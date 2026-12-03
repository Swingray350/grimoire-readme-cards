"""魔導書（magic）テーマの連続コントリビューション（Vigilia Solis・12連月相／日輪）SVG レンダラー / Grimoire GitHub Streak SVG renderer (12 lunar phases / solar emblems)."""

from __future__ import annotations

from datetime import datetime
from xml.sax.saxutils import escape

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_common_defs,
    build_manuscript_frame,
    build_seq_glow_spans,
    get_theme,
    normalize_theme,
)

N_SUNS = 12

# ?demo=true 時に使用するサンプル連続記録情報 / Sample streak payload used for ?demo=true mode
DEMO_STREAK_INFO: dict[str, str | int] = {
    "current": 9,
    "longest": 9,
    "current_span": "Nov 23 - Dec 01",
    "longest_span": "Nov 23 - Dec 01",
}


def _format_span(start_str: str, end_str: str) -> str:
    """開始日・終了日の文字列を短い英語表記（例: Nov 23 - Dec 01）へ整形する / Format start/end date strings into short notation (e.g. Nov 23 - Dec 01)."""
    if not start_str or not end_str:
        return "-"
    start_dt = datetime.strptime(start_str, "%Y-%m-%d")
    end_dt = datetime.strptime(end_str, "%Y-%m-%d")
    if start_str == end_str:
        return start_dt.strftime("%b %d")
    return f"{start_dt.strftime('%b %d')} - {end_dt.strftime('%b %d')}"


def calculate_streaks(days: list[tuple[str, int]]) -> dict[str, str | int]:
    """日別コントリビューション一覧から Current Streak と Longest Streak および期間を算出する / Compute Current Streak, Longest Streak, and date spans from daily contributions."""
    if not days:
        return {
            "current": 0,
            "longest": 0,
            "current_span": "No Active Streak",
            "longest_span": "-",
        }

    longest_streak = 0
    longest_start = ""
    longest_end = ""
    run = 0
    run_start = ""
    for date_str, count in days:
        if count > 0:
            if run == 0:
                run_start = date_str
            run += 1
            if run >= longest_streak:
                longest_streak = run
                longest_start = run_start
                longest_end = date_str
        else:
            run = 0

    idx = len(days) - 1
    if days[idx][1] == 0 and idx > 0 and days[idx - 1][1] > 0:
        idx -= 1

    current_streak = 0
    current_end = ""
    current_start = ""
    while idx >= 0 and days[idx][1] > 0:
        if current_streak == 0:
            current_end = days[idx][0]
        current_start = days[idx][0]
        current_streak += 1
        idx -= 1

    return {
        "current": current_streak,
        "longest": longest_streak,
        "current_span": _format_span(current_start, current_end) if current_streak > 0 else "No Active Streak",
        "longest_span": _format_span(longest_start, longest_end) if longest_streak > 0 else "-",
    }


def _unit_days(count: int) -> str:
    """単数・複数に応じた Day / Days ラベルを返す / Return singular 'Day' or plural 'Days' label."""
    return "Day" if count == 1 else "Days"


def _build_streak_moon_shape(sx: float, sy: float, illum: float, r: float = 8.0) -> tuple[str, str]:
    """輝面割合 illum (0..1) に応じた右側点灯月相の要素種別('circle'|'path')と d 属性を返す / Return shape kind ('circle' or 'path') and path d for a right-lit moon phase at illum (0..1)."""
    if illum >= 0.995:
        return "circle", ""

    rx = r * abs(1.0 - 2.0 * illum)
    top_y = sy - r
    bot_y = sy + r
    arc1 = f"M {sx:.1f},{top_y:.1f} A {r:.1f},{r:.1f} 0 0,1 {sx:.1f},{bot_y:.1f}"
    if rx < 0.15:
        d = f"{arc1} L {sx:.1f},{top_y:.1f} Z"
    else:
        sweep2 = 0 if illum < 0.5 else 1
        d = f"{arc1} A {rx:.2f},{r:.1f} 0 0,{sweep2} {sx:.1f},{top_y:.1f} Z"
    return "path", d


