#!/usr/bin/env python3
"""
RADE callsign text: the V1 End-of-Over "EOO" text channel and (since 2026-12-23) the V2 streamed text channel, receive
side plus the matching transmit encoders used by the tests. A Python port of freedv-backend's src/pipeline/rade_text.cpp + ldpc_decode.cpp + ldpc_encode.cpp + HRA_56_56.h
(BSD-2-Clause, Copyright (c) 2026 Mooneer Salem; see LICENSE-rade-text.txt), so FreeDV-GUI / FreeDV Reporter callsigns
sent in RADE overs show up in SDRME_SDR.

Over-the-air format (one EOO frame at the end of every over):
  8-bit CRC-8 (poly 0x1D) + up to 8 characters x 6 bits = 56 message bits -> LDPC(112,56) (HRA_56_56) -> bit-pair
  interleaver (b = 37) -> 56 QPSK symbols on the axes: 00 -> (1,0), 01 -> (0,1), 10 -> (0,-1), 11 -> (-1,0).
  The rest of the EOO carries the known symbol (1,0); its spread gives the noise variance for the LLRs.
  6-bit characters: 1-9 = ASCII 38-46, 10-19 = '0'-'9', 20-45 = 'A'-'Z', 46 = '/'.
Receive: soft QPSK symbols -> de-interleave -> normalise (amplitude kept) -> max* log-MAP LLRs -> sum-product BP
  (30 iterations) -> converged and CRC ok -> callsign.

RADE V2 (FreeDV 3.x) has no EOO text. It sends one BPSK symbol with every 40 ms modem frame (~25 bit/s) and repeats the
text for the whole over, so the callsign appears about 5 to 10 s into an over:
  8-bit CRC-8 (over framing + characters) + last-block flag + 2-bit block index + 8 characters as one base-38 number
  (42 bits) + 3 reserved bits = 56 bits -> the same LDPC(112,56) -> bit interleaver (b = 37) -> 0 = +1, 1 = -1.
  Characters: 0 = end, 1-10 = '0'-'9', 11-36 = 'A'-'Z', 37 = '/'. Up to 4 blocks (32 characters), sent in turn.
Receive (class V2TextDecoder): a sliding 112-symbol window tried at every symbol, one search over all rotations of the
  first full window, and the sum of repeated copies for weak signals. The original's slip tracking is left out:
  freedv_libs.RadeDecoder counts samples and fills missing symbols with 0 (unknown), so the text keeps its place.

Changelog (UTC):
- 2026-12-23T19:17:00Z: RADE V2 text (V2TextDecoder, encode_v2_symbols), ported from freedv-backend 43761e3.
- 2026-12-15T23:20:00Z: Created (v0.2.65-alpha, FreeDV decoder).
"""

import numpy as np

TOTAL_BITS = 112
N_SYMS = TOTAL_BITS // 2
MAX_LEN = 8
INTERLEAVER_B = 37
LLR_MAX = 10000.0

