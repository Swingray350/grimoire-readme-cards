"""魔導書（magic）テーマの使用言語 天体軌道図（オーラリー）SVG レンダラー / Grimoire Top Languages celestial orrery SVG renderer."""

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

# ?demo=true 時に使用するサンプル言語統計 / Sample language byte counts used for ?demo=true mode
DEMO_LANGS: dict[str, int] = {
    "Python": 5400,
    "C++": 2800,
    "TypeScript": 1100,
    "Rust": 500,
    "HTML": 200,
}


def aggregate_languages(
    lang_bytes: dict[str, int],
    palette: tuple[str, ...],
    max_slices: int = 5,
    exclude: set[str] | None = None,
) -> list[tuple[str, int, float, str]]:
    """言語バイト数を除外適用後に上位 max_slices 件+Otherへ集約し、(言語名, バイト数, 割合%, カラー)を返す / Aggregate language bytes after exclusions into top max_slices + Other, returning (name, bytes, pct, color)."""
    exclude_lower = {item.strip().lower() for item in exclude} if exclude else set()
    positive = [
        (name, int(size))
        for name, size in lang_bytes.items()
        if int(size) > 0 and name.strip().lower() not in exclude_lower
    ]
    if not positive:
        return [("Arcana Null", 1, 100.0, palette[0])]

    positive.sort(key=lambda item: item[1], reverse=True)
    total_bytes = sum(size for _, size in positive)

    clamped_slices = max(1, min(5, max_slices))
    top_items = positive[:clamped_slices]
    other_bytes = sum(size for _, size in positive[clamped_slices:])
    if other_bytes > 0:
        top_items.append(("Other", other_bytes))

    result: list[tuple[str, int, float, str]] = []
    for idx, (name, size) in enumerate(top_items):
        pct = (size / total_bytes) * 100.0
        color = palette[idx % len(palette)]
        result.append((name, size, pct, color))
    return result


