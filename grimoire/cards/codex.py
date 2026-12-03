"""魔導書（magic）テーマのプロフィール記述カード（Codex of the Self・二重縦線Key-Value表）SVGレンダラー / Grimoire Codex card SVG renderer (double vertical rail Key-Value table)."""

from __future__ import annotations

from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text, parse_glow_indices
from grimoire.theme import (
    build_chapter_header_fragment,
    build_common_defs,
    estimate_text_width,
    get_theme,
    normalize_theme,
)

DEMO_CODEX_ITEMS: list[tuple[str, str]] = [
    ("Nomen", "Grimoire Scribe"),
    ("Sigillum", "@grimoire"),
    ("Ordo", "Arcane Engineer"),
    ("Locus", "Terra Incognita"),
    ("Status", "Active · In Scriptorio"),
]
DEMO_CODEX_QUOTE = "Weaving spells from silicon and filament."


def _build_paired_seq_glow(
    key_text: str,
    val_text: str,
    dur: float,
    begin: float,
    char_step_sec: float = 0.08,
    ramp_sec: float = 0.42,
    hold_sec: float = 2.6,
    fade_sec: float = 0.60,
) -> tuple[str, str, str, str, str]:
    """Key と Value を1本の波として左から右へ連続発光させる base/glow tspan 列を返す / Build sequential glow tspans flowing continuously across a Key and Value pair."""
    total_non_space = max(
        1,
        sum(1 for ch in key_text if ch != " ") + sum(1 for ch in val_text if ch != " "),
    )
    start_sec = 0.25
    all_on_sec = start_sec + (total_non_space - 1) * char_step_sec + ramp_sec
    hold_end_sec = all_on_sec + hold_sec
    fade_end_sec = hold_end_sec + fade_sec
    eff_dur = max(dur, round(fade_end_sec + 0.9, 1))

    s_hold = f"{hold_end_sec / eff_dur:.4f}"
    s_fade = f"{fade_end_sec / eff_dur:.4f}"

    def _encode(text: str, start_idx: int) -> tuple[str, str, int]:
        base_parts: list[str] = []
        glow_parts: list[str] = []
        idx = start_idx
        for ch in text:
            esc = escape(ch)
            if ch == " ":
                base_parts.append(" ")
                glow_parts.append(" ")
                continue
            t_pre = (start_sec + idx * char_step_sec) / eff_dur
            t_on = (start_sec + idx * char_step_sec + ramp_sec) / eff_dur
            base_parts.append(f"<tspan>{esc}</tspan>")
            glow_parts.append(
                f'<tspan fill-opacity="0">'
                f'<animate attributeName="fill-opacity" values="0;0;1;1;0;0" '
                f'keyTimes="0;{t_pre:.4f};{t_on:.4f};{s_hold};{s_fade};1" '
                f'dur="{eff_dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
                f"{esc}</tspan>"
            )
            idx += 1
        return "".join(base_parts), "".join(glow_parts), idx

    key_base, key_glow, next_idx = _encode(key_text, 0)
    val_base, val_glow, _ = _encode(val_text, next_idx)
    return key_base, key_glow, val_base, val_glow, f"{eff_dur:.1f}"


