"""魔導書（magic）テーマのバナー（両端の日次星座魔法陣・月相／太陽魔法陣）SVG レンダラー / Grimoire banner SVG renderer with daily zodiac and moon/sun sigils."""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone
from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_common_defs,
    build_seq_glow_spans,
    estimate_text_width,
    get_theme,
    normalize_theme,
)

DEFAULT_LAT_DEG = 35.6762

# 両端魔法陣の基準座標と外半径 / Anchor coordinates and outer radius for left and right sigils
LEFT_CX = 76.0
RIGHT_CX = 724.0
SIGIL_CY = 80.0
SIGIL_OUTER_R = 66.0
HEX_INNER_LIMIT = 29.8

ZODIAC_SIGNS: tuple[str, ...] = (
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
)

ZODIAC_GLYPH_PATHS: dict[str, str] = {
    "aries": (
        "M 0,3.6 L 0,-0.8 C 0,-3.3 -3.4,-3.6 -3.4,-1.2 C -3.4,-0.3 -2.7,0.3 -1.9,0.1 "
        "M 0,-0.8 C 0,-3.3 3.4,-3.6 3.4,-1.2 C 3.4,-0.3 2.7,0.3 1.9,0.1"
    ),
    "taurus": (
        "M 0,-0.9 A 2.1,2.1 0 1,0 0,3.3 A 2.1,2.1 0 1,0 0,-0.9 "
        "M -3.1,-3.4 C -2.7,-1.4 -1.3,-0.9 0,-0.9 C 1.3,-0.9 2.7,-1.4 3.1,-3.4"
    ),
    "gemini": (
        "M -3.2,-3.0 C -1.1,-2.2 1.1,-2.2 3.2,-3.0 "
        "M -3.2,3.0 C -1.1,2.2 1.1,2.2 3.2,3.0 "
        "M -1.3,-2.4 L -1.3,2.4 M 1.3,-2.4 L 1.3,2.4"
    ),
    "cancer": (
        "M -2.0,-2.9 A 1.2,1.2 0 1,0 -2.0,-0.5 A 1.2,1.2 0 1,0 -2.0,-2.9 "
        "M -2.0,-2.9 C 0.7,-3.0 2.5,-2.0 3.4,-0.6 "
        "M 2.0,0.5 A 1.2,1.2 0 1,0 2.0,2.9 A 1.2,1.2 0 1,0 2.0,0.5 "
        "M 2.0,2.9 C -0.7,3.0 -2.5,2.0 -3.4,0.6"
    ),
    "leo": (
        "M -2.3,2.0 A 1.2,1.2 0 1,0 -2.3,-0.4 A 1.2,1.2 0 1,0 -2.3,2.0 "
        "M -1.2,0.2 C -0.8,-3.0 2.2,-3.4 2.4,-0.5 C 2.5,1.4 1.2,3.0 2.7,3.3 "
        "C 3.2,3.4 3.6,3.0 3.6,2.4"
    ),
    "virgo": (
        "M -3.4,-2.2 C -2.8,-2.8 -2.2,-2.2 -2.2,-0.9 L -2.2,2.0 "
        "M -2.2,-1.1 C -1.6,-2.6 -0.3,-2.6 -0.3,-0.9 L -0.3,2.0 "
        "M -0.3,-1.1 C 0.3,-2.6 1.5,-2.6 1.5,-0.9 L 1.5,2.6 C 1.5,3.5 2.7,3.7 3.4,2.9 "
        "M 1.5,-0.7 C 3.0,-1.4 3.5,0.2 2.0,1.9 L 0.5,3.3"
    ),
    "libra": (
        "M -3.4,2.5 L 3.4,2.5 "
        "M -3.4,0.8 L -1.2,0.8 C -1.7,-0.7 -1.1,-2.2 0,-2.2 C 1.1,-2.2 1.7,-0.7 1.2,0.8 L 3.4,0.8"
    ),
    "scorpio": (
        "M -3.4,-2.2 C -2.8,-2.8 -2.2,-2.2 -2.2,-0.9 L -2.2,2.0 "
        "M -2.2,-1.1 C -1.6,-2.6 -0.3,-2.6 -0.3,-0.9 L -0.3,2.0 "
        "M -0.3,-1.1 C 0.3,-2.6 1.5,-2.6 1.5,-0.9 L 1.5,2.0 C 1.5,3.0 2.4,3.3 3.2,2.4 "
        "M 2.3,2.3 L 3.3,2.3 L 3.2,1.2"
    ),
    "sagittarius": (
        "M -3.0,3.0 L 3.0,-3.0 M 0.3,-3.0 L 3.0,-3.0 L 3.0,-0.3 M -2.0,-0.2 L 0.2,2.0"
    ),
    "capricorn": (
        "M -3.4,-2.4 C -2.6,-3.0 -2.0,-2.2 -1.5,0.2 L -0.7,2.6 "
        "M -1.5,0.2 C -0.7,-2.4 0.7,-2.6 1.1,-0.5 L 1.4,1.7 "
        "C 1.7,3.0 3.0,3.2 3.4,2.0 C 3.7,1.1 2.6,0.4 1.7,1.1 C 0.7,1.9 1.3,3.2 2.2,3.4"
    ),
    "aquarius": (
        "M -3.4,-1.1 L -2.0,-2.2 L -0.7,-1.1 L 0.6,-2.2 L 1.9,-1.1 L 3.2,-2.2 "
        "M -3.4,1.7 L -2.0,0.6 L -0.7,1.7 L 0.6,0.6 L 1.9,1.7 L 3.2,0.6"
    ),
    "pisces": (
        "M -2.4,-3.2 C -0.7,-1.5 -0.7,1.5 -2.4,3.2 "
        "M 2.4,-3.2 C 0.7,-1.5 0.7,1.5 2.4,3.2 "
        "M -3.2,0 L 3.2,0"
    ),
}

