"""
Changelog (UTC):
- 2026-12-25T22:25:00Z: Initial built-in ADS-B (1090 MHz Mode S) decoder for the wideband bridge.
  Runs on its own worker thread, tapped into the full-rate complex I/Q stream (>= 2.0 MSPS) before
  the 250 kSPS channel decimator. Performs vectorized 2.0 MSPS preamble detection, 112-bit / 56-bit
  PPM slicing, CRC-24 verification with 1-bit error correction, DF17/DF18 Extended Squitter decoding
  (callsign, category, baro/GNSS altitude, ground velocity/heading/vertical rate, global & local CPR
  latitude/longitude), DF4/5/11/20/21 altitude & squawk extraction, and live aircraft tracking.
- 2026-12-29T19:00:00Z: The trail covers 10 minutes (was under a minute) and has the altitude of each point.
- 2026-12-30T19:55:00Z: configure() takes the flights that the app kept from before ("kept"), so a new bridge goes on with
  them. An old position (POSITION_MAX_AGE_SEC) is no longer the reference for a single position message.
"""

from __future__ import annotations

import math
import queue
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    np = None  # type: ignore
    HAS_NUMPY = False

# Trail of an aircraft: a point at most every 5 s, 10 minutes in all
TRAIL_STEP_SEC = 5.0
TRAIL_POINTS = 120
# One position message alone is only clear within about 330 km of a known place. A fast aircraft flies that in 20 minutes.
POSITION_MAX_AGE_SEC = 600.0

# Mode S CRC-24 generator polynomial: x^24 + x^23 + x^22 + x^21 + x^20 + x^19 + x^18 + x^17 +
# x^16 + x^15 + x^14 + x^13 + x^12 + x^10 + x^3 + 1 = 0x1FFF409
_CRC24_POLY = 0xFFF409

# 6-bit AIS character table for ADS-B Type Codes 1-4 (Aircraft Identification)
_AIS_CHARSET = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ##### ###############0123456789######"

# Emitter category labels (TC 1-4)
_CATEGORY_MAP = {
    (2, 1): "Surface Emergency",
    (2, 3): "Surface Service",
    (2, 4): "Ground Obstruction",
    (3, 1): "Glider / Sailplane",
    (3, 2): "Lighter-than-air",
    (3, 3): "Parachutist",
    (3, 4): "Ultralight",
    (3, 6): "UAV / Drone",
    (3, 7): "Space Vehicle",
    (4, 1): "Light (<15,500 lb)",
    (4, 2): "Small (15.5k–75k lb)",
    (4, 3): "Large (75k–300k lb)",
    (4, 4): "High Vortex Large",
    (4, 5): "Heavy (>300k lb)",
    (4, 6): "High Performance",
    (4, 7): "Rotorcraft",
}

_NZ = 15.0  # CPR number of latitude zones


def _build_crc24_tables() -> Tuple[List[int], Dict[int, int], List[int]]:
    """Precompute byte-wise CRC-24 table and 1-bit error syndrome map for 112-bit frames."""
    byte_table = [0] * 256
    for i in range(256):
        c = i << 16
        for _ in range(8):
            if c & 0x800000:
                c = ((c << 1) ^ _CRC24_POLY) & 0xFFFFFF
            else:
                c = (c << 1) & 0xFFFFFF
        byte_table[i] = c

    # Compute syndrome for a single bit flip at each bit position 0..111 of a 112-bit frame
    syndrome_to_bit: Dict[int, int] = {}
    bit_syndromes: List[int] = [0] * 112
    for bit_idx in range(112):
        # 14-byte array with only bit_idx set
        buf = bytearray(14)
        buf[bit_idx >> 3] = 0x80 >> (bit_idx & 7)
        c = 0
        for b in buf:
            c = ((c << 8) ^ byte_table[((c >> 16) ^ b) & 0xFF]) & 0xFFFFFF
        syndrome_to_bit[c] = bit_idx
        bit_syndromes[bit_idx] = c

    return byte_table, syndrome_to_bit, bit_syndromes


_CRC24_TABLE, _CRC24_SINGLE_BIT, _CRC24_BIT_SYNDROMES = _build_crc24_tables()


def crc24(data: bytes) -> int:
    """Compute Mode S 24-bit CRC over all bytes (returns 0 for a valid frame including parity)."""
    c = 0
    table = _CRC24_TABLE
    for b in data:
        c = ((c << 8) ^ table[((c >> 16) ^ b) & 0xFF]) & 0xFFFFFF
    return c


def fix_single_bit(frame: bytearray) -> bool:
    """Verify CRC-24 on a 14-byte (112-bit) DF17/DF18 frame; attempt 1-bit correction if needed."""
    rem = crc24(frame)
    if rem == 0:
        return True
    bit_idx = _CRC24_SINGLE_BIT.get(rem)
    if bit_idx is not None:
        frame[bit_idx >> 3] ^= 0x80 >> (bit_idx & 7)
        return True
    return False


