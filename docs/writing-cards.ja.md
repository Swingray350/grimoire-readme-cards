<div align="center">

# 自由記述カード（全 4 様式）

自己紹介・スキルセット・使用ツール・制作物リストなどを魔導書の 4 様式で自由に書き換えて使えるカード群です。行数に応じた高さ調整・罫線・中括弧・点線リーダーは自動計算され、`GH_TOKEN` 不要で動作します。

<p>
  <a href="./writing-cards.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-a83232?style=for-the-badge" alt="日本語" /></a>
  <a href="./writing-cards.md"><img src="https://img.shields.io/badge/English-666666?style=for-the-badge" alt="English" /></a>
</p>

[&larr; README トップへ戻る](../README.ja.md) · [Deploy 詳細ガイド](./deploy.ja.md) · [GitHub 統計 5 種](./stats.ja.md) · [バナー・装飾 4 種](./ornaments.ja.md)

</div>

---

## 共通ルールと共通オプション

4 種類（`/api/codex`, `/api/arts`, `/api/grid`, `/api/list`）すべてで以下の仕組みが共通しています。

- **行の指定方法**：1 行につき `item=左の文字列|右の文字列`（または `::` 区切り）を繰り返して並べます。
- **URL 内の記号**：半角スペースは `+` または `%20`、`&` を文字として出したいときは `%26`、`+` 文字自体は `%2B` にします。
- **章見出しの一体化**：`title=...`（任意で `num=...`、`subtitle=...`）を付けると上部に章見出しが付き、`title` を省略すると本文パーツだけを描画します。
- **発光行の指定（`glow`）**：`all` で全行発光、`none` で発光なし、`0,2` のように 0 始まりの番号で特定行だけ光らせることもできます。

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `item` | サンプル行 | 複数回指定できる `Left\|Right` データ（`&item=A\|B&item=C\|D`）。 |
| `num` | `""` | 章番号（例：`I.`）。`title` と併用します。 |
| `title` | `""` | 章タイトル。指定すると見出しヘッダーが上部に付きます。 |
| `subtitle` | `""` | 見出し下の斜体副題。 |
| `glow` | 様式別既定 | 光らせる行番号（0 始まり）：`all` / `none` / `0,1,4`。 |
| `width` | `500` | SVG 横幅（`codex` は `420`〜`800`、それ以外は `460`〜`800`）。 |
| `theme` | `dark` | `dark` または `light`。 |

（※別名として `/api/card?style=codex|arts|grid|list&...` も利用できます）

---

## 1. `/api/codex` — 左二重縦線 Key-Value 表＋引用カード

プロフィール概要・肩書き・ステータス等の記述に最適です。最も長い Key に合わせて中点 `·` と値の位置を自動揃えします（最大 8 行）。

### 専用パラメータ
- `quote`：下部の点線区切り下に表示する斜体引用文（`item` を指定して `quote` を省略した場合は引用行なしになります）。

### 記述パターンと実物プレビュー

**パターン A：章見出し付きサンプル構成（`num=I.&title=Codex+of+the+Self`・Dark / Light）**
```markdown
![Codex](https://your-app.vercel.app/api/codex?num=I.&title=Codex+of+the+Self&subtitle=de+scriptore&theme=dark)
```
<table>
  <tr>
    <th>Dark（見出し＋サンプル5行＋引用）</th>
    <th>Light（見出し＋サンプル5行＋引用）</th>
  </tr>
  <tr>
    <td><img src="./previews/codex-full-dark.svg" alt="Codex Full Dark" /></td>
    <td><img src="./previews/codex-full-light.svg" alt="Codex Full Light" /></td>
  </tr>
</table>

**パターン B：見出しなし・全行発光（`glow=all`）と、指定行発光＋カスタム引用（`glow=0,2`）**
```markdown
<!-- 本文のみ・3行カスタム・全行リレー発光 -->
![Codex Body](https://your-app.vercel.app/api/codex?item=Role|Firmware+Wizard&item=Guild|Open+Hardware&item=Base|Tokyo,+JP&glow=all&theme=dark)

<!-- ライト版・0番目と2番目だけ発光・カスタム引用文付き -->
![Codex Quote](https://your-app.vercel.app/api/codex?item=Name|Aria+Vance&item=Focus|Compilers+%26+Rust&item=Mood|Brewing+Coffee&quote=Turning+espresso+into+assembly.&glow=0,2&theme=light)
```
<table>
  <tr>
    <th>本文のみ＋全行発光 (Dark)</th>
    <th>カスタム引用＋<code>glow=0,2</code> (Light)</th>
  </tr>
  <tr>
    <td><img src="./previews/codex-plain-dark.svg" alt="Codex Plain Dark" /></td>
    <td><img src="./previews/codex-pin-light.svg" alt="Codex Pin Light" /></td>
  </tr>
</table>

---

## 2. `/api/arts` — 朱インク見出し＋波線＋中括弧リスト

スキル分類や技術スタックを、朱インク見出し・波線・中括弧 `}` で結んで表現します（最大 8 行）。左側の見出し長に応じて中括弧の X 位置も自動調整されます。

### 記述パターンと実物プレビュー

**パターン A：章見出し付きスキルカード（Dark / Light）**
```markdown
![Arcane Arts](https://your-app.vercel.app/api/arts?num=II.&title=Arcane+Arts&subtitle=ars+scriptura&theme=dark)
```
<table>
  <tr>
    <th>Dark（見出し＋4系統）</th>
    <th>Light（見出し＋4系統）</th>
  </tr>
  <tr>
    <td><img src="./previews/arts-full-dark.svg" alt="Arts Full Dark" /></td>
    <td><img src="./previews/arts-full-light.svg" alt="Arts Full Light" /></td>
  </tr>
