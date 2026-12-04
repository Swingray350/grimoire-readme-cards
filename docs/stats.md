<div align="center">

# GitHub Statistics Cards (5 Endpoints)

Live GitHub metrics rendered in grimoire aesthetics — complete with parameter details, omit-behavior notes, copy-ready patterns, and real SVG previews.

<p>
  <a href="./stats.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-666666?style=for-the-badge" alt="日本語" /></a>
  <a href="./stats.md"><img src="https://img.shields.io/badge/English-a83232?style=for-the-badge" alt="English" /></a>
</p>

[&larr; Back to README](../README.md) · [Deploy Guide](./deploy.md) · [Ornaments &amp; Banner](./ornaments.md) · [Writing Cards](./writing-cards.md)

</div>

> [!NOTE]
> Replace `https://your-app.vercel.app` and `YOUR_USERNAME` with your Vercel domain and GitHub handle. Add `&demo=true` at any time to preview with sample data without `GH_TOKEN`.

---

## 1. `/api/stats` — Pentagram &amp; Wax Seal Rank

Displays a 5-axis arcane pentagram (Commits, PRs, Stars, Issues, Contrib) alongside a wax-seal rank badge (`C` through `S+`).

### Parameters

| Parameter | Required | Default | Omit behavior / Description |
|---|---|---|---|
| `username` | Required | — | Target GitHub handle (ignored when `demo=true`, defaults to `grimoire`). |
| `theme` | Optional | `dark` | `dark` (night manuscript) or `light` (daylight parchment). |
| `title` | Optional | `GitHub Stats` | Custom heading at top-left (max 28 chars). |
| `demo` | Optional | `false` | Set `true` to render built-in sample data without calling GitHub API. |

### Patterns &amp; Previews

**Pattern A: Basic Dark &amp; Light (`<picture>` auto-switching)**
```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=light" />
  <img alt="GitHub Stats" src="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
</picture>
```
<table>
  <tr>
    <th>Dark (<code>theme=dark</code>)</th>
    <th>Light (<code>theme=light</code>)</th>
  </tr>
  <tr>
    <td><img src="./previews/stats-basic-dark.svg" alt="Stats Basic Dark" /></td>
    <td><img src="./previews/stats-basic-light.svg" alt="Stats Basic Light" /></td>
  </tr>
</table>

**Pattern B: Custom Title &amp; Demo Mode**
```markdown
![Arcane Record](https://your-app.vercel.app/api/stats?username=grimoire&title=Arcane+Record&theme=light&demo=true)
```
<img src="./previews/stats-custom-light.svg" alt="Stats Custom Title Light" />

---

## 2. `/api/langs` — Celestial Orrery Language Share

Draws proportional orbital arcs (exact 360-degree share without minimum clamping) and a starry legend list.

### Parameters

| Parameter | Required | Default | Omit behavior / Description |
|---|---|---|---|
| `username` | Required | — | Target GitHub handle. |
| `theme` | Optional | `dark` | `dark` or `light`. |
| `title` | Optional | `Top Languages` | Custom heading at top-left (max 28 chars). |
| `langs_count` | Optional | `5` | Number of top languages (`1`–`5`) before grouping remaining bytes into `Other`. |
| `exclude` | Optional | `""` | Comma-separated languages to omit case-insensitively (e.g. `HTML,CSS`). When omitted, all owned non-fork repo languages are included. |
| `demo` | Optional | `false` | Set `true` for sample language data. |

### Patterns &amp; Previews

**Pattern A: Standard 5-Orbit Orrery (`theme=dark` / `theme=light`)**
```markdown
![Top Languages](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&theme=dark)
```
<table>
  <tr>
    <th>Dark (<code>theme=dark</code>)</th>
    <th>Light (<code>theme=light</code>)</th>
  </tr>
  <tr>
    <td><img src="./previews/langs-basic-dark.svg" alt="Langs Basic Dark" /></td>
    <td><img src="./previews/langs-basic-light.svg" alt="Langs Basic Light" /></td>
  </tr>
</table>

**Pattern B: Filtered &amp; Compact (`langs_count=3&exclude=HTML,Rust`) vs Custom Title**
```markdown
<!-- Show top 3 excluding HTML & Rust -->
![Langs Filtered](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&langs_count=3&exclude=HTML,Rust&theme=dark)

<!-- Custom heading on light theme -->
![Grimoire Tongues](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&title=Grimoire+Tongues&theme=light)
```
<table>
  <tr>
    <th>Filtered (<code>langs_count=3&amp;exclude=HTML,Rust</code>)</th>
    <th>Custom Title (<code>title=Grimoire+Tongues&amp;theme=light</code>)</th>
  </tr>
  <tr>
    <td><img src="./previews/langs-filtered-dark.svg" alt="Langs Filtered Dark" /></td>
    <td><img src="./previews/langs-custom-light.svg" alt="Langs Custom Light" /></td>
  </tr>
