"""全 13 エンドポイントおよびプレビューギャラリーを処理する HTTP 非依存ルーター / Framework-agnostic HTTP router handling all 13 endpoints and the preview gallery."""

from __future__ import annotations

from datetime import date
from html import escape as html_escape
from urllib.parse import parse_qs

from grimoire.cards.arts import build_arts_svg
from grimoire.cards.badge import build_badge_svg
from grimoire.cards.banner import DEFAULT_LAT_DEG, build_banner_svg
from grimoire.cards.codex import build_codex_svg
from grimoire.cards.daily import DEMO_RECENT_DAYS, build_daily_svg
from grimoire.cards.divider import build_divider_svg
from grimoire.cards.grid import build_grid_svg
from grimoire.cards.heading import build_heading_svg
from grimoire.cards.langs import DEMO_LANGS, build_langs_svg
from grimoire.cards.list_card import build_list_svg
from grimoire.cards.stats import DEMO_STATS, build_stats_svg
from grimoire.cards.streak import DEMO_STREAK_INFO, build_streak_svg, calculate_streaks
from grimoire.cards.total import build_cumulative_series, build_demo_series_info, build_total_svg
from grimoire.github_client import (
    GitHubApiError,
    fetch_contribution_history,
    fetch_github_stats,
    fetch_language_stats,
    fetch_recent_days,
)
from grimoire.sanitize import (
    build_error_svg,
    parse_bool_param,
    parse_float_param,
    parse_int_param,
    parse_items,
    validate_svg,
    validate_username,
)
from grimoire.theme import normalize_theme

_CACHE_STATS = "public, max-age=14400, s-maxage=14400, stale-while-revalidate=86400"
_CACHE_BANNER = "public, max-age=3600, s-maxage=3600, stale-while-revalidate=43200"
_CACHE_STATIC = "public, max-age=86400, s-maxage=86400"
_CACHE_ERROR = "no-cache, no-store, must-revalidate"


def _first(params: dict[str, list[str]], key: str) -> str | None:
    """クエリ辞書から指定キーの先頭値を返す（存在しなければ None） / Return the first value for a key in parsed query dict, or None if absent."""
    vals = params.get(key)
    return vals[0] if vals else None


def _svg_headers(cache_control: str) -> dict[str, str]:
    """SVG レスポンス向けの共通 HTTP ヘッダー（XSS防止CSP含む）を返す / Return standard SVG HTTP headers including strict CSP against XSS."""
    return {
        "Content-Type": "image/svg+xml; charset=utf-8",
        "Cache-Control": cache_control,
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'",
        "X-Content-Type-Options": "nosniff",
    }


def _resolve_route(path: str, params: dict[str, list[str]]) -> str:
    """リクエストパスと Vercel rewrite クエリ __card から正規ルート名を決定する / Resolve canonical route name from URL path and Vercel __card rewrite query."""
    card_override = _first(params, "__card")
    if card_override is not None:
        raw = card_override.strip("/").lower()
    else:
        raw = path.strip("/").lower()
        if raw.startswith("api/"):
            raw = raw[4:]
        elif raw == "api":
            raw = ""

    if raw in ("", "home", "index"):
        return "home"
    if raw == "card":
        style = (_first(params, "style") or "codex").strip().lower()
        return style if style in {"codex", "arts", "grid", "list"} else "codex"
    return raw


