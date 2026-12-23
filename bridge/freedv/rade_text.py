#!/usr/bin/env python3
"""
RADE V1 callsign text (the End-of-Over "EOO" text channel), receive side plus the matching transmit encoder used by the
tests. A Python port of freedv-backend's src/pipeline/rade_text.cpp + ldpc_decode.cpp + ldpc_encode.cpp + HRA_56_56.h
(BSD-2-Clause, Copyright (c) 2026 Mooneer Salem; see LICENSE-rade-text.txt), so FreeDV-GUI / FreeDV Reporter callsigns
sent in RADE overs show up in SDRME_SDR.

Over-the-air format (one EOO frame at the end of every over):
  8-bit CRC-8 (poly 0x1D) + up to 8 characters x 6 bits = 56 message bits -> LDPC(112,56) (HRA_56_56) -> bit-pair
  interleaver (b = 37) -> 56 QPSK symbols on the axes: 00 -> (1,0), 01 -> (0,1), 10 -> (0,-1), 11 -> (-1,0).
  The rest of the EOO carries the known symbol (1,0); its spread gives the noise variance for the LLRs.
  6-bit characters: 1-9 = ASCII 38-46, 10-19 = '0'-'9', 20-45 = 'A'-'Z', 46 = '/'.
Receive: soft QPSK symbols -> de-interleave -> normalise (amplitude kept) -> max* log-MAP LLRs -> sum-product BP
  (30 iterations) -> converged and CRC ok -> callsign.

Changelog (UTC):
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