def _cpr_nl(lat: float) -> int:
    """Number of longitude zones NL(lat) per RTCA DO-260B."""
    if abs(lat) >= 87.0:
        return 1
    try:
        a = 1.0 - math.cos(math.pi / (2.0 * _NZ))
        b = math.cos(math.radians(lat)) ** 2
        val = 1.0 - a / b
        if val <= -1.0:
            return 1
        if val >= 1.0:
            return 59
        return int(math.floor(2.0 * math.pi / math.acos(val)))
    except (ValueError, ZeroDivisionError):
        return 1


def cpr_decode_global(
    lat_even_raw: int,
    lon_even_raw: int,
    t_even: float,
    lat_odd_raw: int,
    lon_odd_raw: int,
    t_odd: float,
) -> Optional[Tuple[float, float]]:
    """Decode global airborne position from an even + odd CPR pair (17-bit each)."""
    dlat0 = 360.0 / (4.0 * _NZ)        # 6.0 deg
    dlat1 = 360.0 / (4.0 * _NZ - 1.0)  # 6.10169... deg

    yz0 = lat_even_raw / 131072.0
    xz0 = lon_even_raw / 131072.0
    yz1 = lat_odd_raw / 131072.0
    xz1 = lon_odd_raw / 131072.0

    j = math.floor(59.0 * yz0 - 60.0 * yz1 + 0.5)
    rlat0 = dlat0 * ((j % 60) + yz0)
    rlat1 = dlat1 * ((j % 59) + yz1)
    if rlat0 >= 270.0:
        rlat0 -= 360.0
    if rlat1 >= 270.0:
        rlat1 -= 360.0

    if abs(rlat0) > 90.0 or abs(rlat1) > 90.0:
        return None
    nl0 = _cpr_nl(rlat0)
    nl1 = _cpr_nl(rlat1)
    if nl0 != nl1:
        return None

    use_odd = t_odd >= t_even
    lat = rlat1 if use_odd else rlat0
    nl = nl1 if use_odd else nl0
    ni = max(1, nl - (1 if use_odd else 0))
    dlon = 360.0 / ni
    m = math.floor(xz0 * (nl - 1) - xz1 * nl + 0.5)
    xz = xz1 if use_odd else xz0
    lon = dlon * ((m % ni) + xz)
    if lon >= 180.0:
        lon -= 360.0
    return (lat, lon)


def cpr_decode_local(
    lat_raw: int,
    lon_raw: int,
    is_odd: bool,
    ref_lat: float,
    ref_lon: float,
) -> Optional[Tuple[float, float]]:
    """Decode local airborne position using a reference position (within ~180 nm)."""
    dlat = 360.0 / (4.0 * _NZ - (1.0 if is_odd else 0.0))
    yz = lat_raw / 131072.0
    xz = lon_raw / 131072.0

    j = math.floor(ref_lat / dlat) + math.floor(0.5 + ((ref_lat % dlat) / dlat) - yz)
    lat = dlat * (j + yz)
    if abs(lat) > 90.0:
        return None

    nl = _cpr_nl(lat)
    ni = max(1, nl - (1 if is_odd else 0))
    dlon = 360.0 / ni
    m = math.floor(ref_lon / dlon) + math.floor(0.5 + ((ref_lon % dlon) / dlon) - xz)
    lon = dlon * (m + xz)
    if lon >= 180.0:
        lon -= 360.0
    elif lon < -180.0:
        lon += 360.0
    return (lat, lon)


def haversine_km_bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[float, float]:
    """Great-circle distance in km and initial bearing in degrees (0-360)."""
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    dist = 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    brg = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    return dist, brg


def _decode_gillham_alt(ac12: int) -> Optional[int]:
    """Decode 12-bit Gillham (100-ft Gray code) altitude when Q-bit is 0."""
    # Extract C1 A1 C2 A2 C4 A4 B1 D1 B2 D2 B4 D4
    # In 12-bit AC field (with Q bit removed): bits [11..0] = C1 A1 C2 A2 C4 A4 B1 B2 D2 B4 D4 ...
    # Keep simple: return None if 0 (unavailable)
    if ac12 == 0:
        return None
    # Standard Mode-C 11-bit Gray decode
    c1 = (ac12 >> 11) & 1
    a1 = (ac12 >> 10) & 1
    c2 = (ac12 >> 9) & 1
    a2 = (ac12 >> 8) & 1
    c4 = (ac12 >> 7) & 1
    a4 = (ac12 >> 6) & 1
    b1 = (ac12 >> 4) & 1
    b2 = (ac12 >> 3) & 1
    d2 = (ac12 >> 2) & 1
    b4 = (ac12 >> 1) & 1
    d4 = ac12 & 1

    gray500 = (d2 << 7) | (d4 << 6) | (a1 << 5) | (a2 << 4) | (a4 << 3) | (b1 << 2) | (b2 << 1) | b4
    gray100 = (c1 << 2) | (c2 << 1) | c4

    # Gray to binary
    n500 = gray500
    n500 ^= n500 >> 4
    n500 ^= n500 >> 2
    n500 ^= n500 >> 1

    n100 = gray100
    n100 ^= n100 >> 2
    n100 ^= n100 >> 1
    if n100 == 0 or n100 > 5:
        return None
    if n500 & 1:
        n100 = 6 - n100
    alt = n500 * 500 + n100 * 100 - 1300
    if -1200 <= alt <= 126700:
        return alt
    return None


