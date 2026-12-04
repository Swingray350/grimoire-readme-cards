<div align="center">

# バナー・見出し・バッジ・区切り線（全 4 種）

日替わり星座・月相・太陽バナー、章見出し、リンクバッジ、区切り線の 4 エンドポイントです。いずれも `GH_TOKEN` 不要で動作します。

<p>
  <a href="./ornaments.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-a83232?style=for-the-badge" alt="日本語" /></a>
  <a href="./ornaments.md"><img src="https://img.shields.io/badge/English-666666?style=for-the-badge" alt="English" /></a>
</p>

[&larr; README トップへ戻る](../README.ja.md) · [Deploy 詳細ガイド](./deploy.ja.md) · [GitHub 統計 5 種](./stats.ja.md) · [自由記述カード 4 様式](./writing-cards.ja.md)

</div>

---

## 1. `/api/banner` — 12 星座＆月相 / 太陽の魔法陣バナー

左側に「今日の日付の黄道 12 星座」、右側に「月相（`moon`）」または「太陽高度アストロラーベ（`sun`）」を描くバナーです。

> [!TIP]
> **毎日自動で更新されます：**
> **`date` パラメータを省略して使えば、サーバーが毎日「今日の日付」を自動計算し、星座・月相・満月までの夜数・太陽高度・二至二分カウントダウンが日替わりで自動更新されます**（キャッシュ最大 1 時間）。`date=YYYY-MM-DD` は、自分の誕生日などで天体をずっと固定表示したい場合だけ指定してください。

### パラメータ

| パラメータ | 既定値 | 省略時の動作・説明 |
|---|---|---|
| `title` | `Grimoire Codex` | 中央のタイトル（最大 28 文字。文字数に応じて自動で縮小し魔法陣と重ならないよう調整します）。 |
| `subtitle` | `Digital art, unique artifacts & creations` | 上部の朱色順次発光テキスト（最大 54 文字）。`subtitle=`（空）で非表示。 |
| `footer` | `Scriptum in Astris · GitHub Profile` | 下部の斜体サブテキスト（最大 64 文字）。`footer=`（空）で非表示。 |
| `theme` | `dark` | `dark` または `light`。 |
| `sigil` | `auto` | 右魔法陣の種類：`auto`（`dark`=月相 / `light`=太陽）、`moon`、`sun`。 |
| `tz` | `0` | UTC からの時差（`-12`〜`14`。**日本時間は `tz=9`**）。`date` 省略時に「今日」を判定する基準になります。 |
| `lat` | `35.6762` | 太陽魔法陣（`sun`）の南中高度・日照弧を計算する緯度（`-65`〜`65`、既定は東京）。 |
| `date` | 今日の自動日付 | **通常は省略してください（毎日自動更新）。** 特定日で固定したい場合のみ `YYYY-MM-DD` を指定します。 |

### 記述パターンと実物プレビュー

**パターン A：毎日自動更新バナー（`auto`＝ダークは月相、ライトは太陽）**
```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/banner?title=Grimoire+Codex&tz=9&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/banner?title=Grimoire+Codex&tz=9&theme=light" />
  <img alt="Grimoire Banner" src="https://your-app.vercel.app/api/banner?title=Grimoire+Codex&tz=9&theme=dark" />
</picture>
```
Dark（`theme=dark`・月相魔法陣）：
<img src="./previews/banner-auto-dark.svg" alt="Banner Auto Dark" />

Light（`theme=light`・太陽魔法陣）：
<img src="./previews/banner-auto-light.svg" alt="Banner Auto Light" />

**パターン B：ダーク背景で太陽魔法陣を表示（`sigil=sun`・夏至固定例）**
```markdown
![Solar Observatory](https://your-app.vercel.app/api/banner?title=Solar+Observatory&sigil=sun&lat=35.6762&tz=9&date=2026-06-21&theme=dark)
```
<img src="./previews/banner-sun-dark.svg" alt="Banner Sun Dark" />

