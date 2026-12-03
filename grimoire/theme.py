"""魔導書（magic）テーマ向けのSVG共通装飾・配色・アニメーション生成ユーティリティ / Shared SVG styling, color palettes, and animation utilities for the grimoire theme."""

from __future__ import annotations

import re
from dataclasses import dataclass
from xml.sax.saxutils import escape


@dataclass(frozen=True)
class ThemePalette:
    """魔導書SVGのテーマ別カラーパレットと2段オーラブラー定義 / Color palette and dual-layer aura blur settings per theme."""

    key: str
    ink: str
    ink_dim: str
    rubric: str
    ink_glow: str
    rubric_glow: str
    pigments: tuple[str, ...]
    matrix_values: str
    outer_std: float
    outer_slope: float
    inner_std: float
    inner_slope: float
    has_light_media: bool


THEMES: dict[str, ThemePalette] = {
    "dark": ThemePalette(
        key="dark",
        ink="#a89c86",
        ink_dim="#7c7160",
        rubric="#ad4343",
        ink_glow="#fff5d6",
        rubric_glow="#ff7070",
        pigments=("#ad4343", "#c9a86a", "#6e8ca8", "#6d967c", "#9576a1", "#a87956"),
        matrix_values="0.82 0 0 0 0  0 0.50 0 0 0  0 0 0.10 0 0  0 0 0 1 0",
        outer_std=4.8,
        outer_slope=0.95,
        inner_std=1.5,
        inner_slope=1.35,
        has_light_media=True,
    ),
    "light": ThemePalette(
        key="light",
        ink="#3a2d21",
        ink_dim="#6b5b49",
        rubric="#8c2626",
        ink_glow="#ffebb0",
        rubric_glow="#ff6b6b",
        pigments=("#8c2626", "#9a7428", "#355675", "#35634b", "#644473", "#7d4f2a"),
        matrix_values="0.80 0 0 0 0  0 0.46 0 0 0  0 0 0.08 0 0  0 0 0 1 0",
        outer_std=4.8,
        outer_slope=1.05,
        inner_std=1.6,
        inner_slope=1.45,
        has_light_media=False,
    ),
}

_ROMAN_TABLE: tuple[tuple[int, str], ...] = (
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
)

_NARROW_CHARS = set("iIljtf1|.,;:'![]()")
_WIDE_CHARS = set("WM@%&QG")


def normalize_theme(raw: str | None) -> str:
    """クエリ等のテーマ指定文字列を安全なテーマキー（'dark' または 'light'）へ正規化する / Normalize a theme query value into 'dark' or 'light'."""
    if raw is not None and raw.strip().lower() == "light":
        return "light"
    return "dark"


def get_theme(theme_key: str) -> ThemePalette:
    """指定されたテーマキーに対応するパレットを返す / Return the ThemePalette matching the given theme key."""
    if theme_key not in THEMES:
        raise ValueError(f"Unknown magic theme key: {theme_key!r}")
    return THEMES[theme_key]


