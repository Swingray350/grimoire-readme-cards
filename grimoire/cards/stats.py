"""魔導書（magic）テーマの GitHub Stats SVG レンダラー（五芒星魔力展開陣＋封蝋ランク印章） / Grimoire GitHub Stats SVG renderer (pentagram magic circle & wax seal rank)."""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_common_defs,
    build_manuscript_frame,
    build_seq_glow_spans,
    get_theme,
    normalize_theme,
)

# ランク算出用の加重パラメータ（重み, 中央値） / Weighted rank calculation parameters (weight, median)
RANK_WEIGHTS: dict[str, tuple[float, float]] = {
    "commits": (2.0, 250.0),
    "prs": (3.0, 50.0),
    "issues": (1.0, 25.0),
    "stars": (4.0, 50.0),
    "contributed": (1.0, 10.0),
}

# ?demo=true やプレビュー時に使用するサンプル統計データ / Sample stats data used for ?demo=true and preview mode
DEMO_STATS: dict[str, int] = {
    "stars": 18,
    "commits": 164,
    "prs": 27,
    "issues": 14,
    "contributed": 9,
}


def calculate_rank(stats: dict[str, int]) -> tuple[str, float]:
    """各統計値の加重達成率からランク文字列と達成度（0.0〜1.0）を算出する / Calculate rank grade and progress ratio (0.0 to 1.0) from weighted stats."""
    weighted_sum = 0.0
    total_weight = 0.0
    for key, (weight, median) in RANK_WEIGHTS.items():
        val = max(0, int(stats.get(key, 0)))
        score = val / (val + median) if val > 0 else 0.0
        weighted_sum += weight * score
        total_weight += weight

    progress = weighted_sum / total_weight if total_weight > 0 else 0.0
    progress = max(0.0, min(1.0, progress))

    if progress < 0.25:
        rank = "C"
    elif progress < 0.45:
        rank = "B"
    elif progress < 0.65:
        rank = "B+"
    elif progress < 0.80:
        rank = "A"
    elif progress < 0.90:
        rank = "A+"
    elif progress < 0.96:
        rank = "S"
    else:
        rank = "S+"

    return rank, progress


