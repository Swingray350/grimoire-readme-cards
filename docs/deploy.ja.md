<div align="center">

# Vercel デプロイ詳細ガイド

**`▲ Deploy`** ボタンを押してから、ご自身の GitHub プロフィール `README.md` にカードを表示するまでの全手順を画面の項目ごとに解説します。

<p>
  <a href="./deploy.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-a83232?style=for-the-badge" alt="日本語" /></a>
  <a href="./deploy.md"><img src="https://img.shields.io/badge/English-666666?style=for-the-badge" alt="English" /></a>
</p>

[&larr; README トップへ戻る](../README.ja.md) · [GitHub 統計 5 種](./stats.ja.md) · [バナー・装飾 4 種](./ornaments.ja.md) · [自由記述カード 4 様式](./writing-cards.ja.md)

</div>

---

## 事前に必要なもの

- 無料の **GitHub** アカウント
- 無料の **Vercel** アカウント（Hobby プラン・クレジットカード登録不要）

> [!NOTE]
> `GH_TOKEN` を設定しない状態でも、装飾・記述カード系（`/api/banner`, `/api/heading`, `/api/badge`, `/api/divider`, `/api/codex`, `/api/arts`, `/api/grid`, `/api/list`）や `?demo=true` 付きのプレビューはそのまま動きます。自分の実データを出す統計系 5 種を使う場合のみ `GH_TOKEN` が必要です。

---

## 手順 1：`▲ Deploy` ボタンをクリック＆Vercel にログイン

1. [README](../README.ja.md) 上部にある **`▲ Deploy`** ボタンをクリックします。
2. Vercel に未ログインの場合は **Continue with GitHub** を押し、運用したい GitHub アカウントでサインインします。
3. プラン選択画面が出たら、個人向け無料の **Hobby**（Personal / Free）を選びます。
4. GitHub アプリ連携（**Install Vercel**）画面で **Repository access** を聞かれたら、**All repositories** を選んで **Install** を押します。

> [!WARNING]
> **「Only select repositories」でプロフィール用リポジトリだけを選択してしまった場合**
> そのままではこれから新しく作るサーバー用リポジトリに Vercel がアクセスできずエラーになります。いつでも以下の手順で直せます：
> 1. GitHub 右上アイコン &rarr; **Settings** &rarr; 左メニュー **Applications** &rarr; **Installed GitHub Apps** タブを開く
> 2. **Vercel** の横にある **Configure** をクリック
> 3. 下部の **Repository access** を **All repositories** に切り替えて **Save**（デプロイ完了後、新しく作られたサーバー用リポジトリだけに絞り直すこともできます）

---

## 手順 2：「Create Git Repository」画面の入力

ここでは、あなた専用のカード生成サーバーのコードを置く「新しい GitHub リポジトリ」を作成します。

| 項目名 | 何を選ぶ・入力するか |
|---|---|
| **Git Scope** | コピー先にする **ご自身の GitHub アカウント名** を選びます（出てこない場合はドロップダウン内の **Add GitHub Account** から連携を許可します）。 |
| **Vercel Team** | 初期選択されている **Hobby プランの個人用チーム**（`<アカウント名>'s projects` 等）のままで OK です。無料アカウントでも自動で 1 人用チームが作られます。 |
| **Repository Name** | サーバー用リポジトリの名前です。既定の `grimoire-readme-cards` や、短めの `grimoirecards` など好きな名前を入力します。 |
| **Create private Git Repository** | チェックを入れて非公開（Private）にしても、外して公開（Public）にしても問題なく動作します。 |

> [!IMPORTANT]
> **ここに「自分のアカウント名（プロフィール用リポジトリ名）」を入れないでください！**
> あなたのプロフィールリポジトリ（`<アカウント名>/<アカウント名>`）は `README.md` を貼る場所であり、今回 Vercel で作るのはそれとは**別物の「画像生成 API サーバー用リポジトリ」**です。アカウント名と揃える必要はありません（同じ名前にしようとすると既存リポジトリと衝突したり `-` 制限に引っかかったりします）。

入力できたら **Create** をクリックします。

---

## 手順 3：`GH_TOKEN` の設定（Provide values for the required environment variables）

**`Name`** が `GH_TOKEN` で固定され、**`Value`** の入力を求める画面が出ます。別タブで GitHub を開いて、公開情報読み取り専用の安全なトークンを発行しましょう。

### Fine-grained Token の作り方（約 30 秒・最小権限）