def _truncate(text: str, max_len: int) -> str:
    """指定文字数を超えるラベルを省略記号付きで短縮する / Truncate a label exceeding max_len with an ellipsis."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


def build_langs_svg(
    lang_bytes: dict[str, int],
    theme_key: str = "dark",
    title: str = "Top Languages",
    langs_count: int = 5,
    exclude: set[str] | None = None,
) -> str:
    """天体軌道図（オーラリー／惑星運行盤）スタイルの使用言語 SVG を生成する / Build a celestial orrery-style Top Languages SVG."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    width, height = 400, 230
    items = aggregate_languages(lang_bytes, theme.pigments, max_slices=langs_count, exclude=exclude)

    safe_title = clean_text(title, default="Top Languages", max_len=28)
    common_defs = build_common_defs(safe_theme)
    frame_defs, frame_body = build_manuscript_frame(width, height, theme, "langs")
    title_spans = build_seq_glow_spans(safe_title, dur=9.4, begin=1.0)

    cx, cy = 108, 130
    m = len(items)
    if m == 1:
        radii = [44.0]
    else:
        radii = [30.0 + (36.0 * idx / (m - 1)) for idx in range(m)]

    orbit_rings: list[str] = []
    planet_groups: list[str] = []
    for idx, ((_, _, pct, color), r) in enumerate(zip(items, radii)):
        circ = 2.0 * math.pi * r
        # 各言語の弧長が割合(%)と厳密に一致し合計360°となるよう、最小長クランプを設けずに算出する / Compute exact arc length from percentage without minimum clamp so total span equals 360 deg
        arc_len = circ * (pct / 100.0)
        # 時計回り公転で惑星ドットを先頭（弧の終端）にするため、12時位置から弧角ぶん戻した角度を始点にする / Start arc behind 12 o'clock by arc angle so the planet dot leads clockwise
        arc_start_deg = -90.0 - (pct * 3.6)
        is_outer = idx == m - 1
        dash_attr = ' stroke-dasharray="2,3"' if is_outer and pct < 5.0 else ""
        base_op = max(0.24, 0.36 - idx * 0.03)
        orbit_rings.append(
            f'  <circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" '
            f'stroke-width="0.7"{dash_attr} stroke-opacity="{base_op:.2f}"/>'
        )

        start_deg = (idx * 75) % 360
        dur_sec = 18 + idx * 7
        arc_width = max(1.6, 2.6 - idx * 0.25)
        planet_r = max(2.1, 4.2 - idx * 0.45)
        planet_y = cy - r

        if idx == 0:
            planet_dot = (
                f'    <circle cx="{cx}" cy="{planet_y:.1f}" r="{planet_r:.1f}" fill="{color}" filter="url(#ink-glow)"/>\n'
                f'    <circle cx="{cx}" cy="{planet_y:.1f}" r="2.0" fill="var(--ink-glow, {theme.ink_glow})"/>'
            )
        else:
            planet_dot = f'    <circle cx="{cx}" cy="{planet_y:.1f}" r="{planet_r:.1f}" fill="{color}"/>'

        # round端の線幅分はみ出しによる角度膨張を防ぐため butt 端を使用する / Use butt linecap to avoid over-extending arcs by stroke width
        planet_groups.append(
            f'  <g>\n'
            f'    <animateTransform attributeName="transform" type="rotate" from="{start_deg} {cx} {cy}" '
            f'to="{start_deg + 360} {cx} {cy}" dur="{dur_sec}s" repeatCount="indefinite"/>\n'
            f'    <circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="none" stroke="{color}" stroke-width="{arc_width:.1f}" '
            f'stroke-linecap="butt" stroke-dasharray="{arc_len:.1f} {circ:.1f}" transform="rotate({arc_start_deg:.2f} {cx} {cy})"/>\n'
            f'{planet_dot}\n'
            f'  </g>'
        )

    _, _, top_pct, _ = items[0]

    # 右側の写本凡例リスト（四芒星マーク＋手書き言語名＋点線リーダー＋割合） / Right manuscript legend list (star marker, language label, dotted leader, percentage)
    start_y = cy - ((m - 1) * 26.0) / 2.0
    legend_elements: list[str] = []
    for idx, (name, _, pct, color) in enumerate(items):
        y = start_y + idx * 26.0
        label = escape(_truncate(name, 11))
        leader_x1 = 216.0 + min(len(label) * 7.8, 92.0)
        leader_x2 = 328.0
        leader_line = ""
        if leader_x2 > leader_x1 + 8.0:
            leader_line = (
                f'  <line x1="{leader_x1:.1f}" y1="{y + 1.0:.1f}" x2="{leader_x2:.1f}" y2="{y + 1.0:.1f}" '
                f'stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.8" stroke-dasharray="1.5,3.5" stroke-opacity="0.55"/>\n'
            )
        legend_elements.append(
            f'  <polygon points="0,-4.5 1.3,-1.3 4.5,0 1.3,1.3 0,4.5 -1.3,1.3 -4.5,0 -1.3,-1.3" '
            f'transform="translate(202, {y:.1f})" fill="{color}"/>\n'
            f'  <text x="213" y="{y + 5.0:.1f}" class="font-scribe-body" font-size="17" fill="var(--ink, {theme.ink})">{label}</text>\n'
            f"{leader_line}"
            f'  <text x="378" y="{y + 5.0:.1f}" class="font-scribe-num" font-size="15" font-weight="bold" fill="{color}" text-anchor="end">{pct:.1f}%</text>'
        )

    orbits_block = "\n".join(orbit_rings)
    planets_block = "\n".join(planet_groups)
    legends_block = "\n".join(legend_elements)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{common_defs}
{frame_defs}
  </defs>

{frame_body}

  <!-- カード見出し（順次発光） / Card heading (sequential glow) -->
  <text x="22" y="34" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--ink, {theme.ink})" letter-spacing="0.8">{title_spans["base"]}</text>
  <text x="22" y="34" class="font-scribe-head" font-size="22" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="0.8" filter="url(#ink-glow)">{title_spans["glow"]}</text>
  <text x="378" y="32" text-anchor="end" class="font-scribe-body" font-size="14" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">Language Share</text>

  <!-- 天球基準十字線と軌道円 / Celestial crosshairs and orbital rings -->
  <line x1="{cx}" y1="54" x2="{cx}" y2="206" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.5" stroke-opacity="0.35"/>
  <line x1="32" y1="{cy}" x2="184" y2="{cy}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.5" stroke-opacity="0.35"/>
{orbits_block}

  <!-- 公転する言語軌道弧と惑星群 / Revolving language orbital arcs and planets -->
{planets_block}

  <!-- 中央太陽コア（最多言語サマリー＋呼吸発光） / Central solar core (top language share with breathing glow) -->
  <circle cx="{cx}" cy="{cy}" r="15" fill="none" stroke="{theme.pigments[1]}" stroke-width="1.0" stroke-opacity="0.72"/>
  <text x="{cx}" y="{cy + 4}" class="font-scribe-num" font-size="14.5" font-weight="bold" fill="var(--ink, {theme.ink})" text-anchor="middle">{top_pct:.0f}%</text>
  <text x="{cx}" y="{cy + 4}" class="font-scribe-num" font-size="14.5" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" text-anchor="middle" filter="url(#ink-glow)" opacity="0">{top_pct:.0f}%<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.35;0.50;0.65;1" dur="7.6s" begin="1.2s" repeatCount="indefinite"/></text>

  <!-- 右側凡例リスト / Right legend list -->
{legends_block}
</svg>
"""