def _build_home_html(theme_key: str) -> bytes:
    """全 13 エンドポイントを確認できる軽量・自己完結型プレビューギャラリー HTML を生成する / Build a lightweight self-contained HTML preview gallery for all 13 endpoints."""
    is_light = theme_key == "light"
    bg = "#f5efe2" if is_light else "#0d1117"
    fg = "#3a2d21" if is_light else "#c9d1d9"
    card_bg = "rgba(255,255,255,0.45)" if is_light else "rgba(22,27,34,0.65)"
    border = "rgba(140,38,38,0.28)" if is_light else "rgba(168,156,134,0.25)"
    accent = "#8c2626" if is_light else "#c9a86a"
    t = html_escape(theme_key)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Grimoire README Cards — Gallery</title>
  <style>
    body {{
      margin: 0; padding: 32px 16px;
      background: {bg}; color: {fg};
      font-family: Georgia, 'Palatino Linotype', serif;
      line-height: 1.6;
    }}
    .wrap {{ max-width: 920px; margin: 0 auto; }}
    header {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 24px; }}
    h1 {{ margin: 0; font-size: 28px; color: {accent}; }}
    .nav a {{
      display: inline-block; padding: 6px 14px; border: 1px solid {border};
      border-radius: 6px; color: {fg}; text-decoration: none; font-size: 14px;
    }}
    .nav a:hover {{ border-color: {accent}; color: {accent}; }}
    h2 {{ margin-top: 32px; border-bottom: 1px solid {border}; padding-bottom: 6px; font-size: 20px; color: {accent}; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 16px; margin-top: 12px; }}
    .panel {{
      background: {card_bg}; border: 1px solid {border}; border-radius: 8px;
      padding: 14px; text-align: center;
    }}
    .panel code {{ display: block; margin-top: 8px; font-size: 12px; opacity: 0.85; word-break: break-all; }}
    img {{ max-width: 100%; height: auto; }}
    .badges {{ display: flex; justify-content: center; gap: 12px; flex-wrap: wrap; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>Grimoire README Cards</h1>
        <div>Medieval grimoire-style dynamic SVG cards &amp; widgets (13 endpoints)</div>
      </div>
      <div class="nav">
        <a href="/?theme=dark">Dark Theme</a>
        <a href="/?theme=light">Light Theme</a>
      </div>
    </header>

    <div class="panel">
      <img src="/api/banner?theme={t}&amp;title=Grimoire%20Codex" alt="Banner preview"/>
      <code>/api/banner?theme={t}&amp;title=Grimoire%20Codex</code>
    </div>

    <h2>GitHub Statistics (Demo Mode: ?demo=true)</h2>
    <div class="grid">
      <div class="panel"><img src="/api/stats?demo=true&amp;theme={t}&amp;username=grimoire" alt="Stats"/><code>/api/stats?username=YOUR_NAME&amp;theme={t}</code></div>
      <div class="panel"><img src="/api/langs?demo=true&amp;theme={t}" alt="Langs"/><code>/api/langs?username=YOUR_NAME&amp;theme={t}</code></div>
      <div class="panel"><img src="/api/streak?demo=true&amp;theme={t}" alt="Streak"/><code>/api/streak?username=YOUR_NAME&amp;theme={t}</code></div>
      <div class="panel"><img src="/api/total?demo=true&amp;theme={t}" alt="Total"/><code>/api/total?username=YOUR_NAME&amp;theme={t}</code></div>
    </div>
    <div class="panel" style="margin-top:16px">
      <img src="/api/daily?demo=true&amp;theme={t}" alt="Daily"/>
      <code>/api/daily?username=YOUR_NAME&amp;theme={t}</code>
    </div>

    <h2>Scriptorium Writing Cards (4 Customizable Styles)</h2>
    <div class="grid">
      <div class="panel"><img src="/api/codex?theme={t}&amp;num=I.&amp;title=Codex%20of%20the%20Self&amp;subtitle=de%20scriptore" alt="Codex"/><code>/api/codex?theme={t}&amp;num=I.&amp;title=...&amp;item=Key|Value</code></div>
      <div class="panel"><img src="/api/arts?theme={t}&amp;num=II.&amp;title=Arcane%20Arts&amp;subtitle=ars%20scriptura" alt="Arts"/><code>/api/arts?theme={t}&amp;num=II.&amp;title=...&amp;item=School|Skills</code></div>
      <div class="panel"><img src="/api/grid?theme={t}&amp;num=III.&amp;title=Workshop&amp;subtitle=instrumenta" alt="Grid"/><code>/api/grid?theme={t}&amp;num=III.&amp;title=...&amp;item=Tool|Note</code></div>
      <div class="panel"><img src="/api/list?theme={t}&amp;num=IV.&amp;title=Rituals&amp;subtitle=opera%20incepta" alt="List"/><code>/api/list?theme={t}&amp;num=IV.&amp;title=...&amp;item=Work|Tag</code></div>
    </div>

    <h2>Ornaments, Headings &amp; Badges</h2>
    <div class="panel">
      <img src="/api/heading?theme={t}&amp;num=IV.&amp;title=Chronicles&amp;subtitle=tabulae%20observationum" alt="Heading"/>
      <code>/api/heading?theme={t}&amp;num=IV.&amp;title=Chronicles</code>
    </div>
    <div class="panel" style="margin-top:16px">
      <div class="badges">
        <img src="/api/badge?theme={t}&amp;label=Discord&amp;delay=0.3" alt="Discord Badge"/>
        <img src="/api/badge?theme={t}&amp;label=Twitter&amp;delay=1.2" alt="Twitter Badge"/>
        <img src="/api/badge?theme={t}&amp;label=Blog&amp;delay=2.1" alt="Blog Badge"/>
      </div>
      <code>/api/badge?theme={t}&amp;label=Discord</code>
    </div>
    <div class="panel" style="margin-top:16px">
      <img src="/api/divider?theme={t}" alt="Divider"/>
      <code>/api/divider?theme={t}</code>
    </div>
  </div>
</body>
</html>
"""
    return html.encode("utf-8")


def dispatch_request(path: str, query_string: str) -> tuple[int, dict[str, str], bytes]:
    """パスとクエリ文字列を解釈し、(HTTPステータス, レスポンスヘッダー辞書, 本文バイト列)を返す / Dispatch path and query string, returning (status_code, headers_dict, body_bytes)."""
    params = parse_qs(query_string, keep_blank_values=True)
    theme_key = normalize_theme(_first(params, "theme"))
    route = _resolve_route(path, params)

    if route == "home":
        return (
            200,
            {
                "Content-Type": "text/html; charset=utf-8",
                "Cache-Control": _CACHE_BANNER,
                "X-Content-Type-Options": "nosniff",
            },
            _build_home_html(theme_key),
        )

    try:
        svg_text, cache_ctrl = _render_route_svg(route, params, theme_key)
        validate_svg(svg_text)
        return 200, _svg_headers(cache_ctrl), svg_text.encode("utf-8")
    except ValueError as exc:
        err_svg = build_error_svg("Invalid Invocation", str(exc), theme_key=theme_key)
        return 400, _svg_headers(_CACHE_ERROR), err_svg.encode("utf-8")
    except GitHubApiError as exc:
        err_svg = build_error_svg("Archive Unreachable", exc.user_message, theme_key=theme_key)
        return exc.status_code, _svg_headers(_CACHE_ERROR), err_svg.encode("utf-8")
    except LookupError as exc:
        err_svg = build_error_svg("Unknown Sigil", str(exc), theme_key=theme_key)
        return 404, _svg_headers(_CACHE_ERROR), err_svg.encode("utf-8")
    except Exception:
        err_svg = build_error_svg("Arcana Interrupted", "Unexpected internal error occurred.", theme_key=theme_key)
        return 500, _svg_headers(_CACHE_ERROR), err_svg.encode("utf-8")


def _render_route_svg(route: str, params: dict[str, list[str]], theme_key: str) -> tuple[str, str]:
    """正規化済みルートに対応する SVG 文字列と Cache-Control 値を生成して返す / Render the SVG string and Cache-Control header value for a resolved route."""
    is_demo = parse_bool_param(_first(params, "demo"), default=False)

    if route == "stats":
        title = _first(params, "title") or "GitHub Stats"
        if is_demo:
            username = _first(params, "username") or "grimoire"
            stats = dict(DEMO_STATS)
            return build_stats_svg(stats, theme_key=theme_key, username=username, title=title), _CACHE_STATIC
        username = validate_username(_first(params, "username"))
        stats = fetch_github_stats(username)
        return build_stats_svg(stats, theme_key=theme_key, username=username, title=title), _CACHE_STATS

    if route == "langs":
        title = _first(params, "title") or "Top Languages"
        langs_count = parse_int_param(_first(params, "langs_count"), default=5, min_val=1, max_val=5)
        raw_exclude = _first(params, "exclude") or ""
        exclude = {item.strip() for item in raw_exclude.split(",") if item.strip()} or None
        if is_demo:
            return (
                build_langs_svg(
                    dict(DEMO_LANGS),
                    theme_key=theme_key,
                    title=title,
                    langs_count=langs_count,
                    exclude=exclude,
                ),
                _CACHE_STATIC,
            )
        username = validate_username(_first(params, "username"))
        lang_bytes = fetch_language_stats(username)
        return (
            build_langs_svg(
                lang_bytes,
                theme_key=theme_key,
                title=title,
                langs_count=langs_count,
                exclude=exclude,
            ),
            _CACHE_STATS,
        )

    if route == "streak":
        title = _first(params, "title") or "GitHub Streak"
        if is_demo:
            return build_streak_svg(dict(DEMO_STREAK_INFO), theme_key=theme_key, title=title), _CACHE_STATIC
        username = validate_username(_first(params, "username"))
        _, days = fetch_contribution_history(username)
        info = calculate_streaks(days)
        return build_streak_svg(info, theme_key=theme_key, title=title), _CACHE_STATS

    if route == "daily":
        title = _first(params, "title") or "Daily Contributions"
        days_count = parse_int_param(_first(params, "days"), default=60, min_val=30, max_val=90)
        if is_demo:
            return (
                build_daily_svg(list(DEMO_RECENT_DAYS), theme_key=theme_key, days_count=days_count, title=title),
                _CACHE_STATIC,
            )
        username = validate_username(_first(params, "username"))
        recent_days = fetch_recent_days(username, days_count=days_count)
        return build_daily_svg(recent_days, theme_key=theme_key, days_count=days_count, title=title), _CACHE_STATS

    if route == "total":
        title = _first(params, "title") or "Total Contributions"
        raw_goal = _first(params, "goal")
        custom_goal = parse_int_param(raw_goal, default=0, min_val=1, max_val=1000000) if raw_goal else None
        if is_demo:
            return (
                build_total_svg(build_demo_series_info(), theme_key=theme_key, custom_goal=custom_goal, title=title),
                _CACHE_STATIC,
            )
        username = validate_username(_first(params, "username"))
        start_date, days = fetch_contribution_history(username)
        series_info = build_cumulative_series(start_date, days)
        return build_total_svg(series_info, theme_key=theme_key, custom_goal=custom_goal, title=title), _CACHE_STATS

    if route == "banner":
        title = _first(params, "title") or "Grimoire Codex"
        subtitle = _first(params, "subtitle")
        if subtitle is None:
            subtitle = "Digital art, unique artifacts & creations"
        footer = _first(params, "footer")
        if footer is None:
            footer = "Scriptum in Astris · GitHub Profile"
        sigil = _first(params, "sigil") or "auto"
        tz_offset = parse_float_param(_first(params, "tz"), default=0.0, min_val=-12.0, max_val=14.0)
        lat_deg = parse_float_param(_first(params, "lat"), default=DEFAULT_LAT_DEG, min_val=-65.0, max_val=65.0)
        raw_date = _first(params, "date")
        target_date: date | None = None
        if raw_date and raw_date.strip():
            try:
                target_date = date.fromisoformat(raw_date.strip())
            except ValueError as exc:
                raise ValueError("Invalid date format. Expected YYYY-MM-DD.") from exc
        svg = build_banner_svg(
            theme_key=theme_key,
            title=title,
            subtitle=subtitle,
            footer=footer,
            sigil=sigil,
            tz_offset_hours=tz_offset,
            lat_deg=lat_deg,
            target_date=target_date,
        )
        return svg, _CACHE_BANNER

    if route == "heading":
        num = _first(params, "num")
        if num is None:
            num = "I."
        title = _first(params, "title") or "Chronicles"
        subtitle = _first(params, "subtitle")
        if subtitle is None:
            subtitle = "tabulae observationum"
        raw_w = _first(params, "width")
        width = parse_int_param(raw_w, default=500, min_val=320, max_val=900) if raw_w else None
        return (
            build_heading_svg(theme_key=theme_key, num=num, title=title, subtitle=subtitle, width=width),
            _CACHE_STATIC,
        )

    if route == "badge":
        label = _first(params, "label") or "GitHub"
        raw_w = _first(params, "width")
        width = parse_int_param(raw_w, default=124, min_val=80, max_val=320) if raw_w else None
        delay = parse_float_param(_first(params, "delay"), default=0.6, min_val=0.0, max_val=5.0)
        return build_badge_svg(theme_key=theme_key, label=label, width=width, delay=delay), _CACHE_STATIC

    if route == "divider":
        width = parse_int_param(_first(params, "width"), default=800, min_val=300, max_val=1200)
        return build_divider_svg(theme_key=theme_key, width=width), _CACHE_STATIC

    if route in {"codex", "arts", "grid", "list"}:
        num = _first(params, "num") or ""
        title = _first(params, "title") or ""
        subtitle = _first(params, "subtitle") or ""
        glow = _first(params, "glow")
        raw_items = params.get("item", [])

        if route == "codex":
            items = parse_items(raw_items, max_items=8, max_left=24, max_right=64) or None
            quote = _first(params, "quote")
            width = parse_int_param(_first(params, "width"), default=500, min_val=420, max_val=800)
            return (
                build_codex_svg(
                    theme_key=theme_key,
                    items=items,
                    quote=quote,
                    glow=glow,
                    num=num,
                    title=title,
                    subtitle=subtitle,
                    width=width,
                ),
                _CACHE_STATIC,
            )

        if route == "arts":
            items = parse_items(raw_items, max_items=8, max_left=28, max_right=64) or None
            width = parse_int_param(_first(params, "width"), default=500, min_val=460, max_val=800)
            return (
                build_arts_svg(
                    theme_key=theme_key,
                    items=items,
                    glow=glow,
                    num=num,
                    title=title,
                    subtitle=subtitle,
                    width=width,
                ),
                _CACHE_STATIC,
            )

        if route == "grid":
            items = parse_items(raw_items, max_items=10, max_left=34, max_right=48) or None
            cols = parse_int_param(_first(params, "cols"), default=2, min_val=1, max_val=2)
            width = parse_int_param(_first(params, "width"), default=500, min_val=460, max_val=800)
            return (
                build_grid_svg(
                    theme_key=theme_key,
                    items=items,
                    cols=cols,
                    glow=glow,
                    num=num,
                    title=title,
                    subtitle=subtitle,
                    width=width,
                ),
                _CACHE_STATIC,
            )

        # route == "list"
        items = parse_items(raw_items, max_items=10, max_left=36, max_right=40) or None
        caption = _first(params, "caption")
        roman = parse_bool_param(_first(params, "roman"), default=True)
        width = parse_int_param(_first(params, "width"), default=500, min_val=460, max_val=800)
        return (
            build_list_svg(
                theme_key=theme_key,
                items=items,
                caption=caption,
                roman=roman,
                glow=glow,
                num=num,
                title=title,
                subtitle=subtitle,
                width=width,
            ),
            _CACHE_STATIC,
        )

    raise LookupError(f"Endpoint '/api/{route}' does not exist.")
