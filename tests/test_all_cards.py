"""grimoire-readme-cards 全 13 エンドポイント・SVG検証・XSS・エッジケース統合テスト / Integration tests for all 13 endpoints, SVG validation, XSS escaping, and edge cases."""

from __future__ import annotations

import re
import sys
import threading
import unittest
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from api.index import handler as vercel_handler  # noqa: E402
from grimoire.cards.banner import ZODIAC_SIGNS, build_banner_svg, compute_lunar_info, get_zodiac_for_date  # noqa: E402
from grimoire.cards.daily import build_daily_svg  # noqa: E402
from grimoire.cards.langs import build_langs_svg  # noqa: E402
from grimoire.cards.streak import build_streak_svg, calculate_streaks  # noqa: E402
from grimoire.cards.total import build_cumulative_series, build_total_svg  # noqa: E402
from grimoire.router import dispatch_request  # noqa: E402


def _assert_valid_grimoire_svg(testcase: unittest.TestCase, svg_bytes: bytes) -> ET.Element:
    """SVG の妥当性・完全透過（<rect>不使用）・全 animate keyTimes の厳密単調増加を検証する / Verify valid XML SVG, zero <rect> elements, and strictly increasing animate keyTimes."""
    svg_text = svg_bytes.decode("utf-8")
    stripped = re.sub(r"<!--[\s\S]*?-->", "", svg_text)
    testcase.assertNotRegex(stripped, r"<rect\b", "SVG must not contain <rect> elements.")

    root = ET.fromstring(svg_text)
    testcase.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

    for elem in root.iter():
        kt = elem.attrib.get("keyTimes")
        if kt is not None:
            nums = [float(x) for x in kt.split(";")]
            for i in range(len(nums) - 1):
                testcase.assertLess(
                    nums[i],
                    nums[i + 1],
                    f"keyTimes must be strictly increasing, got {kt!r} on {elem.tag}",
                )
    return root


def _extract_all_text(root: ET.Element) -> str:
    """SVG 内の <tspan> 分割されたテキスト要素を結合してプレーン文字列として返す / Concatenate text across split <tspan> elements inside an SVG into a plain string."""
    return "".join(root.itertext())


