<div align="center">

# GitHub 統計カード（全 5 種）

GitHub のリアルタイム統計を魔導書スタイルで描画する 5 つのエンドポイントです。パラメータの省略時動作、複数パターンの記述例、実物 SVG プレビューをまとめて掲載しています。

<p>
  <a href="./stats.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-a83232?style=for-the-badge" alt="日本語" /></a>
  <a href="./stats.md"><img src="https://img.shields.io/badge/English-666666?style=for-the-badge" alt="English" /></a>
</p>

[&larr; README トップへ戻る](../README.ja.md) · [Deploy 詳細ガイド](./deploy.ja.md) · [バナー・装飾 4 種](./ornaments.ja.md) · [自由記述カード 4 様式](./writing-cards.ja.md)

</div>

> [!NOTE]
> `https://your-app.vercel.app` はあなたの Vercel 本番 URL に、`YOUR_USERNAME` は自分の GitHub ID に置き換えてください。末尾に `&demo=true` を付けると `GH_TOKEN` なしでもサンプルデータで即プレビューできます。

---

## 1. `/api/stats` — 五芒星魔力展開陣 &amp; 封蝋ランク印章

5 指標（Commits / PRs / Stars / Issues / Contrib）の結界五芒星と、達成度に応じた封蝋ランク（`C` 〜 `S+`）を描画します。

### パラメータ

| パラメータ | 必須/任意 | 既定値 | 省略時の動作・説明 |
|---|---|---|---|
| `username` | 必須 | — | 取得対象の GitHub ユーザー名（`demo=true` 時のみ省略可、既定 `grimoire`）。 |
| `theme` | 任意 | `dark` | `dark`（夜の魔導書）または `light`（昼の羊皮紙）。 |
| `title` | 任意 | `GitHub Stats` | 左上の見出し文字列（最大 28 文字）。 |
| `demo` | 任意 | `false` | `true` にすると API を呼ばずサンプル統計で描画します。 |

### 記述パターンと実物プレビュー

**パターン A：基本のダーク／ライト（`<picture>` で自動切替）**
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

**パターン B：カスタムタイトル＋デモ表示**
```markdown
![Arcane Record](https://your-app.vercel.app/api/stats?username=grimoire&title=Arcane+Record&theme=light&demo=true)
```
<img src="./previews/stats-custom-light.svg" alt="Stats Custom Title Light" />

---

## 2. `/api/langs` — 天体軌道図（オーラリー）使用言語

各言語の割合を 360° に厳密対応する軌道弧として描き、惑星と凡例リストを配置します。

### パラメータ

| パラメータ | 必須/任意 | 既定値 | 省略時の動作・説明 |
|---|---|---|---|
| `username` | 必須 | — | 取得対象の GitHub ユーザー名。 |
| `theme` | 任意 | `dark` | `dark` または `light`。 |
| `title` | 任意 | `Top Languages` | 左上の見出し文字列（最大 28 文字）。 |
| `langs_count` | 任意 | `5` | 個別表示する上位言語数（`1`〜`5`）。残りは `Other` に集約されます。 |
| `exclude` | 任意 | `""` | 除外したい言語名をカンマ区切りで指定（大文字小文字無視、例：`HTML,CSS`）。省略時はすべての言語を集計します。 |
| `demo` | 任意 | `false` | `true` でサンプル言語統計を使用します。 |

### 記述パターンと実物プレビュー

**パターン A：標準 5 軌道オーラリー（`dark` / `light`）**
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

**パターン B：除外・件数絞り込み（`langs_count=3&exclude=HTML,Rust`）とタイトル変更**
```markdown
<!-- HTML と Rust を除外し、上位 3 言語 + Other を表示 -->
![Langs Filtered](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&langs_count=3&exclude=HTML,Rust&theme=dark)

<!-- ライトテーマ＋タイトル変更 -->
![Grimoire Tongues](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&title=Grimoire+Tongues&theme=light)
```
<table>
  <tr>
    <th>絞り込み (<code>langs_count=3&amp;exclude=HTML,Rust</code>)</th>
    <th>タイトル変更 (<code>title=Grimoire+Tongues&amp;theme=light</code>)</th>
  </tr>
  <tr>
    <td><img src="./previews/langs-filtered-dark.svg" alt="Langs Filtered Dark" /></td>
    <td><img src="./previews/langs-custom-light.svg" alt="Langs Custom Light" /></td>
  </tr>
</table>

---

## 3. `/api/streak` — 12 連月相 / 日輪の連続記録

