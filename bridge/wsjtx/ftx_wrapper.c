/*
 * SDRME_SDR FT8 / FT4 decoder library (libftx): a thin C API around ft8_lib (Karlis Goba, MIT licence,
 * https://github.com/kgoba/ft8_lib), loaded with ctypes by bridge/wsjtx/ftx_lib.py.
 *
 * Changelog (UTC):
 * - 2026-12-17T01:00:00Z: Created (v0.2.81-alpha, WSJT-X style digital modes). One call decodes one T/R period
 *   (FT8 15 s, FT4 7.5 s) of 12 kHz mono audio and returns one text line per decode:
 *       snr_db \t dt_s \t freq_hz \t score \t message \n
 *   The SNR is measured the WSJT-X way (signal power over the noise in 2500 Hz) from the decoder's own waterfall;
 *   ft8_lib itself only gives a sync score. A callsign hash table is kept between calls (like WSJT-X), so
 *   <hashed> callsigns of later messages are resolved once the full callsign was heard.
 *
 * Build: bridge/wsjtx/build_ftx_lib.sh (MinGW-w64 for Windows, gcc for Linux).
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <common/monitor.h>
#include <ft8/constants.h>
#include <ft8/decode.h>
#include <ft8/encode.h>
#include <ft8/message.h>

#ifdef _WIN32
#define FTX_EXPORT __declspec(dllexport)
#else
#define FTX_EXPORT __attribute__((visibility("default")))
#endif

#define FTX_WRAPPER_VERSION "sdrme-ftx 1.0 (ft8_lib 9fec6ca)"
#define MAX_CANDIDATES_LIMIT 400
#define MAX_DECODED 200
#define HASHTABLE_SIZE 1024

/* ---------- callsign hash table (as in ft8_lib's demo, larger and with ageing per period) ---------- */
static struct
{
    char callsign[12];
    uint32_t hash; /* 8 MSBs = age in periods, 22 LSBs = hash */
} g_hashtable[HASHTABLE_SIZE];
static int g_hash_count = 0;

static void hashtable_add(const char* callsign, uint32_t hash)
{
    uint16_t hash10 = (hash >> 12) & 0x3FFu;
    int idx = (hash10 * 23) % HASHTABLE_SIZE;
    int probes = 0;
    while (g_hashtable[idx].callsign[0] != '\0' && probes < HASHTABLE_SIZE)
    {
        if (((g_hashtable[idx].hash & 0x3FFFFFu) == hash) && strcmp(g_hashtable[idx].callsign, callsign) == 0)
        {
            g_hashtable[idx].hash &= 0x3FFFFFu; /* heard again: age 0 */
            return;
        }
        idx = (idx + 1) % HASHTABLE_SIZE;
        probes++;
    }
    if (probes >= HASHTABLE_SIZE)
        return; /* full */
    g_hash_count++;
    strncpy(g_hashtable[idx].callsign, callsign, 11);
    g_hashtable[idx].callsign[11] = '\0';
    g_hashtable[idx].hash = hash & 0x3FFFFFu;
}

static bool hashtable_lookup(ftx_callsign_hash_type_t hash_type, uint32_t hash, char* callsign)
{
    uint8_t shift = (hash_type == FTX_CALLSIGN_HASH_10_BITS) ? 12 : (hash_type == FTX_CALLSIGN_HASH_12_BITS ? 10 : 0);
    uint16_t hash10 = (hash >> (12 - shift)) & 0x3FFu;
    int idx = (hash10 * 23) % HASHTABLE_SIZE;
    int probes = 0;
    while (g_hashtable[idx].callsign[0] != '\0' && probes < HASHTABLE_SIZE)
    {
        if (((g_hashtable[idx].hash & 0x3FFFFFu) >> shift) == hash)
        {
            strcpy(callsign, g_hashtable[idx].callsign);
            return true;
        }
        idx = (idx + 1) % HASHTABLE_SIZE;
        probes++;
    }
    callsign[0] = '\0';
    return false;
}

static void hashtable_age(uint8_t max_age)
{
    for (int i = 0; i < HASHTABLE_SIZE; ++i)
    {
        if (g_hashtable[i].callsign[0] == '\0')
            continue;
        uint8_t age = (uint8_t)(g_hashtable[i].hash >> 24);
        if (age > max_age)
        {
            g_hashtable[i].callsign[0] = '\0';
            g_hashtable[i].hash = 0;
            g_hash_count--;
        }
        else
        {
            g_hashtable[i].hash = (((uint32_t)age + 1u) << 24) | (g_hashtable[i].hash & 0x3FFFFFu);
        }
    }
}

