/*
 * SDRME_SDR DRM decoder: C interface around the Dream DRM receiver, loaded by bridge/drm/drm_lib.py.
 *
 * Signal in: 48 kHz, 16-bit, mono, real, with the DRM signal somewhere around 10 kHz (the VFO of the app is at 10 kHz).
 * Sound out: 48 kHz, 16-bit, stereo. Status: a JSON text. Dream runs in its own thread, so no call waits for it.
 * One receiver at a time: Dream keeps its codec list and FFT plans in global variables.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#include "DrmReceiver.h"
#include "util/Settings.h"
#include "tables/TableFAC.h"
#include "sdrme_sound.h"
#include "aac_library.h"

#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <thread>

#ifdef _WIN32
# define API extern "C" __declspec(dllexport)
#else
# define API extern "C" __attribute__((visibility("default")))
#endif

thread_local SdrmeQueues* sdrmeQueues = nullptr;

namespace {

const size_t RATE = 48000;
const size_t MAX_IN = 4 * RATE;            /* unread signal beyond this is dropped */
const size_t MAX_OUT = 2 * 4 * RATE;       /* unread sound beyond this is dropped */
const double SIGNAL_CENTRE_HZ = 10000.0;   /* where the app puts the VFO */
const double SEARCH_WIDTH_HZ = 14000.0;    /* the signal's reference frequency may be 7 kHz off the VFO */

std::string quote(const std::string& s)
{
    std::string o = "\"";
    for (unsigned char c : s)
    {
        if (c == '"' || c == '\\') { o += '\\'; o += char(c); }
        else if (c < 0x20) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); o += b; }
        else o += char(c);
    }
    return o + "\"";
}

std::string number(double v, int digits)
{
    if (!std::isfinite(v)) return "null";
    char b[40];
    snprintf(b, sizeof b, "%.*f", digits, v);
    for (char* p = b; *p; p++) if (*p == ',') *p = '.';
    return b;
}

/* Dream's status lights: 0 nothing, 1 bad, 2 partly, 3 good */
int light(ETypeRxStatus s)
{
    return s == RX_OK ? 3 : s == DATA_ERROR ? 2 : s == CRC_ERROR ? 1 : 0;
}

} // namespace

struct SdrmeDrm
{
    SdrmeQueues q;
    std::thread worker;
    std::mutex sm;
    std::string status = "{}";
    std::string error;
    std::atomic<int> service{-1};
    std::atomic<bool> restart{false};

    void run();
    void report(CDRMReceiver& rx);
};

static std::atomic<bool> inUse{false};

bool SdrmeSoundIn::Read(CVector<short>& data, CParameter&)
{
    const size_t n = size_t(data.Size()) / 2;
    std::unique_lock<std::mutex> l(q->m);
    q->cv.wait(l, [&] { return q->stop || q->in.size() >= n; });
    /* when stopping, feed silence so that Dream comes back from its processing step */
    for (size_t i = 0; i < n; i++)
    {
        const short v = q->stop ? 0 : q->in[i];
        data[int(2 * i)] = v;
        data[int(2 * i + 1)] = v;
    }
    if (!q->stop) q->in.erase(q->in.begin(), q->in.begin() + long(n));
    return false; /* false = no error */
}

bool SdrmeSoundOut::Write(CVector<short>& data)
{
    std::lock_guard<std::mutex> l(q->m);
    for (int i = 0; i < data.Size(); i++) q->out.push_back(data[i]);
    while (q->out.size() > MAX_OUT) q->out.pop_front();
    return false;
}