def build_common_defs(theme_key: str, extra_css: str = "") -> str:
    """公式パレット・手書きフォントクラス・2段オーラブラーの <defs> 断片を返す / Return <defs> fragment with palettes, scribe font classes, and dual aura glow filter."""
    t = get_theme(theme_key)
    light_media_block = ""
    if t.has_light_media:
        light_media_block = """
      @media (prefers-color-scheme: light) {
        svg {
          --ink-glow: #ffebb0;
          --rubric-glow: #e64545;
        }
      }"""

    extra_block = f"\n{extra_css}" if extra_css else ""
    return f"""    <style>
      /* 通常時は落ち着いた古書インク色、発光時だけクリーム芯＋琥珀金オーラで明暗差を際立たせる / Muted antique ink at rest; cream core with amber-gold aura when glowing */
      svg {{
        --ink: {t.ink};
        --ink-dim: {t.ink_dim};
        --rubric: {t.rubric};
        --ink-glow: {t.ink_glow};
        --rubric-glow: {t.rubric_glow};
      }}{light_media_block}
      .font-scribe-head {{
        font-family: 'Blackadder ITC', 'Apple Chancery', 'Gabriola', 'Segoe Script', 'Bradley Hand', cursive;
      }}
      .font-scribe-body {{
        font-family: 'Gabriola', 'Apple Chancery', 'Segoe Script', 'Lucida Calligraphy', 'Bradley Hand', cursive;
      }}
      .font-scribe-num {{
        font-family: 'Gabriola', 'Palatino Linotype', 'Book Antiqua', 'Georgia', serif;
      }}{extra_block}
    </style>
    <!-- クリーム・朱色の芯を保ちつつ深みのある琥珀金・朱紅の2段オーラで包み、ライト背景でもくっきり光らせる / Dual-layer amber and rubric aura around cream/red cores for clear contrast on light backgrounds -->
    <filter id="ink-glow" x="-50%" y="-80%" width="200%" height="260%">
      <feColorMatrix in="SourceGraphic" type="matrix"
        values="{t.matrix_values}" result="auraColor"/>
      <feGaussianBlur in="auraColor" stdDeviation="{t.outer_std}" result="blurOuterRaw"/>
      <feComponentTransfer in="blurOuterRaw" result="auraOuter">
        <feFuncA type="linear" slope="{t.outer_slope}"/>
      </feComponentTransfer>
      <feGaussianBlur in="auraColor" stdDeviation="{t.inner_std}" result="blurInnerRaw"/>
      <feComponentTransfer in="blurInnerRaw" result="auraInner">
        <feFuncA type="linear" slope="{t.inner_slope}"/>
      </feComponentTransfer>
      <feMerge>
        <feMergeNode in="auraOuter"/>
        <feMergeNode in="auraInner"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>"""


def build_seq_glow_spans(
    text: str,
    dur: float,
    begin: float,
    start_sec: float = 0.30,
    char_step_sec: float = 0.08,
    ramp_sec: float = 0.42,
    hold_sec: float = 1.25,
    fade_sec: float = 0.65,
) -> dict[str, str]:
    """文字単位で波状に立ち上がり最後に同時消灯する tspan 列（base / glow）を生成する / Build sequential per-character wave glow tspan strings (base and glow).

    長い任意文字列が渡された場合でも keyTimes の厳密単調増加（< 1.0）が破綻しないよう
    必要に応じて周期 effective_dur を自動拡張する / Automatically extends effective_dur for long strings so keyTimes stays strictly increasing below 1.0.
    <text> 要素内に改行・空白が入ると文字間が崩れるため、必ず1行連結で生成する / Emitted as a single unbroken line to prevent unwanted whitespace gaps in <text>.
    """
    non_space_count = sum(1 for ch in text if ch != " ")
    if non_space_count <= 0:
        return {
            "base": "",
            "glow": "",
            "hold_end_str": "0.5000",
            "fade_end_str": "0.7000",
            "dur_str": f"{max(1.0, dur):.1f}",
        }

    all_on_sec = start_sec + (non_space_count - 1) * char_step_sec + ramp_sec
    hold_end_sec = all_on_sec + hold_sec
    fade_end_sec = hold_end_sec + fade_sec
    # 任意長のユーザー入力でも n_fade < 1.0 を保証するため、必要に応じて周期を自動延長する / Extend cycle duration as needed so n_fade < 1.0 holds for arbitrary input length
    effective_dur = max(float(dur), round(fade_end_sec + 0.9, 1))

    start_ratio = start_sec / effective_dur
    step = char_step_sec / effective_dur
    ramp = ramp_sec / effective_dur
    hold_end_ratio = hold_end_sec / effective_dur
    fade_end_ratio = fade_end_sec / effective_dur

    s_hold = f"{hold_end_ratio:.4f}"
    s_fade = f"{fade_end_ratio:.4f}"
    n_hold = float(s_hold)
    n_fade = float(s_fade)
    if n_fade <= n_hold:
        # 丸めによる同値を防ぐ安全補正 / Safety clamp to prevent equal rounded keyTimes
        n_fade = min(0.9990, round(n_hold + 0.005, 4))
        s_fade = f"{n_fade:.4f}"

    dur_str = f"{effective_dur:.1f}"
    begin_str = f"{begin:.1f}"

    base_parts: list[str] = []
    glow_parts: list[str] = []
    idx = 0
    for ch in text:
        esc = escape(ch)
        if ch == " ":
            base_parts.append(" ")
            glow_parts.append(" ")
            continue
        t_pre = start_ratio + idx * step
        t_on = t_pre + ramp
        s_pre = f"{t_pre:.4f}"
        s_on = f"{t_on:.4f}"
        n_pre = float(s_pre)
        n_on = float(s_on)
        if n_pre <= 0.0:
            n_pre = 0.0005
            s_pre = f"{n_pre:.4f}"
        if n_on <= n_pre:
            n_on = round(n_pre + 0.001, 4)
            s_on = f"{n_on:.4f}"
        if not (0.0 < n_pre < n_on < n_hold < n_fade < 1.0):
            raise ValueError(
                f"Invalid keyTimes for {text!r} char {idx}: 0;{s_pre};{s_on};{s_hold};{s_fade};1"
            )
        base_parts.append(f"<tspan>{esc}</tspan>")
        glow_parts.append(
            f'<tspan fill-opacity="0">'
            f'<animate attributeName="fill-opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{s_pre};{s_on};{s_hold};{s_fade};1" '
            f'dur="{dur_str}s" begin="{begin_str}s" repeatCount="indefinite"/>'
            f"{esc}</tspan>"
        )
        idx += 1

    return {
        "base": "".join(base_parts),
        "glow": "".join(glow_parts),
        "hold_end_str": s_hold,
        "fade_end_str": s_fade,
        "dur_str": dur_str,
    }


