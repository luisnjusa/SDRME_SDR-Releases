/*
 * SDRME_SDR DRM decoder: empty stand-in for Dream's src/datadecoding/Journaline.h.
 * Dream's Journaline decoder is by Fraunhofer IIS and free for non-commercial use only, which does not fit the GPL,
 * so SDRME_SDR's build leaves it out. DRM text messages do not need it.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#ifndef SDRME_NO_JOURNALINE_H
#define SDRME_NO_JOURNALINE_H

#include "../GlobalDefinitions.h"
#include "../util/Vector.h"
#include <string>

struct CNewsItem { std::string sText; int iLink; };

class CNews
{
public:
    CNews() : sTitle(""), vecItem(0) {}
    std::string sTitle;
    CVector<CNewsItem> vecItem;
};

class CJournaline
{
public:
    void GetNews(int, CNews&) {}
    void AddDataUnit(CVector<_BINARY>&) {}
    void Reset() {}
    void AddFile(const std::string) {}
};

#endif
