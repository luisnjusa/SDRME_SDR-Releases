/*
 * SDRME_SDR DRM decoder: sound "devices" for Dream that are memory queues instead of a sound card.
 * build_drm_lib.sh puts them in Dream's src/sound/soundfactory.cpp in place of the sound card drivers.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#ifndef SDRME_SOUND_H
#define SDRME_SOUND_H

#include "sound/soundinterface.h"
#include <condition_variable>
#include <deque>
#include <mutex>

/* The queues of one decoder. The Dream thread waits on `in`, the caller never waits. */
struct SdrmeQueues
{
    std::mutex m;
    std::condition_variable cv;
    std::deque<short> in;    /* 48 kHz mono receiver signal */
    std::deque<short> out;   /* 48 kHz stereo programme audio, interleaved */
    bool stop = false;
};

/* Set by the decoder thread before it creates the receiver (one receiver per thread). */
extern thread_local SdrmeQueues* sdrmeQueues;

template<class Base> class SdrmeDevice : public Base
{
public:
    SdrmeDevice() : q(sdrmeQueues) {}
    bool Init(int, int, bool) override { return true; }
    void Close() override {}
    std::string GetVersion() override { return "SDRME_SDR"; }
    Base* GetItem() override { return this; }
    void Enumerate(std::vector<std::string>& n, std::vector<std::string>& d, std::string& def) override
    {
        n.assign(1, "sdrme:"); d.assign(1, ""); def = "sdrme:";
    }
    std::string GetItemName() override { return "sdrme:"; }
    void SetItem(std::string) override {}
protected:
    SdrmeQueues* q;
};

class SdrmeSoundIn : public SdrmeDevice<CSoundInInterface>
{
public:
    bool Read(CVector<short>& data, CParameter&) override;
};

class SdrmeSoundOut : public SdrmeDevice<CSoundOutInterface>
{
public:
    bool Write(CVector<short>& data) override;
};

#endif
