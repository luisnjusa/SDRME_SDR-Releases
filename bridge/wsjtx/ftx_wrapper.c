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
 * - 2026-12-29T18:40:00Z: DXpedition (Fox) messages "K1ABC RR73; W9XYZ <KH1/KH7Z> -08" (type 0.1), which ft8_lib does not
 *   unpack, so they were lost. Also in ftx_encode_tones.
 * - 2026-12-29T19:20:00Z: Contest messages, lost for the same reason: ARRL Field Day (0.3, 0.4), ARRL RTTY Roundup (3) and
 *   EU VHF (5). Layouts and the section / state lists as in WSJT-X's packjt77.f90 (GPL-3.0).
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

#define FTX_WRAPPER_VERSION "sdrme-ftx 1.2 (ft8_lib 9fec6ca)"
#define MAX_CANDIDATES_LIMIT 400
#define MAX_DECODED 200
#define HASHTABLE_SIZE 1024

/* ---------- callsign hash table (as in ft8_lib's demo, larger and with ageing per period) ---------- */
static struct
{
    char callsign[12];
    uint32_t hash; /* 8 MSBs = age in periods, 22 LSBs = hash */
    uint32_t heard; /* goes up with every callsign heard */
} g_hashtable[HASHTABLE_SIZE];
static int g_hash_count = 0;
static uint32_t g_heard = 0;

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
            g_hashtable[idx].heard = ++g_heard;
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
    g_hashtable[idx].heard = ++g_heard;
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

/* ---------- DXpedition (Fox) messages, type i3.n3 = 0.1 ----------
 * "K1ABC RR73; W9XYZ <KH1/KH7Z> -08": the end of one contact and the report of the next.
 * Bits: call 28, call 28, hash of the Fox 10, report 5 (2 n - 30 dB), n3 3, i3 3. */
#define NO_GRID 32401u /* the standard message's code for "no grid or report" */

static uint32_t get_bits(const uint8_t* p, int start, int len)
{
    uint32_t v = 0;
    for (int i = start; i < start + len; ++i)
        v = (v << 1) | ((p[i / 8] >> (7 - i % 8)) & 1u);
    return v;
}

static void put_bits(uint8_t* p, int start, int len, uint32_t v)
{
    for (int i = 0; i < len; ++i)
    {
        uint8_t mask = (uint8_t)(0x80u >> ((start + i) % 8));
        if ((v >> (len - 1 - i)) & 1u)
            p[(start + i) / 8] |= mask;
        else
            p[(start + i) / 8] &= (uint8_t)~mask;
    }
}

/* A short hash (10 or 12 of the 22 bits) fits many callsigns: take the one heard last, like WSJT-X. */
static const char* lookup_short_hash(uint32_t hash, int bits)
{
    int best = -1;
    for (int i = 0; i < HASHTABLE_SIZE; ++i)
        if (g_hashtable[i].callsign[0] != '\0' && ((g_hashtable[i].hash & 0x3FFFFFu) >> (22 - bits)) == hash
            && (best < 0 || g_hashtable[i].heard > g_hashtable[best].heard))
            best = i;
    return best < 0 ? "..." : g_hashtable[best].callsign;
}

/* Two 28-bit callsigns. ft8_lib unpacks them only as part of a message: put them into a standard one. */
static bool unpack_calls(uint32_t n28a, uint32_t n28b, char call_1[20], char call_2[20])
{
    char extra[20];
    ftx_field_t types[FTX_MAX_MESSAGE_FIELDS];
    ftx_message_t std;
    ftx_message_init(&std);
    put_bits(std.payload, 0, 28, n28a);
    put_bits(std.payload, 29, 28, n28b);
    put_bits(std.payload, 59, 15, NO_GRID);
    put_bits(std.payload, 74, 3, 1);
    return ftx_message_decode_std(&std, &g_hash_if, call_1, call_2, extra, types) == FTX_MESSAGE_RC_OK
        && types[0] == FTX_FIELD_CALL && types[1] == FTX_FIELD_CALL;
}