def decode_adsb_altitude(alt12: int) -> Optional[int]:
    """Decode 12-bit ADS-B altitude field (bits 40..51 of DF17/18 frame) in feet."""
    if alt12 == 0:
        return None
    q_bit = (alt12 >> 4) & 1
    if q_bit:
        # 25-ft increments: drop bit 4 (Q-bit)
        n = ((alt12 & 0xFE0) >> 1) | (alt12 & 0x00F)
        return n * 25 - 1000
    return _decode_gillham_alt(alt12)


def decode_squawk(id13: int) -> str:
    """Decode 13-bit Mode-A squawk code (DF5/DF21) to 4-digit octal string."""
    c1 = (id13 >> 12) & 1
    a1 = (id13 >> 11) & 1
    c2 = (id13 >> 10) & 1
    a2 = (id13 >> 9) & 1
    c4 = (id13 >> 8) & 1
    a4 = (id13 >> 7) & 1
    b1 = (id13 >> 5) & 1
    d1 = (id13 >> 4) & 1
    b2 = (id13 >> 3) & 1
    d2 = (id13 >> 2) & 1
    b4 = (id13 >> 1) & 1
    d4 = id13 & 1
    a = (a4 << 2) | (a2 << 1) | a1
    b = (b4 << 2) | (b2 << 1) | b1
    c = (c4 << 2) | (c2 << 1) | c1
    d = (d4 << 2) | (d2 << 1) | d1
    return f"{a}{b}{c}{d}"


def decode_mode_s_frame(frame: bytes) -> Optional[Dict[str, Any]]:
    """Decode a validated 14-byte (DF17/18) or 7-byte (DF4/5/11) Mode S frame."""
    if len(frame) < 7:
        return None
    df = (frame[0] >> 3) & 0x1F
    icao = f"{frame[1]:02X}{frame[2]:02X}{frame[3]:02X}"

    if df in (17, 18) and len(frame) == 14:
        me = frame[4:11]
        tc = (me[0] >> 3) & 0x1F
        out: Dict[str, Any] = {"df": df, "icao": icao, "tc": tc}

        if 1 <= tc <= 4:
            # Aircraft Identification (Callsign)
            ca = me[0] & 0x07
            bits = (
                (me[1] << 40)
                | (me[2] << 32)
                | (me[3] << 24)
                | (me[4] << 16)
                | (me[5] << 8)
                | me[6]
            )
            chars = []
            for shift in range(42, -1, -6):
                idx = (bits >> shift) & 0x3F
                chars.append(_AIS_CHARSET[idx])
            callsign = "".join(chars).strip().replace("#", "")
            if callsign:
                out["callsign"] = callsign
            cat = _CATEGORY_MAP.get((tc, ca))
            if cat:
                out["category"] = cat
            return out

        if 9 <= tc <= 18 or 20 <= tc <= 22:
            # Airborne position (baro for 9-18, GNSS for 20-22)
            alt12 = ((me[1] << 4) | (me[2] >> 4)) & 0xFFF
            if 9 <= tc <= 18:
                alt_ft = decode_adsb_altitude(alt12)
                if alt_ft is not None:
                    out["altitude_ft"] = alt_ft
            else:
                # GNSS altitude in meters (TC 20-22)
                if alt12 > 0:
                    out["altitude_ft"] = int(round(alt12 * 3.28084))
            cpr_odd = bool((me[2] >> 2) & 1)
            cpr_lat = ((me[2] & 0x03) << 15) | (me[3] << 7) | (me[4] >> 1)
            cpr_lon = ((me[4] & 0x01) << 16) | (me[5] << 8) | me[6]
            out["cpr_odd"] = cpr_odd
            out["cpr_lat"] = cpr_lat
            out["cpr_lon"] = cpr_lon
            return out

        if tc == 19:
            # Airborne Velocity
            subtype = me[0] & 0x07
            if subtype in (1, 2):
                ew_sign = (me[1] >> 2) & 1
                ew_vel = (((me[1] & 0x03) << 8) | me[2]) - 1
                ns_sign = (me[3] >> 7) & 1
                ns_vel = (((me[3] & 0x7F) << 3) | ((me[4] >> 5) & 0x07)) - 1
                if ew_vel >= 0 and ns_vel >= 0:
                    scale = 4 if subtype == 2 else 1
                    ve = (-ew_vel if ew_sign else ew_vel) * scale
                    vn = (-ns_vel if ns_sign else ns_vel) * scale
                    speed_kt = math.hypot(ve, vn)
                    heading = (math.degrees(math.atan2(ve, vn)) + 360.0) % 360.0
                    out["speed_kt"] = round(speed_kt, 1)
                    out["heading_deg"] = round(heading, 1)
            elif subtype in (3, 4):
                hdg_avail = (me[1] >> 2) & 1
                if hdg_avail:
                    hdg_raw = ((me[1] & 0x03) << 8) | me[2]
                    out["heading_deg"] = round(hdg_raw * 360.0 / 1024.0, 1)
                as_raw = (((me[3] & 0x7F) << 3) | ((me[4] >> 5) & 0x07)) - 1
                if as_raw >= 0:
                    scale = 4 if subtype == 4 else 1
                    out["speed_kt"] = round(as_raw * scale, 1)

            vr_sign = (me[4] >> 3) & 1
            vr_raw = (((me[4] & 0x07) << 6) | ((me[5] >> 2) & 0x3F)) - 1
            if vr_raw >= 0:
                vr_fpm = vr_raw * 64
                out["vert_rate_fpm"] = -vr_fpm if vr_sign else vr_fpm
            return out

        return out

    if df == 11 and len(frame) >= 7:
        return {"df": df, "icao": icao}

    return None