class GrimoireApiTests(unittest.TestCase):
    """全エンドポイントの描画・検証・セキュリティをテストするクラス / Test suite covering rendering, structural validation, and security across all endpoints."""

    def test_all_13_endpoints_dark_and_light(self) -> None:
        """全 13 エンドポイントが dark / light 両テーマで HTTP 200 と妥当な SVG を返すこと / All 13 endpoints return HTTP 200 and valid SVG in both dark and light themes."""
        routes = [
            ("/api/stats", "demo=true&username=Swingray350"),
            ("/api/langs", "demo=true"),
            ("/api/streak", "demo=true"),
            ("/api/daily", "demo=true"),
            ("/api/total", "demo=true"),
            ("/api/banner", "title=Grimoire%20Codex"),
            ("/api/heading", "num=IV.&title=Chronicles&subtitle=tabulae%20observationum"),
            ("/api/badge", "label=Discord&delay=1.2"),
            ("/api/divider", "width=800"),
            ("/api/codex", "num=I.&title=Codex%20of%20the%20Self&subtitle=de%20scriptore"),
            ("/api/arts", "num=II.&title=Arcane%20Arts&subtitle=ars%20scriptura"),
            ("/api/grid", "num=III.&title=Workshop&subtitle=instrumenta"),
            ("/api/list", "num=IV.&title=Rituals&subtitle=opera%20incepta"),
        ]
        for path, qs in routes:
            for theme in ("dark", "light"):
                with self.subTest(path=path, theme=theme):
                    status, headers, body = dispatch_request(path, f"{qs}&theme={theme}")
                    self.assertEqual(status, 200)
                    self.assertEqual(headers["Content-Type"], "image/svg+xml; charset=utf-8")
                    self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
                    self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
                    self.assertIn("max-age=", headers["Cache-Control"])
                    _assert_valid_grimoire_svg(self, body)

    def test_vercel_rewrite_query_and_card_alias(self) -> None:
        """vercel.json の __card リライトおよび /api/card?style=... エイリアスが機能すること / Vercel __card rewrite query and /api/card?style=... alias route properly."""
        for card in ("stats", "banner", "codex", "arts", "grid", "list"):
            status, _, body = dispatch_request("/api/index", f"__card={card}&demo=true")
            self.assertEqual(status, 200)
            _assert_valid_grimoire_svg(self, body)

        status, _, body = dispatch_request("/api/card", "style=arts&item=Runes|Python")
        self.assertEqual(status, 200)
        root = _assert_valid_grimoire_svg(self, body)
        self.assertIn("Runes", _extract_all_text(root))

    def test_banner_all_zodiacs_solstices_and_long_title(self) -> None:
        """バナーの全12星座・二至二分・月相代表日・南半球緯度・長タイトルで破綻しないこと / Banner renders cleanly across all 12 zodiacs, solstices/equinoxes, moon phases, southern latitude, and long titles."""
        sample_dates = [
            date(2026, 4, 1), date(2026, 5, 1), date(2026, 6, 1), date(2026, 7, 1),
            date(2026, 8, 1), date(2026, 9, 1), date(2026, 10, 1), date(2026, 11, 1),
            date(2026, 12, 1), date(2026, 1, 1), date(2026, 2, 1), date(2026, 3, 1),
            date(2026, 3, 20), date(2026, 6, 21), date(2026, 9, 23), date(2026, 12, 22),
            date(2026, 11, 24), date(2026, 12, 9),
        ]
        seen = {get_zodiac_for_date(d) for d in sample_dates}
        self.assertEqual(seen, set(ZODIAC_SIGNS))

        for d in sample_dates:
            for theme in ("dark", "light"):
                for sigil in ("auto", "moon", "sun"):
                    svg = build_banner_svg(
                        theme_key=theme,
                        title="Archmage of the Astral Forge",
                        subtitle="Weaving arcane spells from silicon and light",
                        footer="Scriptum ab @example · Maker",
                        sigil=sigil,
                        tz_offset_hours=9.0,
                        lat_deg=-33.8688 if sigil == "sun" else 35.6762,
                        target_date=d,
                    )
                    _assert_valid_grimoire_svg(self, svg.encode("utf-8"))

        # 満月当日の残り日数精度 / Verify zero-night countdown on exact full-moon day
        _, nights, resolved = compute_lunar_info(date(2026, 11, 24), tz_offset_hours=9.0)
        self.assertEqual(nights, 0)
        self.assertEqual(resolved, date(2026, 11, 24))

    def test_scriptorium_cards_customization_variants(self) -> None:
        """4種の記述カードが見出し有無・複数item・glow指定・列数・roman有無で正常生成されること / All 4 scriptorium card styles handle headers, multiple items, glow, cols, and roman options."""
        # 1. codex（見出しなし・複数item・quote指定・glow=all） / 1. codex (no header, multiple items, quote, glow=all)
        s1, _, b1 = dispatch_request(
            "/api/codex",
            "item=Title|Archmage&item=Guild|Open%20Source&quote=Code%20as%20craft&glow=all&theme=light",
        )
        self.assertEqual(s1, 200)
        root1 = _assert_valid_grimoire_svg(self, b1)
        self.assertIn("Archmage", _extract_all_text(root1))

        # 2. arts（長め左ラベル・見出し付き・glow=none） / 2. arts (wide left labels, header, glow=none)
        s2, _, b2 = dispatch_request(
            "/api/arts",
            "num=II.&title=Mystic%20Stack&item=Embedded%20Circuits|ESP32,STM32&item=Frontend%20Alchemy|TypeScript&glow=none",
        )
        self.assertEqual(s2, 200)
        _assert_valid_grimoire_svg(self, b2)

        # 3. grid（1列指定・サブタイトルなし・glow=0,1） / 3. grid (1-column layout, mixed subtitles, glow=0,1)
        s3, _, b3 = dispatch_request(
            "/api/grid",
            "cols=1&item=Oscilloscope&item=Soldering%20Station|Hakko&glow=0,1",
        )
        self.assertEqual(s3, 200)
        _assert_valid_grimoire_svg(self, b3)

        # 4. list（roman=false・caption指定・長文タグ） / 4. list (roman=false, custom caption, long tags)
        s4, _, b4 = dispatch_request(
            "/api/list",
            "roman=false&caption=active%20quests&item=Grimoire%20API|Python%20Serverless&item=PCB%20Design|KiCad",
        )
        self.assertEqual(s4, 200)
        _assert_valid_grimoire_svg(self, b4)

    def test_stats_edge_cases(self) -> None:
        """統計系カードの各エッジケース（0件・除外・カスタム目標・期間変更・New Record）を検証する / Verify stats cards edge cases (zero values, language exclusion, custom goal, day ranges, New Record)."""
        # langs 除外と全除外時 / Language exclusion and all-excluded fallback
        svg_excl = build_langs_svg({"Python": 100, "HTML": 50}, exclude={"html"}, langs_count=1)
        _assert_valid_grimoire_svg(self, svg_excl.encode("utf-8"))
        self.assertNotIn("HTML", svg_excl)

        svg_empty_lang = build_langs_svg({"HTML": 50}, exclude={"html"})
        _assert_valid_grimoire_svg(self, svg_empty_lang.encode("utf-8"))
        self.assertIn("Arcana Null", svg_empty_lang)

        # langs 惑星ドット先頭化: 12時位置から弧角ぶん戻した始点角度となること / Leading planet dot: arc starts behind 12 o'clock by arc angle
        svg_arc_dir = build_langs_svg({"Python": 75, "Rust": 25}, "dark")
        _assert_valid_grimoire_svg(self, svg_arc_dir.encode("utf-8"))
        self.assertIn('transform="rotate(-360.00 108 130)"', svg_arc_dir)
        self.assertIn('transform="rotate(-180.00 108 130)"', svg_arc_dir)

        # streak: 0日 / 更新中 / New Record / Streak states: 0 days, active run, and New Record
        for info in (
            calculate_streaks([]),
            {"current": 3, "longest": 12, "current_span": "Dec 01 - Dec 03", "longest_span": "Nov 01 - Nov 12"},
            {"current": 15, "longest": 15, "current_span": "Nov 19 - Dec 03", "longest_span": "Nov 19 - Dec 03"},
        ):
            for theme in ("dark", "light"):
                _assert_valid_grimoire_svg(self, build_streak_svg(info, theme).encode("utf-8"))

        # daily: days=30 と 90 / Daily chart spans: days=30 and 90
        for days_count in (30, 60, 90):
            svg_daily = build_daily_svg([0, 2, 5, 1, 9] * 20, "dark", days_count=days_count)
            _assert_valid_grimoire_svg(self, svg_daily.encode("utf-8"))
            self.assertIn(f"Last {days_count} Days", svg_daily)

        # total: 0件 / 多件 / custom_goal / Total curve: 0 total, high total, and custom_goal
        s0 = build_cumulative_series("2026-01-01", [("2026-01-01", 0)])
        _assert_valid_grimoire_svg(self, build_total_svg(s0, "dark").encode("utf-8"))
        s_many = build_cumulative_series("2025-01-01", [("2025-01-01", 620), ("2025-06-01", 630)])
        svg_goal = build_total_svg(s_many, "light", custom_goal=2000)
        _assert_valid_grimoire_svg(self, svg_goal.encode("utf-8"))
        self.assertIn("Goal 2000", svg_goal)

    def test_xss_and_injection_escaping(self) -> None:
        """悪意あるタグ・引用符入力が完全にエスケープされ生要素化しないこと / Untrusted tags and quotes are properly escaped and never injected as raw SVG elements."""
        payload = '<script>alert("xss")</script>&"\''
        for path, qs in (
            ("/api/banner", f"title={payload}&subtitle={payload}&footer={payload}"),
            ("/api/heading", f"num={payload}&title={payload}&subtitle={payload}"),
            ("/api/badge", f"label={payload}"),
            ("/api/codex", f"title={payload}&item={payload}|{payload}&quote={payload}"),
            ("/api/arts", f"item={payload}|{payload}"),
            ("/api/grid", f"item={payload}|{payload}"),
            ("/api/list", f"caption={payload}&item={payload}|{payload}"),
            ("/api/stats", f"demo=true&username=alice&title={payload}"),
        ):
            status, _, body = dispatch_request(path, qs)
            self.assertEqual(status, 200)
            text = body.decode("utf-8")
            self.assertNotIn("<script>", text)
            _assert_valid_grimoire_svg(self, body)

    def test_invalid_inputs_return_error_svg_without_cache(self) -> None:
        """不正 username や不明エンドポイントでエラー SVG と no-cache が返ること / Invalid usernames, bad dates, and unknown endpoints return error SVGs with no-cache headers."""
        for path, expected_status in (
            ("/api/stats?username=../evil", 400),
            ("/api/stats?username=bad--name", 400),
            ("/api/banner?date=not-a-date", 400),
            ("/api/unknown-widget", 404),
        ):
            p, _, q = path.partition("?")
            status, headers, body = dispatch_request(p, q)
            self.assertEqual(status, expected_status)
            self.assertEqual(headers["Content-Type"], "image/svg+xml; charset=utf-8")
            self.assertIn("no-cache", headers["Cache-Control"])
            _assert_valid_grimoire_svg(self, body)

    def test_home_gallery_and_live_http_server(self) -> None:
        """ルート / の HTML 応答および実際の HTTP サーバー経由応答が正常動作すること / Root / HTML gallery and live ThreadingHTTPServer responses work end-to-end."""
        status, headers, body = dispatch_request("/", "theme=light")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn(b"Grimoire README Cards", body)

        server = ThreadingHTTPServer(("127.0.0.1", 0), vercel_handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for endpoint in (
                "/",
                "/api/stats?demo=true&theme=dark",
                "/api/banner?theme=light&date=2026-12-03",
                "/api/codex?title=Self&item=Name|Scribe",
            ):
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{endpoint}", timeout=5) as resp:
                    self.assertEqual(resp.status, 200)
                    data = resp.read()
                    if endpoint.startswith("/api/"):
                        self.assertEqual(resp.headers.get("Content-Type"), "image/svg+xml; charset=utf-8")
                        _assert_valid_grimoire_svg(self, data)
                    else:
                        self.assertIn(b"Grimoire README Cards", data)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
