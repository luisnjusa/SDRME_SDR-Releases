/*
 * SDRME_SDR DRM decoder: AAC and xHE-AAC audio through the user's own libfdk-aac, loaded while running.
 * The library is not part of SDRME_SDR. Without it the receiver still shows the station, but plays no sound.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#ifndef SDRME_AAC_LIBRARY_H
#define SDRME_AAC_LIBRARY_H

#include "sourcedecoders/AudioCodec.h"

/* Loads the library (path in UTF-8). Returns an empty string, or what went wrong. */
std::string aacLibraryLoad(const char* path);
bool aacLibraryLoaded();

class AacLibraryCodec : public CAudioCodec
{
public:
    AacLibraryCodec() : h(nullptr), usac(false) {}
    ~AacLibraryCodec() override { DecClose(); }
    std::string DecGetVersion() override { return "FDK-AAC"; }
    bool CanDecode(CAudioParam::EAudCod c) override { return (c == CAudioParam::AC_AAC || c == CAudioParam::AC_xHE_AAC) && aacLibraryLoaded(); }
    bool DecOpen(const CAudioParam& p, int& rate) override;
    EDecError Decode(const std::vector<uint8_t>& frame, uint8_t crc, CVector<_REAL>& l, CVector<_REAL>& r) override;
    void DecClose() override;
    void DecUpdate(CAudioParam&) override {}
    /* receive only */
    std::string EncGetVersion() override { return ""; }
    bool CanEncode(CAudioParam::EAudCod) override { return false; }
    bool EncOpen(const CAudioParam&, unsigned long&, unsigned long&) override { return false; }
    int Encode(CVector<_SAMPLE>&, unsigned long, CVector<uint8_t>&, unsigned long) override { return 0; }
    void EncClose() override {}
    void EncSetBitrate(int) override {}
    void EncUpdate(CAudioParam&) override {}
    std::string fileName(const CParameter&) const override { return ""; }
    void openFile(const CParameter&) override {}
private:
    void* h;
    bool usac;
    std::vector<short> pcm;
};

#endif