void SdrmeDrm::report(CDRMReceiver& rx)
{
    CParameter& P = *rx.GetParameters();
    const bool signal = rx.GetAcquiState() == AS_WITH_SIGNAL;
    std::string j = "{\"signal\":";
    j += signal ? "true" : "false";
    j += ",\"time\":" + std::to_string(light(P.ReceiveStatus.TSync.GetStatus()));
    j += ",\"frame\":" + std::to_string(light(P.ReceiveStatus.FSync.GetStatus()));
    j += ",\"fac\":" + std::to_string(light(P.ReceiveStatus.FAC.GetStatus()));
    j += ",\"sdc\":" + std::to_string(light(P.ReceiveStatus.SDC.GetStatus()));
    j += ",\"audio\":" + std::to_string(light(P.ReceiveStatus.SLAudio.GetStatus()));
    if (signal)
    {
        static const char* const modes[] = {"A", "B", "C", "D"};
        static const char* const widths[] = {"4.5", "5", "9", "10", "18", "20"};
        const int m = int(P.GetWaveMode()), o = int(P.GetSpectrumOccup());
        j += ",\"snr\":" + number(P.GetSNR(), 1);
        j += ",\"mer\":" + number(P.rMER, 1);
        j += ",\"offsetHz\":" + number(P.GetDCFrequency() - SIGNAL_CENTRE_HZ, 1);
        if (m >= 0 && m < 4) j += std::string(",\"mode\":\"") + modes[m] + "\"";
        if (o >= 0 && o < 6) j += std::string(",\"bandwidthKHz\":") + widths[o];
        j += std::string(",\"qam\":") + (P.eMSCCodingScheme == CS_2_SM ? "16" : "64");
        j += std::string(",\"interleaver\":") + (P.eSymbolInterlMode == CParameter::SI_LONG ? "\"2 s\"" : "\"0.4 s\"");
        if (P.iYear > 0)
        {
            char b[32];
            snprintf(b, sizeof b, "%04d-%02d-%02dT%02d:%02dZ", P.iYear, P.iMonth, P.iDay, P.iUTCHour, P.iUTCMin);
            j += std::string(",\"utc\":\"") + b + "\"";
        }
        j += ",\"selected\":" + std::to_string(P.GetCurSelAudioService());
        j += ",\"services\":[";
        bool first = true;
        for (int i = 0; i < MAX_NUM_SERVICES; i++)
        {
            CService& s = P.Service[unsigned(i)];
            if (!s.IsActive()) continue;
            const bool audio = s.eAudDataFlag == CService::SF_AUDIO;
            const CAudioParam& a = s.AudioParam;
            if (!first) j += ",";
            first = false;
            j += "{\"index\":" + std::to_string(i);
            j += std::string(",\"kind\":\"") + (audio ? "audio" : "data") + "\"";
            j += ",\"label\":" + quote(s.strLabel);
            j += ",\"kbps\":" + number(P.GetBitRateKbps(i, !audio), 1);
            std::string lang = s.strLanguageCode.empty() || s.strLanguageCode == "---"
                ? (s.iLanguage > 0 && s.iLanguage < LEN_TABLE_LANGUAGE_CODE ? strTableLanguageCode[s.iLanguage] : "")
                : GetISOLanguageName(s.strLanguageCode);
            j += ",\"language\":" + quote(lang);
            if (!s.strCountryCode.empty() && s.strCountryCode != "--")
                j += ",\"country\":" + quote(GetISOCountryName(s.strCountryCode));
            if (audio)
            {
                if (s.iServiceDescr > 0 && s.iServiceDescr < LEN_TABLE_PROG_TYPE_CODE)
                    j += ",\"programme\":" + quote(strTableProgTypCod[s.iServiceDescr]);
                const char* codec = a.eAudioCoding == CAudioParam::AC_AAC ? "AAC"
                    : a.eAudioCoding == CAudioParam::AC_xHE_AAC ? "xHE-AAC"
                    : a.eAudioCoding == CAudioParam::AC_OPUS ? "Opus" : "other";
                j += std::string(",\"codec\":\"") + codec + "\"";
                j += std::string(",\"sbr\":") + (a.eSBRFlag == CAudioParam::SB_USED ? "true" : "false");
                j += std::string(",\"stereo\":") + (a.eAudioMode == CAudioParam::AM_MONO ? "false" : "true");
                j += ",\"text\":" + quote(a.strTextMessage);
            }
            j += "}";
        }
        j += "]";
    }
    j += "}";
    std::lock_guard<std::mutex> l(sm);
    status.swap(j);
}

