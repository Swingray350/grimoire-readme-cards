<div align="center">

# Grimoire README Cards

Medieval grimoire-style, completely transparent SVG cards &amp; widgets for GitHub profile READMEs — powered by pure Python (zero external dependencies) on Vercel Serverless Functions.

<p>
  <a href="./README.md"><img src="https://img.shields.io/badge/English-Active-8c2626?style=for-the-badge" alt="English" /></a>
  <a href="./README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-Japanese-5c5246?style=for-the-badge" alt="日本語" /></a>
</p>

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FSwingray350%2Fgrimoire-readme-cards&env=GH_TOKEN&envDescription=GitHub%20Personal%20Access%20Token%20(read-only%20public%20access)%20for%20GraphQL%20GitHub%20stats%20endpoints.&project-name=grimoire-readme-cards)

</div>

---

## Features

- **13 endpoints** covering live GitHub stats, celestial banners, chapter headings, social badges, dividers, and **4 fully customizable scriptorium writing styles**.
- **True dark &amp; light themes** (`?theme=dark` / `?theme=light`) designed with parchment ink, rubric red, amber-gold aura glow, and **zero `<rect>` background boxes** (100% transparent).
- **Astronomical precision**: Daily 12-zodiac sigils, Jean Meeus Ch. 49 lunar phase &amp; full-moon countdown (`dark`), and solar altitude &amp; solstice/equinox astrolabe (`light`).
- **Zero third-party dependencies**: Built purely on the Python standard library.

---

## Quick Start (Self-Hosting on Vercel)

Because live GitHub GraphQL stats require a `GH_TOKEN`, deploying your own free Vercel instance takes ~1 minute:

1. Click **Deploy with Vercel** above (or fork this repository and import it in Vercel).
2. Create a GitHub Personal Access Token (Fine-grained token with **public repositories read-only** access, or classic token with minimal `read:user` scope).
3. Add it as `GH_TOKEN` (or comma-separated `GH_TOKENS` for rotation) in your Vercel project's **Environment Variables**.
4. Use your deployment URL (`https://your-app.vercel.app/api/...`) in your GitHub profile `README.md`!

> [!TIP]
> All GitHub statistics endpoints also support `?demo=true` so you can preview every card immediately even without `GH_TOKEN`.

---

## Dark / Light Auto-Switching in GitHub README

Use `<picture>` with `prefers-color-scheme` so GitHub automatically switches between the night grimoire and daylight parchment palettes:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=light" />
  <img alt="GitHub Stats" src="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