</table>

---

## 3. `/api/streak` — 12-Phase Lunar / Solar Streak Calendar

Tracks current and longest contribution streaks with synchronized sequential glow: **12 waxing moon phases** in `dark` mode, and **12 solar emblems** in `light` mode.

### Parameters

| Parameter | Required | Default | Omit behavior / Description |
|---|---|---|---|
| `username` | Required | — | Target GitHub handle. |
| `theme` | Optional | `dark` | `dark` renders 12 moon phases; `light` renders 12 sun emblems. |
| `title` | Optional | `GitHub Streak` | Custom heading at top-left (max 24 chars). |
| `demo` | Optional | `false` | Set `true` for sample streak data (`New Record` state). |

### Patterns &amp; Previews

```markdown
![GitHub Streak Dark](https://your-app.vercel.app/api/streak?username=YOUR_USERNAME&theme=dark)
![GitHub Streak Light](https://your-app.vercel.app/api/streak?username=YOUR_USERNAME&theme=light)
```
<table>
  <tr>
    <th>Dark — 12 Moon Phases (New Record)</th>
    <th>Light — 12 Sun Emblems (Active Streak)</th>
  </tr>
  <tr>
    <td><img src="./previews/streak-dark.svg" alt="Streak Dark Moon Phases" /></td>
    <td><img src="./previews/streak-active-light.svg" alt="Streak Light Sun Emblems" /></td>
  </tr>
</table>

---

## 4. `/api/daily` — Astral Chronicle Daily Contributions

Plots daily contribution counts over the last 30–90 days as stars connected by a glowing constellation line, crowning the peak day with a pulsing double eight-point star.

### Parameters

| Parameter | Required | Default | Omit behavior / Description |
|---|---|---|---|
| `username` | Required | — | Target GitHub handle. |
| `theme` | Optional | `dark` | `dark` or `light`. |
| `days` | Optional | `60` | Lookback span in days (`30`–`90`). Defaults to `60` (`Last 60 Days`). |
| `title` | Optional | `Daily Contributions` | Custom heading at top-left (max 36 chars). |
| `demo` | Optional | `false` | Set `true` for sample contribution wave. |

### Patterns &amp; Previews

**Pattern A: Default 60-Day Span (`dark`)**
```markdown
![Daily Contributions](https://your-app.vercel.app/api/daily?username=YOUR_USERNAME&theme=dark)
```
<img src="./previews/daily-60-dark.svg" alt="Daily 60 Days Dark" />

**Pattern B: Extended 90-Day Span &amp; Custom Title (`light`)**
```markdown
![90-Day Log](https://your-app.vercel.app/api/daily?username=YOUR_USERNAME&days=90&title=90-Day+Astral+Log&theme=light)
```
<img src="./previews/daily-90-light.svg" alt="Daily 90 Days Light" />

---

## 5. `/api/total` — Astral Ascent Cumulative Contributions

Charts cumulative contributions across your entire GitHub history as a smooth monotone Bezier comet ascending toward the next Polaris milestone (`100`, then every `500` unless overridden).

### Parameters

| Parameter | Required | Default | Omit behavior / Description |
|---|---|---|---|
| `username` | Required | — | Target GitHub handle. |
| `theme` | Optional | `dark` | `dark` or `light`. |
| `goal` | Optional | Auto | Custom positive integer target (must exceed current total to take effect). When omitted, auto-selects `100` then multiples of `500`. |
| `title` | Optional | `Total Contributions` | Custom heading at top-left (max 24 chars). |
| `demo` | Optional | `false` | Set `true` for sample cumulative series (428 total). |

### Patterns &amp; Previews

**Pattern A: Automatic Goal (`theme=dark` vs `theme=light`)**
```markdown
![Total Dark](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&theme=dark)
![Total Light](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&theme=light)
```
<table>
  <tr>
    <th>Dark (Auto Goal)</th>
    <th>Light (Auto Goal)</th>
  </tr>
  <tr>
    <td><img src="./previews/total-auto-dark.svg" alt="Total Auto Dark" /></td>
    <td><img src="./previews/total-auto-light.svg" alt="Total Auto Light" /></td>
  </tr>
</table>

**Pattern B: Custom Milestone (`goal=1000&theme=light`)**
```markdown
![Total Goal 1000](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&goal=1000&theme=light)
```
<img src="./previews/total-goal-light.svg" alt="Total Custom Goal 1000 Light" />