void SdrmeDrm::run()
{
    sdrmeQueues = &q;
    try
    {
        CSettings settings;
        settings.Put("command", "fracwincent", SIGNAL_CENTRE_HZ);
        settings.Put("command", "fracwinsize", SEARCH_WIDTH_HZ);
        settings.Put("Receiver", "samplerateaud", int(RATE));
        settings.Put("Receiver", "sampleratesig", int(RATE));
        settings.Put("Receiver", "mlciter", 4);     /* the most careful error correction, still a few % of a core */
        settings.Put("Receiver", "filter", true);   /* removes neighbours once the signal is found */
        settings.Put("Receiver", "reverb", false);
        CDRMReceiver rx(&settings);
        rx.LoadSettings();
        auto last = std::chrono::steady_clock::now();
        for (bool again = true; again;)
        {
            rx.InitReceiverMode();
            rx.SetInStartMode();
            restart = false;
            for (;;)
            {
                rx.process();
                {
                    std::lock_guard<std::mutex> l(q.m);
                    if (q.stop) { again = false; break; }
                }
                if (restart) break;
                const int s = service.exchange(-1);
                if (s >= 0) rx.GetParameters()->SetCurSelAudioService(s);
                const auto now = std::chrono::steady_clock::now();
                if (now - last > std::chrono::milliseconds(200)) { last = now; report(rx); }
            }
        }
        rx.CloseSoundInterfaces();
    }
    catch (const CGenErr& e) { std::lock_guard<std::mutex> l(sm); error = e.strError; }
    catch (const std::exception& e) { std::lock_guard<std::mutex> l(sm); error = e.what(); }
    catch (...) { std::lock_guard<std::mutex> l(sm); error = "the DRM decoder stopped"; }
}

/* Returns 1 when the AAC library is loaded, otherwise 0 and the reason in err. */
API int sdrme_drm_load_aac(const char* path, char* err, int cap)
{
    const std::string e = aacLibraryLoad(path);
    if (err && cap > 0) snprintf(err, size_t(cap), "%s", e.c_str());
    return e.empty() ? 1 : 0;
}

API SdrmeDrm* sdrme_drm_open(void)
{
    if (inUse.exchange(true)) return nullptr;
    SdrmeDrm* d = new SdrmeDrm;
    d->worker = std::thread([d] { d->run(); });
    return d;
}

API void sdrme_drm_close(SdrmeDrm* d)
{
    if (!d) return;
    {
        std::lock_guard<std::mutex> l(d->q.m);
        d->q.stop = true;
    }
    d->q.cv.notify_all();
    d->worker.join();
    delete d;
    inUse = false;
}

/* Returns how many samples wait to be decoded. */
API int sdrme_drm_push(SdrmeDrm* d, const short* x, int n)
{
    std::lock_guard<std::mutex> l(d->q.m);
    if (n > 0 && d->q.in.size() + size_t(n) <= MAX_IN) d->q.in.insert(d->q.in.end(), x, x + n);
    d->q.cv.notify_all();
    return int(d->q.in.size());
}

/* Copies up to `frames` stereo frames of decoded sound; returns how many. */
API int sdrme_drm_pull(SdrmeDrm* d, short* x, int frames)
{
    std::lock_guard<std::mutex> l(d->q.m);
    const size_t n = std::min(size_t(frames > 0 ? frames : 0) * 2, d->q.out.size());
    std::copy(d->q.out.begin(), d->q.out.begin() + long(n), x);
    d->q.out.erase(d->q.out.begin(), d->q.out.begin() + long(n));
    return int(n / 2);
}

/* JSON status, or {"error":"..."} when the decoder stopped. Returns its length (without the end mark). */
API int sdrme_drm_status(SdrmeDrm* d, char* out, int cap)
{
    std::lock_guard<std::mutex> l(d->sm);
    const std::string s = d->error.empty() ? d->status : "{\"error\":" + quote(d->error) + "}";
    if (out && cap > 0) snprintf(out, size_t(cap), "%s", s.c_str());
    return int(s.size());
}

API void sdrme_drm_select(SdrmeDrm* d, int service) { d->service = service; }

/* Look for a signal from the start (after a frequency change). */
API void sdrme_drm_restart(SdrmeDrm* d)
{
    {
        std::lock_guard<std::mutex> l(d->q.m);
        d->q.in.clear();
        d->q.out.clear();
    }
    d->restart = true;
}
