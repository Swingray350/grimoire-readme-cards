"""魔導書（magic）テーマの章見出し（Chapter Heading）SVG レンダラー / Grimoire chapter heading SVG renderer."""

from __future__ import annotations

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_chapter_header_fragment,
    build_common_defs,
    estimate_text_width,
    get_theme,
    normalize_theme,
)


def build_heading_svg(
    theme_key: str = "dark",
    num: str = "I.",
    title: str = "Chronicles",
    subtitle: str = "tabulae observationum",
    width: int | None = None,
) -> str:
    """ローマ数字と順次発光タイトル・ラテン語副題を備えた章見出し SVG を生成する / Build a chapter heading SVG with Roman numeral, glowing title, and italic subtitle."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)

    safe_num = clean_text(num, default="", max_len=8)
    safe_title = clean_text(title, default="Chronicles", max_len=40)
    safe_sub = clean_text(subtitle, default="", max_len=60)

    if width is None:
        est_title = estimate_text_width(safe_title, 28.0, "head") + len(safe_title) * 1.2 + 120.0
        est_sub = estimate_text_width(safe_sub, 16.0, "body") + 110.0
        resolved_w = int(max(500, min(900, max(est_title, est_sub))))
    else:
        resolved_w = max(320, min(900, int(width)))

    height = 50
    common_defs = build_common_defs(safe_theme)
    ch_defs, ch_body, _ = build_chapter_header_fragment(
        safe_num,
        safe_title,
        safe_sub,
        resolved_w,
        theme,
        uid="hd",
        begin=1.2,
        dur=8.8,
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{height}" viewBox="0 0 {resolved_w} {height}">
  <defs>
{common_defs}
{ch_defs}
  </defs>

{ch_body}
</svg>
"""
