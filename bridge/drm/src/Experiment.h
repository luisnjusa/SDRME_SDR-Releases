/*
 * SDRME_SDR DRM decoder: empty stand-in for Dream's src/datadecoding/Experiment.h, a test class that only prints data
 * and needs the Journaline library (see Journaline.h).
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
#ifndef SDRME_NO_EXPERIMENT_H
#define SDRME_NO_EXPERIMENT_H

#include "../GlobalDefinitions.h"
#include "../util/Vector.h"

class CExperiment
{
public:
    void AddDataUnit(CVector<_BINARY>&) {}
};

#endif