# 中央正六角形内（r <= 23.0）に収まる12星座星図データ: (stars, alpha_idx, edges) / 12 zodiac star maps fitted inside the central hexagon (r <= 23.0): (stars, alpha_idx, edges)
ZODIAC_CONSTELLATIONS: dict[
    str,
    tuple[list[tuple[float, float]], int, list[tuple[int, int]]],
] = {
    "aries": (
        [(15.0, -4.0), (5.0, -7.0), (-6.0, -4.0), (-14.0, 4.0)],
        0,
        [(0, 1), (1, 2), (2, 3)],
    ),
    "taurus": (
        [
            (-4.0, 2.0),
            (-10.0, -2.0),
            (-16.0, -8.0),
            (1.0, 6.0),
            (8.0, 11.0),
            (1.0, 11.0),
            (-6.0, 12.0),
            (-14.0, 15.0),
            (15.0, 6.0),
        ],
        0,
        [(2, 1), (1, 0), (0, 3), (3, 4), (4, 5), (5, 6), (6, 7), (4, 8)],
    ),
    "gemini": (
        [
            (-8.0, -16.0),
            (7.0, -15.0),
            (-9.0, -6.0),
            (-13.0, 5.0),
            (-15.0, 16.0),
            (-2.0, 2.0),
            (-3.0, 15.0),
            (6.0, -4.0),
            (13.0, 6.0),
            (16.0, 15.0),
            (6.0, 11.0),
        ],
        0,
        [(0, 1), (0, 2), (2, 3), (3, 4), (2, 5), (5, 6), (1, 7), (7, 8), (8, 9), (7, 10), (5, 7)],
    ),
    "cancer": (
        [
            (13.0, 14.0),
            (-14.0, 13.0),
            (-1.0, -1.0),
            (-2.0, -9.0),
            (-1.0, -18.0),
            (8.0, 6.0),
        ],
        0,
        [(4, 3), (3, 2), (2, 1), (2, 5), (5, 0)],
    ),
    "leo": (
        [
            (10.0, 7.0),
            (11.0, -1.0),
            (15.0, -7.0),
            (12.0, -14.0),
            (5.0, -16.0),
            (2.0, -11.0),
            (-6.0, -4.0),
            (-7.0, 6.0),
            (-18.0, 2.0),
        ],
        0,
        [(5, 4), (4, 3), (3, 2), (2, 1), (1, 0), (0, 7), (7, 6), (6, 1), (6, 8), (7, 8)],
    ),
    "virgo": (
        [
            (12.0, 15.0),
            (3.0, 4.0),
            (-6.0, 1.0),
            (-11.0, -8.0),
            (-16.0, 9.0),
            (12.0, -4.0),
            (17.0, -10.0),
            (-2.0, -10.0),
        ],
        0,
        [(0, 1), (1, 2), (2, 3), (2, 4), (1, 5), (5, 6), (2, 7)],
    ),
    "libra": (
        [
            (10.0, -2.0),
            (0.0, -13.0),
            (-11.0, -3.0),
            (-7.0, 9.0),
            (-9.0, 16.0),
            (8.0, 11.0),
            (15.0, 14.0),
        ],
        0,
        [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (0, 5), (5, 6)],
    ),
    "scorpio": (
        [
            (4.0, -3.0),
            (9.0, -11.0),
            (3.0, -15.0),
            (10.0, -12.0),
            (16.0, -8.0),
            (18.0, -3.0),
            (0.0, 5.0),
            (-2.0, 12.0),
            (-6.0, 16.0),
            (-12.0, 15.0),
            (-15.0, 10.0),
            (-13.0, 6.0),
        ],
        0,
        [(2, 1), (1, 4), (4, 5), (1, 0), (0, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11)],
    ),
    "sagittarius": (
        [
            (-4.0, 15.0),
            (-12.0, 11.0),
            (-11.0, 2.0),
            (-16.0, -4.0),
            (-4.0, -7.0),
            (6.0, -2.0),
            (16.0, 4.0),
            (4.0, 9.0),
            (-3.0, 3.0),
        ],
        0,
        [(0, 1), (1, 8), (8, 2), (2, 4), (4, 5), (5, 6), (6, 7), (7, 8), (5, 7), (2, 3)],
    ),
    "capricorn": (
        [
            (16.0, -9.0),
            (14.0, -3.0),
            (3.0, -5.0),
            (-8.0, -8.0),
            (-17.0, -10.0),
            (-11.0, 1.0),
            (0.0, 12.0),
            (9.0, 6.0),
        ],
        0,
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 1)],
    ),
    "aquarius": (
        [
            (5.0, -11.0),
            (15.0, -7.0),
            (-3.0, -9.0),
            (-8.0, -5.0),
            (-13.0, -9.0),
            (-12.0, -1.0),
            (-5.0, 4.0),
            (2.0, 10.0),
            (-8.0, 15.0),
            (12.0, 13.0),
        ],
        0,
        [(1, 0), (0, 2), (2, 3), (3, 4), (3, 5), (3, 6), (6, 7), (7, 8), (7, 9)],
    ),
    "pisces": (
        [
            (-4.0, 14.0),
            (-11.0, 3.0),
            (-16.0, -7.0),
            (-12.0, -14.0),
            (-7.0, -10.0),
            (4.0, 7.0),
            (12.0, 2.0),
            (17.0, 3.0),
            (18.0, -2.0),
            (13.0, -5.0),
            (9.0, -1.0),
        ],
        0,
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 2), (0, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 6)],
    ),
}


