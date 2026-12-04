<div align="center">

# Banner, Headings, Badges &amp; Dividers (4 Endpoints)

Astronomical grimoire banners, Roman-numeral chapter headings, calligraphic link badges, and ornamental dividers — no `GH_TOKEN` required.

<p>
  <a href="./ornaments.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-666666?style=for-the-badge" alt="日本語" /></a>
  <a href="./ornaments.md"><img src="https://img.shields.io/badge/English-a83232?style=for-the-badge" alt="English" /></a>
</p>

[&larr; Back to README](../README.md) · [Deploy Guide](./deploy.md) · [Stats Cards](./stats.md) · [Writing Cards](./writing-cards.md)

</div>

---

## 1. `/api/banner` — Dual-Sigil Celestial Banner

Features today's zodiac constellation on the left magic circle and either the lunar phase (`moon`) or solar astrolabe (`sun`) on the right.

> [!TIP]
> **Automatic Daily Updates:** Leave `date` **omitted** and the server automatically computes **today's zodiac, moon phase, full-moon countdown, solar altitude, and solstice countdown every day** (cached up to 1 hour). Only pass `date=YYYY-MM-DD` if you want to freeze the sky on a specific anniversary or full moon.

### Parameters

| Parameter | Default | Omit behavior / Description |
|---|---|---|
| `title` | `Grimoire Codex` | Central heading (max 28 chars; font size auto-scales to fit cleanly between the sigils). |
| `subtitle` | `Digital art, unique artifacts & creations` | Top rubric text with sequential wave glow (max 54 chars). Pass `subtitle=` (empty) to hide. |
| `footer` | `Scriptum in Astris · GitHub Profile` | Bottom italic line (max 64 chars). Pass `footer=` (empty) to hide. |
| `theme` | `dark` | `dark` or `light`. |
| `sigil` | `auto` | Right sigil mode: `auto` (`dark`=moon, `light`=sun), `moon`, or `sun`. |
| `tz` | `0` | UTC offset hours (`-12` to `14`, e.g. `9` for JST). Determines "today's date" when `date` is omitted. |
| `lat` | `35.6762` | Observer latitude (`-65` to `65`) used for solar meridian altitude &amp; daylight arc when showing the `sun` sigil. |
| `date` | Today (`tz`) | Optional `YYYY-MM-DD` override to pin the sky to a fixed date. **Omit for daily auto-updates.** |

### Patterns &amp; Previews

**Pattern A: Daily Auto-Updating Banner (`auto` sigil — Moon on Dark, Sun on Light)**
```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/banner?title=Grimoire+Codex&tz=9&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/banner?title=Grimoire+Codex&tz=9&theme=light" />
  <img alt="Grimoire Banner" src="https://your-app.vercel.app/api/banner?title=Grimoire+Codex&tz=9&theme=dark" />
</picture>
```
Dark (`theme=dark`, lunar sigil):
<img src="./previews/banner-auto-dark.svg" alt="Banner Auto Dark" />

Light (`theme=light`, solar sigil):
<img src="./previews/banner-auto-light.svg" alt="Banner Auto Light" />

**Pattern B: Dark Theme + Forced Summer Solstice Solar Astrolabe (`sigil=sun`)**
```markdown
![Solar Observatory](https://your-app.vercel.app/api/banner?title=Solar+Observatory&sigil=sun&lat=35.6762&tz=9&date=2026-06-21&theme=dark)
```
<img src="./previews/banner-sun-dark.svg" alt="Banner Sun Dark" />

**Pattern C: Minimal Typography (`subtitle=` &amp; `footer=` hidden, pinned to Full Moon `2026-12-24`)**
```markdown
![Full Moon Edition](https://your-app.vercel.app/api/banner?title=Full+Moon+Edition&subtitle=&footer=&date=2026-12-24&tz=9&theme=dark)
```
<img src="./previews/banner-minimal-dark.svg" alt="Banner Minimal Dark" />

---

## 2. `/api/heading` — Chapter Heading

