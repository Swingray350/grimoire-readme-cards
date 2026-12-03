"""魔導書（magic）テーマの目次・制作一覧カード（ローマ数字＋点線リーダー＋右端タグ）SVGレンダラー / Grimoire List card SVG renderer (Roman numerals, dotted leaders, right-aligned tags)."""

from __future__ import annotations

from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text, parse_glow_indices
from grimoire.theme import (
    build_chapter_header_fragment,
    build_common_defs,
    build_seq_glow_spans,
    estimate_text_width,
    get_theme,
    int_to_roman,
    normalize_theme,
)

DEMO_LIST_ITEMS: list[tuple[str, str]] = [
    ("Motorized Pen Holder", "XIAO ESP32C6"),
    ("Neon Sign", "Filament LEDs & I2S Audio"),
    ("Smart Desk Light", "mmWave Presence Sensor"),
]
DEMO_LIST_CAPTION = "tria opera incepta"


def build_list_svg(
    theme_key: str = "dark",
    items: list[tuple[str, str]] | None = None,
    caption: str | None = None,
    roman: bool = True,
    glow: str | None = None,
    num: str = "",
    title: str = "",
    subtitle: str = "",
    width: int = 500,
) -> str:
    """ローマ数字インデックス・点線リーダー・右寄せタグを備えた目次風 List カード SVG を生成する / Build a table-of-contents List card SVG with Roman numerals, dotted leaders, and tags."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    resolved_w = max(460, min(800, int(width)))

    using_demo = not items
    rows = list(items) if items else list(DEMO_LIST_ITEMS)
    if caption is None:
        raw_cap = DEMO_LIST_CAPTION if using_demo else ""
    else:
        raw_cap = clean_text(caption, default="", max_len=48)

    if raw_cap and not (raw_cap.startswith("—") and raw_cap.endswith("—")):
        display_caption = f"— {raw_cap} —"
    else:
        display_caption = raw_cap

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
            uid="lst",
            begin=4.8,
            dur=9.8,
        )
        extra_defs.append(ch_defs)
        header_block = f"{ch_body}\n\n"
        body_y = 58
    else:
        header_block = ""
        body_y = 4

    right_x = resolved_w - 8
    caption_el = (
        f'    <text x="{right_x}" y="18" text-anchor="end" class="font-scribe-body" font-size="16" font-style="italic" fill="var(--rubric, {theme.rubric})">{escape(display_caption)}</text>\n\n'
        if display_caption
        else ""
    )

    row0_y = 48 if display_caption else 26
    row_step = 34
    title_x = 60 if roman else 18

    glow_indices = parse_glow_indices(glow, len(rows), set(range(len(rows))))
    sorted_glow = sorted(glow_indices)
    glow_order = {idx: pos for pos, idx in enumerate(sorted_glow)}
    cycle_dur = max(9.6, round(len(sorted_glow) * 3.2, 1)) if sorted_glow else 9.6

    base_lines: list[str] = []
    glow_lines: list[str] = []

    for idx, (item_title, item_tag) in enumerate(rows):
        y = row0_y + idx * row_step
        roman_label = f"{int_to_roman(idx + 1)}." if roman else ""

        est_title_w = estimate_text_width(item_title, 20.0, "body")
        left_end = title_x + est_title_w + 10.0

        tag_clean = item_tag.strip()
        if tag_clean:
            est_tag_w = estimate_text_width(tag_clean, 17.0, "body")
            right_start = float(right_x) - est_tag_w - 10.0
        else:
            right_start = float(right_x)

        leader_el = ""
        if right_start - left_end >= 14.0:
            leader_el = (
                f'    <line x1="{left_end:.1f}" y1="{y - 4}" x2="{right_start:.1f}" y2="{y - 4}" '
                f'stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.9" stroke-dasharray="1.5,4" stroke-opacity="0.7"/>\n'
            )

        tag_el = (
            f'    <text x="{right_x}" y="{y}" text-anchor="end" class="font-scribe-body" font-size="17" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">{escape(tag_clean)}</text>'
            if tag_clean
            else ""
        )

        if idx in glow_order:
            begin = 0.6 + glow_order[idx] * 3.2
            spans = build_seq_glow_spans(
                item_title,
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
            r_pre = f"{0.10 / float(eff_dur):.4f}"
            r_on = f"{0.52 / float(eff_dur):.4f}"

            title_base = spans["base"]
            if roman:
                glow_lines.append(
                    f'      <text x="50" y="{y}" text-anchor="end" class="font-scribe-head" font-size="20" font-weight="bold" fill="var(--rubric-glow, {theme.rubric_glow})" fill-opacity="0">'
                    f'<animate attributeName="fill-opacity" values="0;0;1;1;0;0" keyTimes="0;{r_pre};{r_on};{s_hold};{s_fade};1" dur="{eff_dur}s" begin="{begin:.1f}s" repeatCount="indefinite"/>{escape(roman_label)}</text>'
                )
            glow_lines.append(
                f'      <text x="{title_x}" y="{y}" class="font-scribe-body" font-size="20" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})">{spans["glow"]}</text>'
            )
        else:
            title_base = escape(item_title)

        roman_el = (
            f'    <text x="50" y="{y}" text-anchor="end" class="font-scribe-head" font-size="20" font-weight="bold" fill="var(--rubric, {theme.rubric})">{escape(roman_label)}</text>\n'
            if roman
            else ""
        )
        base_lines.append(
            f'{roman_el}'
            f'    <text x="{title_x}" y="{y}" class="font-scribe-body" font-size="20" font-weight="bold" fill="var(--ink, {theme.ink})">{title_base}</text>\n'
            f'{leader_el}{tag_el}'
        )

    rows_str = "\n\n".join(base_lines)
    glow_str = (
        '\n    <g filter="url(#ink-glow)">\n' + "\n".join(glow_lines) + "\n    </g>"
        if glow_lines
        else ""
    )

    body_h = row0_y + (len(rows) - 1) * row_step + 16
    total_height = body_y + body_h
    extra_defs_str = ("\n" + "\n".join(extra_defs)) if extra_defs else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{total_height}" viewBox="0 0 {resolved_w} {total_height}">
  <defs>
{common_defs}{extra_defs_str}
  </defs>

{header_block}  <!-- 本体：ローマ数字目次・点線リーダー一覧カード / Body: Roman-numeral dotted-leader list card -->
  <g transform="translate(0, {body_y})">
{caption_el}{rows_str}{glow_str}
  </g>
</svg>
"""