def datetime_to_jd(dt_utc: datetime) -> float:
    """UTC の datetime をユリウス日（JD）へ変換する / Convert a UTC datetime into Julian Day (JD)."""
    if dt_utc.tzinfo is None:
        raise ValueError("dt_utc must be timezone-aware UTC datetime.")
    u = dt_utc.astimezone(timezone.utc)
    y = u.year
    m = u.month
    day_frac = u.day + (u.hour + (u.minute + (u.second + u.microsecond / 1e6) / 60.0) / 60.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day_frac + b - 1524.5


def jd_to_datetime_utc(jd: float) -> datetime:
    """ユリウス日（JD）を UTC の datetime へ変換する / Convert a Julian Day (JD) into a UTC datetime."""
    z_f = jd + 0.5
    z = int(math.floor(z_f))
    f = z_f - z
    if z < 2299161:
        a = z
    else:
        alpha = int(math.floor((z - 1867216.25) / 36524.25))
        a = z + 1 + alpha - (alpha // 4)
    b = a + 1524
    c = int(math.floor((b - 122.1) / 365.25))
    d = int(math.floor(365.25 * c))
    e = int(math.floor((b - d) / 30.6001))
    day_val = b - d - int(math.floor(30.6001 * e)) + f
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715

    day_int = int(math.floor(day_val))
    sec_total = (day_val - day_int) * 86400.0
    sec_round = int(round(sec_total))
    base = datetime(year, month, day_int, tzinfo=timezone.utc)
    return base + timedelta(seconds=sec_round)


def jde_true_phase(k: float) -> float:
    """Jean Meeus Ch. 49 に基づき、lunation k（整数=新月, 半整数=満月）の正確な時刻（UTC相当JD）を返す / Return accurate phase time (JD UTC) for lunation k (int=new, half-int=full) per Jean Meeus Ch. 49."""
    t = k / 1236.85
    t2 = t * t
    t3 = t2 * t
    t4 = t3 * t

    jde = (
        2451550.09766
        + 29.530588861 * k
        + 0.00015437 * t2
        - 0.000000150 * t3
        + 0.00000000073 * t4
    )

    e = 1.0 - 0.002516 * t - 0.0000074 * t2
    e2 = e * e

    m = math.radians(2.5534 + 29.10535670 * k - 0.0000014 * t2 - 0.00000011 * t3)
    mp = math.radians(201.5643 + 385.81693528 * k + 0.0107582 * t2 + 0.00001238 * t3 - 0.000000058 * t4)
    f = math.radians(160.7108 + 390.67050284 * k - 0.0016118 * t2 - 0.00000227 * t3 + 0.000000011 * t4)
    omega = math.radians(124.7746 - 1.56375588 * k + 0.0020672 * t2 + 0.00000215 * t3)

    is_full = abs((k - round(k)) - 0.5) < 1e-6 or abs((k - round(k)) + 0.5) < 1e-6
    is_new = abs(k - round(k)) < 1e-6
    if not (is_new or is_full):
        raise ValueError(f"k must be integer (new moon) or half-integer (full moon), got {k!r}")

    if is_new:
        corr = (
            -0.40720 * math.sin(mp)
            + 0.17241 * e * math.sin(m)
            + 0.01608 * math.sin(2.0 * mp)
            + 0.01039 * math.sin(2.0 * f)
            + 0.00739 * e * math.sin(mp - m)
            - 0.00514 * e * math.sin(mp + m)
            + 0.00208 * e2 * math.sin(2.0 * m)
            - 0.00111 * math.sin(mp - 2.0 * f)
            - 0.00057 * math.sin(mp + 2.0 * f)
            + 0.00056 * e * math.sin(2.0 * mp + m)
            - 0.00042 * math.sin(3.0 * mp)
            + 0.00042 * e * math.sin(m + 2.0 * f)
            + 0.00038 * e * math.sin(m - 2.0 * f)
            - 0.00024 * e * math.sin(2.0 * mp - m)
            - 0.00017 * math.sin(omega)
            - 0.00007 * math.sin(mp + 2.0 * m)
            + 0.00004 * math.sin(2.0 * mp - 2.0 * f)
            + 0.00004 * math.sin(3.0 * m)
            + 0.00003 * math.sin(mp + m - 2.0 * f)
            + 0.00003 * math.sin(2.0 * mp + 2.0 * f)
            - 0.00003 * math.sin(mp + m + 2.0 * f)
            + 0.00003 * math.sin(mp - m + 2.0 * f)
            - 0.00002 * math.sin(mp - m - 2.0 * f)
            - 0.00002 * math.sin(3.0 * mp + m)
            + 0.00002 * math.sin(4.0 * mp)
        )
    else:
        corr = (
            -0.40614 * math.sin(mp)
            + 0.17302 * e * math.sin(m)
            + 0.01614 * math.sin(2.0 * mp)
            + 0.01043 * math.sin(2.0 * f)
            + 0.00734 * e * math.sin(mp - m)
            - 0.00515 * e * math.sin(mp + m)
            + 0.00209 * e2 * math.sin(2.0 * m)
            - 0.00111 * math.sin(mp - 2.0 * f)
            - 0.00057 * math.sin(mp + 2.0 * f)
            + 0.00056 * e * math.sin(2.0 * mp + m)
            - 0.00042 * math.sin(3.0 * mp)
            + 0.00042 * e * math.sin(m + 2.0 * f)
            + 0.00038 * e * math.sin(m - 2.0 * f)
            - 0.00024 * e * math.sin(2.0 * mp - m)
            - 0.00017 * math.sin(omega)
            - 0.00007 * math.sin(mp + 2.0 * m)
            + 0.00004 * math.sin(2.0 * mp - 2.0 * f)
            + 0.00004 * math.sin(3.0 * m)
            + 0.00003 * math.sin(mp + m - 2.0 * f)
            + 0.00003 * math.sin(2.0 * mp + 2.0 * f)
            - 0.00003 * math.sin(mp + m + 2.0 * f)
            + 0.00003 * math.sin(mp - m + 2.0 * f)
            - 0.00002 * math.sin(mp - m - 2.0 * f)
            - 0.00002 * math.sin(3.0 * mp + m)
            + 0.00002 * math.sin(4.0 * mp)
        )

    a_terms = (
        0.000325 * math.sin(math.radians(299.77 + 0.107408 * k - 0.009173 * t2))
        + 0.000165 * math.sin(math.radians(251.88 + 0.016321 * k))
        + 0.000164 * math.sin(math.radians(251.83 + 26.651886 * k))
        + 0.000126 * math.sin(math.radians(349.42 + 36.412478 * k))
        + 0.000110 * math.sin(math.radians(84.66 + 18.206239 * k))
        + 0.000062 * math.sin(math.radians(141.74 + 53.303771 * k))
        + 0.000060 * math.sin(math.radians(207.14 + 2.453732 * k))
        + 0.000056 * math.sin(math.radians(154.84 + 7.306860 * k))
        + 0.000047 * math.sin(math.radians(34.52 + 27.261239 * k))
        + 0.000042 * math.sin(math.radians(207.19 + 0.121824 * k))
        + 0.000040 * math.sin(math.radians(291.34 + 1.844379 * k))
        + 0.000037 * math.sin(math.radians(161.72 + 24.198154 * k))
        + 0.000035 * math.sin(math.radians(239.56 + 25.513099 * k))
        + 0.000023 * math.sin(math.radians(331.55 + 3.592518 * k))
    )

    return jde + corr + a_terms - 0.00080


def compute_lunar_info(target_date: date, tz_offset_hours: float = 0.0) -> tuple[float, int, date]:
    """指定日（対象タイムゾーン夜 21:00基準）の月相 phase (0..1)、満月までの夜数、次の満月日を返す / Compute lunar phase (0..1), nights to next full moon, and next full moon date (21:00 local reference)."""
    tz_info = timezone(timedelta(hours=tz_offset_hours))
    obs_local = datetime(target_date.year, target_date.month, target_date.day, 21, 0, 0, tzinfo=tz_info)
    obs_jd = datetime_to_jd(obs_local.astimezone(timezone.utc))

    k_approx = math.floor((obs_jd - 2451550.09766) / 29.530588861)
    k_new = int(k_approx) - 2
    while jde_true_phase(float(k_new + 1)) <= obs_jd:
        k_new += 1

    jd_new0 = jde_true_phase(float(k_new))
    jd_full = jde_true_phase(float(k_new) + 0.5)
    jd_new1 = jde_true_phase(float(k_new + 1))

    if obs_jd <= jd_full:
        phase = 0.5 * (obs_jd - jd_new0) / (jd_full - jd_new0)
    else:
        phase = 0.5 + 0.5 * (obs_jd - jd_full) / (jd_new1 - jd_full)
    phase = max(0.0, min(1.0, phase))

    k_search = k_new - 1
    next_full_date: date | None = None
    for offset in range(5):
        kf = float(k_search + offset) + 0.5
        full_local = jd_to_datetime_utc(jde_true_phase(kf)).astimezone(tz_info).date()
        if full_local >= target_date:
            next_full_date = full_local
            break

    if next_full_date is None:
        raise RuntimeError(f"Failed to resolve next full moon date for {target_date!r}")

    nights_until_full = (next_full_date - target_date).days
    return phase, nights_until_full, next_full_date


def get_zodiac_for_date(target_date: date) -> str:
    """日付に対応する黄道12星座キーを返す / Return the zodiac sign key corresponding to the given date."""
    md = (target_date.month, target_date.day)
    if (3, 21) <= md <= (4, 19):
        return "aries"
    if (4, 20) <= md <= (5, 20):
        return "taurus"
    if (5, 21) <= md <= (6, 21):
        return "gemini"
    if (6, 22) <= md <= (7, 22):
        return "cancer"
    if (7, 23) <= md <= (8, 22):
        return "leo"
    if (8, 23) <= md <= (9, 22):
        return "virgo"
    if (9, 23) <= md <= (10, 23):
        return "libra"
    if (10, 24) <= md <= (11, 22):
        return "scorpio"
    if (11, 23) <= md <= (12, 21):
        return "sagittarius"
    if md >= (12, 22) or md <= (1, 19):
        return "capricorn"
    if (1, 20) <= md <= (2, 18):
        return "aquarius"
    return "pisces"


def _pentagram_points(cx: float, cy: float, r_out: float = 4.6, r_in: float = 1.9) -> str:
    """指定中心に正五芒星（10頂点）の polygon points 文字列を生成する / Generate SVG polygon points string for a 10-vertex pentagram at (cx, cy)."""
    pts: list[str] = []
    for i in range(10):
        ang = math.radians(-90.0 + i * 36.0)
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(ang):.2f},{cy + r * math.sin(ang):.2f}")
    return " ".join(pts)


def _triangle_points(radius: float, start_deg: float) -> str:
    """指定半径と開始角で正三角形の polygon points 文字列を返す / Return SVG polygon points string for an equilateral triangle at radius and start angle."""
    pts: list[str] = []
    for i in range(3):
        ang = math.radians(start_deg + i * 120.0)
        pts.append(f"{radius * math.cos(ang):.2f},{radius * math.sin(ang):.2f}")
    return " ".join(pts)


def _build_inter_circle_arcs_path(r_arc: float, r_center: float = 58.0, r_small: float = 8.0) -> str:
    """12個の小円を横切らない外周補助円弧（隣り合う小円間の12区間）パス文字列を返す / Build SVG arc segments spanning between the 12 zodiac medallions without intersecting them."""
    cos_delta = (r_center * r_center + r_arc * r_arc - r_small * r_small) / (2.0 * r_center * r_arc)
    cos_delta = max(-1.0, min(1.0, cos_delta))
    delta_deg = math.degrees(math.acos(cos_delta))

    segments: list[str] = []
    for k in range(12):
        ang_start = math.radians(-75.0 + k * 30.0 + delta_deg)
        ang_end = math.radians(-75.0 + (k + 1) * 30.0 - delta_deg)
        x1 = r_arc * math.cos(ang_start)
        y1 = r_arc * math.sin(ang_start)
        x2 = r_arc * math.cos(ang_end)
        y2 = r_arc * math.sin(ang_end)
        segments.append(f"M {x1:.2f},{y1:.2f} A {r_arc:.1f},{r_arc:.1f} 0 0,1 {x2:.2f},{y2:.2f}")
    return " ".join(segments)


def _fit_constellation_to_hex(
    stars: list[tuple[float, float]],
    alpha_idx: int,
) -> list[tuple[float, float]]:
    """星座星図を中央揃えし、正六角形（内接円半径 HEX_INNER_LIMIT）内へ余白付きで拡大配置する / Center and uniformly scale constellation stars inside the central hexagon with margin."""
    xs = [s[0] for s in stars]
    ys = [s[1] for s in stars]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    centered = [(x - cx, y - cy) for x, y in stars]

    hex_normals = [math.radians(a) for a in (-90.0, -30.0, 30.0, 90.0, 150.0, 210.0)]
    max_scale = float("inf")
    max_r = 0.0
    for idx, (dx, dy) in enumerate(centered):
        mark_margin = (5.4 + 2.0) if idx == alpha_idx else (2.2 + 2.0)
        limit = HEX_INNER_LIMIT - mark_margin
        r = math.hypot(dx, dy)
        if r > max_r:
            max_r = r
        if r > 1e-6:
            max_scale = min(max_scale, limit / r)
        for ang in hex_normals:
            proj = dx * math.cos(ang) + dy * math.sin(ang)
            if proj > 1e-6:
                max_scale = min(max_scale, limit / proj)

    if max_r > 1e-6:
        max_scale = min(max_scale, 24.0 / max_r)
    else:
        max_scale = 1.0

    return [(dx * max_scale, dy * max_scale) for dx, dy in centered]


def _build_left_zodiac_sigil(theme_key: str, active_sign: str) -> str:
    """左側：12小円（12星座記号）＋二重線六芒星＋中央星座星図（α星五芒星・他星丸）を構築する / Build left zodiac sigil: 12 sign medallions, double hexagram, and active star chart."""
    t = get_theme(theme_key)
    arcs_outer = _build_inter_circle_arcs_path(63.0)
    arcs_inner = _build_inter_circle_arcs_path(53.0)

    tri_up_out = _triangle_points(SIGIL_OUTER_R, -90.0)
    tri_dn_out = _triangle_points(SIGIL_OUTER_R, 90.0)
    tri_up_in = _triangle_points(59.6, -90.0)
    tri_dn_in = _triangle_points(59.6, 90.0)

    small_circle_lines: list[str] = []
    for k, sign in enumerate(ZODIAC_SIGNS):
        theta_deg = -75.0 + k * 30.0
        theta = math.radians(theta_deg)
        cx = 58.0 * math.cos(theta)
        cy = 58.0 * math.sin(theta)
        glyph_d = ZODIAC_GLYPH_PATHS[sign]
        rot = theta_deg + 90.0
        is_active = sign == active_sign

        circle_stroke = f"var(--rubric, {t.rubric})" if is_active else f"var(--ink, {t.ink})"
        circle_w = "1.35" if is_active else "1.0"
        circle_op = "0.95" if is_active else "0.86"
        glyph_stroke = f"var(--rubric, {t.rubric})" if is_active else f"var(--ink, {t.ink})"
        glyph_w = "1.15" if is_active else "0.95"

        small_circle_lines.append(
            f'      <circle cx="{cx:.2f}" cy="{cy:.2f}" r="8.0" fill="none" '
            f'stroke="{circle_stroke}" stroke-width="{circle_w}" stroke-opacity="{circle_op}"/>'
        )
        small_circle_lines.append(
            f'      <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f})" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round">'
        )
        small_circle_lines.append(
            f'        <path d="{glyph_d}" stroke="{glyph_stroke}" stroke-width="{glyph_w}"/>'
        )
        if is_active:
            small_circle_lines.append(
                f'        <path d="{glyph_d}" stroke="var(--rubric-glow, {t.rubric_glow})" '
                f'stroke-width="1.35" filter="url(#ink-glow)" opacity="0">'
                f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.40;0.50;0.60;1" '
                f'dur="8.0s" begin="0.4s" repeatCount="indefinite"/></path>'
            )
        small_circle_lines.append("      </g>")

    raw_stars, alpha_idx, edges = ZODIAC_CONSTELLATIONS[active_sign]
    stars = _fit_constellation_to_hex(raw_stars, alpha_idx)
    edge_elems: list[str] = []
    for i, j in edges:
        x1, y1 = stars[i]
        x2, y2 = stars[j]
        edge_elems.append(
            f'      <line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="var(--ink, {t.ink})" stroke-width="1.15" stroke-opacity="0.86"/>'
        )

    base_star_elems: list[str] = []
    glow_star_elems: list[str] = []
    for idx, (sx, sy) in enumerate(stars):
        if idx == alpha_idx:
            pts = _pentagram_points(sx, sy, r_out=5.4, r_in=2.2)
            base_star_elems.append(
                f'      <polygon points="{pts}" fill="var(--rubric, {t.rubric})"/>'
            )
            glow_star_elems.append(
                f'      <polygon points="{pts}" fill="var(--rubric-glow, {t.rubric_glow})"/>'
            )
        else:
            base_star_elems.append(
                f'      <circle cx="{sx:.2f}" cy="{sy:.2f}" r="2.2" fill="var(--ink, {t.ink})"/>'
            )
            glow_star_elems.append(
                f'      <circle cx="{sx:.2f}" cy="{sy:.2f}" r="2.2" fill="var(--ink-glow, {t.ink_glow})"/>'
            )

    circles_str = "\n".join(small_circle_lines)
    edges_str = "\n".join(edge_elems)
    base_stars_str = "\n".join(base_star_elems)
    glow_stars_str = "\n".join(glow_star_elems)

    return f"""  <!-- 左側：12星座魔法陣（外周リング時計回り120秒＋中央に今日の星座星図 {active_sign}） / Left: 12-zodiac sigil (120s CW outer ring, active star chart: {active_sign}) -->
  <g transform="translate({LEFT_CX:.0f}, {SIGIL_CY:.0f})">
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="120s" repeatCount="indefinite"/>
      <!-- 外枠二重円（r=66, r=50）と小円を避ける二重補助円弧（r=63, r=53） / Outer double rings (r=66, r=50) and inter-medallion arcs (r=63, r=53) -->
      <circle cx="0" cy="0" r="66.0" fill="none" stroke="var(--ink, {t.ink})" stroke-width="1.3" stroke-opacity="0.88"/>
      <circle cx="0" cy="0" r="50.0" fill="none" stroke="var(--rubric, {t.rubric})" stroke-width="0.95" stroke-opacity="0.82"/>
      <path d="{arcs_outer}" fill="none" stroke="var(--ink, {t.ink})" stroke-width="0.75" stroke-opacity="0.65"/>
      <path d="{arcs_inner}" fill="none" stroke="var(--ink, {t.ink})" stroke-width="0.75" stroke-opacity="0.65"/>
      <!-- 二重線六芒星（小円に接しつつ侵入しない平行オフセット） / Double-lined hexagram tangent to medallions without overlap -->
      <polygon points="{tri_up_out}" fill="none" stroke="var(--ink, {t.ink})" stroke-width="1.25" stroke-linejoin="round" stroke-opacity="0.90"/>
      <polygon points="{tri_dn_out}" fill="none" stroke="var(--ink, {t.ink})" stroke-width="1.25" stroke-linejoin="round" stroke-opacity="0.90"/>
      <polygon points="{tri_up_in}" fill="none" stroke="var(--rubric, {t.rubric})" stroke-width="0.85" stroke-linejoin="round" stroke-opacity="0.85"/>
      <polygon points="{tri_dn_in}" fill="none" stroke="var(--rubric, {t.rubric})" stroke-width="0.85" stroke-linejoin="round" stroke-opacity="0.85"/>
      <!-- 12個の小円と時計回り12星座記号 / 12 zodiac medallions arranged clockwise -->
{circles_str}
    </g>
    <!-- 中央星図（α星＝五芒星、その他＝丸、星座線） / Central star chart (pentagram alpha star, circles, edges) -->
    <g>
{edges_str}
{base_stars_str}
    </g>
    <g filter="url(#ink-glow)" opacity="0">
      <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.40;0.50;0.60;1" dur="8.0s" begin="0.4s" repeatCount="indefinite"/>
{glow_stars_str}
    </g>
  </g>"""


def _build_moon_lit_element(phase: float, r: float = 32.0) -> tuple[str, str]:
    """月相 phase (0..1) に対応する輝面形状要素の種別('none'|'circle'|'path')と描画文字列データを返す / Return lunar lit shape kind ('none', 'circle', or 'path') and SVG geometry for phase (0..1)."""
    illum = 0.5 * (1.0 - math.cos(2.0 * math.pi * phase))
    if illum < 0.015:
        return "none", ""
    if illum > 0.985:
        return "circle", f"{r:.1f}"

    rx = r * abs(math.cos(2.0 * math.pi * phase))
    if phase < 0.5:
        arc1 = f"M 0,{-r:.1f} A {r:.1f},{r:.1f} 0 0,1 0,{r:.1f}"
        if rx < 0.15:
            d = f"{arc1} L 0,{-r:.1f} Z"
        else:
            sweep2 = 0 if phase < 0.25 else 1
            d = f"{arc1} A {rx:.2f},{r:.1f} 0 0,{sweep2} 0,{-r:.1f} Z"
    else:
        arc1 = f"M 0,{-r:.1f} A {r:.1f},{r:.1f} 0 0,0 0,{r:.1f}"
        if rx < 0.15:
            d = f"{arc1} L 0,{-r:.1f} Z"
        else:
            sweep2 = 0 if phase < 0.75 else 1
            d = f"{arc1} A {rx:.2f},{r:.1f} 0 0,{sweep2} 0,{-r:.1f} Z"
    return "path", d


def _build_ring_ornaments_6h(rubric: str) -> str:
    """右魔法陣の6時位置（テキスト下部空き領域）に対称配置する朱色ドット＋極小ダイヤを返す / Return symmetrical rubric dots and micro-diamond at 6 o'clock of the right sigil."""
    ornaments: list[str] = []
    for deg in (76.0, 104.0):
        ang = math.radians(deg)
        ox = 58.0 * math.cos(ang)
        oy = 58.0 * math.sin(ang)
        ornaments.append(
            f'      <circle cx="{ox:.2f}" cy="{oy:.2f}" r="1.4" fill="var(--rubric, {rubric})" opacity="0.88"/>'
        )
    ornaments.append(
        f'      <polygon points="0.00,60.80 2.00,58.00 0.00,55.20 -2.00,58.00" '
        f'fill="var(--rubric, {rubric})" opacity="0.90"/>'
    )
    return "\n".join(ornaments)


def _compute_solar_metrics(
    target_date: date,
    lat_deg: float = DEFAULT_LAT_DEG,
    tz_offset_hours: float = 0.0,
) -> tuple[float, float, float, float]:
    """指定日の(太陽黄経°, 赤緯°, 南中高度°, 日照時間[h])を指定緯度・タイムゾーン基準で返す / Compute solar longitude, declination, meridian altitude, and daylight hours for date/latitude/timezone."""
    tz_info = timezone(timedelta(hours=tz_offset_hours))
    obs_local = datetime(target_date.year, target_date.month, target_date.day, 12, 0, 0, tzinfo=tz_info)
    n = datetime_to_jd(obs_local.astimezone(timezone.utc)) - 2451545.0
    mean_lon = (280.460 + 0.9856474 * n) % 360.0
    g_rad = math.radians((357.528 + 0.9856003 * n) % 360.0)
    lam_deg = (mean_lon + 1.915 * math.sin(g_rad) + 0.020 * math.sin(2.0 * g_rad)) % 360.0
    lam_rad = math.radians(lam_deg)

    eps_rad = math.radians(23.439 - 0.0000004 * n)
    decl_rad = math.asin(math.sin(eps_rad) * math.sin(lam_rad))
    decl_deg = math.degrees(decl_rad)
    noon_alt_deg = 90.0 - abs(lat_deg - decl_deg)

    lat_rad = math.radians(lat_deg)
    cos_h0 = (math.sin(math.radians(-0.833)) - math.sin(lat_rad) * math.sin(decl_rad)) / (
        math.cos(lat_rad) * math.cos(decl_rad)
    )
    cos_h0 = max(-1.0, min(1.0, cos_h0))
    daylight_hours = 24.0 * math.acos(cos_h0) / math.pi
    return lam_deg, decl_deg, noon_alt_deg, daylight_hours


def compute_solar_info(
    target_date: date,
    lat_deg: float = DEFAULT_LAT_DEG,
    tz_offset_hours: float = 0.0,
) -> tuple[float, float, float, int, str]:
    """指定日の太陽情報(赤緯°, 南中高度°, 日照時間[h], 次至点/分点までの日数, イベント名)を返す / Compute solar info including declination, altitude, daylight hours, and days to next solstice/equinox."""
    cur_lam, decl_deg, alt_deg, daylight_hours = _compute_solar_metrics(target_date, lat_deg, tz_offset_hours)
    prev_lam = _compute_solar_metrics(target_date - timedelta(days=1), lat_deg, tz_offset_hours)[0]

    # 南半球でも分かりやすいよう標準の天文学イベント名（3月/6月/9月/12月分至点）を使用する / Use standard astronomical solstice/equinox checkpoint names (Mar/Jun/Sep/Dec)
    checkpoints = (
        (0.0, "vernal equinox"),
        (90.0, "summer solstice"),
        (180.0, "autumnal equinox"),
        (270.0, "winter solstice"),
    )
    days_until_event = 0
    event_name = "winter solstice"

    found = False
    for offset in range(375):
        lam = (
            cur_lam
            if offset == 0
            else _compute_solar_metrics(target_date + timedelta(days=offset), lat_deg, tz_offset_hours)[0]
        )
        for cp_deg, cp_name in checkpoints:
            delta_prev = (prev_lam - cp_deg + 180.0) % 360.0 - 180.0
            delta_cur = (lam - cp_deg + 180.0) % 360.0 - 180.0
            if (delta_prev < 0.0 <= delta_cur) or (offset == 0 and abs(delta_cur) < 0.52):
                days_until_event = offset
                event_name = cp_name
                found = True
                break
        if found:
            break
        prev_lam = lam

    return decl_deg, alt_deg, daylight_hours, days_until_event, event_name


def _compute_sun_geometry(decl_deg: float, alt_deg: float, lat_deg: float = DEFAULT_LAT_DEG) -> tuple[float, float, float, float]:
    """南中高度位置と季節・日照パワーに応じた(sun_y, r_core, r_long, r_short)を返す / Map solar altitude and seasonal declination to (sun_y, r_core, r_long, r_short)."""
    # 南半球では北半球と季節位相が反転するため赤緯の符号を合わせる / Flip declination sign for southern hemisphere seasonal sizing
    signed_decl = decl_deg if lat_deg >= 0.0 else -decl_deg
    power = max(0.0, min(1.0, (signed_decl + 23.44) / 46.88))
    alt_norm = max(0.0, min(1.0, (alt_deg - 15.0) / 68.0))
    sun_y = 8.5 - alt_norm * 29.0
    r_core = 4.9 + 4.5 * power
    r_long = 9.5 + 10.5 * power
    r_short = 7.4 + 7.6 * power
    return sun_y, r_core, r_long, r_short


def _sun_rays_svg(
    cx: float,
    cy: float,
    r_core: float,
    r_ray_in: float,
    r_long: float,
    r_short: float,
    n_pairs: int,
    stroke: str,
    core_fill: str,
    core_fill_opacity: str,
    ray_width: float,
) -> str:
    """指定中心に太陽コア円と長短交互の放射光線SVG要素群を生成する / Generate solar disc circle and alternating long/short radial rays centered at (cx, cy)."""
    elems: list[str] = []
    total = n_pairs * 2
    for i in range(total):
        ang = math.radians(-90.0 + i * (360.0 / total))
        r_out = r_long if i % 2 == 0 else r_short
        x1 = cx + r_ray_in * math.cos(ang)
        y1 = cy + r_ray_in * math.sin(ang)
        x2 = cx + r_out * math.cos(ang)
        y2 = cy + r_out * math.sin(ang)
        elems.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{stroke}" stroke-width="{ray_width:.2f}" stroke-linecap="round"/>'
        )
    elems.append(
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_core:.2f}" '
        f'fill="{core_fill}" fill-opacity="{core_fill_opacity}" stroke="{stroke}" stroke-width="{ray_width:.2f}"/>'
    )
    return "".join(elems)


