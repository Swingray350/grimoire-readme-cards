<div align="center">

# Scriptorium Writing Cards (4 Customizable Styles)

Write your own profile bio, skills, tools, or project lists in 4 grimoire layouts — auto-sized height, adaptive rules/braces/leaders, and zero `GH_TOKEN` required.

<p>
  <a href="./writing-cards.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-666666?style=for-the-badge" alt="日本語" /></a>
  <a href="./writing-cards.md"><img src="https://img.shields.io/badge/English-a83232?style=for-the-badge" alt="English" /></a>
</p>

[&larr; Back to README](../README.md) · [Deploy Guide](./deploy.md) · [Stats Cards](./stats.md) · [Ornaments &amp; Banner](./ornaments.md)

</div>

---

## Common Rules &amp; Shared Options

All 4 styles (`/api/codex`, `/api/arts`, `/api/grid`, `/api/list`) share these options:

- **Passing rows**: Repeat `item=Left|Right` (or `item=Left::Right`) once per entry.
- **URL spaces &amp; symbols**: Replace spaces in query strings with `+` or `%20` (and `&` inside text with `%26`).
- **Integrated chapter header**: Pass `title=...` (plus optional `num=...` and `subtitle=...`) to include a chapter header at the top; omit `title` to render only the body card.
- **Glow control (`glow`)**: `all` highlights every row, `none` turns off row glow, or specify 0-based indices like `0,2`.

| Parameter | Default | Description |
|---|---|---|
| `item` | Sample data | Repeatable `Left\|Right` entry (`&item=A\|B&item=C\|D`). |
| `num` | `""` | Optional chapter numeral (e.g. `I.`). |
| `title` | `""` | Optional chapter title; enables the top chapter header when non-empty. |
| `subtitle` | `""` | Optional italic subtext under the chapter rule. |
| `glow` | Style preset | Glow target indices: `all`, `none`, or `0,1,4`. |
| `width` | `500` | SVG width (`420`–`800` for `codex`, `460`–`800` for others). |
| `theme` | `dark` | `dark` or `light`. |

*(Tip: `/api/card?style=codex|arts|grid|list&...` also works as an alias.)*

---

## 1. `/api/codex` — Double Vertical Rail Key-Value Table

Ideal for self-introductions, specs, or status blocks. Automatically aligns the middle dot `·` and value column to your longest key, and supports up to 8 rows.

### Extra Parameter
- `quote`: Optional italic motto below a fading dotted separator (when `item` is supplied and `quote` is omitted, no quote line is drawn).

### Patterns &amp; Previews

**Pattern A: Full Chapter Card (`num=I.&title=Codex+of+the+Self` in Dark &amp; Light)**
```markdown
![Codex](https://your-app.vercel.app/api/codex?num=I.&title=Codex+of+the+Self&subtitle=de+scriptore&theme=dark)
```
<table>
  <tr>
    <th>Dark (Sample + Header + Quote)</th>
    <th>Light (Sample + Header + Quote)</th>
  </tr>
  <tr>
    <td><img src="./previews/codex-full-dark.svg" alt="Codex Full Dark" /></td>
    <td><img src="./previews/codex-full-light.svg" alt="Codex Full Light" /></td>
  </tr>
</table>

**Pattern B: Body-Only Card (`item` × 3, `glow=all`) vs Pinned Glow + Quote (`glow=0,2`)**
```markdown
<!-- Body only (no chapter header, no quote, all rows glow) -->
![Codex Body](https://your-app.vercel.app/api/codex?item=Role|Firmware+Wizard&item=Guild|Open+Hardware&item=Base|Tokyo,+JP&glow=all&theme=dark)

<!-- Light theme with custom quote and only rows 0 and 2 glowing -->
![Codex Quote](https://your-app.vercel.app/api/codex?item=Name|Aria+Vance&item=Focus|Compilers+%26+Rust&item=Mood|Brewing+Coffee&quote=Turning+espresso+into+assembly.&glow=0,2&theme=light)
```
<table>
  <tr>
    <th>Body Only + <code>glow=all</code> (Dark)</th>
    <th>Custom Quote + <code>glow=0,2</code> (Light)</th>
  </tr>
  <tr>
    <td><img src="./previews/codex-plain-dark.svg" alt="Codex Plain Dark" /></td>
    <td><img src="./previews/codex-pin-light.svg" alt="Codex Pin Light" /></td>
  </tr>
</table>

---

## 2. `/api/arts` — Rubric Category + Wave + Curly Brace List

Displays rubric-red categories connected via organic wave curves and hand-drawn curly braces `}` to your skills or domains (up to 8 rows). Brace positions adjust automatically to your longest category label.

### Patterns &amp; Previews

**Pattern A: Integrated Chapter II Card (`dark` &amp; `light`)**
```markdown
![Arcane Arts](https://your-app.vercel.app/api/arts?num=II.&title=Arcane+Arts&subtitle=ars+scriptura&theme=dark)
```
<table>
  <tr>
    <th>Dark (Header + 4 Categories)</th>
    <th>Light (Header + 4 Categories)</th>
  </tr>
  <tr>
    <td><img src="./previews/arts-full-dark.svg" alt="Arts Full Dark" /></td>
    <td><img src="./previews/arts-full-light.svg" alt="Arts Full Light" /></td>
  </tr>
</table>