static bool dxpedition_decode(const ftx_message_t* msg, char* text, size_t text_len)
{
    char fox[12], call_1[20], call_2[20];
    strcpy(fox, lookup_short_hash(get_bits(msg->payload, 56, 10), 10)); /* before the two callsigns go into the table */
    if (!unpack_calls(get_bits(msg->payload, 0, 28), get_bits(msg->payload, 28, 28), call_1, call_2))
        return false;
    snprintf(text, text_len, "%s RR73; %s <%s> %+03d", call_1, call_2, fox, 2 * (int)get_bits(msg->payload, 66, 5) - 30);
    return true;
}

static uint32_t g_last_hash;
static void keep_hash(const char* callsign, uint32_t hash)
{
    g_last_hash = hash;
    hashtable_add(callsign, hash);
}

static bool dxpedition_encode(ftx_message_t* msg, const char* text)
{
    char call_1[12], call_2[12], fox[12];
    int report, end = 0;
    if (sscanf(text, "%11s RR73; %11s <%11[^>]> %d%n", call_1, call_2, fox, &report, &end) != 4 || text[end] != '\0'
        || report < -30 || report > 32)
        return false;
    ftx_message_t std;
    ftx_message_init(&std);
    if (ftx_message_encode_std(&std, &g_hash_if, call_1, call_2, "") != FTX_MESSAGE_RC_OK || get_bits(std.payload, 28, 1)
        || get_bits(std.payload, 57, 1))
        return false; /* no room for /R and /P */
    ftx_callsign_hash_interface_t hash_if = { .lookup_hash = hashtable_lookup, .save_hash = keep_hash };
    ftx_message_t other;
    ftx_message_init(&other);
    if (ftx_message_encode_std(&other, &hash_if, "DE", fox, "") != FTX_MESSAGE_RC_OK)
        return false;
    ftx_message_init(msg);
    put_bits(msg->payload, 0, 28, get_bits(std.payload, 0, 28));
    put_bits(msg->payload, 28, 28, get_bits(std.payload, 29, 28));
    put_bits(msg->payload, 56, 10, g_last_hash >> 12);
    put_bits(msg->payload, 66, 5, (uint32_t)(report + 30) / 2);
    put_bits(msg->payload, 71, 3, 1);
    return true;
}

/* ---------- contest messages ---------- */
static const char* const ARRL_SECTIONS[] = {
    "AB", "AK", "AL", "AR", "AZ", "BC", "CO", "CT", "DE", "EB", "EMA", "ENY", "EPA", "EWA", "GA", "GH", "IA", "ID",
    "IL", "IN", "KS", "KY", "LA", "LAX", "NS", "MB", "MDC", "ME", "MI", "MN", "MO", "MS", "MT", "NC", "ND", "NE",
    "NFL", "NH", "NL", "NLI", "NM", "NNJ", "NNY", "TER", "NTX", "NV", "OH", "OK", "ONE", "ONN", "ONS", "OR", "ORG",
    "PAC", "PR", "QC", "RI", "SB", "SC", "SCV", "SD", "SDG", "SF", "SFL", "SJV", "SK", "SNJ", "STX", "SV", "TN",
    "UT", "VA", "VI", "VT", "WCF", "WI", "WMA", "WNY", "WPA", "WTX", "WV", "WWA", "WY", "DX", "PE", "NB",
};
/* US states and Canadian provinces; X01 .. X99 follow */
static const char* const RTTY_STATES[] = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA",
    "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK",
    "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "NB", "NS", "QC", "ON",
    "MB", "SK", "AB", "BC", "NWT", "NF", "LB", "NU", "YT", "PEI", "DC", "DR", "FR", "GD", "GR", "OV", "ZH", "ZL",
};
#define COUNT(a) ((int)(sizeof(a) / sizeof((a)[0])))

/* "WA9XYZ KA1ABC R 16A EMA": transmitters, class and section. Bits: 28, 28, R 1, transmitters 4, class 3, section 7. */
static bool field_day_decode(const ftx_message_t* msg, char* text, size_t text_len)
{
    const uint8_t* p = msg->payload;
    char call_1[20], call_2[20];
    int transmitters = (int)get_bits(p, 57, 4) + (get_bits(p, 71, 3) == 4 ? 17 : 1);
    int section = (int)get_bits(p, 64, 7);
    if (section < 1 || section > COUNT(ARRL_SECTIONS) || !unpack_calls(get_bits(p, 0, 28), get_bits(p, 28, 28), call_1, call_2))
        return false;
    snprintf(text, text_len, "%s %s %s%d%c %s", call_1, call_2, get_bits(p, 56, 1) ? "R " : "", transmitters,
             (char)('A' + get_bits(p, 61, 3)), ARRL_SECTIONS[section - 1]);
    return true;
}