**パターン C：上下サブテキスト非表示＋満月日付固定（`subtitle=&footer=&date=2026-12-24`）**
```markdown
![Full Moon Edition](https://your-app.vercel.app/api/banner?title=Full+Moon+Edition&subtitle=&footer=&date=2026-12-24&tz=9&theme=dark)
```
<img src="./previews/banner-minimal-dark.svg" alt="Banner Minimal Dark" />

---

## 2. `/api/heading` — 章見出し

単体で使える章見出し SVG です。朱クロス・ローマ数字・順次発光タイトル・フェード罫線・斜体副題を描画します。

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `num` | `I.` | 左端の朱色章番号（最大 8 文字）。`num=`（空）で番号なしにできます。 |
| `title` | `Chronicles` | 順次発光する章タイトル（最大 40 文字）。 |
| `subtitle` | `tabulae observationum` | 罫線下の斜体サブタイトル（最大 60 文字）。`subtitle=`（空）で非表示。 |
| `width` | 自動（`500`〜`900`） | 横幅（`320`〜`900`）。省略時は文字幅に合わせて自動決定します。 |
| `theme` | `dark` | `dark` または `light`。 |

### 記述パターンと実物プレビュー

**パターン A：標準の章見出し（`dark` / `light`）**
```markdown
![Chapter IV](https://your-app.vercel.app/api/heading?num=IV.&title=Chronicles&subtitle=tabulae+observationum&theme=dark)
```
Dark：
<img src="./previews/heading-full-dark.svg" alt="Heading Full Dark" />

Light：
<img src="./previews/heading-full-light.svg" alt="Heading Full Light" />

**パターン B：番号なし・副題なしのシンプル見出し（`num=&subtitle=`）**
```markdown
![About Me](https://your-app.vercel.app/api/heading?num=&title=About+Me&subtitle=&theme=dark)
```
<img src="./previews/heading-simple-dark.svg" alt="Heading Simple Dark" />

**パターン C：横幅指定・ライト版（`width=640&theme=light`）**
```markdown
![Introduction](https://your-app.vercel.app/api/heading?num=I.&title=Introduction&subtitle=prologus&width=640&theme=light)
```
<img src="./previews/heading-wide-light.svg" alt="Heading Wide Light" />

---

## 3. `/api/badge` — リンクバッジ

頭文字を朱インク太字で際立たせ、文字数に応じて横幅を自動調整するリンクバッジです。`delay` を変えて複数並べると順番に光ります。

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `label` | `GitHub` | バッジに表示する文字（最大 24 文字）。 |
| `delay` | `0.6` | 光り始めるタイミングの遅延秒数（`0.0`〜`5.0`）。 |
| `width` | 自動（`124`〜`320`） | 明示的な横幅指定（`80`〜`320`）。省略時は文字幅に自動フィットします。 |
| `theme` | `dark` | `dark` または `light`。 |

### 記述パターンと実物プレビュー

**パターン A：時間差リレーで横に並べる（`delay=0.3 / 1.2 / 2.1`）**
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

**パターン B：長めラベルの自動幅調整（`label=Portfolio&theme=light`）**
```markdown
[![Portfolio](https://your-app.vercel.app/api/badge?label=Portfolio&theme=light)](https://example.com)
```
<img src="./previews/badge-portfolio-light.svg" alt="Portfolio Badge Light" />

---

## 4. `/api/divider` — 装飾区切り線

左右にフェードするインク罫線と、5.6 秒周期で脈動する中央朱クロスを描きます。

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `width` | `800` | SVG の横幅（`300`〜`1200`）。 |
| `theme` | `dark` | `dark` または `light`。 |

### 記述パターンと実物プレビュー

**パターン A：標準 800px 区切り線（`dark` / `light`）**
```markdown
![Divider](https://your-app.vercel.app/api/divider?width=800&theme=dark)
```
Dark：
<img src="./previews/divider-800-dark.svg" alt="Divider 800 Dark" />

Light：
<img src="./previews/divider-800-light.svg" alt="Divider 800 Light" />

**パターン B：コンパクト 500px 区切り線（`width=500&theme=light`）**
```markdown
![Divider Narrow](https://your-app.vercel.app/api/divider?width=500&theme=light)
```
<img src="./previews/divider-500-light.svg" alt="Divider 500 Light" />
