<div align="center">

# Grimoire README Cards

GitHub プロフィール README 向けの中世魔導書スタイル・完全透過 SVG カード＆ウィジェット生成 API（外部ライブラリ不要の純粋な Python 製・Vercel Serverless Functions 対応）。

<p>
  <a href="./README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-a83232?style=for-the-badge" alt="日本語" /></a>
  <a href="./README.md"><img src="https://img.shields.io/badge/English-666666?style=for-the-badge" alt="English" /></a>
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

## ドキュメントガイド

| ガイドページ | 内容 |
|---|---|
| **[Vercel デプロイ詳細ガイド](./docs/deploy.ja.md)** | **`▲ Deploy`** ボタンを押した後の各画面の入力方法（`Git Scope`・`Vercel Team`・リポジトリ名の注意点・`GH_TOKEN` 作成・本番 URL の確認・トラブル対処）。 |
| **[GitHub 統計カード（全 5 種）](./docs/stats.ja.md)** | `/api/stats`, `/api/langs`, `/api/streak`, `/api/daily`, `/api/total` のパラメータと複数記述パターン＆実物プレビュー。 |
| **[バナー・見出し・バッジ・区切り線（全 4 種）](./docs/ornaments.ja.md)** | `/api/banner`（`date` 省略時の毎日自動更新・タイムゾーン設定）や `/api/heading`, `/api/badge`, `/api/divider` の実物プレビュー。 |
| **[自由記述カード（全 4 様式）](./docs/writing-cards.ja.md)** | `/api/codex`, `/api/arts`, `/api/grid`, `/api/list` を使って自己紹介・スキル・ツール・制作一覧を自由に書く方法と実物プレビュー。 |

---

## 主な特徴

- **全 13 エンドポイント**：GitHub 統計カード 5 種、天体バナー・見出し・バッジ・区切り線 4 種、**内容を自由に書き換えられる写本カード 4 様式** を網羅。
- **ダーク／ライト完全対応＆完全透過**：`?theme=dark` / `?theme=light` を切り替えられ、背景矩形 `<rect>` を一切使わない 100% 透過 SVG です。
- **毎日自動更新される天体バナー**：`/api/banner` は `date` を省略するだけで、日替わりの黄道 12 星座・月相・満月カウントダウン・太陽高度・二至二分カウントダウンを毎日自動で描き直します。
- **外部依存パッケージゼロ**：Python 標準ライブラリのみで高速にセルフホストできます。

---

## クイックスタート（Vercel へのセルフホスト）

1. 上の **`▲ Deploy`** ボタンをクリックして Vercel を開きます。
2. **Create Git Repository** 画面で、**Git Scope** に自分の GitHub アカウントを選び、**Vercel Team** は既定のまま、**Repository Name** に好きな名前（例：`grimoire-readme-cards`。**プロフィール用リポジトリ名と同じにはしない**）を入れて **Create** を押します。
3. GitHub で Fine-grained Personal Access Token（Public repositories 読み取り専用・追加権限不要）を作成して `GH_TOKEN` の **Value** に貼り付け、**Deploy** をクリックします。
4. 完了後のダッシュボードから一番短い URL（`https://あなたのURL.vercel.app`）をコピーし、`README.md` に `![Alt](https://あなたのURL.vercel.app/api/...)` の形式で貼り付けます。

> [!TIP]
> 各画面の項目（`Git Scope`、`Only select repositories` 対策、`GH_TOKEN` 作成手順、URL の選び方）に迷ったら、**[Vercel デプロイ詳細ガイド](./docs/deploy.ja.md)** をご覧ください。
> 統計系カードもすべて `?demo=true` を付けるとトークンなしで即座にサンプル表示できます。

---

## GitHub README でのダーク／ライト自動切替

HTML の `<picture>` タグを使うと、閲覧者の GitHub テーマに合わせて自動切替できます。

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
  <source media="(prefers-color-scheme: light)" srcset="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=light" />
  <img alt="GitHub Stats" src="https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark" />
</picture>
```

---

## 全 13 エンドポイント早見表

| 分類 | エンドポイント | 内容 | 詳細・実物プレビュー |
|---|---|---|---|
| 統計 | `/api/stats` | 五芒星魔力展開陣＆封蝋ランク（`username` 必須） | [詳細とプレビュー](./docs/stats.ja.md#1-apistats--五芒星魔力展開陣--封蝋ランク印章) |
| 統計 | `/api/langs` | 天体軌道図（オーラリー）使用言語割合（`username` 必須） | [詳細とプレビュー](./docs/stats.ja.md#2-apilangs--天体軌道図オーラリー使用言語) |
| 統計 | `/api/streak` | 12 連月相 / 12 連太陽 連続記録（`username` 必須） | [詳細とプレビュー](./docs/stats.ja.md#3-apistreak--12-連月相--日輪の連続記録) |
| 統計 | `/api/daily` | 直近 30〜90 日別コントリビューション星座（`username` 必須） | [詳細とプレビュー](./docs/stats.ja.md#4-apidaily--日別コントリビューション星座グラフ) |
| 統計 | `/api/total` | 北極星へ昇る累積コントリビューション彗星（`username` 必須） | [詳細とプレビュー](./docs/stats.ja.md#5-apitotal--累積コントリビューション彗星軌道) |
| バナー | `/api/banner` | 12 星座＋月相/太陽バナー（`date` 省略で毎日自動更新） | [詳細とプレビュー](./docs/ornaments.ja.md#1-apibanner--12-星座月相--太陽の魔法陣バナー) |
| 見出し | `/api/heading` | 朱ローマ数字＆順次発光タイトルの章見出し | [詳細とプレビュー](./docs/ornaments.ja.md#2-apiheading--章見出し) |
| バッジ | `/api/badge` | 頭文字朱インク＆順次発光のリンクバッジ | [詳細とプレビュー](./docs/ornaments.ja.md#3-apibadge--リンクバッジ) |
| 区切り | `/api/divider` | 中央クロス脈動付きの装飾区切り線 | [詳細とプレビュー](./docs/ornaments.ja.md#4-apidivider--装飾区切り線) |
| 記述 | `/api/codex` | 左二重縦線 Key-Value 表＋引用文カード | [詳細とプレビュー](./docs/writing-cards.ja.md#1-apicodex--左二重縦線-key-value-表引用カード) |
| 記述 | `/api/arts` | 朱インク見出し＋波線＋中括弧リスト | [詳細とプレビュー](./docs/writing-cards.ja.md#2-apiarts--朱インク見出し波線中括弧リスト) |
| 記述 | `/api/grid` | クロス印章付き 2 列／1 列グリッドカード | [詳細とプレビュー](./docs/writing-cards.ja.md#3-apigrid--クロス印章付き-2-列--1-列グリッドカード) |
| 記述 | `/api/list` | ローマ数字＋点線リーダー目次カード | [詳細とプレビュー](./docs/writing-cards.ja.md#4-apilist--ローマ数字点線リーダー目次カード) |

---

## ローカル開発・テスト

開発サーバーを起動して `http://127.0.0.1:8000/` を開くと、全 13 エンドポイントのライブプレビューギャラリーを確認できます。

```bash
python dev_server.py
```

全エンドポイントの XML 検証・`<rect>` 不使用チェック・`keyTimes` 検証・XSS 対策・HTTP 応答テストを実行するには：

```bash
python -B -m unittest discover -s tests -v
```

---

## ライセンス

[MIT License](LICENSE) の下で公開されています。
