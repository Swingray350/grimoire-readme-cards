"""魔導書（magic）テーマの機器・アイテム紹介グリッド（クロス印章＋太字＋斜体補足＋下線）SVGレンダラー / Grimoire Grid card SVG renderer (cross sigils, bold titles, italic notes, rules)."""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text, parse_glow_indices
from grimoire.theme import (
    build_chapter_header_fragment,
    build_common_defs,
    build_seq_glow_spans,
    get_theme,
    normalize_theme,
)

DEMO_GRID_ITEMS: list[tuple[str, str]] = [
    ("Bambu Lab X1 Carbon", "the Forge of Layers"),
    ("Autodesk Fusion", "the Scrying Lens"),
    ("Seeed XIAO ESP32S3 / C6", "the Familiar"),
    ("Arduino Nano", "the Lesser Golem Core"),
]


def build_grid_svg(
    theme_key: str = "dark",
    items: list[tuple[str, str]] | None = None,
    cols: int = 2,
    glow: str | None = None,
    num: str = "",
    title: str = "",
    subtitle: str = "",
    width: int = 500,
) -> str:
    """クロス印章付き 1列/2列 グリッドカード（使用機材・ツール等）SVG を生成する / Build a 1-column or 2-column Grid writing card SVG with cross sigils and underlined cells."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    resolved_w = max(460, min(800, int(width)))
    resolved_cols = 1 if cols == 1 else 2
    rows_data = list(items) if items else list(DEMO_GRID_ITEMS)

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
            uid="grid",
            begin=4.8,
            dur=9.8,
        )
        extra_defs.append(ch_defs)
        header_block = f"{ch_body}\n\n"
        body_y = 58
    else:
        header_block = ""
        body_y = 4

    has_any_sub = any(bool(sub.strip()) for _, sub in rows_data)
    row_step = 56 if has_any_sub else 38
    num_rows = max(1, math.ceil(len(rows_data) / resolved_cols))

    glow_indices = parse_glow_indices(glow, len(rows_data), set(range(len(rows_data))))
    sorted_glow = sorted(glow_indices)
    glow_order = {idx: pos for pos, idx in enumerate(sorted_glow)}
    cycle_dur = max(9.6, round(len(sorted_glow) * 2.4, 1)) if sorted_glow else 9.6

    col_xs = [8] if resolved_cols == 1 else [8, resolved_w // 2 + 10]
    line_end_x = (resolved_w - 24) if resolved_cols == 1 else (resolved_w // 2 - 24)

    cell_blocks: list[str] = []
    for idx, (name_raw, sub_raw) in enumerate(rows_data):
        r_idx = idx // resolved_cols
        c_idx = idx % resolved_cols
        gx = col_xs[c_idx]
        gy = 12 + r_idx * row_step

        sub_clean = sub_raw.strip()
        rule_y = 40 if has_any_sub else 24
        sub_el = (
            f'      <text x="20" y="34" class="font-scribe-body" font-size="16" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">{escape(sub_clean)}</text>\n'
            if sub_clean
            else ""
        )

        if idx in glow_order:
            begin = 0.4 + glow_order[idx] * 2.4
            spans = build_seq_glow_spans(
                name_raw,
                dur=cycle_dur,
                begin=begin,
                start_sec=0.28,
                char_step_sec=0.08,
                ramp_sec=0.42,
                hold_sec=1.60,
                fade_sec=0.60,
            )
            eff_dur = spans["dur_str"]
            s_hold = spans["hold_end_str"]
            s_fade = spans["fade_end_str"]
            c_pre = f"{0.10 / float(eff_dur):.4f}"
            c_on = f"{0.52 / float(eff_dur):.4f}"
            title_base = spans["base"]
            glow_el = (
                f'      <g filter="url(#ink-glow)">\n'
                f'        <g transform="translate(6, 10)" stroke="var(--rubric-glow, {theme.rubric_glow})" stroke-width="1.3" fill="none" opacity="0">\n'
                f'          <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{c_pre};{c_on};{s_hold};{s_fade};1" dur="{eff_dur}s" begin="{begin:.1f}s" repeatCount="indefinite"/>\n'
                f'          <line x1="0" y1="-5" x2="0" y2="5"/><line x1="-5" y1="0" x2="5" y2="0"/>\n'
                f'        </g>\n'
                f'        <text x="20" y="15" class="font-scribe-body" font-size="20" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})">{spans["glow"]}</text>\n'
                f'      </g>\n'
            )
        else:
            title_base = escape(name_raw)
            glow_el = ""

        cell_blocks.append(
            f'    <g transform="translate({gx}, {gy})">\n'
            f'      <g transform="translate(6, 10)" stroke="var(--rubric, {theme.rubric})" stroke-width="1" fill="none">\n'
            f'        <line x1="0" y1="-5" x2="0" y2="5"/><line x1="-5" y1="0" x2="5" y2="0"/>\n'
            f'        <circle cx="0" cy="-5" r="1" fill="var(--rubric, {theme.rubric})"/><circle cx="0" cy="5" r="1" fill="var(--rubric, {theme.rubric})"/>\n'
            f'        <circle cx="-5" cy="0" r="1" fill="var(--rubric, {theme.rubric})"/><circle cx="5" cy="0" r="1" fill="var(--rubric, {theme.rubric})"/>\n'
            f'      </g>\n'
            f'      <text x="20" y="15" class="font-scribe-body" font-size="20" font-weight="bold" fill="var(--ink, {theme.ink})">{title_base}</text>\n'
            f'{sub_el}'
            f'      <line x1="20" y1="{rule_y}" x2="{line_end_x}" y2="{rule_y}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-opacity="0.45"/>\n'
            f'{glow_el}    </g>'
        )

    cells_str = "\n".join(cell_blocks)
    body_h = 12 + num_rows * row_step + 4
    total_height = body_y + body_h
    extra_defs_str = ("\n" + "\n".join(extra_defs)) if extra_defs else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{total_height}" viewBox="0 0 {resolved_w} {total_height}">
  <defs>
{common_defs}{extra_defs_str}
  </defs>

{header_block}  <!-- 本体：2列／1列 機器・ツールグリッドカード / Body: 1-column or 2-column tools/items grid card -->
  <g transform="translate(0, {body_y})">
{cells_str}
  </g>
</svg>
"""
