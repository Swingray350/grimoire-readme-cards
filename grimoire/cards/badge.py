"""魔導書（magic）テーマのリンクバッジ（1文字目朱インク＋順次発光）SVG レンダラー / Grimoire link badge SVG renderer (rubric initial and sequential glow)."""

from __future__ import annotations

from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_common_defs,
    estimate_text_width,
    get_theme,
    normalize_theme,
)


def build_badge_svg(
    theme_key: str = "dark",
    label: str = "GitHub",
    width: int | None = None,
    delay: float = 0.6,
) -> str:
    """古写本風の上下細罫線・左右クロス印章・頭文字朱インク発光を備えたリンクバッジ SVG を生成する / Build a manuscript-styled link badge SVG with top/bottom rules, side crosses, and glowing initial."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    safe_label = clean_text(label, default="GitHub", max_len=24)
    safe_delay = max(0.0, min(5.0, float(delay)))

    if width is None:
        est = estimate_text_width(safe_label, 21.0, "body") + len(safe_label) * 0.6 + 52.0
        resolved_w = int(max(124, min(320, round(est))))
    else:
        resolved_w = max(80, min(320, int(width)))

    height = 32
    center_x = resolved_w / 2.0
    line_start = 8.0
    line_end = float(resolved_w - 8)
    left_cross_x = 14.0
    right_cross_x = float(resolved_w - 14)

    # 頭文字のみ朱インク太字、残りを古書インクで文字単位に順次発光させる（1行連結必須） / Highlight initial letter in bold rubric and rest in antique ink on one unbroken line
    non_space_count = max(1, sum(1 for ch in safe_label if ch != " "))
    start_sec = 0.30
    char_step = 0.08
    ramp_sec = 0.42
    hold_sec = 1.25
    fade_sec = 0.65
    all_on_sec = start_sec + (non_space_count - 1) * char_step + ramp_sec
    hold_end_sec = all_on_sec + hold_sec
    fade_end_sec = hold_end_sec + fade_sec
    dur = max(7.2, round(fade_end_sec + 1.0, 1))

    s_hold = f"{hold_end_sec / dur:.4f}"
    s_fade = f"{fade_end_sec / dur:.4f}"

    base_parts: list[str] = []
    glow_parts: list[str] = []
    char_idx = 0
    first_non_space = True
    for ch in safe_label:
        esc = escape(ch)
        if ch == " ":
            base_parts.append(" ")
            glow_parts.append(" ")
            continue
        t_pre = (start_sec + char_idx * char_step) / dur
        t_on = (start_sec + char_idx * char_step + ramp_sec) / dur
        s_pre = f"{t_pre:.4f}"
        s_on = f"{t_on:.4f}"

        if first_non_space:
            base_parts.append(f'<tspan font-weight="bold" fill="var(--rubric, {theme.rubric})">{esc}</tspan>')
            glow_parts.append(
                f'<tspan font-weight="bold" fill="var(--rubric-glow, {theme.rubric_glow})" fill-opacity="0">'
                f'<animate attributeName="fill-opacity" values="0;0;1;1;0;0" '
                f'keyTimes="0;{s_pre};{s_on};{s_hold};{s_fade};1" '
                f'dur="{dur:.1f}s" begin="{safe_delay:.1f}s" repeatCount="indefinite"/>{esc}</tspan>'
            )
            first_non_space = False
        else:
            base_parts.append(f"<tspan>{esc}</tspan>")
            glow_parts.append(
                f'<tspan fill-opacity="0">'
                f'<animate attributeName="fill-opacity" values="0;0;1;1;0;0" '
                f'keyTimes="0;{s_pre};{s_on};{s_hold};{s_fade};1" '
                f'dur="{dur:.1f}s" begin="{safe_delay:.1f}s" repeatCount="indefinite"/>{esc}</tspan>'
            )
        char_idx += 1

    base_text = "".join(base_parts)
    glow_text = "".join(glow_parts)
    common_defs = build_common_defs(safe_theme)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{height}" viewBox="0 0 {resolved_w} {height}">
  <defs>
{common_defs}
  </defs>

  <line x1="{line_start:.0f}" y1="3" x2="{line_end:.0f}" y2="3" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.7" stroke-opacity="0.75"/>
  <line x1="{line_start:.0f}" y1="29" x2="{line_end:.0f}" y2="29" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.7" stroke-opacity="0.75"/>

  <g stroke="var(--rubric, {theme.rubric})" stroke-width="1" fill="none">
    <line x1="{left_cross_x - 4:.0f}" y1="16" x2="{left_cross_x + 4:.0f}" y2="16"/><line x1="{left_cross_x:.0f}" y1="12" x2="{left_cross_x:.0f}" y2="20"/>
    <circle cx="{left_cross_x:.0f}" cy="16" r="1" fill="var(--rubric, {theme.rubric})"/>
    <line x1="{right_cross_x - 4:.0f}" y1="16" x2="{right_cross_x + 4:.0f}" y2="16"/><line x1="{right_cross_x:.0f}" y1="12" x2="{right_cross_x:.0f}" y2="20"/>
    <circle cx="{right_cross_x:.0f}" cy="16" r="1" fill="var(--rubric, {theme.rubric})"/>
  </g>

  <text x="{center_x:.1f}" y="21.5" text-anchor="middle" class="font-scribe-body" font-size="21" fill="var(--ink, {theme.ink})" letter-spacing="0.6">{base_text}</text>
  <text x="{center_x:.1f}" y="21.5" text-anchor="middle" class="font-scribe-body" font-size="21" fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="0.6" filter="url(#ink-glow)">{glow_text}</text>
</svg>
"""