def build_corner_cross(
    cx: float,
    cy: float,
    size: float = 4.5,
    stroke_attr: str = "var(--rubric, #ad4343)",
    dot_r: float = 1.0,
) -> str:
    """古写本風の4端点ドット付きクロス印章SVGグループを返す / Return an SVG group for a manuscript-style cross sigil with four endpoint dots."""
    return (
        f'<g transform="translate({cx:.1f}, {cy:.1f})" stroke="{stroke_attr}" stroke-width="0.9" fill="none">'
        f'<line x1="{-size:.1f}" y1="0" x2="{size:.1f}" y2="0"/>'
        f'<line x1="0" y1="{-size:.1f}" x2="0" y2="{size:.1f}"/>'
        f'<circle cx="{-size:.1f}" cy="0" r="{dot_r:.1f}" fill="{stroke_attr}" stroke="none"/>'
        f'<circle cx="{size:.1f}" cy="0" r="{dot_r:.1f}" fill="{stroke_attr}" stroke="none"/>'
        f'<circle cx="0" cy="{-size:.1f}" r="{dot_r:.1f}" fill="{stroke_attr}" stroke="none"/>'
        f'<circle cx="0" cy="{size:.1f}" r="{dot_r:.1f}" fill="{stroke_attr}" stroke="none"/>'
        f"</g>"
    )


