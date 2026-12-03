<div align="center">

# Grimoire README Cards

GitHub プロフィール README 向けの中世魔導書スタイル・完全透過 SVG カード＆ウィジェット生成 API（外部ライブラリ不要の純粋な Python 製・Vercel Serverless Functions 対応）。

<p>
  <a href="./README.md"><img src="https://img.shields.io/badge/English-English-5c5246?style=for-the-badge" alt="English" /></a>
  <a href="./README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-%E8%A1%A8%E7%A4%BA%E4%B8%AD-8c2626?style=for-the-badge" alt="日本語" /></a>
</p>

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FSwingray350%2Fgrimoire-readme-cards&env=GH_TOKEN&envDescription=GitHub%20Personal%20Access%20Token%20(read-only%20public%20access)%20for%20GraphQL%20GitHub%20stats%20endpoints.&project-name=grimoire-readme-cards)

</div>

---

## 主な特徴

- **全 13 エンドポイント**: GitHub 統計カード 5 種、天体バナー、章見出し、リンクバッジ、区切り線、さらに **内容を自由に記述できる 4 種類の写本カード** を網羅。
- **ダーク／ライト完全対応＆透過背景**: `?theme=dark` / `?theme=light` で古書インク・朱色・琥珀金オーラを切り替え可能。背景矩形 `<rect>` を使わない 100% 透過 SVG です。
- **天文学計算による動的バナー**: 日替わりの黄道 12 星座、Jean Meeus Ch. 49 に基づく月相と満月カウントダウン（`dark`）、太陽の南中高度と二至二分アストロラーベ（`light`）を自動描画します。
- **外部依存パッケージゼロ**: Python 標準ライブラリのみで動作するため高速・軽量にセルフホストできます。

---

## クイックスタート（Vercel へのセルフホスト）

GitHub GraphQL API からリアルタイム統計を取得するため、ご自身の Vercel 環境（無料プラン対応）へ約 1 分でデプロイして利用できます。

1. 上の **Deploy with Vercel** ボタンをクリック（またはこのリポジトリを Fork して Vercel にインポート）。
2. GitHub で Personal Access Token を発行します（Fine-grained token の **public repositories read-only** 権限、または Classic token の最小 `read:user` 権限を推奨）。
3. Vercel プロジェクトの **Environment Variables** に `GH_TOKEN` として設定します（レート制限分散用にカンマ区切りの `GH_TOKENS` も指定可能）。
4. デプロイされた URL（`https://your-app.vercel.app/api/...`）をあなたの GitHub プロフィール `README.md` に貼り付けます！

> [!TIP]
> GitHub 統計系エンドポイントはすべて `?demo=true` に対応しているため、`GH_TOKEN` を設定しなくてもサンプルデータで即座にプレビューできます。

---

## GitHub README でのダーク／ライト自動切替

GitHub のテーマ設定に合わせて自動切替するには、HTML の `<picture>` タグで `prefers-color-scheme` を指定します。

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=light" />
  <img alt="GitHub Stats" src="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