1. GitHub 右上のアイコン &rarr; **Settings** を開く
2. 左メニュー一番下にある **Developer settings** をクリック
3. **Personal access tokens** &rarr; **Fine-grained tokens** &rarr; **Generate new token** をクリック
4. **Token name** に分かりやすい名前を入力（例：`grimoire-cards`）
5. **Expiration**（有効期限）を好みで選択（例：`90 days` など）
6. **Repository access** は初期状態の **Public repositories** のままで OK です（下の Permissions は何も追加する必要はありません）
7. ページ一番下の **Generate token** をクリック
8. 表示された `github_pat_...` で始まる文字列をコピー（この画面を閉じると再表示できないので注意）
9. Vercel 画面へ戻り、**`GH_TOKEN` の `Value` 欄**に貼り付けて **Deploy** を押します！

<details>
<summary>応用：非公開リポジトリの草を含めたい場合／複数トークンで負荷分散したい場合</summary>

- **非公開リポジトリの貢献数も合算したい場合**：Fine-grained ではなく **Tokens (classic)** で `read:user` スコープだけ付けたトークンを作り、GitHub プロフィール設定の「Include private contributions on my profile」を ON にしてください。
- **アクセスが多くレート制限を分散したい場合**：Vercel の環境変数に `GH_TOKENS` という名前でカンマ区切りの複数トークン（例：`token1,token2`）を登録すると自動でローテーションします。

</details>

---

## 手順 4：本番 URL の確認

30〜60 秒ほど待つと **「Congratulations!」** 画面になります。

1. **Continue to Dashboard** をクリックします。
2. **Domains** 欄に表示されている **一番短い `.vercel.app` の URL**（例：`https://grimoirecards.vercel.app` や `https://grimoirecards-〇〇.vercel.app`）をコピーします。
   - ※同じ名前が他のユーザーに使われていると、末尾にランダムな英数字が付きます。
   - ※`-git-main-...` が入った長いプレビュー用 URL は保護認証が掛かることがあるため使わないでください。
3. **Visit** ボタンをクリックするか、コピーした本番 URL（`https://あなたのURL.vercel.app/`）をブラウザで開いて、**「Grimoire README Cards」のギャラリー一覧** が表示されればサーバー起動成功です！

---

## 手順 5：プロフィール `README.md` への貼り付け方

Vercel の URL をそのまま `README.md` に書くとただのテキストリンクになってしまいます。**後ろに `/api/〇〇?...` を付け、Markdown の画像記法 `![名前](URL)` または `<picture>` タグ** として貼り付けてください。

```markdown
![Banner](https://あなたの本番URL.vercel.app/api/banner?title=Your+Name&tz=9&theme=dark)
![GitHub Stats](https://あなたの本番URL.vercel.app/api/stats?username=あなたのGitHub_ID&theme=dark)
![Top Languages](https://あなたの本番URL.vercel.app/api/langs?username=あなたのGitHub_ID&theme=dark)
```

各カードの詳しいパラメータと実物プレビューは、それぞれのカタログページをご覧ください：
- [GitHub 統計系 5 種](./stats.ja.md)
- [バナー・見出し・バッジ・区切り線](./ornaments.ja.md)
- [自由記述カード 4 様式](./writing-cards.ja.md)

---

## よくあるつまずきと対処法

| 症状 | 原因と解決方法 |
|---|---|
| README に貼っても画像にならずリンクだけになる | 先頭に `!` を付けて `![Stats](https://.../api/stats?...)` の形式にし、末尾をトップ `/` ではなく `/api/〇〇` にしてください。 |
| `GH_TOKEN is not configured` という赤い枠の画像が出る | 環境変数 `GH_TOKEN` が未設定のままデプロイされています。Vercel の **Settings &rarr; Environment Variables** に `GH_TOKEN` を追加し、**Deployments** タブから最新のものを **Redeploy** してください。 |
| `Invalid GitHub username format` と表示される | `?username=YOUR_USERNAME` の部分を実在する GitHub ID に書き換えてください。 |
| パラメータを書き換えたのに古い画像が表示され続ける | GitHub 側の画像キャッシュ（Camo）が残っているためです。URL 末尾に `&v=2` などを足すと強制再読み込みできます。 |
| `Create` やデプロイでリポジトリ権限エラーが出る | 手順 1 の注意点に沿って、GitHub の **Installed GitHub Apps &rarr; Vercel &rarr; Configure** から `All repositories` へ変更して再試行してください。 |