def build_manuscript_frame(
    width: int,
    height: int,
    theme: ThemePalette,
    uid: str,
) -> tuple[str, str]:
    """完全透過の写本フレーム（上下フェード二重罫線・縦余白線・四隅クロス印章）のdefsと本体を返す / Return defs and body for a transparent manuscript frame (fading rules, side guides, corner crosses)."""
    defs_str = f"""    <linearGradient id="{uid}-rule-ink" gradientUnits="userSpaceOnUse" x1="16" y1="0" x2="{width - 16}" y2="0">
      <stop offset="0%" stop-color="{theme.ink}" stop-opacity="0"/>
      <stop offset="12%" stop-color="{theme.ink}" stop-opacity="0.72"/>
      <stop offset="88%" stop-color="{theme.ink}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{theme.ink}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-rule-rubric" gradientUnits="userSpaceOnUse" x1="24" y1="0" x2="{width - 24}" y2="0">
      <stop offset="0%" stop-color="{theme.rubric}" stop-opacity="0"/>
      <stop offset="15%" stop-color="{theme.rubric}" stop-opacity="0.62"/>
      <stop offset="85%" stop-color="{theme.rubric}" stop-opacity="0.62"/>
      <stop offset="100%" stop-color="{theme.rubric}" stop-opacity="0"/>
    </linearGradient>"""

    rubric_stroke = f"var(--rubric, {theme.rubric})"
    cross_tl = build_corner_cross(11.0, 10.5, 4.0, stroke_attr=rubric_stroke)
    cross_tr = build_corner_cross(float(width - 11), 10.5, 4.0, stroke_attr=rubric_stroke)
    cross_bl = build_corner_cross(11.0, float(height - 10.5), 4.0, stroke_attr=rubric_stroke)
    cross_br = build_corner_cross(float(width - 11), float(height - 10.5), 4.0, stroke_attr=rubric_stroke)

    body_str = f"""  <!-- 写本の完全透過フレーム（上下二重細罫線・余白縦ガイド・四隅クロス印章） / Transparent manuscript frame (double horizontal rules, side margin guides, corner crosses) -->
  <line x1="16" y1="8.5" x2="{width - 16}" y2="8.5" stroke="url(#{uid}-rule-ink)" stroke-width="0.9"/>
  <line x1="24" y1="11.5" x2="{width - 24}" y2="11.5" stroke="url(#{uid}-rule-rubric)" stroke-width="0.7"/>
  <line x1="24" y1="{height - 11.5}" x2="{width - 24}" y2="{height - 11.5}" stroke="url(#{uid}-rule-rubric)" stroke-width="0.7"/>
  <line x1="16" y1="{height - 8.5}" x2="{width - 16}" y2="{height - 8.5}" stroke="url(#{uid}-rule-ink)" stroke-width="0.9"/>
  <line x1="7.5" y1="18" x2="7.5" y2="{height - 18}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.7" stroke-opacity="0.32"/>
  <line x1="{width - 7.5}" y1="18" x2="{width - 7.5}" y2="{height - 18}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.7" stroke-opacity="0.32"/>
  {cross_tl}
  {cross_tr}
  {cross_bl}
  {cross_br}"""

    return defs_str, body_str


def estimate_text_width(text: str, font_size: float, style: str = "body") -> float:
    """手書きフォント等でのテキスト描画幅を文字種ごとの係数から概算する / Estimate rendered text width in scribe fonts using per-character width factors."""
    if not text:
        return 0.0
    units = 0.0
    for ch in text:
        if ch == " ":
            units += 0.28
        elif ord(ch) > 0x7F:
            units += 0.95
        elif ch in _NARROW_CHARS:
            units += 0.28
        elif ch in _WIDE_CHARS:
            units += 0.68
        elif ch.isupper():
            units += 0.55
        else:
            units += 0.42
    scale = 1.08 if style == "head" else 1.0
    return units * font_size * scale


def int_to_roman(n: int) -> str:
    """1〜39 程度の正の整数をローマ数字表記（I, II, III...）へ変換する / Convert a positive integer (1 to 39) into Roman numeral notation (I, II, III...)."""
    if n <= 0:
        return str(n)
    val = n
    parts: list[str] = []
    for arabic, sym in _ROMAN_TABLE:
        while val >= arabic:
            parts.append(sym)
            val -= arabic
    return "".join(parts)