def build_stats_svg(
    stats: dict[str, int],
    theme_key: str = "dark",
    username: str = "grimoire",
    title: str = "GitHub Stats",
) -> str:
    """左側に五芒星・魔力展開陣、右側に封蝋ワックスシール印章を備えた魔導書 GitHub Stats SVG を生成する / Build grimoire GitHub Stats SVG with pentagram chart on left and wax seal rank on right."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    width, height = 465, 230
    rank, progress = calculate_rank(stats)

    safe_title = clean_text(title, default="GitHub Stats", max_len=28)
    safe_username = escape(clean_text(username, default="grimoire", max_len=39))

    common_defs = build_common_defs(safe_theme)
    frame_defs, frame_body = build_manuscript_frame(width, height, theme, "stats")
    title_spans = build_seq_glow_spans(safe_title, dur=9.0, begin=0.4)

    # 左側：五芒星・魔力展開陣 (中心 144, 132 / 外半径 54) / Left side: Pentagram magic circle (center 144, 132; outer radius 54)
    pcx, pcy = 144.0, 132.0
    outer_r = 54.0
    vertex_specs: list[tuple[str, str, float, str, tuple[float, float], str]] = [
        ("commits", "Commits", -90.0, theme.rubric, (144.0, 61.0), "middle"),
        ("prs", "PRs", -18.0, theme.pigments[2], (206.0, 109.0), "start"),
        ("stars", "Stars", 54.0, theme.pigments[1], (184.0, 196.0), "start"),
        ("issues", "Issues", 126.0, theme.pigments[3], (104.0, 196.0), "end"),
        ("contributed", "Contrib", 198.0, theme.pigments[4], (82.0, 109.0), "end"),
    ]

    star_order_angles = (-90.0, 54.0, 198.0, -18.0, 126.0)
    pentagram_pts = " ".join(
        f"{pcx + outer_r * math.cos(math.radians(deg)):.1f},{pcy + outer_r * math.sin(math.radians(deg)):.1f}"
        for deg in star_order_angles
    )

    radial_axes: list[str] = []
    barrier_coords: list[tuple[float, float]] = []
    vertex_markers: list[str] = []
    vertex_labels: list[str] = []

    for key, label, deg, color, (lx, ly), anchor in vertex_specs:
        rad = math.radians(deg)
        ox = pcx + outer_r * math.cos(rad)
        oy = pcy + outer_r * math.sin(rad)
        radial_axes.append(f'    <line x1="{pcx:.1f}" y1="{pcy:.1f}" x2="{ox:.1f}" y2="{oy:.1f}"/>')

        val = max(0, int(stats.get(key, 0)))
        _, median = RANK_WEIGHTS[key]
        score = val / (val + median) if val > 0 else 0.0
        # 実績が0でも五角形結界が潰れないよう最小半径 9.0px を確保し、実績に応じて外周 52.0px まで広げる / Keep a 9.0px minimum radius when zero so the pentagon stays visible, scaling up to 52.0px
        r_val = 9.0 + 43.0 * score
        bx = pcx + r_val * math.cos(rad)
        by = pcy + r_val * math.sin(rad)
        barrier_coords.append((bx, by))

        if val > 0:
            vertex_markers.append(
                f'    <polygon points="0,-3.2 3.2,0 0,3.2 -3.2,0" transform="translate({bx:.1f},{by:.1f})" fill="var(--ink-glow, {theme.ink_glow})"/>'
            )
        else:
            vertex_markers.append(
                f'    <circle cx="{bx:.1f}" cy="{by:.1f}" r="1.6" fill="var(--ink-dim, {theme.ink_dim})"/>'
            )

        vertex_labels.append(
            f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="font-scribe-body" font-size="14" '
            f'fill="var(--ink, {theme.ink})">{label} '
            f'<tspan class="font-scribe-num" font-weight="bold" fill="{color}">{val}</tspan></text>'
        )

    barrier_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in barrier_coords)
    axes_block = "\n".join(radial_axes)
    markers_block = "\n".join(vertex_markers)
    labels_block = "\n".join(vertex_labels)
    seal_path_d = (
        "M 366,68 Q 379,66 387,74 Q 400,76 404,88 Q 411,99 406,112 "
        "Q 409,125 399,133 Q 393,146 380,147 Q 368,153 356,147 "
        "Q 343,146 335,134 Q 324,126 327,112 Q 322,99 329,88 "
        "Q 333,75 345,74 Q 354,67 366,68 Z"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{common_defs}
{frame_defs}
    <!-- 封蝋の内側に重なるリボン上部を切り抜き、封蝋から透けないようにするマスク（矩形要素不使用） / Mask clipping ribbon tops behind the translucent wax seal (no <rect> used) -->
    <mask id="stats-ribbon-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{height}">
      <polygon points="0,0 {width},0 {width},{height} 0,{height}" fill="white"/>
      <path d="{seal_path_d}" fill="black"/>
    </mask>
  </defs>

{frame_body}

  <!-- カード見出し（順次発光） / Card heading (sequential glow) -->
  <text x="22" y="34" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--ink, {theme.ink})" letter-spacing="0.8">{title_spans["base"]}</text>
  <text x="22" y="34" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="0.8" filter="url(#ink-glow)">{title_spans["glow"]}</text>
  <text x="442" y="32" text-anchor="end" class="font-scribe-body" font-size="14" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">@{safe_username}</text>

  <!-- 左側：天体五芒星・魔力展開陣 / Left: Celestial pentagram magic circle -->
  <circle cx="{pcx:.0f}" cy="{pcy:.0f}" r="62" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.7" stroke-dasharray="2,3" stroke-opacity="0.45"/>
  <circle cx="{pcx:.0f}" cy="{pcy:.0f}" r="{outer_r:.0f}" fill="none" stroke="var(--ink, {theme.ink})" stroke-width="0.9" stroke-opacity="0.75"/>
  <circle cx="{pcx:.0f}" cy="{pcy:.0f}" r="27" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-dasharray="1.5,3" stroke-opacity="0.4"/>
  <polygon points="{pentagram_pts}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.8" stroke-opacity="0.55" stroke-linejoin="round"/>
  <g stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-opacity="0.4">
{axes_block}
  </g>

  <!-- 実績値に応じた五角形魔力結界と脈動する光輪 / Pentagon barrier scaled to stats with pulsing aura -->
  <polygon points="{barrier_pts}" fill="var(--rubric, {theme.rubric})" fill-opacity="0.18" stroke="var(--rubric, {theme.rubric})" stroke-width="1.5" stroke-linejoin="round"/>
  <polygon points="{barrier_pts}" fill="none" stroke="var(--ink-glow, {theme.ink_glow})" stroke-width="1.4" stroke-linejoin="round" filter="url(#ink-glow)" opacity="0.25">
    <animate attributeName="opacity" values="0.25;0.95;0.25" keyTimes="0;0.5;1" dur="5.2s" repeatCount="indefinite"/>
  </polygon>
  <g filter="url(#ink-glow)">
{markers_block}
  </g>

  <!-- 5頂点の指標ラベルと数値 / Metric labels and values at the 5 vertices -->
{labels_block}

  <!-- 右側区切り縦線と封蝋（ワックスシール）ランク印章 / Right vertical divider and wax-seal rank emblem -->
  <line x1="278" y1="54" x2="278" y2="202" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-dasharray="2,3" stroke-opacity="0.45"/>

  <!-- 印章から垂れ下がる2本の写本リボン（封蝋内側をマスクで抜いて透けを防止） / Twin manuscript ribbons below the seal (masked behind the seal to prevent bleed-through) -->
  <g mask="url(#stats-ribbon-mask)">
    <polygon points="354,132 364,132 361,182 354,173 347,182" fill="var(--ink, {theme.ink})" fill-opacity="0.22" stroke="var(--ink, {theme.ink})" stroke-width="0.9"/>
    <polygon points="370,132 380,132 385,186 376,176 368,186" fill="var(--rubric, {theme.rubric})" fill-opacity="0.28" stroke="var(--rubric, {theme.rubric})" stroke-width="0.9"/>
  </g>

  <!-- 有機的に波打つ封蝋外縁と二重刻印輪 / Organic scalloped wax seal outline and double embossed rings -->
  <path d="{seal_path_d}" fill="var(--rubric, {theme.rubric})" fill-opacity="0.78" stroke="var(--ink, {theme.ink})" stroke-width="1.0"/>
  <circle cx="366" cy="108" r="29" fill="none" stroke="var(--ink-glow, {theme.ink_glow})" stroke-width="1.1" stroke-opacity="0.65"/>
  <circle cx="366" cy="108" r="25" fill="none" stroke="var(--ink, {theme.ink})" stroke-width="0.7" stroke-dasharray="2,2" stroke-opacity="0.75"/>

  <!-- 中央ランク刻印と進捗％ / Center rank stamp and progress percentage -->
  <text x="366" y="117" class="font-scribe-head" font-size="28" font-weight="bold" fill="var(--ink, {theme.ink})" text-anchor="middle">{rank}</text>
  <text x="366" y="117" class="font-scribe-head" font-size="28" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" text-anchor="middle" filter="url(#ink-glow)" opacity="0">{rank}<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.35;0.50;0.65;1" dur="7.0s" begin="0.6s" repeatCount="indefinite"/></text>
  <text x="366" y="205" class="font-scribe-num" font-size="13.5" font-weight="bold" fill="var(--ink, {theme.ink})" text-anchor="middle">Rank Progress · {progress * 100:.1f}%</text>
</svg>
"""