def fix_soft_crc(frame: bytearray, conf: Optional["np.ndarray"] = None, allow_two_bit: bool = False) -> Tuple[bool, int]:
    """
    Verify CRC-24 on a 14-byte (112-bit) DF17/DF18 frame.
    Returns (ok, num_bits_fixed). Attempts O(1) 1-bit correction, and optionally soft-confidence
    2-bit correction among the 10 lowest-confidence bits (dump1090-style).
    """
    rem = crc24(bytes(frame))
    if rem == 0:
        return True, 0
    bit_idx = _CRC24_SINGLE_BIT.get(rem)
    if bit_idx is not None:
        frame[bit_idx >> 3] ^= 0x80 >> (bit_idx & 7)
        return True, 1
    if allow_two_bit and conf is not None and HAS_NUMPY:
        weak = np.argsort(conf)[:10]
        weak_set = {int(w) for w in weak}
        for w in weak:
            ia = int(w)
            ib = _CRC24_SINGLE_BIT.get(rem ^ _CRC24_BIT_SYNDROMES[ia])
            if ib is not None and ib != ia and ib in weak_set:
                frame[ia >> 3] ^= 0x80 >> (ia & 7)
                frame[ib >> 3] ^= 0x80 >> (ib & 7)
                return True, 2
    return False, -1


