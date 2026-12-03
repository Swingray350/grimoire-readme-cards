"""魔導書（magic）テーマのスキル分類カード（Arcane Arts・波線＋中括弧リスト）SVGレンダラー / Grimoire Arts card SVG renderer (rubric category, wave, curly brace list)."""

from __future__ import annotations

from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text, parse_glow_indices
from grimoire.theme import (
    build_chapter_header_fragment,
    build_common_defs,
    build_seq_glow_spans,
    estimate_text_width,
    get_theme,
    normalize_theme,
)

DEMO_ARTS_ITEMS: list[tuple[str, str]] = [
    ("Lightning Runes", "ESP32, Arduino"),
    ("Transmutation", "3D Printing, Fusion"),
    ("Incantations", "C, C++, Python"),
    ("Ritual Tools", "Blender, Git, VS Code"),
]


def build_arts_svg(
    theme_key: str = "dark",
    items: list[tuple[str, str]] | None = None,
    glow: str | None = None,
    num: str = "",
    title: str = "",
    subtitle: str = "",
    width: int = 500,
) -> str:
    """朱インク見出し・波線・手書き風中括弧・内容テキストを備えた Arts 記述カード SVG を生成する / Build an Arts writing card SVG with rubric categories, wave connectors, braces, and items."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    resolved_w = max(460, min(800, int(width)))
    rows = list(items) if items else list(DEMO_ARTS_ITEMS)

    safe_num = clean_text(num, default="", max_len=8)
    safe_title = clean_text(title, default="", max_len=40)
    safe_sub = clean_text(subtitle, default="", max_len=60)

    common_defs = build_common_defs(safe_theme)
    extra_defs: list[str] = []

    if safe_title:
        ch_defs, ch_body, _ = build_chapter_header_fragment(
            safe_num,
            safe_title,
            safe_sub,
            resolved_w,
            theme,
            uid="arts",
            begin=2.6,
            dur=9.2,
        )
        extra_defs.append(ch_defs)
        header_block = f"{ch_body}\n\n"
        body_y = 60
    else:
        header_block = ""
        body_y = 4

    # 左側カテゴリ名の最大推定幅から中括弧の共通X座標を決める / Align shared curly brace X dynamically from the widest left category label
    max_left_w = max(estimate_text_width(left, 22.0, "head") for left, _ in rows)
    brace_x = int(round(max(200.0, min(260.0, 12.0 + max_left_w + 34.0))))
    right_x = brace_x + 22

    glow_indices = parse_glow_indices(glow, len(rows), set(range(len(rows))))
    sorted_glow = sorted(glow_indices)
    glow_order = {row_idx: pos for pos, row_idx in enumerate(sorted_glow)}
    cycle_dur = max(10.4, round(len(sorted_glow) * 2.6, 1)) if sorted_glow else 10.4

    row_step = 40
    row_blocks: list[str] = []
    glow_blocks: list[str] = []

    for idx, (left_raw, right_raw) in enumerate(rows):
        y = 34 + idx * row_step
        mid_y = y - 5
        est_w = estimate_text_width(left_raw, 22.0, "head")
        wave_x2 = float(brace_x - 8)
        wave_x1 = min(wave_x2 - 16.0, 12.0 + est_w + 8.0)
        wave_cx = (wave_x1 + wave_x2) * 0.5
        wave_cy = mid_y - 4.0 if idx % 2 == 0 else mid_y + 3.0

        bx = float(brace_x)
        brace_d = (
            f"M {bx:.0f},{mid_y - 9} C {bx + 6:.0f},{mid_y - 9} {bx + 4:.0f},{mid_y - 2} {bx + 11:.0f},{mid_y} "
            f"C {bx + 4:.0f},{mid_y + 2} {bx + 6:.0f},{mid_y + 9} {bx:.0f},{mid_y + 9}"
        )

        if idx in glow_order:
            begin = 0.5 + glow_order[idx] * 2.6
            spans = build_seq_glow_spans(
                left_raw,
                dur=cycle_dur,
                begin=begin,
                start_sec=0.30,
                char_step_sec=0.08,
                ramp_sec=0.42,
                hold_sec=1.60,
                fade_sec=0.65,
            )
            left_base = spans["base"]
            glow_blocks.append(
                f'      <text x="12" y="{y}" class="font-scribe-head" font-size="22" fill="var(--rubric-glow, {theme.rubric_glow})">{spans["glow"]}</text>'
            )
        else:
            left_base = escape(left_raw)

        row_blocks.append(
            f'    <text x="12" y="{y}" class="font-scribe-head" font-size="22" fill="var(--rubric, {theme.rubric})">{left_base}</text>\n'
            f'    <path d="M {wave_x1:.1f},{mid_y} Q {wave_cx:.1f},{wave_cy:.1f} {wave_x2:.1f},{mid_y}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.9"/>\n'
            f'    <path d="{brace_d}" fill="none" stroke="var(--ink, {theme.ink})" stroke-width="1.1" stroke-linecap="round"/>\n'
            f'    <text x="{right_x}" y="{y}" class="font-scribe-body" font-size="20" fill="var(--ink, {theme.ink})">{escape(right_raw)}</text>'
        )

    rows_str = "\n\n".join(row_blocks)
    glow_str = (
        '\n    <g filter="url(#ink-glow)">\n' + "\n".join(glow_blocks) + "\n    </g>"
        if glow_blocks
        else ""
    )

    body_h = len(rows) * row_step + 20
    total_height = body_y + body_h
    extra_defs_str = ("\n" + "\n".join(extra_defs)) if extra_defs else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{total_height}" viewBox="0 0 {resolved_w} {total_height}">
  <defs>
{common_defs}{extra_defs_str}
  </defs>

{header_block}  <!-- 本体：魔術系統・波線中括弧リストカード / Body: Category wave-and-brace list card -->
  <g transform="translate(0, {body_y})">
{rows_str}{glow_str}
  </g>
</svg>
"""