現在の連続記録と自己ベストを比較表示します。`dark` では**三日月〜満月の 12 連月相**、`light` では**12 連太陽紋章**が左から順に点灯します。

### パラメータ

| パラメータ | 必須/任意 | 既定値 | 省略時の動作・説明 |
|---|---|---|---|
| `username` | 必須 | — | 取得対象の GitHub ユーザー名。 |
| `theme` | 任意 | `dark` | `dark` で 12 連月相、`light` で 12 連太陽を描画します。 |
| `title` | 任意 | `GitHub Streak` | 左上の見出し文字列（最大 24 文字）。 |
| `demo` | 任意 | `false` | `true` でサンプル連続記録（`New Record` 状態）を表示します。 |

### 記述パターンと実物プレビュー

```markdown
![GitHub Streak Dark](https://your-app.vercel.app/api/streak?username=YOUR_USERNAME&theme=dark)
![GitHub Streak Light](https://your-app.vercel.app/api/streak?username=YOUR_USERNAME&theme=light)
```
<table>
  <tr>
    <th>Dark — 12 連月相（記録更新中）</th>
    <th>Light — 12 連太陽（継続中サンプル）</th>
  </tr>
  <tr>
    <td><img src="./previews/streak-dark.svg" alt="Streak Dark Moon Phases" /></td>
    <td><img src="./previews/streak-active-light.svg" alt="Streak Light Sun Emblems" /></td>
  </tr>
</table>

---

## 4. `/api/daily` — 日別コントリビューション星座グラフ

直近 30〜90 日間の日々の活動を夜空の星としてプロットし、光る星座線で結びます。最大ピーク日には二重八芒星が輝きます。

### パラメータ

| パラメータ | 必須/任意 | 既定値 | 省略時の動作・説明 |
|---|---|---|---|
| `username` | 必須 | — | 取得対象の GitHub ユーザー名。 |
| `theme` | 任意 | `dark` | `dark` または `light`。 |
| `days` | 任意 | `60` | 表示日数（`30`〜`90`）。省略時は直近 60 日間（`Last 60 Days`）を表示します。 |
| `title` | 任意 | `Daily Contributions` | 左上の見出し文字列（最大 36 文字）。 |
| `demo` | 任意 | `false` | `true` でサンプル波形を表示します。 |

### 記述パターンと実物プレビュー

**パターン A：標準 60 日表示（`dark`）**
```markdown
![Daily Contributions](https://your-app.vercel.app/api/daily?username=YOUR_USERNAME&theme=dark)
```
<img src="./previews/daily-60-dark.svg" alt="Daily 60 Days Dark" />

**パターン B：90 日へ期間拡張＋カスタム見出し（`light`）**
```markdown
![90-Day Log](https://your-app.vercel.app/api/daily?username=YOUR_USERNAME&days=90&title=90-Day+Astral+Log&theme=light)
```
<img src="./previews/daily-90-light.svg" alt="Daily 90 Days Light" />

---

## 5. `/api/total` — 累積コントリビューション彗星軌道

アカウント作成から現在までの累計コントリビューション推移を単調ベジェ曲線で描き、北極星（次の目標値）へ向かって昇る彗星として可視化します。

### パラメータ

| パラメータ | 必須/任意 | 既定値 | 省略時の動作・説明 |
|---|---|---|---|
| `username` | 必須 | — | 取得対象の GitHub ユーザー名。 |
| `theme` | 任意 | `dark` | `dark` または `light`。 |
| `goal` | 任意 | 自動算出 | 任意の目標整数（現在累計より大きい値のみ有効）。省略時は初回 `100`、以降 `500` 刻みで自動決定します。 |
| `title` | 任意 | `Total Contributions` | 左上の見出し文字列（最大 24 文字）。 |
| `demo` | 任意 | `false` | `true` でサンプル累計データ（428 件）を表示します。 |

### 記述パターンと実物プレビュー

**パターン A：目標値自動算出（`dark` / `light`）**
```markdown
![Total Dark](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&theme=dark)
![Total Light](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&theme=light)
```
<table>
  <tr>
    <th>Dark（目標自動算出）</th>
    <th>Light（目標自動算出）</th>
  </tr>
  <tr>
    <td><img src="./previews/total-auto-dark.svg" alt="Total Auto Dark" /></td>
    <td><img src="./previews/total-auto-light.svg" alt="Total Auto Light" /></td>
  </tr>
</table>

**パターン B：目標値を固定指定（`goal=1000&theme=light`）**
```markdown
![Total Goal 1000](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&goal=1000&theme=light)
```
<img src="./previews/total-goal-light.svg" alt="Total Custom Goal 1000 Light" />