def _build_right_sun_sigil(
    theme_key: str,
    target_date: date,
    lat_deg: float = DEFAULT_LAT_DEG,
    tz_offset_hours: float = 0.0,
) -> str:
    """右側：太陽高度＆日照アーク＋季節日輪魔法陣（南中頂点固定＋常時発光）を構築する / Build right solar astrolabe sigil with noon-fixed glowing sun, daylight arc, and seasonal ring."""
    t = get_theme(theme_key)
    decl_deg, alt_deg, daylight_hours, days_until_event, event_name = compute_solar_info(
        target_date, lat_deg=lat_deg, tz_offset_hours=tz_offset_hours
    )
    unit = "day" if days_until_event == 1 else "days"
    ring_text = f"{days_until_event} more {unit} until the {event_name}"
    ring_spans = build_seq_glow_spans(
        ring_text,
        dur=10.5,
        begin=0.8,
        start_sec=0.30,
        char_step_sec=0.06,
        ramp_sec=0.42,
        hold_sec=1.35,
        fade_sec=0.65,
    )
    ornaments_str = _build_ring_ornaments_6h(t.rubric)

    sun_y, r_core, r_long, r_short = _compute_sun_geometry(decl_deg, alt_deg, lat_deg=lat_deg)
    horizon_y = 18.0
    r_arc = 43.5
    day_frac = max(0.05, min(0.95, daylight_hours / 24.0))
    half_span_deg = day_frac * 180.0
    a_start = math.radians(-90.0 - half_span_deg)
    a_end = math.radians(-90.0 + half_span_deg)
    sx1, sy1 = r_arc * math.cos(a_start), r_arc * math.sin(a_start)
    sx2, sy2 = r_arc * math.cos(a_end), r_arc * math.sin(a_end)
    large_arc = 1 if day_frac > 0.5 else 0
    day_arc_d = f"M {sx1:.2f},{sy1:.2f} A {r_arc:.1f},{r_arc:.1f} 0 {large_arc},1 {sx2:.2f},{sy2:.2f}"

    arch_ctrl_y = 2.0 * sun_y - horizon_y
    dh_h = int(daylight_hours)
    dh_m = int(round((daylight_hours - dh_h) * 60))
    if dh_m == 60:
        dh_h += 1
        dh_m = 0

    sun_base = _sun_rays_svg(
        0.0,
        0.0,
        r_core,
        r_core + 1.4,
        r_long,
        r_short,
        8,
        stroke=t.pigments[1],
        core_fill=f"var(--ink, {t.ink})",
        core_fill_opacity="0.82",
        ray_width=1.10,
    )
    sun_glow = _sun_rays_svg(
        0.0,
        0.0,
        r_core,
        r_core + 1.4,
        r_long,
        r_short,
        8,
        stroke=f"var(--ink-glow, {t.ink_glow})",
        core_fill=f"var(--ink-glow, {t.ink_glow})",
        core_fill_opacity="0.95",
        ray_width=1.00,
    )

    return f"""  <!-- 右側：太陽高度＆日照アーク＋季節日輪魔法陣（外周反時計回り120秒＋南中頂点固定太陽） / Right: Solar altitude & daylight arc astrolabe (120s CCW ring, steady noon sun) -->
  <g transform="translate({RIGHT_CX:.0f}, {SIGIL_CY:.0f})">
    <g>
      <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="120s" repeatCount="indefinite"/>
      <circle cx="0" cy="0" r="66.0" fill="none" stroke="var(--ink, {t.ink})" stroke-width="1.3" stroke-opacity="0.88"/>
      <circle cx="0" cy="0" r="50.0" fill="none" stroke="var(--rubric, {t.rubric})" stroke-width="1.0" stroke-opacity="0.85"/>
      <text class="font-scribe-ring" font-size="10.4" letter-spacing="1.4" fill="var(--rubric, {t.rubric})" text-anchor="middle"><textPath href="#banner-moon-ring" startOffset="50%">{ring_spans["base"]}</textPath></text>
      <text class="font-scribe-ring" font-size="10.4" letter-spacing="1.4" fill="var(--rubric-glow, {t.rubric_glow})" text-anchor="middle" filter="url(#ink-glow)"><textPath href="#banner-moon-ring" startOffset="50%">{ring_spans["glow"]}</textPath></text>
{ornaments_str}
    </g>
    <g>
      <circle cx="0" cy="0" r="{r_arc:.1f}" fill="none" stroke="var(--ink-dim, {t.ink_dim})" stroke-width="0.8" stroke-dasharray="2.2 2.6" stroke-opacity="0.55"/>
      <path d="{day_arc_d}" fill="none" stroke="{t.pigments[1]}" stroke-width="2.0" stroke-linecap="round"/>
      <path d="M -33.0,{horizon_y:.1f} Q 0.0,{arch_ctrl_y:.2f} 33.0,{horizon_y:.1f}" fill="none" stroke="var(--ink-dim, {t.ink_dim})" stroke-width="0.95" stroke-dasharray="2.2 2.4" stroke-opacity="0.82"/>
      <line x1="0" y1="{horizon_y:.1f}" x2="0" y2="{sun_y:.1f}" stroke="var(--rubric, {t.rubric})" stroke-width="0.7" stroke-dasharray="1.5 2.0" stroke-opacity="0.55"/>
      <line x1="-38" y1="{horizon_y:.1f}" x2="38" y2="{horizon_y:.1f}" stroke="var(--ink, {t.ink})" stroke-width="1.05" stroke-opacity="0.88"/>
      <text x="-35.5" y="26.5" text-anchor="middle" class="font-scribe-num" font-size="7.2" font-weight="bold" fill="var(--ink-dim, {t.ink_dim})">E</text>
      <text x="35.5" y="26.5" text-anchor="middle" class="font-scribe-num" font-size="7.2" font-weight="bold" fill="var(--ink-dim, {t.ink_dim})">W</text>
      <text x="0" y="31.0" text-anchor="middle" class="font-scribe-num" font-size="8.8" font-weight="bold" fill="var(--ink, {t.ink})">{alt_deg:.1f}° · {dh_h}h{dh_m:02d}m</text>
    </g>
    <g filter="url(#ink-glow)">
      <path d="{day_arc_d}" fill="none" stroke="var(--ink-glow, {t.ink_glow})" stroke-width="1.35" stroke-linecap="round"/>
    </g>
    <g transform="translate(0, {sun_y:.2f})">
      {sun_base}
      <g filter="url(#ink-glow)">
        {sun_glow}
      </g>
    </g>
  </g>"""


