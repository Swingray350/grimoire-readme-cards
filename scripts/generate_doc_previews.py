"""ドキュメント埋め込み用の実物 SVG プレビュー一式を生成するスクリプト / Script to generate real SVG previews for documentation."""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlencode

# リポジトリルートを解決し grimoire パッケージをインポート可能にする / Add repo root to sys.path so grimoire can be imported
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from grimoire.cards.streak import build_streak_svg  # noqa: E402
from grimoire.router import dispatch_request  # noqa: E402
from grimoire.sanitize import validate_svg  # noqa: E402

PREVIEWS_DIR = ROOT_DIR / "docs" / "previews"


def _render_via_router(path: str, params: list[tuple[str, str]]) -> str:
    """ルーター経由で API と完全同一の SVG を生成する / Render SVG through router to match live API output."""
    qs = urlencode(params)
    status, _, body = dispatch_request(path, qs)
    if status != 200:
        raise RuntimeError(f"Failed to render {path}?{qs}: status={status}, body={body.decode('utf-8', 'replace')}")
    return body.decode("utf-8")


def main() -> None:
    """全ドキュメント用プレビュー SVG を検証付きで生成する / Generate and validate all documentation preview SVGs."""
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

    # ルーター経由で生成するエンドポイント別プレビュー定義 / Router-rendered preview definitions
    route_specs: dict[str, tuple[str, list[tuple[str, str]]]] = {
        # 1. 統計系 5 種 / Statistics cards (5 endpoints)
        "stats-basic-dark.svg": ("/api/stats", [("demo", "true"), ("username", "grimoire"), ("theme", "dark")]),
        "stats-basic-light.svg": ("/api/stats", [("demo", "true"), ("username", "grimoire"), ("theme", "light")]),
        "stats-custom-light.svg": (
            "/api/stats",
            [("demo", "true"), ("username", "grimoire"), ("title", "Arcane Record"), ("theme", "light")],
        ),
        "langs-basic-dark.svg": ("/api/langs", [("demo", "true"), ("theme", "dark")]),
        "langs-basic-light.svg": ("/api/langs", [("demo", "true"), ("theme", "light")]),
        "langs-filtered-dark.svg": (
            "/api/langs",
            [("demo", "true"), ("langs_count", "3"), ("exclude", "HTML,Rust"), ("theme", "dark")],
        ),
        "langs-custom-light.svg": (
            "/api/langs",
            [("demo", "true"), ("title", "Grimoire Tongues"), ("theme", "light")],
        ),
        "streak-dark.svg": ("/api/streak", [("demo", "true"), ("theme", "dark")]),
        "daily-60-dark.svg": ("/api/daily", [("demo", "true"), ("days", "60"), ("theme", "dark")]),
        "daily-60-light.svg": ("/api/daily", [("demo", "true"), ("days", "60"), ("theme", "light")]),
        "daily-90-light.svg": (
            "/api/daily",
            [("demo", "true"), ("days", "90"), ("title", "90-Day Astral Log"), ("theme", "light")],
        ),
        "total-auto-dark.svg": ("/api/total", [("demo", "true"), ("theme", "dark")]),
        "total-auto-light.svg": ("/api/total", [("demo", "true"), ("theme", "light")]),
        "total-goal-light.svg": ("/api/total", [("demo", "true"), ("goal", "1000"), ("theme", "light")]),
        # 2. 装飾系 4 種 / Ornaments, banner, headings, badges, dividers
        "banner-auto-dark.svg": (
            "/api/banner",
            [("title", "Grimoire Codex"), ("tz", "9"), ("date", "2026-12-04"), ("theme", "dark")],
        ),
        "banner-auto-light.svg": (
            "/api/banner",
            [("title", "Grimoire Codex"), ("tz", "9"), ("date", "2026-12-04"), ("theme", "light")],
        ),
        "banner-sun-dark.svg": (
            "/api/banner",
            [
                ("title", "Solar Observatory"),
                ("sigil", "sun"),
                ("lat", "35.6762"),
                ("tz", "9"),
                ("date", "2026-06-21"),
                ("theme", "dark"),
            ],
        ),
        "banner-minimal-dark.svg": (
            "/api/banner",
            [
                ("title", "Full Moon Edition"),
                ("subtitle", ""),
                ("footer", ""),
                ("date", "2026-12-24"),
                ("tz", "9"),
                ("theme", "dark"),
            ],
        ),
        "heading-full-dark.svg": (
            "/api/heading",
            [("num", "IV."), ("title", "Chronicles"), ("subtitle", "tabulae observationum"), ("theme", "dark")],
        ),
        "heading-full-light.svg": (
            "/api/heading",
            [("num", "IV."), ("title", "Chronicles"), ("subtitle", "tabulae observationum"), ("theme", "light")],
        ),
        "heading-simple-dark.svg": ("/api/heading", [("num", ""), ("title", "About Me"), ("subtitle", ""), ("theme", "dark")]),
        "heading-wide-light.svg": (
            "/api/heading",
            [("num", "I."), ("title", "Introduction"), ("subtitle", "prologus"), ("width", "640"), ("theme", "light")],
        ),
        "badge-discord-dark.svg": ("/api/badge", [("label", "Discord"), ("delay", "0.3"), ("theme", "dark")]),
        "badge-twitter-dark.svg": ("/api/badge", [("label", "Twitter"), ("delay", "1.2"), ("theme", "dark")]),
        "badge-blog-dark.svg": ("/api/badge", [("label", "Blog"), ("delay", "2.1"), ("theme", "dark")]),
        "badge-portfolio-light.svg": ("/api/badge", [("label", "Portfolio"), ("theme", "light")]),
        "divider-800-dark.svg": ("/api/divider", [("width", "800"), ("theme", "dark")]),
        "divider-800-light.svg": ("/api/divider", [("width", "800"), ("theme", "light")]),
        "divider-500-light.svg": ("/api/divider", [("width", "500"), ("theme", "light")]),
        # 3. 自由記述カード 4 様式 / Scriptorium writing cards (4 styles)
        "codex-full-dark.svg": (
            "/api/codex",
            [
                ("num", "I."),
                ("title", "Codex of the Self"),
                ("subtitle", "de scriptore"),
                ("theme", "dark"),
            ],
        ),
        "codex-full-light.svg": (
            "/api/codex",
            [
                ("num", "I."),
                ("title", "Codex of the Self"),
                ("subtitle", "de scriptore"),
                ("theme", "light"),
            ],
        ),
        "codex-plain-dark.svg": (
            "/api/codex",
            [
                ("item", "Role|Firmware Wizard"),
                ("item", "Guild|Open Hardware"),
                ("item", "Base|Tokyo, JP"),
                ("glow", "all"),
                ("theme", "dark"),
            ],
        ),
        "codex-pin-light.svg": (
            "/api/codex",
            [
                ("item", "Name|Aria Vance"),
                ("item", "Focus|Compilers & Rust"),
                ("item", "Mood|Brewing Coffee"),
                ("quote", "Turning espresso into assembly."),
                ("glow", "0,2"),
                ("theme", "light"),
            ],
        ),
        "arts-full-dark.svg": (
            "/api/arts",
            [
                ("num", "II."),
                ("title", "Arcane Arts"),
                ("subtitle", "ars scriptura"),
                ("theme", "dark"),
            ],
        ),
        "arts-full-light.svg": (
            "/api/arts",
            [
                ("num", "II."),
                ("title", "Arcane Arts"),
                ("subtitle", "ars scriptura"),
                ("theme", "light"),
            ],
        ),
        "arts-quiet-light.svg": (
            "/api/arts",
            [
                ("item", "Backend|Go, Python, SQL"),
                ("item", "Frontend|TypeScript, React"),
                ("item", "Infra|Docker, Terraform"),
                ("glow", "none"),
                ("theme", "light"),
            ],
        ),
        "grid-full-dark.svg": (
            "/api/grid",
            [
                ("num", "III."),
                ("title", "Workshop"),
                ("subtitle", "instrumenta"),
                ("theme", "dark"),
            ],
        ),
        "grid-full-light.svg": (
            "/api/grid",
            [
                ("num", "III."),
                ("title", "Workshop"),
                ("subtitle", "instrumenta"),
                ("theme", "light"),
            ],
        ),
        "grid-single-dark.svg": (
            "/api/grid",
            [
                ("cols", "1"),
                ("width", "560"),
                ("item", "KiCad 9|PCB Alchemy Bench"),
                ("item", "Saleae Logic|Signal Divination"),
                ("item", "Neovim|The Scribe's Quill"),
                ("theme", "dark"),
            ],
        ),
        "grid-compact-light.svg": (
            "/api/grid",
            [
                ("cols", "2"),
                ("item", "Rust|"),
                ("item", "Python|"),
                ("item", "TypeScript|"),
                ("item", "WebGL|"),
                ("theme", "light"),
            ],
        ),
        "list-full-dark.svg": (
            "/api/list",
            [
                ("num", "IV."),
                ("title", "Rituals"),
                ("subtitle", "opera incepta"),
                ("theme", "dark"),
            ],
        ),
        "list-full-light.svg": (
            "/api/list",
            [
                ("num", "IV."),
                ("title", "Rituals"),
                ("subtitle", "opera incepta"),
                ("theme", "light"),
            ],
        ),
        "list-body-dark.svg": (
            "/api/list",
            [
                ("caption", "current quests"),
                ("item", "Grimoire API|Python Serverless"),
                ("item", "Synth Firmware|RP2040 C++"),
                ("item", "Split Keyboard|QMK & KiCad"),
                ("theme", "dark"),
            ],
        ),
        "list-plain-light.svg": (
            "/api/list",
            [
                ("roman", "false"),
                ("item", "Micro-OS Kernel|Rust no_std"),
                ("item", "Shader Toybox|GLSL ES 3.0"),
                ("theme", "light"),
            ],
        ),
    }

    written_count = 0
    for filename, (path, params) in route_specs.items():
        svg_text = _render_via_router(path, params)
        validate_svg(svg_text)
        (PREVIEWS_DIR / filename).write_text(svg_text, encoding="utf-8", newline="\n")
        written_count += 1

    # 継続中の連続記録状態を示すため直接レンダラーからライト版 12 連太陽プレビューを生成 / Build active-run solar streak preview via direct renderer
    active_streak_svg = build_streak_svg(
        {
            "current": 5,
            "longest": 12,
            "current_span": "Nov 28 - Dec 02",
            "longest_span": "Nov 01 - Nov 12",
        },
        theme_key="light",
        title="GitHub Streak",
    )
    validate_svg(active_streak_svg)
    (PREVIEWS_DIR / "streak-active-light.svg").write_text(active_streak_svg, encoding="utf-8", newline="\n")
    written_count += 1

    print(f"Generated {written_count} validated SVG previews in {PREVIEWS_DIR}")


if __name__ == "__main__":
    main()