</picture>
```

---

## エンドポイントリファレンス

すべての SVG エンドポイント共通のパラメータ：

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `theme` | `dark` | 配色テーマ：`dark`（夜の魔導書）または `light`（昼の羊皮紙）。 |

### 1. GitHub 統計系（5 エンドポイント）

| エンドポイント | 内容 | 追加パラメータ |
|---|---|---|
| `/api/stats` | 五芒星魔力展開陣＆封蝋ランク印章 | `username` *(必須)*, `title` (既定 `GitHub Stats`), `demo=true` |
| `/api/langs` | 天体軌道図（オーラリー）使用言語割合 | `username` *(必須)*, `title`, `langs_count` (`1`–`5`, 既定 `5`), `exclude` (カンマ区切り除外言語 例: `HTML,CSS`), `demo=true` |
| `/api/streak` | 12 連月相（`dark`）／12 連太陽（`light`）連続記録 | `username` *(必須)*, `title`, `demo=true` |
| `/api/daily` | 直近の日別コントリビューション星座グラフ | `username` *(必須)*, `title`, `days` (`30`–`90`, 既定 `60`), `demo=true` |
| `/api/total` | 北極星（Goal）へ昇る累積彗星軌道 | `username` *(必須)*, `title`, `goal` (任意の目標値), `demo=true` |

記述例：
```markdown
![Stats](https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark)
![Top Languages](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&langs_count=5&exclude=HTML&theme=dark)
![Streak](https://your-app.vercel.app/api/streak?username=YOUR_USERNAME&theme=dark)
![Daily](https://your-app.vercel.app/api/daily?username=YOUR_USERNAME&days=60&theme=dark)
![Total](https://your-app.vercel.app/api/total?username=YOUR_USERNAME&theme=dark)
```

---

### 2. バナー・見出し・バッジ・区切り線（4 エンドポイント）

| エンドポイント | 内容 | パラメータ |
|---|---|---|
| `/api/banner` | 12 星座＋月相/太陽の魔法陣バナー | `title`, `subtitle`, `footer`, `theme`, `sigil` (`auto` \| `moon` \| `sun`), `tz` (`-12`..`14`, 日本時間は `9`), `lat` (`-65`..`65`, 既定 `35.6762`), `date` (`YYYY-MM-DD`) |
| `/api/heading` | 朱ローマ数字＆順次発光タイトルの章見出し | `num` (例: `IV.`), `title`, `subtitle`, `width` (`320`–`900`), `theme` |
| `/api/badge` | 頭文字朱インク＆順次発光のリンクバッジ | `label`, `width` (`80`–`320`), `delay` (`0.0`–`5.0`), `theme` |
| `/api/divider` | 中央クロス脈動付きの装飾区切り線 | `width` (`300`–`1200`, 既定 `800`), `theme` |

記述例：
```markdown
[![GitHub](https://your-app.vercel.app/api/badge?label=GitHub&delay=0.4&theme=dark)](https://github.com/YOUR_USERNAME)
[![Twitter](https://your-app.vercel.app/api/badge?label=Twitter&delay=1.2&theme=dark)](https://x.com/YOUR_HANDLE)
```

---

### 3. 自由記述カード（4 種類の写本スタイル）

4 種類すべてで、上部の章見出し（`num`, `title`, `subtitle` — `title` を省略すると本文単体のみ描画）を任意で追加できます。`item=左要素|右要素`（または `左要素::右要素`）を複数回指定すると、カードの高さ・罫線・中括弧・点線リーダーが自動で調整されます。

`/api/codex`・`/api/arts`・`/api/grid`・`/api/list` 共通オプション：

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `item` | サンプル行 | 複数指定可能な `Left\|Right` 形式のデータ（`&item=A\|B&item=C\|D`）。 |
| `num` | `""` | 章番号（例: `I.`）。 |
| `title` | `""` | 章タイトル。指定すると見出しヘッダーが上部に付きます。 |
| `subtitle` | `""` | 見出し下のイタリック副題。 |
| `glow` | 様式別既定 | 発光させる行番号（0 始まり）：`all`, `none`, または `0,1,4`。 |
| `width` | `500` | SVG 横幅（`codex` は `420`–`800`、その他は `460`–`800`）。 |

#### `/api/codex` — 左二重縦線 Key-Value 表＋引用カード
- 追加パラメータ：`quote`（下部点線区切りの下にイタリック引用文を表示）
```text
/api/codex?theme=dark&num=I.&title=Codex%20of%20the%20Self&subtitle=de%20scriptore&item=Nomen|Your%20Name&item=Ordo|Systems%20Engineer&item=Locus|Tokyo&quote=Forging%20clarity%20from%20chaos.
```

#### `/api/arts` — 朱インク見出し＋波線＋中括弧リスト
```text
/api/arts?theme=dark&num=II.&title=Arcane%20Arts&subtitle=ars%20scriptura&item=Languages|Rust,%20Python,%20Go&item=Frontend|TypeScript,%20WebGL&item=Ritual%20Tools|Neovim,%20Git
```

#### `/api/grid` — クロス印章付き 2 列／1 列グリッドカード
- 追加パラメータ：`cols`（`1` または `2`、既定 `2`）
```text
/api/grid?theme=dark&num=III.&title=Workshop&subtitle=instrumenta&cols=2&item=Neovim|the%20Scribe%27s%20Quill&item=Docker|the%20Containment%20Vessel
```

#### `/api/list` — ローマ数字＋点線リーダー目次カード
- 追加パラメータ：`caption`（右上イタリック小見出し）、`roman`（`true` \| `false`、既定 `true`）
```text
/api/list?theme=dark&caption=opera%20incepta&item=Grimoire%20API|Python%20Serverless&item=Synth%20Firmware|RP2040%20C%2B%2B
```

---

## ローカル開発・テスト

以下のコマンドで開発サーバーを起動すると、`http://127.0.0.1:8000/` で全 13 エンドポイントのライブプレビューギャラリーを確認できます。

```bash
python dev_server.py
```

全エンドポイントの XML 検証・`<rect>` 不使用チェック・`keyTimes` 検証・XSS 対策・HTTP 応答をまとめてテストするには：

```bash
python -B -m unittest discover -s tests -v
```

---

## ライセンス

[MIT License](LICENSE) の下で公開されています。