# HRA_56_56 parity check matrix, one row per check node, 112 columns as a hex number (MSB = column 0)
_HRA_HEX = (
    "1004000000800080000000000000",
    "00000000800402c0000000000000",
    "0000040002020060000000000000",
    "4000002000100030000000000000",
    "0200000000200118000000000000",
    "001004000004000c000000000000",
    "0002300000000006000000000000",
    "0000000000880203000000000000",
    "0401080000000001800000000000",
    "4000020001000000c00000000000",
    "0100000208000000600000000000",
    "1000000000001800300000000000",
    "a008000000000000180000000000",
    "03000001000000000c0000000000",
    "0000100000003000060000000000",
    "0048040000000000030000000000",
    "4000000300000000018000000000",
    "802001000000000000c000000000",
    "0000001200100000006000000000",
    "0200000010400000003000000000",
    "2020000000008000001800000000",
    "0000009004000000000c00000000",
    "0000400400010000000600000000",
    "0000290000000000000300000000",
    "0000800004000100000180000000",
    "00020040000100000000c0000000",
    "0100000000404000000060000000",
    "0008000802000000000030000000",
    "0080024000000000000018000000",
    "001000008000400000000c000000",
    "0000000002080400000006000000",
    "0400204000000000000003000000",
    "0000801008000000000001800000",
    "0000000101000100000000c00000",
    "2044000000000000000000600000",
    "0400022000000000000000300000",
    "0040000000840000000000180000",
    "00004080001000000000000c0000",
    "1000000800080000000000060000",
    "0000000050200000000000030000",
    "8000000800000800000000018000",
    "000400000000900000000000c000",
    "0080000005000000000000006000",
    "0820080000000000000000003000",
    "0002000400002000000000001800",
    "0010000000420000000000000c00",
    "0801000400000000000000000600",
    "0000000028004000000000000300",
    "080000000000a000000000000180",
    "00008000202000000000000000c0",
    "0001402000000000000000000060",
    "0000000010020400000000000030",
    "0000110000000800000000000018",
    "008000800001000000000000000c",
    "0000000040000600000000000006",
    "00000000e0000000000000000003"
)
H = np.array([[int(b) for b in format(int(h, 16), "0112b")] for h in _HRA_HEX], dtype=np.uint8)
_EDGES = np.argwhere(H == 1)                         # (check, var) per edge, row-major like the C++ graph
_CHECK_EDGES = [np.nonzero(_EDGES[:, 0] == i)[0] for i in range(56)]
_VAR_EDGES = [np.nonzero(_EDGES[:, 1] == j)[0] for j in range(TOTAL_BITS)]


def _crc8(data):
    crc = 0
    for ch in data:
        if ch == 0:
            break
        crc ^= ch
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1D) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def _to_ota(text):
    out = []
    for c in text[:MAX_LEN]:
        o = ord(c.upper())
        if 38 <= o <= 46:
            out.append(o - 37)
        elif c == "/":
            out.append(46)
        elif "0" <= c <= "9":
            out.append(o - ord("0") + 10)
        elif "A" <= c.upper() <= "Z":
            out.append(o - ord("A") + 20)
    return out


def _from_ota(codes):
    s = ""
    for v in codes:
        if v == 0:
            break
        if v <= 9:
            s += chr(v + 37)
        elif v <= 19:
            s += chr(v - 10 + ord("0"))
        elif v <= 45:
            s += chr(v - 20 + ord("A"))
        elif v == 46:
            s += "/"
    return s


def ldpc_encode(msg56):
    cw = np.zeros(TOTAL_BITS, dtype=np.uint8)
    cw[:56] = msg56
    for i in range(56):
        ctr = int(np.dot(cw[:56].astype(int), H[i, :56].astype(int)))
        if i > 0:
            ctr += int(cw[56 + i - 1])
        cw[56 + i] = ctr & 1
    return cw


