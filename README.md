<div align="center">

# Grimoire README Cards

Medieval grimoire-style, completely transparent SVG cards &amp; widgets for GitHub profile READMEs — powered by pure Python (zero external dependencies) on Vercel Serverless Functions.

<p>
  <a href="./README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-666666?style=for-the-badge" alt="日本語" /></a>
  <a href="./README.md"><img src="https://img.shields.io/badge/English-a83232?style=for-the-badge" alt="English" /></a>
</p>

[![Deploy](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FSwingray350%2Fgrimoire-readme-cards&env=GH_TOKEN&envDescription=GitHub%20Personal%20Access%20Token%20(read-only%20public%20access)%20for%20GraphQL%20GitHub%20stats%20endpoints.&project-name=grimoire-readme-cards)

<br />

<!-- テーマ連動プレビュー（ダーク／ライト自動切替） / Auto-switching theme showcase -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/previews/banner-auto-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./docs/previews/banner-auto-light.svg" />
  <img src="./docs/previews/banner-auto-dark.svg" alt="Grimoire Banner Showcase" />
</picture>

<br />

<table>
  <tr>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./docs/previews/stats-basic-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./docs/previews/stats-basic-light.svg" />
        <img src="./docs/previews/stats-basic-dark.svg" alt="GitHub Stats Showcase" />
      </picture>
    </td>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./docs/previews/langs-basic-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./docs/previews/langs-basic-light.svg" />
        <img src="./docs/previews/langs-basic-dark.svg" alt="Top Languages Showcase" />
      </picture>
    </td>
  </tr>
  <tr>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./docs/previews/codex-full-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./docs/previews/codex-full-light.svg" />
        <img src="./docs/previews/codex-full-dark.svg" alt="Codex Card Showcase" />
      </picture>
    </td>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./docs/previews/arts-full-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./docs/previews/arts-full-light.svg" />
        <img src="./docs/previews/arts-full-dark.svg" alt="Arts Card Showcase" />
      </picture>
    </td>
  </tr>
</table>

</div>

---

## Documentation Guide

| Guide | What is inside |
|---|---|
| **[Vercel Deployment Guide](./docs/deploy.md)** | Screen-by-screen walkthrough after clicking the **`Deploy`** button (`Git Scope`, `Vercel Team`, repo naming, creating `GH_TOKEN`, finding your production URL, troubleshooting). |
| **[GitHub Statistics (5 Cards)](./docs/stats.md)** | `/api/stats`, `/api/langs`, `/api/streak`, `/api/daily`, `/api/total` — parameters, patterns, and dark/light previews. |
| **[Ornaments &amp; Banner (4 Widgets)](./docs/ornaments.md)** | `/api/banner` (daily auto-update vs fixed `date`), `/api/heading`, `/api/badge`, `/api/divider` — patterns and previews. |
| **[Scriptorium Writing Cards (4 Styles)](./docs/writing-cards.md)** | `/api/codex`, `/api/arts`, `/api/grid`, `/api/list` — write custom bios, skills, tools, and project lists with previews. |

---

## Features

- **13 endpoints**: 5 live GitHub statistics cards, 4 astronomical ornaments (daily zodiac banner, headings, badges, dividers), and **4 customizable scriptorium writing styles**.
- **True dark &amp; light themes** (`?theme=dark` / `?theme=light`) with **zero `<rect>` background boxes** (100% transparent over any GitHub theme).
- **Automatic daily celestial updates**: Leave `date` omitted on `/api/banner` to update today's zodiac constellation, Jean Meeus Ch. 49 lunar phase, full-moon countdown, solar altitude, and solstice countdown every day.
- **Zero third-party dependencies**: Pure Python standard library for fast, reliable self-hosting.

---

## Quick Start (Self-Hosting on Vercel)

1. Click the **`▲ Deploy`** button above to open Vercel.
2. In **Create Git Repository**, choose your GitHub account under **Git Scope**, keep the default **Vercel Team**, and enter any repository name (e.g. `grimoire-readme-cards` — do **not** reuse your profile repo name).
3. Create a GitHub Fine-grained PAT (Public repositories read-only, no extra permissions needed) and paste it into the `GH_TOKEN` **Value** box, then click **Deploy**.
4. Copy the shortest domain URL from your Vercel Dashboard (`https://your-app.vercel.app`) and embed images in your `README.md` using `![Alt](https://your-app.vercel.app/api/...)`.

> [!TIP]
> Unsure about `Git Scope`, `Only select repositories`, `GH_TOKEN`, or finding your URL? Read the **[step-by-step Vercel Deployment Guide](./docs/deploy.md)**.
> All stats endpoints also support `?demo=true` for instant previews without a token.

---

## Dark / Light Auto-Switching in GitHub README

Use `<picture>` with `prefers-color-scheme` so GitHub switches automatically between dark and light palettes:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=light" />
  <img alt="GitHub Stats" src="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
</picture>
```

---

## All 13 Endpoints Overview

| Category | Endpoint | Description | Guide &amp; Previews |
|---|---|---|---|
| Stats | `/api/stats` | Pentagram magic circle &amp; wax-seal rank (`username` required) | [Details &amp; Previews](./docs/stats.md#1-apistats--pentagram--wax-seal-rank) |
| Stats | `/api/langs` | Celestial orrery language share (`username` required) | [Details &amp; Previews](./docs/stats.md#2-apilangs--celestial-orrery-language-share) |
| Stats | `/api/streak` | 12-phase moon / sun streak calendar (`username` required) | [Details &amp; Previews](./docs/stats.md#3-apistreak--12-phase-lunar--solar-streak-calendar) |
| Stats | `/api/daily` | Recent 30–90 day constellation chart (`username` required) | [Details &amp; Previews](./docs/stats.md#4-apidaily--astral-chronicle-daily-contributions) |
| Stats | `/api/total` | Cumulative comet curve to Polaris goal (`username` required) | [Details &amp; Previews](./docs/stats.md#5-apitotal--astral-ascent-cumulative-contributions) |
| Banner | `/api/banner` | Dual-sigil zodiac + moon/sun banner (auto-updates daily) | [Details &amp; Previews](./docs/ornaments.md#1-apibanner--dual-sigil-celestial-banner) |
| Heading | `/api/heading` | Chapter heading with rubric Roman numeral &amp; glow | [Details &amp; Previews](./docs/ornaments.md#2-apiheading--chapter-heading) |
| Badge | `/api/badge` | Calligraphic link badge with rubric initial | [Details &amp; Previews](./docs/ornaments.md#3-apibadge--calligraphic-link-badge) |
| Divider | `/api/divider` | Fading double-ink rule with pulsing central cross | [Details &amp; Previews](./docs/ornaments.md#4-apidivider--ornamental-section-divider) |
| Writing | `/api/codex` | Double-rail Key-Value bio table + optional quote | [Details &amp; Previews](./docs/writing-cards.md#1-apicodex--double-vertical-rail-key-value-table) |
| Writing | `/api/arts` | Rubric category + wave curve + curly brace list | [Details &amp; Previews](./docs/writing-cards.md#2-apiarts--rubric-category--wave--curly-brace-list) |
| Writing | `/api/grid` | Cross-sigil 2-column / 1-column tools &amp; items grid | [Details &amp; Previews](./docs/writing-cards.md#3-apigrid--cross-sigil-2-column--1-column-grid) |
| Writing | `/api/list` | Roman-numeral dotted-leader table of contents | [Details &amp; Previews](./docs/writing-cards.md#4-apilist--roman-numeral-dotted-leader-table) |

---

## Local Development &amp; Testing

Start the local preview server (gallery available at `http://127.0.0.1:8000/`):

```bash
python dev_server.py
```

Run the full test suite (all 13 endpoints, XML validity, `<rect>` check, `keyTimes` monotonicity, XSS escaping, and live HTTP server probe):

```bash
python -B -m unittest discover -s tests -v
```

---

## License

Released under the [MIT License](LICENSE).
