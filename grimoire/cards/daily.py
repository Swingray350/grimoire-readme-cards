"""魔導書（magic）テーマの日別コントリビューション 星辰の連なり（星座）SVG レンダラー / Grimoire Daily Contributions constellation SVG renderer."""

from __future__ import annotations

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_common_defs,
    build_manuscript_frame,
    build_seq_glow_spans,
    get_theme,
    normalize_theme,
)

# ?demo=true 時に使用するサンプル直近91日分データ（days=30..90 で末尾切り出し可能） / Sample 91-day contribution counts for ?demo=true (sliced to last days=30..90)
DEMO_RECENT_DAYS: list[int] = (
    [0, 1, 2, 0, 4, 3, 1, 0, 2, 6] * 8 + [1, 3, 8, 4, 2, 0, 5, 11, 3, 7, 2]
)


def build_daily_svg(
    recent_days: list[int],
    theme_key: str = "dark",
    days_count: int = 60,
    title: str = "Daily Contributions",
) -> str:
    """活動日を星としてプロットし星座線で結ぶ魔導書風 Astral Chronicle SVG を生成する / Build an Astral Chronicle SVG plotting active days as stars linked by constellation lines."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    width, height = 800, 200

    clamped_days = max(30, min(90, int(days_count)))
    needed = clamped_days + 1
    days = recent_days[-needed:] if len(recent_days) >= needed else ([0] * (needed - len(recent_days)) + recent_days)
    last_idx = needed - 1

    actual_max = max(days) if days else 0
    if actual_max <= 8:
        max_count = 8
    else:
        max_count = actual_max + 1 if actual_max % 2 != 0 else actual_max

    plot_x0, plot_x1 = 62.0, 750.0
    plot_w = plot_x1 - plot_x0
    plot_y_bottom, plot_y_top = 152.0, 56.0
    plot_h = plot_y_bottom - plot_y_top

    # 始点・終点・活動日（count > 0）に加え、0と活動日の境界日を0ノードとして含め、 / Include start, end, active days, and zero-boundary transitions
    # 非活動期間が斜めの直線で横切られるのを防ぐ / so inactive spans stay grounded along the baseline instead of diagonal shortcuts
    boundary_zeros = {
        i
        for i, c in enumerate(days)
        if c == 0 and ((i + 1 < len(days) and days[i + 1] > 0) or (i - 1 >= 0 and days[i - 1] > 0))
    }
    node_indices = sorted({0, last_idx} | boundary_zeros | {i for i, c in enumerate(days) if c > 0})
    peak_idx = -1
    peak_val = 0
    for i, c in enumerate(days):
        if c > peak_val:
            peak_val = c
            peak_idx = i

    node_points: list[str] = []
    star_elements: list[str] = []
    peak_star_block = ""

    for i in node_indices:
        c = days[i]
        x = plot_x0 + (i / float(last_idx)) * plot_w
        y = plot_y_bottom if c <= 0 else plot_y_bottom - (float(c) / max_count) * plot_h
        node_points.append(f"{x:.1f},{y:.1f}")

        if c <= 0:
            star_elements.append(
                f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="2.0" fill="var(--ink-dim, {theme.ink_dim})" opacity="0.65"/>'
            )
        elif i == peak_idx and actual_max > 0:
            peak_star_block = (
                f'  <!-- 最高ピーク地点の一等星（二重八芒星＋クリーム発光脈動） / Peak-day first-magnitude star (double 8-point star with pulsing cream glow) -->\n'
                f'  <g transform="translate({x:.1f},{y:.1f})" filter="url(#ink-glow)">\n'
                f'    <polygon points="0,-8 2,-2 8,0 2,2 0,8 -2,2 -8,0 -2,-2" fill="var(--ink-glow, {theme.ink_glow})"/>\n'
                f'    <polygon points="0,-5.5 1.4,-1.4 5.5,0 1.4,1.4 0,5.5 -1.4,1.4 -5.5,0 -1.4,-1.4" transform="rotate(45)" fill="var(--rubric-glow, {theme.rubric_glow})"/>\n'
                f'    <animate attributeName="opacity" values="0.65;1;0.65" keyTimes="0;0.5;1" dur="2.6s" repeatCount="indefinite"/>\n'
                f'  </g>'
            )
        else:
            ratio = c / actual_max if actual_max > 0 else 0.0
            if ratio >= 0.35:
                star_elements.append(
                    f'    <polygon points="0,-5.5 1.5,-1.5 5.5,0 1.5,1.5 0,5.5 -1.5,1.5 -5.5,0 -1.5,-1.5" '
                    f'transform="translate({x:.1f},{y:.1f})" fill="var(--rubric, {theme.rubric})"/>'
                )
            else:
                star_elements.append(
                    f'    <polygon points="0,-4.0 1.1,-1.1 4.0,0 1.1,1.1 0,4.0 -1.1,1.1 -4.0,0 -1.1,-1.1" '
                    f'transform="translate({x:.1f},{y:.1f})" fill="{theme.pigments[1]}"/>'
                )

    constellation_d = "M " + " L ".join(node_points)

    # 背景の微細な星屑（期間内で均等配置する装飾ドット） / Subtle background stardust dots spaced across the timeline
    dust_dots: list[str] = []
    step_d = max(5, last_idx // 7)
    for k, d_idx in enumerate(range(5, last_idx - 2, step_d)):
        dx = plot_x0 + (d_idx / float(last_idx)) * plot_w
        dy = plot_y_top + 12.0 + ((k * 37) % 68)
        dust_dots.append(f'    <circle cx="{dx:.1f}" cy="{dy:.1f}" r="1.1"/>')

    # 下部時間軸（4区間5目盛り） / Bottom timeline axis (5 evenly spaced ticks)
    x_ticks: list[str] = []
    tick_indices = [0, round(last_idx * 0.25), round(last_idx * 0.5), round(last_idx * 0.75), last_idx]
    for i in tick_indices:
        xx = plot_x0 + (i / float(last_idx)) * plot_w
        label = "Today" if i == last_idx else f"-{last_idx - i}d"
        color = f"var(--rubric, {theme.rubric})" if i == last_idx else f"var(--ink-dim, {theme.ink_dim})"
        weight = ' font-weight="bold"' if i == last_idx else ""
        x_ticks.append(
            f'  <line x1="{xx:.1f}" y1="{plot_y_bottom:.1f}" x2="{xx:.1f}" y2="{plot_y_bottom + 4.0:.1f}" '
            f'stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.8" stroke-opacity="0.6"/>\n'
            f'  <text x="{xx:.1f}" y="{plot_y_bottom + 17.5:.1f}" class="font-scribe-num" font-size="11"{weight} '
            f'fill="{color}" text-anchor="middle">{label}</text>'
        )

    safe_title = clean_text(title, default="Daily Contributions", max_len=36)
    common_defs = build_common_defs(safe_theme)
    frame_defs, frame_body = build_manuscript_frame(width, height, theme, "ecg")
    title_spans = build_seq_glow_spans(safe_title, dur=9.2, begin=0.5)

    dust_block = "\n".join(dust_dots)
    stars_block = "\n".join(star_elements)
    x_ticks_block = "\n".join(x_ticks)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{common_defs}
{frame_defs}
  </defs>

{frame_body}

  <!-- カード見出し（順次発光） / Card heading (sequential glow) -->
  <text x="60" y="34" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--ink, {theme.ink})" letter-spacing="0.8">{title_spans["base"]}</text>
  <text x="60" y="34" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="0.8" filter="url(#ink-glow)">{title_spans["glow"]}</text>
  <text x="750" y="32" text-anchor="end" class="font-scribe-body" font-size="14" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">Last {clamped_days} Days</text>

  <!-- 背景の天球経緯弧線と星屑ドット / Background celestial coordinate arcs and stardust -->
  <path d="M 62,136 Q 406,64 750,126" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-dasharray="3,4" stroke-opacity="0.32"/>
  <path d="M 62,82 Q 406,148 750,74" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-dasharray="3,4" stroke-opacity="0.26"/>
  <g fill="var(--ink-dim, {theme.ink_dim})" opacity="0.28">
{dust_block}
  </g>

  <!-- 基準地平線と補助Y目盛り / Baseline horizon and Y-axis bounds -->
  <line x1="62" y1="{plot_y_bottom:.1f}" x2="750" y2="{plot_y_bottom:.1f}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.8" stroke-opacity="0.55"/>
  <text x="53" y="{plot_y_top + 4:.1f}" class="font-scribe-num" font-size="10.5" fill="var(--ink-dim, {theme.ink_dim})" text-anchor="end" opacity="0.75">{max_count}</text>
  <text x="53" y="{plot_y_bottom + 3:.1f}" class="font-scribe-num" font-size="10.5" fill="var(--ink-dim, {theme.ink_dim})" text-anchor="end" opacity="0.75">0</text>
{x_ticks_block}

  <!-- 星座の軌跡線（ベース薄金線＋左から右へ光りながら結ばれるクリーム発光線） / Constellation trace (subtle gold base plus animated left-to-right glowing beam) -->
  <path d="{constellation_d}" fill="none" stroke="{theme.pigments[1]}" stroke-width="1.2" stroke-opacity="0.38"/>
  <path d="{constellation_d}" fill="none" stroke="var(--ink-glow, {theme.ink_glow})" stroke-width="1.6" stroke-linecap="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="101" filter="url(#ink-glow)">
    <animate attributeName="stroke-dashoffset" values="101;0;0" keyTimes="0;0.58;1" dur="5.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.95;0.95;0;0" keyTimes="0;0.75;0.92;1" dur="5.2s" repeatCount="indefinite"/>
  </path>

  <!-- 各活動日の星ノード / Star nodes for plotted contribution days -->
  <g>
{stars_block}
  </g>

{peak_star_block}
</svg>
"""