**Pattern B: Custom Tech Stack Body (`glow=none&theme=light`)**
```markdown
![Tech Stack](https://your-app.vercel.app/api/arts?item=Backend|Go,+Python,+SQL&item=Frontend|TypeScript,+React&item=Infra|Docker,+Terraform&glow=none&theme=light)
```
<img src="./previews/arts-quiet-light.svg" alt="Arts Quiet Light" />

---

## 3. `/api/grid` — Cross-Sigil 2-Column / 1-Column Grid

Lists tools, hardware, libraries, or highlights with rubric cross sigils, bold titles, optional italic subtitles, and underlines (up to 10 items).

### Extra Parameter
- `cols`: `2` (default, side-by-side pairs) or `1` (single vertical stack).

### Patterns &amp; Previews

**Pattern A: 2-Column Workshop Card with Header (`dark` &amp; `light`)**
```markdown
![Workshop Grid](https://your-app.vercel.app/api/grid?num=III.&title=Workshop&subtitle=instrumenta&theme=dark)
```
<table>
  <tr>
    <th>Dark (2 Columns + Header)</th>
    <th>Light (2 Columns + Header)</th>
  </tr>
  <tr>
    <td><img src="./previews/grid-full-dark.svg" alt="Grid Full Dark" /></td>
    <td><img src="./previews/grid-full-light.svg" alt="Grid Full Light" /></td>
  </tr>
</table>

**Pattern B: 1-Column List (`cols=1&width=560`) vs Compact Title-Only Grid**
```markdown
<!-- Single column stack -->
![Grid 1 Col](https://your-app.vercel.app/api/grid?cols=1&width=560&item=KiCad+9|PCB+Alchemy+Bench&item=Saleae+Logic|Signal+Divination&item=Neovim|The+Scribe%27s+Quill&theme=dark)

<!-- Compact 2-column with empty subtitles (trailing '|') -->
![Grid Compact](https://your-app.vercel.app/api/grid?cols=2&item=Rust|&item=Python|&item=TypeScript|&item=WebGL|&theme=light)
```
<table>
  <tr>
    <th>1-Column (<code>cols=1&amp;width=560</code>)</th>
    <th>Compact Without Subtitles (Light)</th>
  </tr>
  <tr>
    <td><img src="./previews/grid-single-dark.svg" alt="Grid Single Dark" /></td>
    <td><img src="./previews/grid-compact-light.svg" alt="Grid Compact Light" /></td>
  </tr>
</table>

---

## 4. `/api/list` — Roman-Numeral Dotted Leader Table

Formats ongoing projects, publications, or links like a manuscript table of contents with dotted leaders bridging title and tag (up to 10 rows). Leaders omit themselves gracefully if text fills the row.

### Extra Parameters
- `caption`: Optional right-aligned italic caption (`— text —`).
- `roman`: `true` (default, numbers rows `I.`, `II.`, `III.`, ...) or `false`.

### Patterns &amp; Previews

**Pattern A: Full Table with Chapter Header &amp; Caption (`dark` &amp; `light`)**
```markdown
![Rituals List](https://your-app.vercel.app/api/list?num=IV.&title=Rituals&subtitle=opera+incepta&theme=dark)
```
<table>
  <tr>
    <th>Dark (Header + Caption + Roman)</th>
    <th>Light (Header + Caption + Roman)</th>
  </tr>
  <tr>
    <td><img src="./previews/list-full-dark.svg" alt="List Full Dark" /></td>
    <td><img src="./previews/list-full-light.svg" alt="List Full Light" /></td>
  </tr>
</table>

**Pattern B: Body with Custom Caption vs Plain List (`roman=false`)**
```markdown
<!-- Body only with caption -->
![Current Quests](https://your-app.vercel.app/api/list?caption=current+quests&item=Grimoire+API|Python+Serverless&item=Synth+Firmware|RP2040+C%2B%2B&item=Split+Keyboard|QMK+%26+KiCad&theme=dark)

<!-- Plain list without Roman numerals or caption -->
![Plain List](https://your-app.vercel.app/api/list?roman=false&item=Micro-OS+Kernel|Rust+no_std&item=Shader+Toybox|GLSL+ES+3.0&theme=light)
```
<table>
  <tr>
    <th>Custom Caption (Dark)</th>
    <th>No Numerals (<code>roman=false</code>, Light)</th>
  </tr>
  <tr>
    <td><img src="./previews/list-body-dark.svg" alt="List Body Dark" /></td>
    <td><img src="./previews/list-plain-light.svg" alt="List Plain Light" /></td>
  </tr>
</table>

---

## Combining Styles (Section III Composite Example)

Because you can omit `title` on the second card, you can stack `/api/grid` (with a chapter header) right above `/api/list` (body only) to recreate a multi-part grimoire chapter:

```markdown
![Workshop Grid](https://your-app.vercel.app/api/grid?num=III.&title=Workshop&subtitle=instrumenta&theme=dark)
![Quests List](https://your-app.vercel.app/api/list?caption=current+quests&item=Grimoire+API|Python+Serverless&item=Synth+Firmware|RP2040+C%2B%2B&item=Split+Keyboard|QMK+%26+KiCad&theme=dark)
```

<img src="./previews/grid-full-dark.svg" alt="Composite Top Grid" />
<br />
<img src="./previews/list-body-dark.svg" alt="Composite Bottom List" />