def build_codex_svg(
    theme_key: str = "dark",
    items: list[tuple[str, str]] | None = None,
    quote: str | None = None,
    glow: str | None = None,
    num: str = "",
    title: str = "",
    subtitle: str = "",
    width: int = 500,
) -> str:
    """左端二重縦罫線＋Key·Valueリスト＋任意引用文を備えた Codex 記述カード SVG を生成する / Build a Codex writing card SVG with double left rails, Key-Value rows, and optional quote."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    resolved_w = max(420, min(800, int(width)))

    using_demo = not items
    rows = list(items) if items else list(DEMO_CODEX_ITEMS)
    if quote is None:
        safe_quote = DEMO_CODEX_QUOTE if using_demo else ""
    else:
        safe_quote = clean_text(quote, default="", max_len=80)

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
            uid="cdx",
            begin=0.6,
            dur=8.6,
        )
        extra_defs.append(ch_defs)
        header_block = f"{ch_body}\n\n"
        body_y = 62
    else:
        header_block = ""
        body_y = 6

    # Key の最大推定幅に応じて中点・値開始 X 座標を動的計算する / Compute separator dot and value X offsets dynamically from widest Key label
    max_key_w = max(estimate_text_width(k, 20.0, "head") for k, _ in rows)
    dot_x = int(round(max(104.0, min(190.0, 24.0 + max_key_w + 14.0))))
    val_x = dot_x + 16

    row_step = 26
    first_y = 28
    last_row_y = first_y + (len(rows) - 1) * row_step

    if safe_quote:
        sep_y = last_row_y + 12
        quote_y = sep_y + 20
        body_h = quote_y + 14
        sep_x2 = resolved_w - 20
        extra_defs.append(
            f"""    <linearGradient id="cdx-id-sep" gradientUnits="userSpaceOnUse" x1="22" y1="{sep_y}" x2="{sep_x2}" y2="{sep_y}">
      <stop offset="0%" stop-color="{theme.rubric}" stop-opacity="0.7"/>
      <stop offset="65%" stop-color="{theme.ink_dim}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{theme.ink_dim}" stop-opacity="0"/>
    </linearGradient>"""
        )
        quote_block = (
            f'\n    <line x1="22" y1="{sep_y}" x2="{sep_x2}" y2="{sep_y}" stroke="url(#cdx-id-sep)" stroke-width="0.7" stroke-dasharray="2,3"/>\n'
            f'    <text x="24" y="{quote_y}" class="font-scribe-body" font-size="18" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">“{escape(safe_quote)}”</text>'
        )
    else:
        body_h = last_row_y + 18
        quote_block = ""

    rail_y1 = 12
    rail_y2 = max(36, body_h - 14)

    default_glow = {0, 1, len(rows) - 1} if len(rows) >= 3 else set(range(len(rows)))
    glow_indices = parse_glow_indices(glow, len(rows), default_glow)
    sorted_glow = sorted(glow_indices)
    total_dur = max(9.0, round(len(sorted_glow) * 3.0, 1)) if sorted_glow else 9.0

    row_elements: list[str] = []
    glow_elements: list[str] = []
    glow_order = {row_idx: pos for pos, row_idx in enumerate(sorted_glow)}

    for idx, (k_raw, v_raw) in enumerate(rows):
        y = first_y + idx * row_step
        is_bold_val = idx == 0
        is_italic_val = idx == len(rows) - 1 and len(rows) >= 2
        bold_attr = ' font-weight="bold"' if is_bold_val else ""
        italic_attr = ' font-style="italic"' if is_italic_val else ""

        if idx in glow_order:
            begin = 0.4 + glow_order[idx] * 3.0
            kb, kg, vb, vg, _ = _build_paired_seq_glow(k_raw, v_raw, dur=total_dur, begin=begin)
            row_elements.append(
                f'    <text x="24" y="{y}" class="font-scribe-head" font-size="20" fill="var(--rubric, {theme.rubric})">{kb}</text>\n'
                f'    <text x="{dot_x}" y="{y}" class="font-scribe-body" font-size="18" fill="var(--ink-dim, {theme.ink_dim})">·</text>\n'
                f'    <text x="{val_x}" y="{y}" class="font-scribe-body" font-size="20"{bold_attr}{italic_attr} fill="var(--ink, {theme.ink})">{vb}</text>'
            )
            glow_elements.append(
                f'      <text x="24" y="{y}" class="font-scribe-head" font-size="20" fill="var(--rubric-glow, {theme.rubric_glow})">{kg}</text>\n'
                f'      <text x="{val_x}" y="{y}" class="font-scribe-body" font-size="20"{bold_attr}{italic_attr} fill="var(--ink-glow, {theme.ink_glow})">{vg}</text>'
            )
        else:
            row_elements.append(
                f'    <text x="24" y="{y}" class="font-scribe-head" font-size="20" fill="var(--rubric, {theme.rubric})">{escape(k_raw)}</text>\n'
                f'    <text x="{dot_x}" y="{y}" class="font-scribe-body" font-size="18" fill="var(--ink-dim, {theme.ink_dim})">·</text>\n'
                f'    <text x="{val_x}" y="{y}" class="font-scribe-body" font-size="20"{bold_attr}{italic_attr} fill="var(--ink, {theme.ink})">{escape(v_raw)}</text>'
            )

    rows_block = "\n\n".join(row_elements)
    glow_block = (
        '\n    <g filter="url(#ink-glow)">\n' + "\n\n".join(glow_elements) + "\n    </g>"
        if glow_elements
        else ""
    )

    total_height = body_y + body_h
    extra_defs_str = ("\n" + "\n".join(extra_defs)) if extra_defs else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{total_height}" viewBox="0 0 {resolved_w} {total_height}">
  <defs>
{common_defs}{extra_defs_str}
  </defs>

{header_block}  <!-- 本体：術者プロフィール・Key-Valueリストカード / Body: Key-Value profile table card -->
  <g transform="translate(0, {body_y})">
    <line x1="8" y1="{rail_y1}" x2="8" y2="{rail_y2}" stroke="var(--ink, {theme.ink})" stroke-width="0.9" stroke-opacity="0.75"/>
    <line x1="12" y1="{rail_y1 + 2}" x2="12" y2="{rail_y2 - 2}" stroke="var(--rubric, {theme.rubric})" stroke-width="0.7" stroke-opacity="0.8"/>
    <g stroke="var(--rubric, {theme.rubric})" stroke-width="0.8" fill="none">
      <line x1="5" y1="{rail_y1}" x2="11" y2="{rail_y1}"/><line x1="8" y1="{rail_y1 - 3}" x2="8" y2="{rail_y1 + 3}"/>
      <line x1="5" y1="{rail_y2}" x2="11" y2="{rail_y2}"/><line x1="8" y1="{rail_y2 - 3}" x2="8" y2="{rail_y2 + 3}"/>
    </g>

{rows_block}{quote_block}{glow_block}
  </g>
</svg>
"""