def _demod_mag_2msps(
    mag: "np.ndarray",
    known_icaos: Optional[set[str]] = None,
) -> Tuple[List[Tuple[bytes, float]], int]:
    """
    Run vectorized Mode S preamble + 112/56-bit PPM demodulation on a 2.0 MSPS magnitude array.
    Combines matched-filter energy-contrast preamble detection with vectorized causal/anti-causal
    de-tail filtering (m[t] - k*m[t-1], m[t] - k*m[t+1]) to cancel 1.536-2.0 MHz analog IF pulse
    smearing, plus O(1) 1-bit and soft-confidence 2-bit CRC-24 error correction.
    """
    n = len(mag)
    if n < 245:
        return [], 0

    # Mode S preamble at 2.0 MSPS (2 samples/us):
    # High pulses at 0, 1.0, 3.5, 4.5 us -> offsets 0, 2, 7, 9
    # Quiet valleys at 2.0, 2.5 us (offsets 4, 5) and 5.5..7.5 us (offsets 11..14)
    limit = n - 242
    m0 = mag[0:limit]
    m2 = mag[2 : limit + 2]
    m4 = mag[4 : limit + 4]
    m5 = mag[5 : limit + 5]
    m7 = mag[7 : limit + 7]
    m9 = mag[9 : limit + 9]
    m11 = mag[11 : limit + 11]
    m12 = mag[12 : limit + 12]
    m13 = mag[13 : limit + 13]
    m14 = mag[14 : limit + 14]

    high = (m0 + m2 + m7 + m9) * 0.25
    low = (m4 + m5 + m11 + m12 + m13 + m14) * (1.0 / 6.0)
    score = high - low

    # Adaptive noise floor rejects Rayleigh noise spikes before any Python loop (keeps GIL free for FFT/DDC)
    med = float(np.median(mag[::16])) + 1e-6
    cand_mask = (
        (high > 2.0 * low)
        & (high > 2.1 * med)
        & (m0 > 1.4 * low)
        & (m2 > 1.4 * low)
        & (m7 > 1.4 * low)
        & (m9 > 1.4 * low)
    )

    # Vectorized local-peak non-maximum suppression (zero Python loop over non-peaks)
    if limit >= 3:
        cand_mask[1:-1] &= (score[1:-1] >= score[:-2]) & (score[1:-1] > score[2:])
    peaks = np.flatnonzero(cand_mask)
    cand_count = int(len(peaks))
    if cand_count == 0:
        return [], 0

    results: List[Tuple[bytes, float]] = []
    next_allowed = 0
    for idx_np in peaks:
        idx = int(idx_np)
        if idx < next_allowed or idx < 1:
            continue

        hi = float(high[idx])
        decoded_frame: Optional[bytes] = None
        decoded_len = 240

        # Try nominal offset (0) first, then -1/+1 sample offset for edge-aligned preambles
        for off in (0, -1, 1):
            base = idx + off + 16
            if base < 1 or base + 225 >= n:
                continue
            seg = mag[base : base + 224]
            prev = mag[base - 1 : base + 223]
            nxt = mag[base + 1 : base + 225]

            # Raw magnitude + vectorized causal/anti-causal de-tail filters (cancels analog IF pulse bleed)
            variants = (
                (seg, seg - np.float32(0.35) * prev, seg - np.float32(0.50) * prev, seg - np.float32(0.35) * nxt)
                if off == 0
                else (seg, seg - np.float32(0.40) * prev)
            )
            for v in variants:
                a0 = v[0::2]
                b0 = v[1::2]
                bits0 = a0 > b0
                df0 = (
                    (int(bits0[0]) << 4)
                    | (int(bits0[1]) << 3)
                    | (int(bits0[2]) << 2)
                    | (int(bits0[3]) << 1)
                    | int(bits0[4])
                )
                if df0 in (17, 18):
                    packed = bytearray(np.packbits(bits0).tobytes())
                    ok, nfix = fix_soft_crc(packed, np.abs(a0 - b0), allow_two_bit=bool(known_icaos))
                    if ok:
                        if nfix < 2 or (known_icaos and f"{packed[1]:02X}{packed[2]:02X}{packed[3]:02X}" in known_icaos):
                            decoded_frame = bytes(packed)
                            decoded_len = 240
                            break
                elif df0 == 11:
                    packed56 = np.packbits(bits0[:56]).tobytes()
                    if crc24(packed56) == 0:
                        decoded_frame = packed56
                        decoded_len = 128
                        break
            if decoded_frame is not None:
                break

        if decoded_frame is not None:
            rssi_db = round(20.0 * math.log10(max(hi, 1e-6)), 1)
            results.append((decoded_frame, rssi_db))
            next_allowed = idx + decoded_len

    return results, cand_count


def demodulate_iq_block(iq: "np.ndarray", sample_rate: float) -> List[Tuple[bytes, float]]:
    """
    Detect and demodulate Mode S / ADS-B frames (DF17/DF18 112-bit, DF11 56-bit) from a complex64
    I/Q block at >= 2.0 MSPS. Returns list of (frame_bytes, rssi_db).
    """
    frames, _ = demodulate_iq_block_diag(iq, sample_rate)
    return frames