def build_streak_svg(
    info: dict[str, str | int],
    theme_key: str = "dark",
    title: str = "GitHub Streak",
) -> str:
    """12連月相（ダーク）／12連日輪（ライト）を備えた魔導書風 GitHub Streak SVG を生成する / Build grimoire GitHub Streak SVG with 12 moon phases (dark) or 12 suns (light)."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    width, height = 470, 195
    current = max(0, int(info["current"]))
    longest = max(0, int(info["longest"]))
    current_span = escape(str(info["current_span"]))
    longest_span = escape(str(info["longest_span"]))

    if longest > 0:
        ratio = min(1.0, current / longest)
        pct = min(100.0, (current / longest) * 100.0)
        lit_count = max(1, min(N_SUNS, round(ratio * N_SUNS))) if current > 0 else 0
    else:
        pct = 0.0
        lit_count = 0

    if current > 0 and current >= longest:
        status_color = f"var(--rubric, {theme.rubric})"
        status_glow = f"var(--rubric-glow, {theme.rubric_glow})"
        status_text = "New Record"
    elif current > 0:
        status_color = theme.pigments[1]
        status_glow = f"var(--ink-glow, {theme.ink_glow})"
        status_text = "Active Streak"
    else:
        status_color = f"var(--ink-dim, {theme.ink_dim})"
        status_glow = f"var(--ink-glow, {theme.ink_glow})"
        status_text = "Standby"

    # 共通サイクル同期（見出し → 左から順にシンボル → Current ＆ New Record! → 全点灯保持 → 一斉消灯） / Shared cycle sync: heading -> left-to-right symbols -> Current & New Record! -> hold -> fade out together
    cycle_begin = 0.4
    title_text = clean_text(title, default="GitHub Streak", max_len=24)
    title_start_sec = 0.30
    title_step_sec = 0.08
    title_ramp_sec = 0.42
    title_non_space = max(1, sum(1 for ch in title_text if ch != " "))
    title_done_sec = title_start_sec + (title_non_space - 1) * title_step_sec + title_ramp_sec

    sun_step_sec = 0.08
    sun_ramp_sec = 0.42
    if lit_count > 0:
        sun_start_sec = title_done_sec + 0.08
        sun_done_sec = sun_start_sec + (lit_count - 1) * sun_step_sec + sun_ramp_sec
    else:
        sun_start_sec = title_done_sec
        sun_done_sec = title_done_sec

    curr_start_sec = sun_done_sec + 0.10
    curr_ramp_sec = 0.55
    curr_done_sec = curr_start_sec + curr_ramp_sec
    hold_sec = 1.40
    fade_sec = 0.65
    hold_end_sec = curr_done_sec + hold_sec
    fade_end_sec = hold_end_sec + fade_sec
    cycle_dur = round(fade_end_sec + 1.32, 1)

    title_spans = build_seq_glow_spans(
        title_text,
        dur=cycle_dur,
        begin=cycle_begin,
        start_sec=title_start_sec,
        char_step_sec=title_step_sec,
        ramp_sec=title_ramp_sec,
        hold_sec=hold_end_sec - title_done_sec,
        fade_sec=fade_sec,
    )
    eff_dur = float(title_spans["dur_str"])
    s_hold = title_spans["hold_end_str"]
    s_fade = title_spans["fade_end_str"]
    s_curr_pre = f"{curr_start_sec / eff_dur:.4f}"
    s_curr_on = f"{curr_done_sec / eff_dur:.4f}"

    is_dark = safe_theme == "dark"
    moon_r = 8.0
    suns_base: list[str] = []
    suns_glow: list[str] = []
    for i in range(N_SUNS):
        sx = 36 + i * 36
        sy = 88
        if is_dark:
            # 左端(i=0)を三日月(0.18)、右端(i=11)を満月(1.00)として輝面割合を均等補間する / Interpolate illumination from crescent (0.18) on left to full moon (1.00) on right
            illum = 0.18 + 0.82 * (i / (N_SUNS - 1))
            kind, payload = _build_streak_moon_shape(float(sx), float(sy), illum, r=moon_r)
            suns_base.append(
                f'    <circle cx="{sx}" cy="{sy}" r="{moon_r:.1f}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-dasharray="1.6 1.8" stroke-opacity="0.42"/>'
            )
            if i < lit_count:
                if i < 4:
                    col = theme.pigments[1]
                elif i < 8:
                    col = theme.pigments[5]
                else:
                    col = theme.rubric
                if kind == "circle":
                    suns_base.append(
                        f'    <circle cx="{sx}" cy="{sy}" r="{moon_r:.1f}" fill="{col}" stroke="{col}" stroke-width="0.8"/>'
                    )
                else:
                    suns_base.append(
                        f'    <path d="{payload}" fill="{col}" stroke="{col}" stroke-width="0.8" stroke-linejoin="round"/>'
                    )
                t_pre = (sun_start_sec + i * sun_step_sec) / eff_dur
                t_on = (sun_start_sec + i * sun_step_sec + sun_ramp_sec) / eff_dur
                s_pre = f"{t_pre:.4f}"
                s_on = f"{t_on:.4f}"
                anim = (
                    f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
                    f'keyTimes="0;{s_pre};{s_on};{s_hold};{s_fade};1" '
                    f'dur="{eff_dur:.1f}s" begin="{cycle_begin:.1f}s" repeatCount="indefinite"/>'
                )
                if kind == "circle":
                    suns_glow.append(f'    <circle cx="{sx}" cy="{sy}" r="{moon_r:.1f}" opacity="0">{anim}</circle>')
                else:
                    suns_glow.append(f'    <path d="{payload}" opacity="0">{anim}</path>')
            else:
                if kind == "circle":
                    suns_base.append(
                        f'    <circle cx="{sx}" cy="{sy}" r="{moon_r:.1f}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.85" stroke-opacity="0.48"/>'
                    )
                else:
                    suns_base.append(
                        f'    <path d="{payload}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.85" stroke-opacity="0.48" stroke-linejoin="round"/>'
                    )
        else:
            if i < lit_count:
                if i < 4:
                    col = theme.pigments[1]
                elif i < 8:
                    col = theme.pigments[5]
                else:
                    col = theme.rubric
                suns_base.append(
                    f'    <use xlink:href="#streak-sun-icon" x="{sx}" y="{sy}" fill="{col}" stroke="{col}" stroke-width="1.2"/>'
                )
                t_pre = (sun_start_sec + i * sun_step_sec) / eff_dur
                t_on = (sun_start_sec + i * sun_step_sec + sun_ramp_sec) / eff_dur
                s_pre = f"{t_pre:.4f}"
                s_on = f"{t_on:.4f}"
                suns_glow.append(
                    f'    <use xlink:href="#streak-sun-icon" x="{sx}" y="{sy}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{s_pre};{s_on};{s_hold};{s_fade};1" dur="{eff_dur:.1f}s" begin="{cycle_begin:.1f}s" repeatCount="indefinite"/>'
                    f"</use>"
                )
            else:
                suns_base.append(
                    f'    <use xlink:href="#streak-sun-icon" x="{sx}" y="{sy}" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.9" stroke-opacity="0.45"/>'
                )

    if current > 0 and current >= longest:
        right_value = "New Record!"
        right_color = f"var(--rubric, {theme.rubric})"
        right_glow = (
            f'  <text x="347" y="164" class="font-scribe-head" font-size="19" font-weight="bold" '
            f'fill="var(--rubric-glow, {theme.rubric_glow})" text-anchor="middle" filter="url(#ink-glow)" opacity="0">'
            f'New Record!<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{s_curr_pre};{s_curr_on};{s_hold};{s_fade};1" dur="{eff_dur:.1f}s" begin="{cycle_begin:.1f}s" repeatCount="indefinite"/></text>'
        )
    else:
        remain = max(0, longest - current)
        right_value = f"{remain} {_unit_days(remain)} to Record"
        right_color = f"var(--ink, {theme.ink})"
        right_glow = ""

    common_defs = build_common_defs(safe_theme)
    frame_defs, frame_body = build_manuscript_frame(width, height, theme, "streak")

    star_x = round(444.0 - len(status_text) * 7.2 - 12.0, 1)
    suns_base_block = "\n".join(suns_base)
    suns_glow_block = "\n".join(suns_glow)
    sun_def_block = (
        ""
        if is_dark
        else """
    <!-- 日輪（8本光線の太陽紋章）共通シンボル / Shared 8-ray solar emblem symbol -->
    <g id="streak-sun-icon">
      <circle cx="0" cy="0" r="5"/>
      <line x1="0" y1="-9" x2="0" y2="-6.5"/><line x1="0" y1="6.5" x2="0" y2="9"/>
      <line x1="-9" y1="0" x2="-6.5" y2="0"/><line x1="6.5" y1="0" x2="9" y2="0"/>
      <line x1="-6.4" y1="-6.4" x2="-4.6" y2="-4.6"/><line x1="4.6" y1="4.6" x2="6.4" y2="6.4"/>
      <line x1="-6.4" y1="6.4" x2="-4.6" y2="4.6"/><line x1="4.6" y1="-4.6" x2="6.4" y2="-6.4"/>
    </g>"""
    )
    celestial_comment = "<!-- 12連月相（三日月→満月）の暦と波状オーラ発光 / 12-phase lunar calendar with wave aura glow -->" if is_dark else "<!-- 12連日輪の暦と波状オーラ発光 / 12-sun calendar with wave aura glow -->"
    glow_group_stroke = 'stroke-width="0.8" stroke-linejoin="round"' if is_dark else 'stroke-width="1.2" stroke-linecap="round"'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{common_defs}
{frame_defs}{sun_def_block}
  </defs>

{frame_body}

  <!-- カード見出しと右側ステータス印章 / Card heading and right status seal -->
  <text x="22" y="32" class="font-scribe-head" font-size="21" font-weight="bold" fill="var(--ink, {theme.ink})" letter-spacing="0.8">{title_spans["base"]}</text>
  <text x="22" y="32" class="font-scribe-head" font-size="21" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="0.8" filter="url(#ink-glow)">{title_spans["glow"]}</text>
  <polygon points="0,-4 4,0 0,4 -4,0" transform="translate({star_x}, 27)" fill="{status_color}"/>
  <polygon points="0,-4.5 4.5,0 0,4.5 -4.5,0" transform="translate({star_x}, 27)" fill="{status_glow}" filter="url(#ink-glow)" opacity="0">
    <animate attributeName="opacity" values="0;1;0" keyTimes="0;0.5;1" dur="2.2s" repeatCount="indefinite"/>
  </polygon>
  <text x="444" y="31" class="font-scribe-body" font-size="14" font-weight="bold" fill="{status_color}" text-anchor="end">{status_text}</text>

  <!-- メイン指標 / Primary streak metrics -->
  <text x="22" y="59" class="font-scribe-head" font-size="21" font-weight="bold" fill="var(--rubric, {theme.rubric})">Current: {current} {_unit_days(current)}</text>
  <text x="22" y="59" class="font-scribe-head" font-size="21" font-weight="bold" fill="var(--rubric-glow, {theme.rubric_glow})" filter="url(#ink-glow)" opacity="0">Current: {current} {_unit_days(current)}<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{s_curr_pre};{s_curr_on};{s_hold};{s_fade};1" dur="{eff_dur:.1f}s" begin="{cycle_begin:.1f}s" repeatCount="indefinite"/></text>
  <text x="446" y="58" class="font-scribe-body" font-size="15" font-style="italic" fill="var(--ink, {theme.ink})" text-anchor="end">Best Record: {longest} {_unit_days(longest)} ({pct:.0f}%)</text>

  {celestial_comment}
  <line x1="24" y1="88" x2="446" y2="88" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.6" stroke-opacity="0.35"/>
  <g stroke-linecap="round">
{suns_base_block}
  </g>
  <g filter="url(#ink-glow)" fill="var(--ink-glow, {theme.ink_glow})" stroke="var(--ink-glow, {theme.ink_glow})" {glow_group_stroke}>
{suns_glow_block}
  </g>

  <!-- 右端ベスト到達マーカー / Rightmost best-record threshold marker -->
  <line x1="446" y1="75" x2="446" y2="103" stroke="var(--rubric, {theme.rubric})" stroke-width="1.2" stroke-dasharray="2,2" stroke-opacity="0.75"/>
  <text x="446" y="113" class="font-scribe-body" font-size="12" font-style="italic" fill="var(--rubric, {theme.rubric})" text-anchor="end">Best</text>

  <!-- 下部2区画（完全透過のまま細枠と四隅ドットのみを描画する） / Bottom two panels (transparent background with thin frames and corner dots) -->
  <polygon points="22,124 224,124 224,174 22,174" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.8" stroke-opacity="0.55"/>
  <circle cx="22" cy="124" r="1.2" fill="var(--rubric, {theme.rubric})"/><circle cx="224" cy="124" r="1.2" fill="var(--rubric, {theme.rubric})"/>
  <circle cx="22" cy="174" r="1.2" fill="var(--rubric, {theme.rubric})"/><circle cx="224" cy="174" r="1.2" fill="var(--rubric, {theme.rubric})"/>
  <text x="123" y="142" class="font-scribe-body" font-size="13.5" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})" text-anchor="middle">Current Span</text>
  <text x="123" y="164" class="font-scribe-body" font-size="17" font-weight="bold" fill="var(--ink, {theme.ink})" text-anchor="middle">{current_span}</text>

  <polygon points="246,124 448,124 448,174 246,174" fill="none" stroke="var(--ink-dim, {theme.ink_dim})" stroke-width="0.8" stroke-opacity="0.55"/>
  <circle cx="246" cy="124" r="1.2" fill="var(--rubric, {theme.rubric})"/><circle cx="448" cy="124" r="1.2" fill="var(--rubric, {theme.rubric})"/>
  <circle cx="246" cy="174" r="1.2" fill="var(--rubric, {theme.rubric})"/><circle cx="448" cy="174" r="1.2" fill="var(--rubric, {theme.rubric})"/>
  <text x="347" y="142" class="font-scribe-body" font-size="13.5" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})" text-anchor="middle">Best: {longest_span}</text>
  <text x="347" y="164" class="font-scribe-head" font-size="18.5" font-weight="bold" fill="{right_color}" text-anchor="middle">{right_value}</text>
{right_glow}
</svg>
"""