def build_chapter_header_fragment(
    num: str,
    title: str,
    subtitle: str,
    width: int,
    theme: ThemePalette,
    uid: str,
    begin: float = 0.6,
    dur: float = 8.8,
) -> tuple[str, str, int]:
    """章見出し（クロス印章・朱数字・順次発光タイトル・フェード罫線・斜体副題）のdefs/body/高さを返す / Return defs, body, and height for a chapter header (cross, numeral, glowing title, fading rule, subtitle)."""
    rule_id = f"{uid}-ch-rule"
    rule_end_x = max(120, width - 14)
    defs_str = f"""    <linearGradient id="{rule_id}" gradientUnits="userSpaceOnUse" x1="4" y1="30" x2="{rule_end_x}" y2="30">
      <stop offset="0%" stop-color="{theme.rubric}" stop-opacity="0.85"/>
      <stop offset="55%" stop-color="{theme.ink}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{theme.ink}" stop-opacity="0"/>
    </linearGradient>"""

    # 章番号の長さに応じてタイトル開始X座標を動的に配置する（既存 I./II./III./IV. のバランスを保つ） / Compute title X dynamically from numeral width while keeping I./II./III./IV. spacing
    clean_num = num.strip()
    if clean_num:
        num_w = estimate_text_width(clean_num, 28.0, "head")
        title_x = int(round(max(58.0, min(140.0, 24.0 + num_w + 18.0))))
        if clean_num == "I.":
            title_x = 58
        elif clean_num == "II.":
            title_x = 70
        elif clean_num == "III.":
            title_x = 84
        elif clean_num == "IV.":
            title_x = 78
    else:
        title_x = 26

    title_spans = build_seq_glow_spans(title, dur=dur, begin=begin)
    eff_dur = title_spans["dur_str"]
    s_hold = title_spans["hold_end_str"]
    s_fade = title_spans["fade_end_str"]
    num_pre = f"{0.10 / float(eff_dur):.4f}"
    num_on = f"{0.52 / float(eff_dur):.4f}"

    esc_num = escape(clean_num)
    esc_sub = escape(subtitle.strip()) if subtitle.strip() else ""

    num_base_el = (
        f'  <text x="24" y="25" class="font-scribe-head" font-size="28" font-weight="bold" '
        f'fill="var(--rubric, {theme.rubric})">{esc_num}</text>\n'
        if esc_num
        else ""
    )
    num_glow_el = (
        f'      <text x="24" y="25" class="font-scribe-head" font-size="28" font-weight="bold" '
        f'fill="var(--rubric-glow, {theme.rubric_glow})">{esc_num}</text>\n'
        if esc_num
        else ""
    )
    sub_el = (
        f'  <text x="{title_x}" y="44" class="font-scribe-body" font-size="16" font-style="italic" '
        f'fill="var(--ink-dim, {theme.ink_dim})" letter-spacing="0.4">{esc_sub}</text>\n'
        if esc_sub
        else ""
    )

    body_str = (
        f'  <!-- 章見出し (y=0..50) / Chapter header (y=0..50) -->\n'
        f'  <g transform="translate(10, 17)" stroke="var(--rubric, {theme.rubric})" stroke-width="1" fill="none">\n'
        f'    <line x1="0" y1="-5" x2="0" y2="5"/><line x1="-5" y1="0" x2="5" y2="0"/>\n'
        f'    <circle cx="0" cy="-5" r="1.1" fill="var(--rubric, {theme.rubric})"/><circle cx="0" cy="5" r="1.1" fill="var(--rubric, {theme.rubric})"/>\n'
        f'    <circle cx="-5" cy="0" r="1.1" fill="var(--rubric, {theme.rubric})"/><circle cx="5" cy="0" r="1.1" fill="var(--rubric, {theme.rubric})"/>\n'
        f'  </g>\n'
        f'{num_base_el}'
        f'  <text x="{title_x}" y="25" class="font-scribe-head" font-size="28" font-weight="bold" '
        f'fill="var(--ink, {theme.ink})" letter-spacing="1.2">{title_spans["base"]}</text>\n'
        f'  <line x1="4" y1="30" x2="{rule_end_x}" y2="30" stroke="url(#{rule_id})" stroke-width="0.9"/>\n'
        f'{sub_el}'
        f'  <g filter="url(#ink-glow)">\n'
        f'    <g opacity="0">\n'
        f'      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{num_pre};{num_on};{s_hold};{s_fade};1" dur="{eff_dur}s" begin="{begin:.1f}s" repeatCount="indefinite"/>\n'
        f'      <g transform="translate(10, 17)" stroke="var(--rubric-glow, {theme.rubric_glow})" stroke-width="1.3" fill="none">\n'
        f'        <line x1="0" y1="-5" x2="0" y2="5"/><line x1="-5" y1="0" x2="5" y2="0"/>\n'
        f'        <circle cx="0" cy="-5" r="1.3" fill="var(--rubric-glow, {theme.rubric_glow})"/><circle cx="0" cy="5" r="1.3" fill="var(--rubric-glow, {theme.rubric_glow})"/>\n'
        f'        <circle cx="-5" cy="0" r="1.3" fill="var(--rubric-glow, {theme.rubric_glow})"/><circle cx="5" cy="0" r="1.3" fill="var(--rubric-glow, {theme.rubric_glow})"/>\n'
        f'      </g>\n'
        f'{num_glow_el}'
        f'    </g>\n'
        f'    <text x="{title_x}" y="25" class="font-scribe-head" font-size="28" font-weight="bold" '
        f'fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="1.2">{title_spans["glow"]}</text>\n'
        f'  </g>'
    )
    return defs_str, body_str, 50