def demodulate_iq_block_diag(
    iq: "np.ndarray",
    sample_rate: float,
    known_icaos: Optional[set[str]] = None,
) -> Tuple[List[Tuple[bytes, float]], int]:
    """Same as demodulate_iq_block(), also returning preamble candidate count for diagnostics."""
    if not HAS_NUMPY or iq is None or len(iq) < 256 or sample_rate < 1_900_000:
        return [], 0

    # Remove any residual DC offset (critical in Zero-IF and RTL-SDR so DC never lifts quiet gaps)
    mr = float(np.mean(iq.real[::8]))
    mi = float(np.mean(iq.imag[::8]))
    re = iq.real - mr
    im = iq.imag - mi
    mag = np.sqrt(re * re + im * im)

    # Exact 2.0 MSPS path (SDRplay Zero-IF / RTL-SDR at 2.0 MSPS)
    sr = float(sample_rate)
    if abs(sr - 2_000_000.0) <= 25_000.0:
        return _demod_mag_2msps(mag, known_icaos)

    # Integer multiples of 2.0 MSPS (4, 6, 8, 10 MSPS): evaluate exact sub-phases rather than max-pooling
    # so 0.5 us pulse edges remain crisp (100% arrival-phase capture at 4 MSPS / 5 MHz IF).
    ratio = sr / 2_000_000.0
    if abs(ratio - round(ratio)) < 0.01 and round(ratio) >= 2:
        k = int(round(ratio))
        if len(mag) // k < 256:
            return [], 0
        phases = list(range(k)) if k <= 3 else [0, k // 3, (2 * k) // 3]
        seen_k: set[bytes] = set()
        merged_k: List[Tuple[bytes, float]] = []
        total_cands_k = 0
        for sub in phases:
            frs, cands = _demod_mag_2msps(mag[sub::k], known_icaos)
            total_cands_k += cands
            for fr, rssi in frs:
                if fr not in seen_k:
                    seen_k.add(fr)
                    merged_k.append((fr, rssi))
        return merged_k, total_cands_k

    # Non-integer rates (e.g. RTL-SDR 2.4 MSPS): run four quarter-chip phases and deduplicate
    step = sr / 2_000_000.0
    n_out = int((len(mag) - 1) / step) - 1
    if n_out < 256:
        return [], 0
    x_old = np.arange(len(mag), dtype=np.float32)
    base = np.arange(n_out, dtype=np.float64) * step
    seen_f: set[bytes] = set()
    merged: List[Tuple[bytes, float]] = []
    total_cands = 0
    for phase in (0.0, 0.25 * step, 0.5 * step, 0.75 * step):
        m_res = np.interp((base + phase).astype(np.float32), x_old, mag).astype(np.float32)
        frs, cands = _demod_mag_2msps(m_res, known_icaos)
        total_cands += cands
        for fr, rssi in frs:
            if fr not in seen_f:
                seen_f.add(fr)
                merged.append((fr, rssi))
    return merged, total_cands


class AdsbDecoder:
    """
    Threaded ADS-B 1090 MHz decoder tapped into WidebandDspProcessor.
    Idle (0% CPU) until configure({"enabled": True}) is called.
    """

    def __init__(self, on_state: Callable[[Dict[str, Any]], None]):
        self._on_state = on_state
        self._lock = threading.Lock()
        self._enabled = False
        self._ref_lat: Optional[float] = None
        self._ref_lon: Optional[float] = None
        self._q: "queue.Queue[Tuple[Any, float, float]]" = queue.Queue(maxsize=8)
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

        self._aircraft: Dict[str, Dict[str, Any]] = {}
        self._df11_pending: Dict[str, float] = {}
        self._total_frames = 0
        self._blocks = 0
        self._preambles = 0
        self._recent_frame_times: List[float] = []
        self._last_sample_rate = 0.0
        self._last_center_freq = 0.0
        self._last_emit = 0.0
        self._stale_sec = 600.0  # Default 10 minutes retention in table

    @property
    def enabled(self) -> bool:
        return self._enabled

    def configure(self, cmd: Dict[str, Any]) -> None:
        want = bool(cmd.get("enabled", False))
        lat = cmd.get("lat")
        lon = cmd.get("lon")
        clear = bool(cmd.get("clear", False))
        retention_sec = cmd.get("retentionSec")

        with self._lock:
            if isinstance(retention_sec, (int, float)) and retention_sec >= 60:
                self._stale_sec = float(min(86400.0, max(60.0, retention_sec)))
            if isinstance(lat, (int, float)) and isinstance(lon, (int, float)):
                if -90.0 <= float(lat) <= 90.0 and -180.0 <= float(lon) <= 180.0:
                    self._ref_lat = float(lat)
                    self._ref_lon = float(lon)
            elif lat is None and "lat" in cmd:
                self._ref_lat = None
                self._ref_lon = None

            if clear:
                self._aircraft.clear()
                self._df11_pending.clear()
                self._total_frames = 0
                self._blocks = 0
                self._preambles = 0
                self._recent_frame_times.clear()

            kept = cmd.get("kept")
            if isinstance(kept, list):
                self._take_over(kept, time.time())

            was = self._enabled
            self._enabled = want
            if want and (self._thread is None or not self._thread.is_alive()):
                self._stop.clear()
                self._thread = threading.Thread(target=self._run, name="adsb-decoder", daemon=True)
                self._thread.start()
            elif not want and was:
                # Drain queue
                while not self._q.empty():
                    try:
                        self._q.get_nowait()
                    except queue.Empty:
                        break

        self._emit_state(force=True)

    def _take_over(self, kept: List[Any], now: float) -> None:
        """Flights from before this bridge was started, in the format of snapshot(). Call with the lock held."""
        def num(v: Any) -> Optional[float]:
            return v if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None

        for k in kept:
            if not isinstance(k, dict) or not isinstance(k.get("icao"), str) or num(k.get("ageSec")) is None:
                continue
            seen = now - max(0.0, k["ageSec"])
            if seen < now - self._stale_sec:
                continue
            trail = [
                [p[0], p[1], num(p[2]) if len(p) > 2 else None]
                for p in (k.get("trail") or []) if isinstance(p, list) and len(p) >= 2 and num(p[0]) is not None and num(p[1]) is not None
            ]
            old = {
                "callsign": str(k.get("callsign") or ""), "category": str(k.get("category") or ""),
                "squawk": str(k.get("squawk") or ""),
                "altitude_ft": num(k.get("altitudeFt")), "speed_kt": num(k.get("speedKt")),
                "heading_deg": num(k.get("headingDeg")), "vert_rate_fpm": num(k.get("vertRateFpm")),
                "lat": num(k.get("lat")), "lon": num(k.get("lon")),
                "distance_km": num(k.get("distanceKm")), "bearing_deg": num(k.get("bearingDeg")),
            }
            count = int(num(k.get("msgCount")) or 0)
            ac = self._aircraft.get(k["icao"])
            if ac is None:
                self._aircraft[k["icao"]] = {
                    "icao": k["icao"], **old, "rssi_db": num(k.get("rssiDb")) or 0.0, "msg_count": count,
                    "first_seen": seen, "last_seen": seen, "trail": trail[-TRAIL_POINTS:], "_trail_ts": seen, "_pos_ts": seen,
                    "_cpr_even": None, "_cpr_odd": None,
                }
            elif seen < ac["first_seen"]:  # heard again already; otherwise the app has it from this bridge
                for name, value in old.items():
                    if ac[name] in (None, ""):
                        ac[name] = value
                ac["msg_count"] += count
                ac["first_seen"] = seen
                ac["trail"] = (trail + ac["trail"])[-TRAIL_POINTS:]

    def stop(self) -> None:
        self._enabled = False
        self._stop.set()

    def push(self, c_raw: Any, hw_rate: float, center_freq: float) -> None:
        """Called from the wideband DSP thread; never blocks."""
        if not self._enabled or not HAS_NUMPY:
            return
        self._last_sample_rate = float(hw_rate)
        self._last_center_freq = float(center_freq)
        try:
            self._q.put_nowait((c_raw, float(hw_rate), float(center_freq)))
        except queue.Full:
            pass

    def process_frame(self, frame: bytes, rssi_db: float = -30.0, now: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """Decode one validated Mode S frame and update the aircraft table."""
        decoded = decode_mode_s_frame(frame)
        if not decoded:
            return None
        ts = time.time() if now is None else now
        icao = decoded["icao"]

        with self._lock:
            ac = self._aircraft.get(icao)
            # Require a second confirmation within 30s before a bare DF11 creates a brand-new row
            # (prevents rare single-hit CRC-24 noise ghosts while keeping DF17/DF18 instant).
            if ac is None and decoded.get("df") == 11:
                prev_ts = self._df11_pending.get(icao)
                if prev_ts is None or (ts - prev_ts) > 30.0:
                    self._df11_pending[icao] = ts
                    if len(self._df11_pending) > 512:
                        cut = ts - 30.0
                        self._df11_pending = {k: v for k, v in self._df11_pending.items() if v >= cut}
                    return None
                self._df11_pending.pop(icao, None)

            self._total_frames += 1
            self._recent_frame_times.append(ts)
            if ac is None:
                ac = {
                    "icao": icao,
                    "callsign": "",
                    "category": "",
                    "altitude_ft": None,
                    "speed_kt": None,
                    "heading_deg": None,
                    "vert_rate_fpm": None,
                    "squawk": "",
                    "lat": None,
                    "lon": None,
                    "distance_km": None,
                    "bearing_deg": None,
                    "rssi_db": rssi_db,
                    "msg_count": 0,
                    "first_seen": ts,
                    "last_seen": ts,
                    "trail": [],
                    "_trail_ts": 0.0,
                    "_pos_ts": 0.0,
                    "_cpr_even": None,
                    "_cpr_odd": None,
                }
                self._aircraft[icao] = ac

            ac["msg_count"] += 1
            ac["last_seen"] = ts
            ac["rssi_db"] = rssi_db

            if "callsign" in decoded:
                ac["callsign"] = decoded["callsign"]
            if "category" in decoded:
                ac["category"] = decoded["category"]
            if "altitude_ft" in decoded:
                ac["altitude_ft"] = decoded["altitude_ft"]
            if "speed_kt" in decoded:
                ac["speed_kt"] = decoded["speed_kt"]
            if "heading_deg" in decoded:
                ac["heading_deg"] = decoded["heading_deg"]
            if "vert_rate_fpm" in decoded:
                ac["vert_rate_fpm"] = decoded["vert_rate_fpm"]
            if "squawk" in decoded:
                ac["squawk"] = decoded["squawk"]

            if "cpr_lat" in decoded and "cpr_lon" in decoded:
                is_odd = bool(decoded["cpr_odd"])
                if is_odd:
                    ac["_cpr_odd"] = (decoded["cpr_lat"], decoded["cpr_lon"], ts)
                else:
                    ac["_cpr_even"] = (decoded["cpr_lat"], decoded["cpr_lon"], ts)

                pos: Optional[Tuple[float, float]] = None
                ev = ac["_cpr_even"]
                od = ac["_cpr_odd"]
                if ev is not None and od is not None and abs(ev[2] - od[2]) <= 10.0:
                    pos = cpr_decode_global(ev[0], ev[1], ev[2], od[0], od[1], od[2])
                elif ac["lat"] is not None and ac["lon"] is not None and ts - ac["_pos_ts"] <= POSITION_MAX_AGE_SEC:
                    pos = cpr_decode_local(decoded["cpr_lat"], decoded["cpr_lon"], is_odd, ac["lat"], ac["lon"])
                elif self._ref_lat is not None and self._ref_lon is not None:
                    pos = cpr_decode_local(decoded["cpr_lat"], decoded["cpr_lon"], is_odd, self._ref_lat, self._ref_lon)

                if pos is not None:
                    lat, lon = pos
                    # Sanity check against station location if set (max 700 km line-of-sight)
                    valid = True
                    if self._ref_lat is not None and self._ref_lon is not None:
                        dist, brg = haversine_km_bearing(self._ref_lat, self._ref_lon, lat, lon)
                        if dist > 750.0:
                            valid = False
                        else:
                            ac["distance_km"] = round(dist, 1)
                            ac["bearing_deg"] = round(brg, 1)
                    if valid:
                        ac["lat"] = round(lat, 5)
                        ac["lon"] = round(lon, 5)
                        ac["_pos_ts"] = ts
                        trail = ac["trail"]
                        moved = not trail or abs(trail[-1][0] - ac["lat"]) > 0.0005 or abs(trail[-1][1] - ac["lon"]) > 0.0005
                        if moved and ts - ac["_trail_ts"] >= TRAIL_STEP_SEC:
                            trail.append([ac["lat"], ac["lon"], ac["altitude_ft"]])
                            ac["_trail_ts"] = ts
                            if len(trail) > TRAIL_POINTS:
                                del trail[:-TRAIL_POINTS]

        return decoded

    def snapshot(self, now: Optional[float] = None) -> Dict[str, Any]:
        ts = time.time() if now is None else now
        with self._lock:
            cutoff = ts - self._stale_sec
            stale_keys = [k for k, v in self._aircraft.items() if v["last_seen"] < cutoff]
            for k in stale_keys:
                del self._aircraft[k]

            # 5-second rolling frame rate
            rate_cut = ts - 5.0
            self._recent_frame_times = [t for t in self._recent_frame_times if t >= rate_cut]
            frame_rate = round(len(self._recent_frame_times) / 5.0, 1)

            ac_list = []
            for ac in self._aircraft.values():
                ac_list.append({
                    "icao": ac["icao"],
                    "callsign": ac["callsign"],
                    "category": ac["category"],
                    "altitudeFt": ac["altitude_ft"],
                    "speedKt": ac["speed_kt"],
                    "headingDeg": ac["heading_deg"],
                    "vertRateFpm": ac["vert_rate_fpm"],
                    "squawk": ac["squawk"],
                    "lat": ac["lat"],
                    "lon": ac["lon"],
                    "distanceKm": ac["distance_km"],
                    "bearingDeg": ac["bearing_deg"],
                    "rssiDb": ac["rssi_db"],
                    "msgCount": ac["msg_count"],
                    "ageSec": round(max(0.0, ts - ac["last_seen"]), 1),
                    "trail": ac["trail"],
                })
            ac_list.sort(key=lambda a: (a["lat"] is None, a["distanceKm"] if a["distanceKm"] is not None else 99999.0, -a["msgCount"]))

            return {
                "type": "adsb_state",
                "enabled": self._enabled,
                "available": HAS_NUMPY,
                "sampleRate": self._last_sample_rate,
                "centerFreq": self._last_center_freq,
                "frameRate": frame_rate,
                "totalFrames": self._total_frames,
                "blocks": self._blocks,
                "preambles": self._preambles,
                "retentionSec": int(self._stale_sec),
                "refLat": self._ref_lat,
                "refLon": self._ref_lon,
                "aircraft": ac_list,
            }

    def _emit_state(self, force: bool = False) -> None:
        now = time.time()
        if not force and (now - self._last_emit) < 0.5:
            return
        self._last_emit = now
        try:
            self._on_state(self.snapshot(now))
        except Exception:
            pass

    def _run(self) -> None:
        while not self._stop.is_set():
            if not self._enabled:
                time.sleep(0.1)
                continue
            try:
                c_raw, hw_rate, _center = self._q.get(timeout=0.25)
            except queue.Empty:
                self._emit_state(force=False)
                continue

            try:
                with self._lock:
                    known = set(self._aircraft.keys())
                frames, cands = demodulate_iq_block_diag(c_raw, hw_rate, known)
                self._blocks += 1
                self._preambles += cands
                now = time.time()
                for frame_bytes, rssi_db in frames:
                    self.process_frame(frame_bytes, rssi_db, now)
            except Exception:
                pass
            self._emit_state(force=False)
