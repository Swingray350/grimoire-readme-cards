"""魔導書（magic）テーマの装飾区切り線（Divider）SVG レンダラー / Grimoire ornamental section divider SVG renderer."""

from __future__ import annotations

from grimoire.theme import build_common_defs, get_theme, normalize_theme


def build_divider_svg(theme_key: str = "dark", width: int = 800) -> str:
    """左右フェード水平線と中央朱クロス脈動グローを備えた区切り線 SVG を生成する / Build a fading horizontal divider SVG with a pulsing central rubric cross."""
    safe_theme = normalize_theme(theme_key)
    t = get_theme(safe_theme)
    resolved_w = max(300, min(1200, int(width)))
    height = 24
    cx = resolved_w / 2.0
    left_end = cx - 20.0
    right_start = cx + 20.0
    left_outer = 20.0
    right_outer = float(resolved_w - 20)
    left_diamond = cx - 44.0
    right_diamond = cx + 44.0

    common_defs = build_common_defs(safe_theme)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{resolved_w}" height="{height}" viewBox="0 0 {resolved_w} {height}">
  <defs>
{common_defs}
    <linearGradient id="div-ink-left" gradientUnits="userSpaceOnUse" x1="{left_outer:.0f}" y1="12" x2="{left_end:.0f}" y2="12">
      <stop offset="0%" stop-color="{t.ink}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t.ink}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t.ink}" stop-opacity="0.75"/>
    </linearGradient>
    <linearGradient id="div-ink-right" gradientUnits="userSpaceOnUse" x1="{right_start:.0f}" y1="12" x2="{right_outer:.0f}" y2="12">
      <stop offset="0%" stop-color="{t.ink}" stop-opacity="0.75"/>
      <stop offset="70%" stop-color="{t.ink}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t.ink}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <line x1="{left_outer:.0f}" y1="12" x2="{left_end:.0f}" y2="12" stroke="url(#div-ink-left)" stroke-width="0.9"/>
  <line x1="{right_start:.0f}" y1="12" x2="{right_outer:.0f}" y2="12" stroke="url(#div-ink-right)" stroke-width="0.9"/>

  <polygon points="{left_diamond:.1f},9.5 {left_diamond + 2.5:.1f},12 {left_diamond:.1f},14.5 {left_diamond - 2.5:.1f},12" fill="none" stroke="var(--ink-dim, {t.ink_dim})" stroke-width="0.9"/>
  <polygon points="{right_diamond:.1f},9.5 {right_diamond + 2.5:.1f},12 {right_diamond:.1f},14.5 {right_diamond - 2.5:.1f},12" fill="none" stroke="var(--ink-dim, {t.ink_dim})" stroke-width="0.9"/>

  <!-- 中央の朱インク写本クロス（通常色ベース） / Central rubric manuscript cross (base ink layer) -->
  <g transform="translate({cx:.0f}, 12)" stroke="var(--rubric, {t.rubric})" stroke-width="1.1" fill="none">
    <line x1="0" y1="-7" x2="0" y2="7"/><line x1="-7" y1="0" x2="7" y2="0"/>
    <circle cx="0" cy="-7" r="1.4" fill="var(--rubric, {t.rubric})"/><circle cx="0" cy="7" r="1.4" fill="var(--rubric, {t.rubric})"/>
    <circle cx="-7" cy="0" r="1.4" fill="var(--rubric, {t.rubric})"/><circle cx="7" cy="0" r="1.4" fill="var(--rubric, {t.rubric})"/>
    <circle cx="0" cy="0" r="1.6" fill="var(--ink, {t.ink})" stroke="none"/>
  </g>

  <!-- 中央クロスの高輝度2層グロー脈動レイヤー（5.6秒周期） / Central cross dual-layer aura pulse layer (5.6s cycle) -->
  <g transform="translate({cx:.0f}, 12)" stroke="var(--rubric-glow, {t.rubric_glow})" stroke-width="1.4" fill="none" filter="url(#ink-glow)" opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.35;0.50;0.65;1" dur="5.6s" begin="0.6s" repeatCount="indefinite"/>
    <line x1="0" y1="-7" x2="0" y2="7"/><line x1="-7" y1="0" x2="7" y2="0"/>
    <circle cx="0" cy="-7" r="1.6" fill="var(--rubric-glow, {t.rubric_glow})"/><circle cx="0" cy="7" r="1.6" fill="var(--rubric-glow, {t.rubric_glow})"/>
    <circle cx="-7" cy="0" r="1.6" fill="var(--rubric-glow, {t.rubric_glow})"/><circle cx="7" cy="0" r="1.6" fill="var(--rubric-glow, {t.rubric_glow})"/>
    <circle cx="0" cy="0" r="1.9" fill="var(--ink-glow, {t.ink_glow})" stroke="none"/>
  </g>
</svg>
"""