def encode_eoo_bits(callsign, n_eoo_bits):
    """Transmit side (tests): callsign -> n_eoo_bits floats (I,Q pairs) for rade_tx_set_eoo_bits()."""
    codes = _to_ota(callsign)
    raw = codes + [0] * (MAX_LEN - len(codes))
    crc = _crc8(bytes(raw))
    msg = np.zeros(56, dtype=np.uint8)
    for b in range(8):
        msg[b] = (crc >> b) & 1
    for k in range(8, 56):
        n = k - 8
        msg[k] = (raw[n // 6] >> (n % 6)) & 1
    cw = ldpc_encode(msg)
    inter = np.zeros(TOTAL_BITS, dtype=np.uint8)
    for i in range(N_SYMS):
        j = (INTERLEAVER_B * i) % N_SYMS
        inter[2 * j] = cw[2 * i]
        inter[2 * j + 1] = cw[2 * i + 1]
    out = np.zeros(n_eoo_bits, dtype=np.float32)
    table = {(0, 0): (1, 0), (0, 1): (0, 1), (1, 0): (0, -1), (1, 1): (-1, 0)}
    for i in range(N_SYMS):
        out[2 * i], out[2 * i + 1] = table[(int(inter[2 * i]), int(inter[2 * i + 1]))]
    for k in range(TOTAL_BITS, n_eoo_bits):
        out[k] = 0.0 if k % 2 else 1.0
    return out


def _max_star(x, y):
    m = np.maximum(x, y)
    d = np.abs(x - y)
    return m + np.where(d <= 2.45, -0.24 * d + 0.596, np.where(d <= 3.5, 0.048, 0.0))


def _llrs(syms, amps, noise_var):
    mean_amp = float(np.mean(amps))
    esno = 1.0 / (2.0 * noise_var)
    a = (amps / mean_amp) ** 2
    pts = [(1, 0), (0, 1), (0, -1), (-1, 0)]
    lk = [-esno * a * ((syms.real - r) ** 2 + (syms.imag - i) ** 2) for r, i in pts]
    neg = np.full(N_SYMS, -LLR_MAX)
    den0 = _max_star(_max_star(neg, lk[0]), lk[1])
    num0 = _max_star(_max_star(neg, lk[2]), lk[3])
    den1 = _max_star(_max_star(neg, lk[0]), lk[2])
    num1 = _max_star(_max_star(neg, lk[1]), lk[3])
    llr = np.empty(TOTAL_BITS)
    llr[0::2] = -np.clip(num0 - den0, -LLR_MAX, LLR_MAX)
    llr[1::2] = -np.clip(num1 - den1, -LLR_MAX, LLR_MAX)
    return llr


def _phi(x):
    x = np.asarray(x, dtype=np.float64)
    out = np.full(x.shape, LLR_MAX)
    ok = x >= 1e-10
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        ex = np.exp(x[ok])
        v = np.log((ex + 1.0) / (ex - 1.0))
    v[~np.isfinite(v)] = LLR_MAX
    out[ok] = v
    return out


def ldpc_decode(syms, amps, noise_var, max_iter=30):
    noise_var = max(noise_var, 1e-10)
    llr_ch = _llrs(syms, amps, noise_var)
    m_vc = llr_ch[_EDGES[:, 1]].copy()
    m_cv = np.zeros(len(_EDGES))
    msg = np.zeros(TOTAL_BITS, dtype=np.uint8)
    for _ in range(max_iter):
        for ce in _CHECK_EDGES:
            v = m_vc[ce]
            sgn = np.where(v >= 0, 1, -1)
            total_sign = int(np.prod(sgn))
            ph = np.maximum(0.0, _phi(np.abs(v)))
            s = float(np.sum(ph))
            m_cv[ce] = np.clip(sgn * total_sign * np.maximum(0.0, _phi(s - _phi(np.abs(v)))), -LLR_MAX, LLR_MAX)
        tot = llr_ch.copy()
        for j, ve in enumerate(_VAR_EDGES):
            tot[j] += np.sum(m_cv[ve])
        for j, ve in enumerate(_VAR_EDGES):
            m_vc[ve] = np.clip(tot[j] - m_cv[ve], -LLR_MAX, LLR_MAX)
        msg = (tot < 0).astype(np.uint8)
        if not np.any((H.astype(int) @ msg.astype(int)) % 2):
            return msg, True
    return msg, False


def decode_eoo(eoo_bits):
    """eoo_bits: the rade_rx() eoo_out[] floats (I,Q pairs). Returns the callsign, or None (no convergence / bad CRC)."""
    raw = np.asarray(eoo_bits, dtype=np.float32)
    sym_all = raw[0::2] + 1j * raw[1::2]
    sym_size = len(sym_all)
    if sym_size < N_SYMS:
        return None
    idx = (INTERLEAVER_B * np.arange(N_SYMS)) % N_SYMS
    syms = sym_all[idx].copy()
    extra = sym_all[N_SYMS:]
    amp_x = np.abs(extra)
    good = amp_x > 0
    ss = float(np.sum((1 - extra.real[good] / amp_x[good]) ** 2 + (extra.imag[good] / amp_x[good]) ** 2))
    ss_cnt = 2 * int(np.sum(good))
    noise_var = ss / (ss_cnt - 1) if ss_cnt > 1 else 1.0
    amps = np.abs(syms)
    amps[amps == 0] = 1e-9
    syms = syms / amps
    msg, converged = ldpc_decode(syms, amps, max(noise_var, 1e-6))
    if not converged:
        return None
    crc = int(sum(int(msg[b]) << b for b in range(8)))
    codes = [0] * MAX_LEN
    for k in range(8, 56):
        n = k - 8
        if msg[k]:
            codes[n // 6] |= 1 << (n % 6)
    if crc != _crc8(bytes(codes)):
        return None
    text = _from_ota(codes)
    return text or None


# ---------------------------------------------------------------------------------------------------------------------
# [2026-12-23T19:17:00Z] RADE V2 streamed text
# ---------------------------------------------------------------------------------------------------------------------
V2_ALPHABET = "\0" + "0123456789" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ" + "/"
V2_CHARS = 8                 # characters per block
V2_MAX_BLOCKS = 4
V2_MAX_ITER = 10             # a real codeword converges quickly; more iterations only add false decodes
V2_DECAY = 0.7               # weight of the older copies when repeats are summed
_V2_INTER = (INTERLEAVER_B * np.arange(TOTAL_BITS)) % TOTAL_BITS

# The graph as padded index tables, so a whole batch of windows is decoded with array operations. Edge number
# len(_EDGES) is a dummy: the entries that pad short rows point to it.
_N_EDGES = len(_EDGES)


def _pad(groups):
    out = np.full((len(groups), max(len(g) for g in groups)), _N_EDGES)
    for i, g in enumerate(groups):
        out[i, :len(g)] = g
    return out


_CHECK_PAD = _pad(_CHECK_EDGES)
_VAR_PAD = _pad(_VAR_EDGES)
_EDGE_VAR = _EDGES[:, 1]


def _phi_fast(x):
    e = np.exp(-np.maximum(x, 1e-10))
    return np.minimum(np.log((1.0 + e) / np.maximum(1.0 - e, 1e-300)), LLR_MAX)


def _ldpc_decode_batch(llr):
    """llr: (windows, 112). Returns (bits, converged) after at most V2_MAX_ITER sum-product iterations."""
    n = len(llr)
    m_vc = np.zeros((n, _N_EDGES + 1))
    m_vc[:, :_N_EDGES] = llr[:, _EDGE_VAR]
    m_cv = np.zeros((n, _N_EDGES + 1))
    bits = np.zeros((n, TOTAL_BITS), dtype=np.uint8)
    done = np.zeros(n, dtype=bool)
    pad = _CHECK_PAD == _N_EDGES
    has_info = np.any(llr != 0, axis=1)     # all-zero input would "converge" to the all-zero codeword
    for _ in range(V2_MAX_ITER):
        v = m_vc[:, _CHECK_PAD]
        ph = _phi_fast(np.abs(v))
        ph[:, pad] = 0.0
        sgn = np.where((v >= 0) | pad, 1.0, -1.0)
        out = sgn * np.prod(sgn, axis=2, keepdims=True) * _phi_fast(np.sum(ph, axis=2, keepdims=True) - ph)
        m_cv[:, _CHECK_PAD] = np.clip(out, -LLR_MAX, LLR_MAX)
        m_cv[:, _N_EDGES] = 0.0
        tot = llr + np.sum(m_cv[:, _VAR_PAD], axis=2)
        m_vc[:, :_N_EDGES] = np.clip(tot[:, _EDGE_VAR] - m_cv[:, :_N_EDGES], -LLR_MAX, LLR_MAX)
        hard = tot < 0
        ok = ~np.any(np.sum(hard[:, _EDGE_VAR][:, np.minimum(_CHECK_PAD, _N_EDGES - 1)] & ~pad, axis=2) % 2, axis=1)
        new = ok & ~done & has_info
        bits[new] = hard[new]
        done |= new
        if np.all(done | ~has_info):
            break
    return bits, done


def _v2_crc(codes, index, last):
    crc = 0
    for v in [index | (4 if last else 0), *codes]:
        crc ^= v
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1D) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def _v2_decode_windows(windows):
    """windows: (n, 112) received symbols, oldest first. Returns [(row, block index, last block, characters)]."""
    w = np.asarray(windows, dtype=np.float64)
    amp = np.abs(w)
    mean = np.maximum(np.mean(amp, axis=1, keepdims=True), 1e-12)
    var = np.maximum(np.var(amp, axis=1, ddof=1, keepdims=True), 1e-6)
    s = w[:, _V2_INTER]
    llr = np.clip(2.0 * (s / mean) ** 2 * np.sign(s) / var, -LLR_MAX, LLR_MAX)
    bits, done = _ldpc_decode_batch(llr)
    found = []
    for i in np.nonzero(done)[0]:
        val = [int(b) for b in bits[i, :56]]
        num = lambda start, n: sum(val[start + k] << k for k in range(n))  # noqa: E731
        packed = num(11, 42)
        codes = []
        for _ in range(V2_CHARS):
            codes.append(packed % 38)
            packed //= 38
        codes.reverse()
        last, index = bool(val[8]), num(9, 2)
        if num(0, 8) == _v2_crc(codes, index, last):
            found.append((int(i), index, last, tuple(codes)))
    return found


def encode_v2_symbols(callsign):
    """Transmit side (tests): one pass of the text cycle, +1 / -1 per modem frame, for rade_tx_set_data_symbol()."""
    codes = [V2_ALPHABET.index(c) for c in callsign.upper() if c in V2_ALPHABET[1:]][:V2_CHARS * V2_MAX_BLOCKS]
    n_blocks = max(1, -(-len(codes) // V2_CHARS))
    codes += [0] * (n_blocks * V2_CHARS - len(codes))
    out = []
    for b in range(n_blocks):
        part = codes[b * V2_CHARS:(b + 1) * V2_CHARS]
        last = b == n_blocks - 1
        packed = 0
        for c in part:
            packed = packed * 38 + c
        value = _v2_crc(part, b, last) | (int(last) << 8) | (b << 9) | (packed << 11)
        cw = ldpc_encode(np.array([(value >> k) & 1 for k in range(56)], dtype=np.uint8))
        inter = np.zeros(TOTAL_BITS, dtype=np.uint8)
        inter[_V2_INTER] = cw
        out.append(1.0 - 2.0 * inter)
    return np.concatenate(out)


class V2TextDecoder:
    """Feed the soft data symbol of every decoded RADE V2 modem frame; push() returns the text when one is complete."""

    def __init__(self):
        self.reset()

    def reset(self):
        """After a gap too long to bridge: the place in the transmitter's text cycle is lost."""
        self.win = np.zeros(TOTAL_BITS)
        self.count = 0
        self.acc = [np.zeros((b + 1) * TOTAL_BITS) for b in range(V2_MAX_BLOCKS)]
        self.pending = {}        # block index -> (symbol count, block) of a block seen only in summed copies
        self.blocks = {}
        self.total = None
        self.cycle = 0

    def _ingest(self, block):
        _, index, last, codes = block
        if index == 0:
            self.blocks, self.total = {}, None
        self.blocks[index] = codes
        if last:
            self.total = self.cycle = index + 1
        if self.total is None or any(b not in self.blocks for b in range(self.total)):
            return None
        text = "".join(V2_ALPHABET[c] for b in range(self.total) for c in self.blocks[b]).split("\0")[0]
        self.blocks, self.total = {}, None
        return text or None

    def push(self, sym):
        sym = float(sym)
        if not np.isfinite(sym):
            sym = 0.0
        self.win = np.append(self.win[1:], sym)
        for a in self.acc:
            k = self.count % len(a)
            a[k] = V2_DECAY * a[k] + sym
        self.count += 1
        if self.count < TOTAL_BITS:
            return None
        # The live window first, then the summed copies (cycle lengths of 1 to 4 blocks) that hold at least two copies.
        windows = [self.win]
        for b, a in enumerate(self.acc):
            if self.count >= 2 * len(a) and (not self.cycle or (b + 1) % self.cycle == 0):
                windows.append(a[(self.count + np.arange(-TOTAL_BITS, 0)) % len(a)])
        found = _v2_decode_windows(windows)
        if found:
            block = found[0]
            if block[0] == 0:
                return self._ingest(block)
            # Only in the sum: wait until the same block decodes again a whole number of codewords later.
            old = self.pending.get(block[1])
            self.pending[block[1]] = (self.count, block[1:])
            if old and old[1] == block[1:] and (self.count - old[0]) % TOTAL_BITS == 0:
                return self._ingest(block)
            return None
        if self.count == TOTAL_BITS:
            # First full window: a one-block text is in it completely, only rotated. Accept a single match only.
            rot = np.stack([np.roll(self.win, -r) for r in range(1, TOTAL_BITS)])
            found = _v2_decode_windows(rot)
            if len(found) == 1:
                return self._ingest(found[0])
        return None