</picture>
```

---

## Endpoints Reference

Common query parameters supported across SVG endpoints:

| Parameter | Default | Description |
|---|---|---|
| `theme` | `dark` | Color palette: `dark` (night manuscript) or `light` (daylight parchment). |

### 1. GitHub Statistics (5 Endpoints)

| Endpoint | Description | Extra Parameters |
|---|---|---|
| `/api/stats` | Pentagram magic circle &amp; wax-seal rank badge | `username` *(required)*, `title` (default `GitHub Stats`), `demo=true` |
| `/api/langs` | Celestial orrery planetary language chart | `username` *(required)*, `title`, `langs_count` (`1`–`5`, default `5`), `exclude` (comma-separated, e.g. `HTML,CSS`), `demo=true` |
| `/api/streak` | 12-phase lunar (`dark`) / solar (`light`) streak calendar | `username` *(required)*, `title`, `demo=true` |
| `/api/daily` | Constellation line chart of recent daily contributions | `username` *(required)*, `title`, `days` (`30`–`90`, default `60`), `demo=true` |
| `/api/total` | Comet ascent curve toward Polaris goal | `username` *(required)*, `title`, `goal` (custom positive integer target), `demo=true` |

Example:
```markdown
![Stats](https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark)
![Top Languages](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&langs_count=5&exclude=HTML&theme=dark)
![Streak](https://your-app.vercel.app/api/streak?username=YOUR_USERNAME&theme=dark)
![Daily](https://your-app.vercel.app/api/daily?username=YOUR_USERNAME&days=60&theme=dark)
![Total](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&theme=dark)
```

---

### 2. Banner, Headings, Badges &amp; Dividers (4 Endpoints)

| Endpoint | Description | Parameters |
|---|---|---|
| `/api/banner` | Dual-sigil grimoire banner (zodiac + moon/sun) | `title`, `subtitle`, `footer`, `theme`, `sigil` (`auto` \| `moon` \| `sun`), `tz` (`-12`..`14`, e.g. `9` for JST), `lat` (`-65`..`65`, default `35.6762`), `date` (`YYYY-MM-DD`) |
| `/api/heading` | Chapter heading with rubric Roman numeral &amp; glow | `num` (e.g. `IV.`), `title`, `subtitle`, `width` (`320`–`900`), `theme` |
| `/api/badge` | Calligraphic link badge with rubric initial | `label`, `width` (`80`–`320`), `delay` (`0.0`–`5.0`), `theme` |
| `/api/divider` | Fading double-ink rule with pulsing central cross | `width` (`300`–`1200`, default `800`), `theme` |

Example:
```markdown
[![GitHub](https://your-app.vercel.app/api/badge?label=GitHub&delay=0.4&theme=dark)](https://github.com/YOUR_USERNAME)
[![Twitter](https://your-app.vercel.app/api/badge?label=Twitter&delay=1.2&theme=dark)](https://x.com/YOUR_HANDLE)
```

---

### 3. Scriptorium Writing Cards (4 Customizable Styles)

All 4 writing styles support an optional integrated chapter header via `num`, `title`, and `subtitle` (omit `title` to render only the body block). Repeat `item=Left|Right` (or `Left::Right`) to populate rows. Card height, rules, braces, and dotted leaders adjust automatically.

Common optional parameters for `/api/codex`, `/api/arts`, `/api/grid`, and `/api/list`:

| Parameter | Default | Description |
|---|---|---|
| `item` | Sample rows | Repeatable `Left\|Right` entry (`&item=A\|B&item=C\|D`). |
| `num` | `""` | Optional chapter numeral (e.g. `I.`). |
| `title` | `""` | Optional chapter title; enables header block when non-empty. |
| `subtitle` | `""` | Optional italic Latin/subtext line under the chapter rule. |
| `glow` | Preset | Row animation indices: `all`, `none`, or `0,1,4` (0-based). |
| `width` | `500` | SVG width (`420`–`800` for `codex`, `460`–`800` for others). |

#### `/api/codex` — Double Vertical Rule Key-Value Card
- Extra parameter: `quote` (optional italic quotation separated by a dotted rule at the bottom).
```text
/api/codex?theme=dark&num=I.&title=Codex%20of%20the%20Self&subtitle=de%20scriptore&item=Nomen|Your%20Name&item=Ordo|Systems%20Engineer&item=Locus|Tokyo&quote=Forging%20clarity%20from%20chaos.
```

#### `/api/arts` — Rubric Category + Wave + Curly Brace List
```text
/api/arts?theme=dark&num=II.&title=Arcane%20Arts&subtitle=ars%20scriptura&item=Languages|Rust,%20Python,%20Go&item=Frontend|TypeScript,%20WebGL&item=Ritual%20Tools|Neovim,%20Git
```

#### `/api/grid` — Cross-Sigil 2-Column / 1-Column Card
- Extra parameter: `cols` (`1` or `2`, default `2`).
```text
/api/grid?theme=dark&num=III.&title=Workshop&subtitle=instrumenta&cols=2&item=Neovim|the%20Scribe%27s%20Quill&item=Docker|the%20Containment%20Vessel
```

#### `/api/list` — Roman-Numeral Dotted Leader Table
- Extra parameters: `caption` (right-aligned italic heading), `roman` (`true` \| `false`, default `true`).
```text
/api/list?theme=dark&caption=opera%20incepta&item=Grimoire%20API|Python%20Serverless&item=Synth%20Firmware|RP2040%20C%2B%2B
```

---

## Local Development &amp; Testing

Start the local preview server (opens a full interactive gallery at `http://127.0.0.1:8000/`):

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
