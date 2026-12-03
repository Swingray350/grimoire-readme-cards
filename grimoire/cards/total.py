"""魔導書（magic）テーマの累積コントリビューション推移（Astral Ascent・彗星軌道）SVG レンダラー / Grimoire Astral Ascent cumulative contributions SVG renderer."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from grimoire.sanitize import clean_text
from grimoire.theme import (
    build_common_defs,
    build_manuscript_frame,
    build_seq_glow_spans,
    get_theme,
    normalize_theme,
)

PLOT_X_START = 40.0
PLOT_X_END = 276.0
PLOT_Y_TOP = 48.0
PLOT_Y_BOTTOM = 164.0
PLOT_WIDTH = PLOT_X_END - PLOT_X_START
PLOT_HEIGHT = PLOT_Y_BOTTOM - PLOT_Y_TOP
Y_TICK_DIVISIONS = 5
MAX_CURVE_SEGMENTS = 20

BezierSegment = tuple[float, float, float, float, float, float, float, float]


def build_demo_series_info() -> dict[str, object]:
    """?demo=true 時に使用するサンプル累積推移情報（合計428件）を返す / Return sample cumulative series data (428 total) for ?demo=true mode."""
    start_date = "2025-04-01"
    base = datetime(2025, 4, 1)
    daily_counts = [1] * 80 + [2] * 90 + [3] * 56
    days = [
        ((base + timedelta(days=i)).strftime("%Y-%m-%d"), count)
        for i, count in enumerate(daily_counts)
    ]
    return build_cumulative_series(start_date, days)


def calculate_goals(total: int, custom_goal: int | None = None) -> tuple[int, list[int]]:
    """総コントリビューション数から次の GOAL 値と通過済み過去 GOAL 一覧を算出する / Compute the next Polaris goal and previously passed goal milestones."""
    safe_total = max(0, total)
    if custom_goal is not None and custom_goal > safe_total:
        next_goal = int(custom_goal)
        candidates = [100] + list(range(500, next_goal, 500))
        past_goals = [g for g in candidates if g < next_goal and g <= safe_total]
        return next_goal, past_goals

    if safe_total < 100:
        return 100, []
    next_goal = ((safe_total // 500) + 1) * 500
    past_goals = [100] + list(range(500, next_goal, 500))
    return next_goal, past_goals


def _format_tick_label(value: int) -> str:
    """縦軸目盛りラベルを整形する（10,000以上は枠収まりのため k 表記にする） / Format Y-axis tick label (abbreviates >= 10,000 with 'k' suffix to fit layout)."""
    if value >= 10000 and value % 1000 == 0:
        return f"{value // 1000}k"
    return str(value)


def _build_monotone_bezier_segments(points: list[tuple[float, float]]) -> tuple[str, list[BezierSegment]]:
    """Fritsch-Carlson の単調3次エルミート補間で SVG ベジェパスと制御点一覧を生成する / Generate SVG cubic Bezier path and control points via monotone Fritsch-Carlson interpolation."""
    n = len(points)
    if n == 0:
        return f"M {PLOT_X_START:.1f} {PLOT_Y_BOTTOM:.1f}", []
    if n == 1:
        x0, y0 = points[0]
        return f"M {x0:.1f} {y0:.1f}", []
    if n == 2:
        (x0, y0), (x1, y1) = points
        c1x = x0 + (x1 - x0) / 3.0
        c1y = y0 + (y1 - y0) / 3.0
        c2x = x1 - (x1 - x0) / 3.0
        c2y = y1 - (y1 - y0) / 3.0
        seg: BezierSegment = (x0, y0, c1x, c1y, c2x, c2y, x1, y1)
        return f"M {x0:.1f} {y0:.1f} C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {x1:.1f} {y1:.1f}", [seg]

    h: list[float] = []
    delta: list[float] = []
    for i in range(n - 1):
        dx = points[i + 1][0] - points[i][0]
        dy = points[i + 1][1] - points[i][1]
        h.append(dx)
        delta.append(dy / dx if dx != 0.0 else 0.0)

    m: list[float] = [0.0] * n
    m[0] = delta[0]
    m[-1] = delta[-1]
    for i in range(1, n - 1):
        if delta[i - 1] == 0.0 or delta[i] == 0.0 or (delta[i - 1] * delta[i] < 0.0):
            m[i] = 0.0
        else:
            m[i] = (delta[i - 1] + delta[i]) * 0.5

    for i in range(n - 1):
        if delta[i] == 0.0:
            m[i] = 0.0
            m[i + 1] = 0.0
        else:
            alpha = m[i] / delta[i]
            beta = m[i + 1] / delta[i]
            norm_sq = alpha * alpha + beta * beta
            if norm_sq > 9.0:
                tau = 3.0 / (norm_sq ** 0.5)
                m[i] = tau * alpha * delta[i]
                m[i + 1] = tau * beta * delta[i]

    commands = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    segments: list[BezierSegment] = []
    for i in range(n - 1):
        x_i, y_i = points[i]
        x_next, y_next = points[i + 1]
        step_x = h[i] / 3.0
        c1x = x_i + step_x
        c1y = y_i + m[i] * step_x
        c2x = x_next - step_x
        c2y = y_next - m[i + 1] * step_x
        commands.append(f"C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {x_next:.1f} {y_next:.1f}")
        segments.append((x_i, y_i, c1x, c1y, c2x, c2y, x_next, y_next))

    return " ".join(commands), segments


def _find_curve_x_at_y(segments: list[BezierSegment], target_y: float) -> float | None:
    """単調非増加の3次ベジェ曲線群から指定 Y 座標との交点 X を二分探索で求める / Find intersection X at a given Y on monotone Bezier segments using binary search."""
    for x0, y0, c1x, c1y, c2x, c2y, x1, y1 in segments:
        if target_y <= y0 + 1e-6 and target_y >= y1 - 1e-6:
            if abs(y0 - y1) < 1e-9:
                return x0
            lo, hi = 0.0, 1.0
            for _ in range(50):
                t = (lo + hi) * 0.5
                u = 1.0 - t
                y = (u * u * u * y0) + (3.0 * u * u * t * c1y) + (3.0 * u * t * t * c2y) + (t * t * t * y1)
                if y > target_y:
                    lo = t
                else:
                    hi = t
            t_final = (lo + hi) * 0.5
            u_final = 1.0 - t_final
            return (
                (u_final * u_final * u_final * x0)
                + (3.0 * u_final * u_final * t_final * c1x)
                + (3.0 * u_final * t_final * t_final * c2x)
                + (t_final * t_final * t_final * x1)
            )
    return None


def build_cumulative_series(start_date: str, days: list[tuple[str, int]]) -> dict[str, object]:
    """日別コントリビューション配列から累積推移・総数・開始日ラベル（YYYY/MM/DD）を算出する / Compute cumulative totals and YYYY/MM/DD start label from daily counts."""
    if len(start_date) >= 10:
        start_date_label = start_date[:10].replace("-", "/")
    else:
        start_date_label = datetime.now(timezone.utc).strftime("%Y/%m/%d")

    cumulative: list[int] = []
    running = 0
    for _, count in days:
        running += max(0, int(count))
        cumulative.append(running)

    total = cumulative[-1] if cumulative else 0
    return {
        "start_date_label": start_date_label,
        "total": total,
        "cumulative": cumulative,
    }


def build_total_svg(
    series_info: dict[str, object],
    theme_key: str = "dark",
    custom_goal: int | None = None,
    title: str = "Total Contributions",
) -> str:
    """北極星（Polaris）へ昇る彗星軌道を描く魔導書風 Astral Ascent SVG を生成する / Build an Astral Ascent SVG depicting a comet rising toward the Polaris goal."""
    safe_theme = normalize_theme(theme_key)
    theme = get_theme(safe_theme)
    width, height = 300, 195
    start_date_label = str(series_info["start_date_label"])
    total = max(0, int(series_info["total"]))
    cumulative = list(series_info["cumulative"])  # type: ignore[arg-type]

    next_goal, past_goals = calculate_goals(total, custom_goal=custom_goal)
    y_max = next_goal
    remaining = max(0, next_goal - total)

    tick_values = [round(y_max * (Y_TICK_DIVISIONS - i) / Y_TICK_DIVISIONS) for i in range(Y_TICK_DIVISIONS + 1)]
    tick_ys = [PLOT_Y_TOP + (PLOT_HEIGHT / Y_TICK_DIVISIONS) * i for i in range(Y_TICK_DIVISIONS + 1)]
    past_goal_set = set(past_goals)

    grid_lines: list[str] = []
    for i, (val, gy) in enumerate(zip(tick_values, tick_ys)):
        if i == 0:
            grid_lines.append(
                f'  <line x1="38" y1="{gy:.1f}" x2="278" y2="{gy:.1f}" stroke="{theme.pigments[1]}" stroke-opacity="0.65" stroke-dasharray="5,3" stroke-width="0.9"/>'
            )
        elif i == Y_TICK_DIVISIONS:
            grid_lines.append(
                f'  <line x1="38" y1="{gy:.1f}" x2="278" y2="{gy:.1f}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-opacity="0.52" stroke-width="0.8"/>'
            )
        elif val not in past_goal_set:
            grid_lines.append(
                f'  <line x1="38" y1="{gy:.1f}" x2="278" y2="{gy:.1f}" stroke="var(--ink-dim, {theme.ink_dim})" stroke-opacity="0.22" stroke-dasharray="2,3" stroke-width="0.7"/>'
            )

    past_goal_lines: list[str] = []
    placed_label_ys: list[float] = []
    for g in reversed(past_goals):
        gy = PLOT_Y_BOTTOM - (g / y_max) * PLOT_HEIGHT
        past_goal_lines.append(
            f'  <line x1="38" y1="{gy:.1f}" x2="278" y2="{gy:.1f}" stroke="{theme.pigments[1]}" stroke-opacity="0.45" stroke-dasharray="3,3" stroke-width="0.7"/>'
        )
        candidate_y = gy + 8.5 if gy + 8.5 <= PLOT_Y_BOTTOM - 1.5 else gy - 2.5
        if all(abs(candidate_y - prev_y) >= 9.0 for prev_y in placed_label_ys):
            past_goal_lines.append(
                f'  <text x="275" y="{candidate_y:.1f}" text-anchor="end" class="font-scribe-num" font-size="9" fill="{theme.pigments[1]}" opacity="0.85">Star {g}</text>'
            )
            placed_label_ys.append(candidate_y)

    y_labels: list[str] = []
    for i, (val, gy) in enumerate(zip(tick_values, tick_ys)):
        label = _format_tick_label(val)
        ly = gy + 3.0
        if i == 0:
            y_labels.append(f'    <text x="34" y="{ly:.1f}" fill="{theme.pigments[1]}" font-weight="bold">{label}</text>')
        elif val in past_goal_set:
            y_labels.append(f'    <text x="34" y="{ly:.1f}" fill="{theme.pigments[1]}">{label}</text>')
        else:
            y_labels.append(f'    <text x="34" y="{ly:.1f}">{label}</text>')
    y_labels_block = "\n".join(y_labels)

    if not cumulative or total == 0:
        points = [(PLOT_X_START, PLOT_Y_BOTTOM), (PLOT_X_END, PLOT_Y_BOTTOM)]
    else:
        total_days = len(cumulative)
        num_segments = min(MAX_CURVE_SEGMENTS, max(1, total_days))
        points = [(PLOT_X_START, PLOT_Y_BOTTOM)]
        for k in range(1, num_segments + 1):
            x_val = PLOT_X_START + PLOT_WIDTH * (k / num_segments)
            if k == num_segments:
                cum_val = total
            else:
                idx = min(total_days - 1, round((total_days - 1) * (k / num_segments)))
                cum_val = cumulative[idx]
            y_val = PLOT_Y_BOTTOM - (cum_val / y_max) * PLOT_HEIGHT
            points.append((x_val, y_val))

    end_y = points[-1][1]
    curve_d, segments = _build_monotone_bezier_segments(points)

    checkpoint_stars: list[str] = []
    for g in past_goals:
        gy = PLOT_Y_BOTTOM - (g / y_max) * PLOT_HEIGHT
        gx = _find_curve_x_at_y(segments, gy)
        if gx is not None:
            frac = max(0.0, min(1.0, (gx - PLOT_X_START) / PLOT_WIDTH))
            t_hit = 0.05 + 0.41 * frac
            t_on = min(0.48, t_hit + 0.05)
            checkpoint_stars.append(
                f'      <polygon points="0,-4.5 1.3,-1.3 4.5,0 1.3,1.3 0,4.5 -1.3,1.3 -4.5,0 -1.3,-1.3" '
                f'transform="translate({gx:.1f} {gy:.1f})" fill="{theme.pigments[1]}" filter="url(#ink-glow)" opacity="0">\n'
                f'        <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{t_hit:.4f};{t_on:.4f};1" dur="6.0s" repeatCount="indefinite"/>\n'
                f"      </polygon>"
            )
    checkpoints_block = "\n".join(checkpoint_stars)

    connector_y1 = end_y - 5.5
    connector_y2 = PLOT_Y_TOP + 5.5
    if connector_y1 > connector_y2 + 1.0:
        connector_block = (
            '    <!-- 終点から北極星への予測軌道線（到達後に表示） / Projected trajectory line from curve end to Polaris (appears after arrival) -->\n'
            f'    <line x1="276" y1="{connector_y1:.1f}" x2="276" y2="{connector_y2:.1f}" '
            f'stroke="{theme.pigments[1]}" stroke-width="1.0" stroke-dasharray="1.5,2.2" opacity="0">\n'
            '      <animate attributeName="opacity" values="0;0;0.85;0.85" keyTimes="0;0.48;0.55;1" dur="6.0s" repeatCount="indefinite"/>\n'
            "    </line>"
        )
    else:
        connector_block = ""

    grid_block = "\n".join(grid_lines)
    past_goal_block = (
        "\n  <!-- 通過済み節目ライン / Passed milestone goal lines -->\n" + "\n".join(past_goal_lines)
        if past_goal_lines
        else ""
    )

    safe_title = clean_text(title, default="Total Contributions", max_len=24)
    common_defs = build_common_defs(safe_theme)
    frame_defs, frame_body = build_manuscript_frame(width, height, theme, "total")
    title_spans = build_seq_glow_spans(safe_title, dur=9.0, begin=0.7)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{common_defs}
{frame_defs}
    <!-- プロット範囲外に光の帯がはみ出さないよう polygon でクリップ（矩形要素不使用） / Polygon clip path keeping glow trails within plot bounds (no <rect> used) -->
    <clipPath id="total-plot-clip">
      <polygon points="0,44 300,44 300,{PLOT_Y_BOTTOM:.0f} 0,{PLOT_Y_BOTTOM:.0f}"/>
    </clipPath>
  </defs>

{frame_body}

  <!-- カード見出し（順次発光） / Card heading (sequential glow) -->
  <text x="18" y="30" class="font-scribe-head" font-size="19" font-weight="bold" fill="var(--ink, {theme.ink})" letter-spacing="0.4">{title_spans["base"]}</text>
  <text x="18" y="30" class="font-scribe-head" font-size="19" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" letter-spacing="0.4" filter="url(#ink-glow)">{title_spans["glow"]}</text>

  <!-- 水平グリッド線とY軸目盛り / Horizontal grid lines and Y-axis ticks -->
{grid_block}{past_goal_block}
  <g class="font-scribe-num" font-size="10.5" fill="var(--ink-dim, {theme.ink_dim})" text-anchor="end">
{y_labels_block}
  </g>

  <!-- 累積総数（左上＋彗星到達時の発光演出） / Cumulative total readout (with glow pulse upon comet arrival) -->
  <text x="48" y="88" class="font-scribe-head" font-size="36" font-weight="bold" fill="var(--rubric, {theme.rubric})">{total}</text>
  <text x="48" y="88" class="font-scribe-head" font-size="36" font-weight="bold" fill="var(--ink-glow, {theme.ink_glow})" opacity="0" filter="url(#ink-glow)">{total}<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.44;0.49;0.68;1" dur="6.0s" repeatCount="indefinite"/></text>

  <!-- 北極星（Polaris Goal）表示 / Polaris goal star and remaining count -->
  <polygon points="0,-6 1.7,-1.7 6,0 1.7,1.7 0,6 -1.7,1.7 -6,0 -1.7,-1.7" transform="translate(276, 48)" fill="none" stroke="{theme.pigments[1]}" stroke-width="1.2">
    <animate attributeName="opacity" values="0.5;1;0.5" keyTimes="0;0.5;1" dur="2.0s" repeatCount="indefinite"/>
  </polygon>
  <text x="264" y="43" text-anchor="end" class="font-scribe-body" font-size="12.5" font-weight="bold" fill="{theme.pigments[1]}">Goal {next_goal} · {remaining} left</text>

  <!-- 彗星軌道レイヤー / Comet trajectory layer -->
  <g>
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.82;0.95;1" calcMode="spline" keySplines="0 0 1 1;0.42 0 0.58 1;0 0 1 1" dur="6.0s" repeatCount="indefinite"/>

    <!-- 光りながら描く彗星軌道（彗星ヘッドの mpath 参照先を兼ねる） / Animated glowing comet curve (also serves as mpath target for comet head) -->
    <path id="curve-line" d="{curve_d}" fill="none" stroke="var(--ink-glow, {theme.ink_glow})" stroke-width="1.8" stroke-linecap="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="101" filter="url(#ink-glow)">
      <animate attributeName="stroke-dashoffset" values="101;101;0;0" keyTimes="0;0.05;0.46;1" calcMode="spline" keySplines="0 0 1 1;0.45 0 0.25 1;0 0 1 1" dur="6.0s" repeatCount="indefinite"/>
    </path>

{checkpoints_block}
{connector_block}

    <!-- 到達波紋と終点の輝き / Arrival ripple and terminal star glow -->
    <circle cx="276" cy="{end_y:.1f}" r="3.5" fill="none" stroke="var(--rubric-glow, {theme.rubric_glow})" stroke-width="1.4" filter="url(#ink-glow)" opacity="0">
      <animate attributeName="r" values="3.5;3.5;14;14" keyTimes="0;0.45;0.66;1" calcMode="spline" keySplines="0 0 1 1;0.2 0.6 0.35 1;0 0 1 1" dur="6.0s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0;0.9;0;0" keyTimes="0;0.44;0.46;0.66;1" dur="6.0s" repeatCount="indefinite"/>
    </circle>
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.44;0.47;1" dur="6.0s" repeatCount="indefinite"/>
      <polygon points="0,-5 1.4,-1.4 5,0 1.4,1.4 0,5 -1.4,1.4 -5,0 -1.4,-1.4" transform="translate(276, {end_y:.1f})" fill="var(--ink-glow, {theme.ink_glow})" filter="url(#ink-glow)"/>
    </g>
  </g>

  <!-- 軌道を駆け昇る彗星ヘッド / Comet head ascending along the curve -->
  <g clip-path="url(#total-plot-clip)">
    <g opacity="0">
      <animateMotion dur="6.0s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;0.05;0.46;1" calcMode="spline" keySplines="0 0 1 1;0.45 0 0.25 1;0 0 1 1">
        <mpath xlink:href="#curve-line"/>
      </animateMotion>
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.04;0.08;0.44;0.49;1" dur="6.0s" repeatCount="indefinite"/>
      <circle r="3.6" fill="var(--ink-glow, {theme.ink_glow})" filter="url(#ink-glow)"/>
    </g>
  </g>

  <!-- 下部軸ラベル / Bottom axis labels -->
  <text x="40" y="177" class="font-scribe-num" font-size="11" fill="var(--ink-dim, {theme.ink_dim})">{start_date_label}</text>
  <text x="160" y="177" text-anchor="middle" class="font-scribe-body" font-size="12" font-style="italic" fill="var(--ink-dim, {theme.ink_dim})">Cumulative</text>
  <text x="278" y="177" text-anchor="end" class="font-scribe-body" font-size="12" font-weight="bold" fill="var(--rubric, {theme.rubric})">Now</text>
</svg>
"""