Standalone chapter header with a rubric cross, Roman numeral, sequential glowing title, fading rule, and optional Latin subtitle.

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `num` | `I.` | Chapter numeral in rubric ink (max 8 chars). Pass `num=` (empty) to omit. |
| `title` | `Chronicles` | Sequential glowing heading text (max 40 chars). |
| `subtitle` | `tabulae observationum` | Italic subtext below the rule (max 60 chars). Pass `subtitle=` (empty) to hide. |
| `width` | Auto (`500`–`900`) | Optional explicit SVG width (`320`–`900`). Auto-fits text width when omitted. |
| `theme` | `dark` | `dark` or `light`. |

### Patterns &amp; Previews

**Pattern A: Full Chapter Heading (`dark` / `light`)**
```markdown
![Chapter IV](https://your-app.vercel.app/api/heading?num=IV.&title=Chronicles&subtitle=tabulae+observationum&theme=dark)
```
Dark:
<img src="./previews/heading-full-dark.svg" alt="Heading Full Dark" />

Light:
<img src="./previews/heading-full-light.svg" alt="Heading Full Light" />

**Pattern B: Minimal Title Only (`num=&subtitle=`)**
```markdown
![About Me](https://your-app.vercel.app/api/heading?num=&title=About+Me&subtitle=&theme=dark)
```
<img src="./previews/heading-simple-dark.svg" alt="Heading Simple Dark" />

**Pattern C: Wide Custom Width (`width=640&theme=light`)**
```markdown
![Introduction](https://your-app.vercel.app/api/heading?num=I.&title=Introduction&subtitle=prologus&width=640&theme=light)
```
<img src="./previews/heading-wide-light.svg" alt="Heading Wide Light" />

---

## 3. `/api/badge` — Calligraphic Link Badge

Compact link badge with a rubric-highlighted initial letter, staggered glow animation (`delay`), and side cross sigils. Width auto-expands to fit any label.

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `label` | `GitHub` | Badge text (max 24 chars). |
| `delay` | `0.6` | Animation start offset in seconds (`0.0`–`5.0`). Stagger values so multiple badges glow in sequence! |
| `width` | Auto (`124`–`320`) | Optional explicit SVG width (`80`–`320`). |
| `theme` | `dark` | `dark` or `light`. |

### Patterns &amp; Previews

**Pattern A: Staggered Social Row (`delay=0.3 / 1.2 / 2.1`)**
```html
<p align="center">
  <a href="https://discord.com/"><img src="https://your-app.vercel.app/api/badge?label=Discord&delay=0.3&theme=dark" alt="Discord" /></a>
  <a href="https://x.com/"><img src="https://your-app.vercel.app/api/badge?label=Twitter&delay=1.2&theme=dark" alt="Twitter" /></a>
  <a href="https://example.com/"><img src="https://your-app.vercel.app/api/badge?label=Blog&delay=2.1&theme=dark" alt="Blog" /></a>
</p>
```
<p>
  <img src="./previews/badge-discord-dark.svg" alt="Discord Badge" />
  <img src="./previews/badge-twitter-dark.svg" alt="Twitter Badge" />
  <img src="./previews/badge-blog-dark.svg" alt="Blog Badge" />
</p>

**Pattern B: Auto-Widened Light Badge (`label=Portfolio&theme=light`)**
```markdown
[![Portfolio](https://your-app.vercel.app/api/badge?label=Portfolio&theme=light)](https://example.com)
```
<img src="./previews/badge-portfolio-light.svg" alt="Portfolio Badge Light" />

---

## 4. `/api/divider` — Ornamental Section Divider

Symmetrical fading double ink lines with small diamonds and a pulsing central rubric cross.

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `width` | `800` | SVG width (`300`–`1200`). |
| `theme` | `dark` | `dark` or `light`. |

### Patterns &amp; Previews

**Pattern A: Full-Width Divider (`width=800`)**
```markdown
![Divider](https://your-app.vercel.app/api/divider?width=800&theme=dark)
```
Dark:
<img src="./previews/divider-800-dark.svg" alt="Divider 800 Dark" />

Light:
<img src="./previews/divider-800-light.svg" alt="Divider 800 Light" />

**Pattern B: Narrow Section Break (`width=500&theme=light`)**
```markdown
![Divider Narrow](https://your-app.vercel.app/api/divider?width=500&theme=light)
```
<img src="./previews/divider-500-light.svg" alt="Divider 500 Light" />