</table>

**パターン B：技術スタック 3 行カスタム＋発光オフ（`glow=none&theme=light`）**
```markdown
![Tech Stack](https://your-app.vercel.app/api/arts?item=Backend|Go,+Python,+SQL&item=Frontend|TypeScript,+React&item=Infra|Docker,+Terraform&glow=none&theme=light)
```
<img src="./previews/arts-quiet-light.svg" alt="Arts Quiet Light" />

---

## 3. `/api/grid` — クロス印章付き 2 列 / 1 列グリッドカード

使用ツール・機材・お気に入りライブラリなどをクロス印章＋太字＋斜体説明＋細下線で整理します（最大 10 件）。

### 専用パラメータ
- `cols`：`2`（既定・2 列グリッド）または `1`（縦 1 列）。

### 記述パターンと実物プレビュー

**パターン A：見出し付き 2 列グリッド（Dark / Light）**
```markdown
![Workshop Grid](https://your-app.vercel.app/api/grid?num=III.&title=Workshop&subtitle=instrumenta&theme=dark)
```
<table>
  <tr>
    <th>Dark（見出し＋2列4件）</th>
    <th>Light（見出し＋2列4件）</th>
  </tr>
  <tr>
    <td><img src="./previews/grid-full-dark.svg" alt="Grid Full Dark" /></td>
    <td><img src="./previews/grid-full-light.svg" alt="Grid Full Light" /></td>
  </tr>
</table>

**パターン B：1 列構成（`cols=1&width=560`）と補足なしコンパクト 2 列（Light）**
```markdown
<!-- 1列構成で長めの説明をゆったり表示 -->
![Grid 1 Col](https://your-app.vercel.app/api/grid?cols=1&width=560&item=KiCad+9|PCB+Alchemy+Bench&item=Saleae+Logic|Signal+Divination&item=Neovim|The+Scribe%27s+Quill&theme=dark)

<!-- 末尾に「|」だけを付けて補足なし2列をコンパクト表示 -->
![Grid Compact](https://your-app.vercel.app/api/grid?cols=2&item=Rust|&item=Python|&item=TypeScript|&item=WebGL|&theme=light)
```
<table>
  <tr>
    <th>1 列表示 (<code>cols=1&amp;width=560</code>)</th>
    <th>補足なしコンパクト 2 列 (Light)</th>
  </tr>
  <tr>
    <td><img src="./previews/grid-single-dark.svg" alt="Grid Single Dark" /></td>
    <td><img src="./previews/grid-compact-light.svg" alt="Grid Compact Light" /></td>
  </tr>
</table>

---

## 4. `/api/list` — ローマ数字＋点線リーダー目次カード

進行中のプロジェクト・公開記事・制作実績などを、写本の目次風にローマ数字＋点線リーダー＋右端タグでまとめます（最大 10 行）。文字が長い行は点線が重ならないよう自動で調整されます。

### 専用パラメータ
- `caption`：右寄せの斜体小見出し（`— テキスト —` 形式で表示）。
- `roman`：`true`（既定・`I.`, `II.`, `III.`... を自動採番）または `false`。

### 記述パターンと実物プレビュー

**パターン A：見出し＋小見出し＋ローマ数字目次（Dark / Light）**
```markdown
![Rituals List](https://your-app.vercel.app/api/list?num=IV.&title=Rituals&subtitle=opera+incepta&theme=dark)
```
<table>
  <tr>
    <th>Dark（見出し＋小見出し＋3行）</th>
    <th>Light（見出し＋小見出し＋3行）</th>
  </tr>
  <tr>
    <td><img src="./previews/list-full-dark.svg" alt="List Full Dark" /></td>
    <td><img src="./previews/list-full-light.svg" alt="List Full Light" /></td>
  </tr>
</table>

**パターン B：本文＋小見出しのみ vs ローマ数字なしリスト（`roman=false`）**
```markdown
<!-- 見出しなし＋右小見出しあり -->
![Current Quests](https://your-app.vercel.app/api/list?caption=current+quests&item=Grimoire+API|Python+Serverless&item=Synth+Firmware|RP2040+C%2B%2B&item=Split+Keyboard|QMK+%26+KiCad&theme=dark)

<!-- ローマ数字・小見出しなし（Light） -->
![Plain List](https://your-app.vercel.app/api/list?roman=false&item=Micro-OS+Kernel|Rust+no_std&item=Shader+Toybox|GLSL+ES+3.0&theme=light)
```
<table>
  <tr>
    <th>カスタム小見出し付き (Dark)</th>
    <th>番号なし (<code>roman=false</code>, Light)</th>
  </tr>
  <tr>
    <td><img src="./previews/list-body-dark.svg" alt="List Body Dark" /></td>
    <td><img src="./previews/list-plain-light.svg" alt="List Plain Light" /></td>
  </tr>
</table>

---

## 応用例：2 様式を縦に連結する（第 III 章スタイル）

上のカード（`/api/grid`）にだけ章見出し `title=...` を付け、すぐ下に配置する `/api/list` の `title` を省略すると、**1 つの章の中にグリッドと目次が同居する写本カード**をそのまま再現できます。

```markdown
![Workshop Grid](https://your-app.vercel.app/api/grid?num=III.&title=Workshop&subtitle=instrumenta&theme=dark)
![Quests List](https://your-app.vercel.app/api/list?caption=current+quests&item=Grimoire+API|Python+Serverless&item=Synth+Firmware|RP2040+C%2B%2B&item=Split+Keyboard|QMK+%26+KiCad&theme=dark)
```

<img src="./previews/grid-full-dark.svg" alt="Composite Top Grid" />
<br />
<img src="./previews/list-body-dark.svg" alt="Composite Bottom List" />