def _build_right_moon_sigil(theme_key: str, phase: float, nights_until_full: int) -> str:
    """右側：二重円＋円周カウントダウン銘文＋今日の月相シルエットを構築する / Build right lunar sigil with double ring, full-moon countdown inscription, and today's moon phase."""
    t = get_theme(theme_key)
    unit = "night" if nights_until_full == 1 else "nights"
    ring_text = f"{nights_until_full} more {unit} until the full moon"
    ring_spans = build_seq_glow_spans(
        ring_text,
        dur=10.0,
        begin=0.8,
        start_sec=0.30,
        char_step_sec=0.07,
        ramp_sec=0.42,
        hold_sec=1.35,
        fade_sec=0.65,
    )
    ornaments_str = _build_ring_ornaments_6h(t.rubric)

    kind, payload = _build_moon_lit_element(phase, r=32.0)
    if kind == "none":
        moon_base = (
            f'      <circle cx="0" cy="0" r="29.0" fill="none" stroke="var(--ink-dim, {t.ink_dim})" stroke-width="0.7" stroke-opacity="0.45"/>\n'
            f'      <polygon points="0.00,-3.80 1.20,-1.20 3.80,0.00 1.20,1.20 0.00,3.80 -1.20,1.20 -3.80,0.00 -1.20,-1.20" fill="var(--ink, {t.ink})" opacity="0.88"/>'
        )
        moon_glow = (
            f'      <polygon points="0.00,-3.80 1.20,-1.20 3.80,0.00 1.20,1.20 0.00,3.80 -1.20,1.20 -3.80,0.00 -1.20,-1.20" fill="var(--ink-glow, {t.ink_glow})"/>'
        )
    elif kind == "circle":
        moon_base = (
            f'      <circle cx="0" cy="0" r="{payload}" fill="var(--ink, {t.ink})" fill-opacity="0.72" '
            f'stroke="var(--ink, {t.ink})" stroke-width="1.2"/>'
        )
        moon_glow = (
            f'      <circle cx="0" cy="0" r="{payload}" fill="var(--ink-glow, {t.ink_glow})" fill-opacity="0.92" '
            f'stroke="var(--ink-glow, {t.ink_glow})" stroke-width="1.0"/>'
        )
    else:
        moon_base = (
            f'      <path d="{payload}" fill="var(--ink, {t.ink})" fill-opacity="0.72" '
            f'stroke="var(--ink, {t.ink})" stroke-width="1.2" stroke-linejoin="round"/>'
        )
        moon_glow = (
            f'      <path d="{payload}" fill="var(--ink-glow, {t.ink_glow})" fill-opacity="0.92" '
            f'stroke="var(--ink-glow, {t.ink_glow})" stroke-width="0.9" stroke-linejoin="round"/>'
        )

    stardust = [
        (-38.0, -18.0, 1.1),
        (37.5, -20.0, 1.2),
        (40.0, 14.0, 0.9),
        (-36.5, 21.0, 1.2),
        (23.0, -35.0, 0.9),
    ]
    stardust_str = "\n".join(
        f'      <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="var(--ink-dim, {t.ink_dim})" opacity="0.65"/>'
        for x, y, r in stardust
    )

    return f"""  <!-- 右側：月相と満月カウントダウン魔法陣（外周リング反時計回り120秒＋中央に今日の月相） / Right: Moon phase & full-moon countdown sigil (120s CCW ring, current lunar phase) -->
  <g transform="translate({RIGHT_CX:.0f}, {SIGIL_CY:.0f})">
    <g>
      <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="120s" repeatCount="indefinite"/>
      <circle cx="0" cy="0" r="66.0" fill="none" stroke="var(--ink, {t.ink})" stroke-width="1.3" stroke-opacity="0.88"/>
      <circle cx="0" cy="0" r="50.0" fill="none" stroke="var(--rubric, {t.rubric})" stroke-width="1.0" stroke-opacity="0.85"/>
      <text class="font-scribe-ring" font-size="11.2" letter-spacing="2.2" fill="var(--rubric, {t.rubric})" text-anchor="middle"><textPath href="#banner-moon-ring" startOffset="50%">{ring_spans["base"]}</textPath></text>
      <text class="font-scribe-ring" font-size="11.2" letter-spacing="2.2" fill="var(--rubric-glow, {t.rubric_glow})" text-anchor="middle" filter="url(#ink-glow)"><textPath href="#banner-moon-ring" startOffset="50%">{ring_spans["glow"]}</textPath></text>
{ornaments_str}
    </g>
    <g>
{stardust_str}
      <circle cx="0" cy="0" r="32.0" fill="none" stroke="var(--ink-dim, {t.ink_dim})" stroke-width="0.95" stroke-dasharray="2.5 2.5" stroke-opacity="0.58"/>
{moon_base}
    </g>
    <g filter="url(#ink-glow)">
{moon_glow}
    </g>
  </g>"""


