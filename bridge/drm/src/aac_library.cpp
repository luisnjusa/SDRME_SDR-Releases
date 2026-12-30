/*
 * SDRME_SDR DRM decoder: AAC and xHE-AAC audio through the user's own libfdk-aac (see aac_library.h).
 * Only the few functions of the library's public interface that are needed are declared here.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#include "aac_library.h"

#ifdef _WIN32
# include <windows.h>
#else
# include <dlfcn.h>
#endif

namespace {

const int TRANSPORT_DRM = 12;      /* TT_DRM */
const int TYPE_USAC = 42, TYPE_DRM_USAC = 147; /* AOT_USAC, AOT_DRM_USAC: xHE-AAC */
const int PCM_CAPACITY = 2 * 8192;

/* start of the library's CStreamInfo (public since version 0.1, same in 2.0.x) */
struct StreamInfo
{
    int sampleRate, frameSize, numChannels;
    void* channelType;
    unsigned char* channelIndices;
    int aacSampleRate, profile, aot, channelConfig, bitRate, aacSamplesPerFrame, aacNumChannels, extAot, extSamplingRate;
};

typedef void* (*OpenFn)(int, unsigned);
typedef int (*ConfigFn)(void*, unsigned char*[], const unsigned[]);
typedef int (*FillFn)(void*, unsigned char*[], const unsigned[], unsigned*);
typedef int (*DecodeFn)(void*, short*, int, unsigned);
typedef StreamInfo* (*InfoFn)(void*);
typedef void (*CloseFn)(void*);

struct Library
{
    OpenFn open; ConfigFn config; FillFn fill; DecodeFn decode; InfoFn info; CloseFn close;
} lib;
bool loaded = false;

void* symbol(void* m, const char* name)
{
#ifdef _WIN32
    return reinterpret_cast<void*>(GetProcAddress(static_cast<HMODULE>(m), name));
#else
    return dlsym(m, name);
#endif
}

} // namespace

bool aacLibraryLoaded() { return loaded; }

std::string aacLibraryLoad(const char* path)
{
    if (loaded) return "";
    if (path == nullptr || !*path) return "no AAC library";
#ifdef _WIN32
    wchar_t w[1024];
    if (!MultiByteToWideChar(CP_UTF8, 0, path, -1, w, 1024)) return "bad path";
    /* also finds DLLs that lie next to this one */
    void* m = LoadLibraryExW(w, nullptr, LOAD_WITH_ALTERED_SEARCH_PATH);
    if (!m) return "cannot be loaded (Windows error " + std::to_string(GetLastError()) + ")";
#else
    void* m = dlopen(path, RTLD_NOW | RTLD_LOCAL);
    if (!m) { const char* e = dlerror(); return e ? e : "cannot be loaded"; }
#endif
    lib.open = reinterpret_cast<OpenFn>(symbol(m, "aacDecoder_Open"));
    lib.config = reinterpret_cast<ConfigFn>(symbol(m, "aacDecoder_ConfigRaw"));
    lib.fill = reinterpret_cast<FillFn>(symbol(m, "aacDecoder_Fill"));
    lib.decode = reinterpret_cast<DecodeFn>(symbol(m, "aacDecoder_DecodeFrame"));
    lib.info = reinterpret_cast<InfoFn>(symbol(m, "aacDecoder_GetStreamInfo"));
    lib.close = reinterpret_cast<CloseFn>(symbol(m, "aacDecoder_Close"));
    if (!lib.open || !lib.config || !lib.fill || !lib.decode || !lib.info || !lib.close)
        return "this is not a libfdk-aac library";
    void* probe = lib.open(TRANSPORT_DRM, 3);
    if (!probe) return "this libfdk-aac was built without DRM support";
    lib.close(probe);
    loaded = true;
    return "";
}

bool AacLibraryCodec::DecOpen(const CAudioParam& p, int& rate)
{
    DecClose();
    static const int rates[] = {9600, 12000, 16000, 19200, 24000, 32000, 38400, 48000}; /* EAudSamRat */
    rate = rates[p.eAudioSamplRate];
    if (p.eAudioCoding == CAudioParam::AC_AAC && p.eSBRFlag == CAudioParam::SB_USED) rate *= 2;
    h = lib.open(TRANSPORT_DRM, 3);
    if (!h) return false;
    std::vector<uint8_t> type9 = p.getType9Bytes();
    unsigned char* conf = type9.data();
    unsigned len = unsigned(type9.size());
    if (lib.config(h, &conf, &len) != 0) { DecClose(); return false; }
    const StreamInfo* i = lib.info(h);
    usac = i && (i->aot == TYPE_USAC || i->aot == TYPE_DRM_USAC);
    if (i && i->extSamplingRate > 0) rate = i->extSamplingRate;
    pcm.assign(PCM_CAPACITY, 0);
    return true;
}

CAudioCodec::EDecError
AacLibraryCodec::Decode(const std::vector<uint8_t>& frame, uint8_t crc, CVector<_REAL>& l, CVector<_REAL>& r)
{
    if (!h || frame.empty()) return DECODER_ERROR_UNKNOWN;
    /* AAC: the frame's CRC byte goes first. xHE-AAC: Dream has already checked and removed the CRC. */
    std::vector<uint8_t> data;
    if (!usac) data.push_back(crc);
    data.insert(data.end(), frame.begin(), frame.end());
    unsigned char* p = data.data();
    unsigned size = unsigned(data.size()), left = size;
    if (lib.fill(h, &p, &size, &left) != 0 || left != 0) return DECODER_ERROR_UNKNOWN;
    if (lib.decode(h, pcm.data(), PCM_CAPACITY, 0) != 0) return DECODER_ERROR_CRC;
    const StreamInfo* i = lib.info(h);
    if (!i || i->frameSize <= 0 || i->numChannels < 1 || i->numChannels > 2 ||
        i->frameSize * i->numChannels > PCM_CAPACITY)
        return DECODER_ERROR_UNKNOWN;
    const int n = i->frameSize, ch = i->numChannels;
    l.Init(n, 0.0);
    r.Init(n, 0.0);
    for (int k = 0; k < n; k++)
    {
        l[k] = pcm[size_t(k * ch)];
        r[k] = pcm[size_t(k * ch + ch - 1)];
    }
    return DECODER_ERROR_OK;
}

void AacLibraryCodec::DecClose()
{
    if (h) lib.close(h);
    h = nullptr;
}