static ftx_callsign_hash_interface_t g_hash_if = { .lookup_hash = hashtable_lookup, .save_hash = hashtable_add };

/* ---------- SNR from the waterfall ---------- */
static float wf_db(const ftx_waterfall_t* wf, int block, int time_sub, int freq_sub, int bin)
{
    if (block < 0 || block >= wf->num_blocks || bin < 0 || bin >= wf->num_bins)
        return NAN;
    size_t off = (((size_t)block * wf->time_osr + time_sub) * wf->freq_osr + freq_sub) * wf->num_bins + bin;
    return ((float)wf->mag[off] - 240.0f) / 2.0f;
}

static int cmp_float(const void* a, const void* b)
{
    float fa = *(const float*)a, fb = *(const float*)b;
    return (fa > fb) - (fa < fb);
}

/* WSJT-X style SNR (dB in 2500 Hz): mean power of the decoded tones over the median power of the band. */
static float estimate_snr(const monitor_t* mon, const ftx_candidate_t* cand, const ftx_message_t* msg, ftx_protocol_t protocol)
{
    const ftx_waterfall_t* wf = &mon->wf;
    uint8_t tones[FT4_NN > FT8_NN ? FT4_NN : FT8_NN];
    int nn = (protocol == FTX_PROTOCOL_FT4) ? FT4_NN : FT8_NN;
    if (protocol == FTX_PROTOCOL_FT4)
        ft4_encode(msg->payload, tones);
    else
        ft8_encode(msg->payload, tones);

    double sig = 0.0;
    int nsig = 0;
    int first_block = cand->time_offset, last_block = cand->time_offset + nn;
    for (int k = 0; k < nn; ++k)
    {
        /* FT4: tones[0] and tones[104] are the ramp symbols (no power worth measuring) */
        if (protocol == FTX_PROTOCOL_FT4 && (k == 0 || k == nn - 1))
            continue;
        int block = cand->time_offset + k;
        float db = wf_db(wf, block, cand->time_sub, cand->freq_sub, cand->freq_offset + tones[k]);
        if (!isnan(db))
        {
            sig += pow(10.0, db / 10.0);
            nsig++;
        }
    }
    if (nsig < nn / 3)
        return -24.0f;
    sig /= nsig;

    /* noise: median bin power over the message's time span, all bins */
    if (first_block < 0)
        first_block = 0;
    if (last_block > wf->num_blocks)
        last_block = wf->num_blocks;
    int nb = wf->num_bins;
    int span = last_block - first_block;
    if (span <= 0 || nb <= 0)
        return -24.0f;
    int step = span > 20 ? span / 20 : 1;
    int count = 0;
    float* vals = (float*)malloc(sizeof(float) * (size_t)nb * (span / step + 1));
    if (!vals)
        return -24.0f;
    for (int b = first_block; b < last_block; b += step)
        for (int bin = 0; bin < nb; ++bin)
            vals[count++] = wf_db(wf, b, cand->time_sub, cand->freq_sub, bin);
    qsort(vals, count, sizeof(float), cmp_float);
    float noise_db = vals[count / 2];
    free(vals);
    /* the median of exponentially distributed noise power is ln2 = -1.59 dB below its mean */
    double noise = pow(10.0, (noise_db + 1.59) / 10.0);
    double ratio = sig / noise - 1.0;
    if (ratio < 1e-4)
        ratio = 1e-4;
    double bin_hz = 1.0 / mon->symbol_period; /* tone spacing = FFT bin width */
    float snr = (float)(10.0 * log10(ratio) - 10.0 * log10(2500.0 / bin_hz));
    if (snr < -28.0f)
        snr = -28.0f;
    return snr;
}

/* ---------- public API ---------- */
FTX_EXPORT const char* ftx_version(void)
{
    return FTX_WRAPPER_VERSION;
}

FTX_EXPORT void ftx_reset_hashes(void)
{
    memset(g_hashtable, 0, sizeof(g_hashtable));
    g_hash_count = 0;
}

FTX_EXPORT int ftx_hash_count(void)
{
    return g_hash_count;
}

/*
 * Decode one T/R period. samples: mono float audio (any scale), sample_rate: 12000 (block sizes must be whole),
 * protocol: 0 = FT8, 1 = FT4. f_min / f_max: audio band to search (Hz). max_candidates: 1..400 (WSJT-X-like depth:
 * 100 fast, 200 normal, 400 deep), ldpc_iterations: 10..100. time_osr / freq_osr: 1..4 (2 = ft8_lib default).
 * out: text lines (see top of file). Returns the number of decodes, or -1 on bad arguments.
 */