def _fit_title_font_size(title: str) -> float:
    """中央魔法陣間に美しく収まるようタイトル文字数・推定幅に応じてフォントサイズを調整する / Auto-scale banner title font size so text fits comfortably between the two sigils."""
    base_size = 56.0
    est = estimate_text_width(title, base_size, "head") + max(0, len(title) - 1) * 2.0
    max_width = 430.0
    if est <= max_width:
        return base_size
    scaled = base_size * (max_width / est)
    return max(26.0, round(scaled, 1))


def build_banner_svg(
    theme_key: str = "dark",
    title: str = "Grimoire Codex",
    subtitle: str = "Digital art, unique artifacts & creations",
    footer: str = "Scriptum in Astris · GitHub Profile",
    sigil: str = "auto",
    tz_offset_hours: float = 0.0,
    lat_deg: float = DEFAULT_LAT_DEG,
    target_date: date | None = None,
) -> str:
    """カスタマイズ可能な魔導書バナー SVG を生成する（12星座＋月相/太陽魔法陣） / Build a customizable grimoire banner SVG with daily zodiac and lunar/solar sigils."""
    safe_theme = normalize_theme(theme_key)
    t = get_theme(safe_theme)

    if target_date is None:
        tz_info = timezone(timedelta(hours=tz_offset_hours))
        target_date = datetime.now(tz_info).date()

    sigil_mode = sigil.strip().lower() if sigil else "auto"
    if sigil_mode not in {"moon", "sun"}:
        sigil_mode = "sun" if safe_theme == "light" else "moon"

    if sigil_mode == "sun":
        right_sigil = _build_right_sun_sigil(
            safe_theme,
            target_date,
            lat_deg=lat_deg,
            tz_offset_hours=tz_offset_hours,
        )
    else:
        phase, nights_until_full, _ = compute_lunar_info(target_date, tz_offset_hours=tz_offset_hours)
        right_sigil = _build_right_moon_sigil(safe_theme, phase, nights_until_full)

    active_sign = get_zodiac_for_date(target_date)
    left_sigil = _build_left_zodiac_sigil(safe_theme, active_sign)

    safe_title = clean_text(title, default="Grimoire Codex", max_len=28)
    safe_sub = clean_text(subtitle, default="", max_len=54)
    safe_footer = clean_text(footer, default="", max_len=64)

    title_size = _fit_title_font_size(safe_title)
    title_spans = build_seq_glow_spans(safe_title, dur=9.6, begin=0.4)

    sub_base_el = ""
    sub_glow_el = ""
    if safe_sub:
        sub_spans = build_seq_glow_spans(safe_sub, dur=10.0, begin=1.4, char_step_sec=0.06)
        sub_base_el = (
            f'  <text x="400" y="47" text-anchor="middle" class="font-scribe-head" font-size="16.5" '
            f'fill="var(--rubric, {t.rubric})" letter-spacing="0.8">{sub_spans["base"]}</text>\n'
        )
        sub_glow_el = (
            f'  <text x="400" y="47" text-anchor="middle" class="font-scribe-head" font-size="16.5" '
            f'fill="var(--rubric-glow, {t.rubric_glow})" letter-spacing="0.8" filter="url(#ink-glow)">{sub_spans["glow"]}</text>\n'
        )

    footer_el = (
        f'  <text x="400" y="126" text-anchor="middle" class="font-scribe-body" font-size="20" '
        f'font-style="italic" fill="var(--ink-dim, {t.ink_dim})" letter-spacing="0.5">{escape(safe_footer)}</text>\n'
        if safe_footer
        else ""
    )

    ring_css = (
        "      .font-scribe-ring {\n"
        "        font-family: 'Palatino Linotype', 'Book Antiqua', 'Georgia', serif;\n"
        "      }"
    )
    common_defs = build_common_defs(safe_theme, extra_css=ring_css)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="160" viewBox="0 0 800 160">
  <defs>
{common_defs}
    <linearGradient id="banner-rule-ink" gradientUnits="userSpaceOnUse" x1="162" y1="22" x2="638" y2="22">
      <stop offset="0%" stop-color="{t.ink}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{t.ink}" stop-opacity="0.75"/>
      <stop offset="82%" stop-color="{t.ink}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t.ink}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="banner-rule-rubric" gradientUnits="userSpaceOnUse" x1="188" y1="26" x2="612" y2="26">
      <stop offset="0%" stop-color="{t.rubric}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t.rubric}" stop-opacity="0.7"/>
      <stop offset="78%" stop-color="{t.rubric}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t.rubric}" stop-opacity="0"/>
    </linearGradient>
    <!-- 右魔法陣の二重円（r=50..66）間に文字を配する円周パス（6時始点・12時中央） / Circular text path (radius 54.5, centered at 12 o'clock) between right ring borders -->
    <path id="banner-moon-ring" d="M 0,54.5 A 54.5,54.5 0 1,1 0.01,54.5 Z"/>
  </defs>

  <line x1="162" y1="16" x2="638" y2="16" stroke="url(#banner-rule-ink)" stroke-width="1"/>
  <line x1="188" y1="20" x2="612" y2="20" stroke="url(#banner-rule-rubric)" stroke-width="0.8"/>
  <line x1="188" y1="140" x2="612" y2="140" stroke="url(#banner-rule-rubric)" stroke-width="0.8"/>
  <line x1="162" y1="144" x2="638" y2="144" stroke="url(#banner-rule-ink)" stroke-width="1"/>

  <g transform="translate(400, 18)" stroke="var(--rubric, {t.rubric})" stroke-width="1" fill="none">
    <line x1="0" y1="-6" x2="0" y2="6"/><line x1="-6" y1="0" x2="6" y2="0"/>
    <circle cx="0" cy="-6" r="1.2" fill="var(--rubric, {t.rubric})"/><circle cx="0" cy="6" r="1.2" fill="var(--rubric, {t.rubric})"/>
    <circle cx="-6" cy="0" r="1.2" fill="var(--rubric, {t.rubric})"/><circle cx="6" cy="0" r="1.2" fill="var(--rubric, {t.rubric})"/>
  </g>
  <g transform="translate(400, 142)" stroke="var(--rubric, {t.rubric})" stroke-width="1" fill="none">
    <line x1="0" y1="-6" x2="0" y2="6"/><line x1="-6" y1="0" x2="6" y2="0"/>
    <circle cx="0" cy="-6" r="1.2" fill="var(--rubric, {t.rubric})"/><circle cx="0" cy="6" r="1.2" fill="var(--rubric, {t.rubric})"/>
    <circle cx="-6" cy="0" r="1.2" fill="var(--rubric, {t.rubric})"/><circle cx="6" cy="0" r="1.2" fill="var(--rubric, {t.rubric})"/>
  </g>

{left_sigil}

{right_sigil}

  <!-- 中央タイポグラフィ（通常色ベース＋高輝度2段グロー発光レイヤー） / Center typography (base ink layer plus dual aura glow layer) -->
{sub_base_el}  <text x="400" y="96" text-anchor="middle" class="font-scribe-head" font-size="{title_size}" font-weight="bold" fill="var(--ink, {t.ink})" letter-spacing="2">{title_spans["base"]}</text>
{footer_el}{sub_glow_el}  <text x="400" y="96" text-anchor="middle" class="font-scribe-head" font-size="{title_size}" font-weight="bold" fill="var(--ink-glow, {t.ink_glow})" letter-spacing="2" filter="url(#ink-glow)">{title_spans["glow"]}</text>
</svg>
"""