/* "TU; W9XYZ K1ABC R 579 MA" or, from outside the US and Canada, a serial number instead of the state.
 * Bits: TU 1, 28, 28, R 1, report 3, number or state 13. */
static bool rtty_roundup_decode(const ftx_message_t* msg, char* text, size_t text_len)
{
    const uint8_t* p = msg->payload;
    char call_1[20], call_2[20], exchange[8];
    int n = (int)get_bits(p, 61, 13);
    int state = n - 8000;
    if (n >= 1 && n < 8000)
        snprintf(exchange, sizeof(exchange), "%04d", n);
    else if (state >= 1 && state <= COUNT(RTTY_STATES))
        strcpy(exchange, RTTY_STATES[state - 1]);
    else if (state > COUNT(RTTY_STATES) && state <= COUNT(RTTY_STATES) + 99)
        snprintf(exchange, sizeof(exchange), "X%02d", state - COUNT(RTTY_STATES));
    else
        return false;
    if (!unpack_calls(get_bits(p, 1, 28), get_bits(p, 29, 28), call_1, call_2))
        return false;
    snprintf(text, text_len, "%s%s %s %s5%d9 %s", get_bits(p, 0, 1) ? "TU; " : "", call_1, call_2,
             get_bits(p, 57, 1) ? "R " : "", (int)get_bits(p, 58, 3) + 2, exchange);
    return true;
}

/* "<DL1ABC> <G4ABC/P> R 590003 IO91NP": report with serial number, and grid.
 * Bits: hash 12, hash 22, R 1, report 3, serial number 11, grid 25. */
static bool eu_vhf_decode(const ftx_message_t* msg, char* text, size_t text_len)
{
    const uint8_t* p = msg->payload;
    uint32_t n = get_bits(p, 49, 25);
    if (n >= 18u * 18 * 10 * 10 * 24 * 24)
        return false;
    char grid[7] = { 0 };
    grid[5] = (char)('A' + n % 24), n /= 24;
    grid[4] = (char)('A' + n % 24), n /= 24;
    grid[3] = (char)('0' + n % 10), n /= 10;
    grid[2] = (char)('0' + n % 10), n /= 10;
    grid[1] = (char)('A' + n % 18), n /= 18;
    grid[0] = (char)('A' + n);
    snprintf(text, text_len, "<%s> <%s> %s%d%04d %s", lookup_short_hash(get_bits(p, 0, 12), 12),
             lookup_short_hash(get_bits(p, 12, 22), 22), get_bits(p, 34, 1) ? "R " : "", 52 + (int)get_bits(p, 35, 3),
             (int)get_bits(p, 38, 11), grid);
    return true;
}

static bool decode_text(const ftx_message_t* msg, char* text, size_t text_len)
{
    ftx_message_offsets_t offsets;
    switch (ftx_message_get_type(msg))
    {
    case FTX_MESSAGE_TYPE_DXPEDITION:
        return dxpedition_decode(msg, text, text_len);
    case FTX_MESSAGE_TYPE_ARRL_FD:
        return field_day_decode(msg, text, text_len);
    case FTX_MESSAGE_TYPE_ARRL_RTTY:
        return rtty_roundup_decode(msg, text, text_len);
    case FTX_MESSAGE_TYPE_WWROF: /* type 5: WSJT-X uses it for the EU VHF contest */
        return eu_vhf_decode(msg, text, text_len);
    default:
        return ftx_message_decode(msg, &g_hash_if, text, &offsets) == FTX_MESSAGE_RC_OK;
    }
}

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

        char text[72];
        if (!decode_text(&message, text, sizeof(text)))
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
    if (!dxpedition_encode(&msg, text) && ftx_message_encode(&msg, &g_hash_if, text) != FTX_MESSAGE_RC_OK)
        return -1;
    if (protocol == 1)
    {
        ft4_encode(msg.payload, tones);
        return FT4_NN;
    }
    ft8_encode(msg.payload, tones);
    return FT8_NN;
}