FTX_EXPORT int ftx_decode(const float* samples, int num_samples, int sample_rate, int protocol, float f_min, float f_max,
                          int max_candidates, int ldpc_iterations, int time_osr, int freq_osr, float dt_nominal, char* out,
                          int out_len)
{
    if (!samples || num_samples <= 0 || sample_rate <= 0 || !out || out_len <= 0)
        return -1;
    out[0] = '\0';
    if (max_candidates < 1)
        max_candidates = 1;
    if (max_candidates > MAX_CANDIDATES_LIMIT)
        max_candidates = MAX_CANDIDATES_LIMIT;
    if (ldpc_iterations < 5)
        ldpc_iterations = 5;
    if (time_osr < 1 || time_osr > 4)
        time_osr = 2;
    if (freq_osr < 1 || freq_osr > 4)
        freq_osr = 2;
    ftx_protocol_t proto = protocol == 1 ? FTX_PROTOCOL_FT4 : FTX_PROTOCOL_FT8;

    monitor_t mon;
    monitor_config_t cfg = {
        .f_min = f_min, .f_max = f_max, .sample_rate = sample_rate, .time_osr = time_osr, .freq_osr = freq_osr, .protocol = proto
    };
    monitor_init(&mon, &cfg);
    for (int pos = 0; pos + mon.block_size <= num_samples; pos += mon.block_size)
        monitor_process(&mon, samples + pos);

    ftx_candidate_t* cands = (ftx_candidate_t*)malloc(sizeof(ftx_candidate_t) * max_candidates);
    if (!cands)
    {
        monitor_free(&mon);
        return -1;
    }
    int num_cand = ftx_find_candidates(&mon.wf, max_candidates, cands, 10);

    static ftx_message_t decoded[MAX_DECODED];
    static ftx_message_t* slots[MAX_DECODED];
    for (int i = 0; i < MAX_DECODED; ++i)
        slots[i] = NULL;
    int num_decoded = 0;
    int used = 0;

    for (int idx = 0; idx < num_cand && num_decoded < MAX_DECODED; ++idx)
    {
        const ftx_candidate_t* cand = &cands[idx];
        ftx_message_t message;
        ftx_decode_status_t status;
        if (!ftx_decode_candidate(&mon.wf, cand, ldpc_iterations, &message, &status))
            continue;
        int h = message.hash % MAX_DECODED;
        bool dup = false;
        while (slots[h] != NULL)
        {
            if (slots[h]->hash == message.hash && memcmp(slots[h]->payload, message.payload, sizeof(message.payload)) == 0)
            {
                dup = true;
                break;
            }
            h = (h + 1) % MAX_DECODED;
        }
        if (dup)
            continue;
        decoded[h] = message;
        slots[h] = &decoded[h];
        num_decoded++;

        char text[FTX_MAX_MESSAGE_LENGTH + 8];
        ftx_message_offsets_t offsets;
        if (ftx_message_decode(&message, &g_hash_if, text, &offsets) != FTX_MESSAGE_RC_OK)
            continue; /* not a valid message (rare: CRC passed on garbage) */
        float freq_hz = (mon.min_bin + cand->freq_offset + (float)cand->freq_sub / mon.wf.freq_osr) / mon.symbol_period;
        float time_s = (cand->time_offset + (float)cand->time_sub / mon.wf.time_osr) * mon.symbol_period;
        float snr = estimate_snr(&mon, cand, &message, proto);
        int n = snprintf(out + used, out_len - used, "%.1f\t%.2f\t%.1f\t%d\t%s\n", snr, time_s - dt_nominal, freq_hz,
                         (int)cand->score, text);
        if (n < 0 || n >= out_len - used)
            break;
        used += n;
    }
    hashtable_age(60);
    free(cands);
    monitor_free(&mon);
    return num_decoded;
}

/*
 * Message text -> channel symbols (tones 0..7 for FT8, 0..3 for FT4), used by the self-test and the synthetic test
 * signal generator. Returns the number of symbols (79 / 105) or -1 when the text cannot be packed.
 */
FTX_EXPORT int ftx_encode_tones(const char* text, int protocol, uint8_t* tones)
{
    ftx_message_t msg;
    ftx_message_init(&msg);
    if (ftx_message_encode(&msg, &g_hash_if, text) != FTX_MESSAGE_RC_OK)
        return -1;
    if (protocol == 1)
    {
        ft4_encode(msg.payload, tones);
        return FT4_NN;
    }
    ft8_encode(msg.payload, tones);
    return FT8_NN;
}
