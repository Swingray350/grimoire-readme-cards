<div align="center">

# Vercel Deployment Guide

Step-by-step walkthrough from clicking the **`Deploy`** button to embedding your live cards in a GitHub profile README.

<p>
  <a href="./deploy.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-666666?style=for-the-badge" alt="日本語" /></a>
  <a href="./deploy.md"><img src="https://img.shields.io/badge/English-a83232?style=for-the-badge" alt="English" /></a>
</p>

[&larr; Back to README](../README.md) · [Stats Cards](./stats.md) · [Ornaments &amp; Banner](./ornaments.md) · [Writing Cards](./writing-cards.md)

</div>

---

## Prerequisites

- A free **GitHub** account
- A free **Vercel** account (Hobby plan — no credit card required)

> [!NOTE]
> Even without setting `GH_TOKEN`, static/customizable cards (`/api/banner`, `/api/heading`, `/api/badge`, `/api/divider`, `/api/codex`, `/api/arts`, `/api/grid`, `/api/list`) and `?demo=true` previews work immediately. `GH_TOKEN` is required only for live GitHub statistics endpoints.

---

## Step 1: Click the `Deploy` Button &amp; Sign In to Vercel

1. Click the **`▲ Deploy`** button at the top of the [README](../README.md).
2. If you do not have a Vercel account yet, click **Continue with GitHub** and authorize with the GitHub account where you want to host the generator.
3. If asked to choose a plan, select **Hobby** (Personal / Free).
4. When GitHub asks you to **Install Vercel** and choose **Repository access**, select **All repositories** and click **Install**.

> [!WARNING]
> **What if you already chose "Only select repositories" and picked only your profile repo?**
> Vercel will fail to create or read the new API repository. To fix this anytime:
> 1. Open GitHub **Settings** &rarr; **Applications** &rarr; **Installed GitHub Apps**.
> 2. Click **Configure** next to **Vercel**.
> 3. Under **Repository access**, switch to **All repositories** and click **Save** (after deployment finishes, you can restrict access back to only your newly created API repo if desired).

---

## Step 2: Fill Out "Create Git Repository"

Vercel creates a copy of this server codebase in your own GitHub account so you control your own instance.

| Field | What to choose / enter |
|---|---|
| **Git Scope** | Select your **GitHub username** where the new server repository will be created. (If missing, click **Add GitHub Account** in the dropdown.) |
| **Vercel Team** | Keep the default **Hobby** personal team (Vercel automatically creates a single-person team like `<name>'s projects` even on the free plan). |
| **Repository Name** | Enter any name for this card generator repo, e.g. `grimoire-readme-cards` or `grimoirecards`. |
| **Create private Git Repository** | Either checked (Private) or unchecked (Public) works fine. |

> [!IMPORTANT]
> **Do NOT use your profile repository name (your GitHub username) here.**
> Your profile README repo (`<username>/<username>`) holds your `README.md`. The repository you are creating on this screen is a **separate API server** that serves SVG images via URL. Using a distinct name such as `grimoirecards` avoids conflicts and hyphen errors.

Click **Create** to proceed.

---

## Step 3: Set `GH_TOKEN` ("Provide values for the required environment variables")

Vercel asks for an environment variable with **`Name`** fixed to `GH_TOKEN`. Open GitHub in another browser tab to create a minimal read-only token:

### Creating a Fine-Grained Token (Recommended, ~30 seconds)

1. In GitHub, click your avatar (top right) &rarr; **Settings**.
2. Scroll down the left sidebar and click **Developer settings** (at the very bottom).
3. Go to **Personal access tokens** &rarr; **Fine-grained tokens** &rarr; **Generate new token**.
4. Enter a **Token name** (e.g. `grimoire-cards`).
5. Pick an **Expiration** (e.g. `90 days` or custom).
6. Keep **Repository access** at its default **Public repositories**. You do **not** need to add any extra account or repository permissions—public GraphQL profile stats work out of the box with read-only public access.
7. Scroll down and click **Generate token**.
8. Copy the generated string starting with `github_pat_...` (it is shown only once).
9. Return to the Vercel tab, paste it into the **`Value`** box next to `GH_TOKEN`, and click **Deploy**.

<details>
<summary>Optional: Including private contributions or rotating multiple tokens</summary>

- **Private contributions**: Create a **Tokens (classic)** token with the `read:user` scope instead, and enable *"Include private contributions on my profile"* in your GitHub profile settings.
- **Rate-limit rotation**: If you serve high traffic, you can add a variable named `GH_TOKENS` in Vercel containing comma-separated tokens (`token1,token2`). The server rotates through them automatically on rate limits.

</details>

---

## Step 4: Find Your Production URL

After roughly 30–60 seconds, Vercel shows **"Congratulations!"**.

1. Click **Continue to Dashboard**.
2. Look at the **Domains** section and copy the **shortest `.vercel.app` URL** (for example, `https://grimoirecards.vercel.app` or `https://grimoirecards-abc123.vercel.app`).
   - Do **not** use long branch preview URLs (containing `-git-main-...`), as Vercel Deployment Protection may block GitHub's image proxy from fetching them.
3. Click **Visit** (or open `https://your-app.vercel.app/` in your browser). If you see the **Grimoire README Cards** gallery page, your deployment is live!

---

## Step 5: Embed Cards in Your GitHub Profile README

Pasting the bare domain URL into Markdown only creates a clickable text link. To render an image, append `/api/<endpoint>?...` and wrap it in Markdown image syntax (`![...](...)`) or an HTML `<picture>` tag:

```markdown
![Banner](https://your-app.vercel.app/api/banner?title=Your+Name&tz=0&theme=dark)
![GitHub Stats](https://your-app.vercel.app/api/stats?username=YOUR_USERNAME&theme=dark)
![Top Languages](https://your-app.vercel.app/api/langs?username=YOUR_USERNAME&theme=dark)
```

- Browse [GitHub Statistics](./stats.md), [Ornaments &amp; Banner](./ornaments.md), and [Writing Cards](./writing-cards.md) for copy-paste examples and live SVG previews.

---

## Troubleshooting

| Symptom | Cause &amp; Fix |
|---|---|
| Pasting the URL into `README.md` only shows a text link | Make sure the line starts with `!` (`![Alt](https://.../api/stats?...)`) and points to `/api/...`, not the root `/`. |
| `GH_TOKEN is not configured` error SVG (`503`) | `GH_TOKEN` was missing or empty during deploy. Add it under Vercel **Settings** &rarr; **Environment Variables**, then click **Redeploy** under **Deployments**. |
| `Invalid GitHub username format` error SVG (`400`) | Replace `YOUR_USERNAME` with an actual GitHub handle (1–39 alphanumeric characters or single hyphens). |
| GitHub shows an old cached card after changing parameters | GitHub's Camo proxy caches URLs briefly. Either wait or add a dummy parameter like `&v=2` when testing layout tweaks. |
| Vercel failed to create or access the repo | Revisit GitHub **Installed GitHub Apps &rarr; Vercel &rarr; Configure** and grant repository access to your newly created API repo. |
