"""標準ライブラリのみで動作する GitHub GraphQL / REST API クライアント / Zero-dependency GitHub GraphQL and REST API client using Python stdlib only."""

from __future__ import annotations

import json
import os
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

_USER_AGENT = "grimoire-readme-cards/1.0"
_GRAPHQL_URL = "https://api.github.com/graphql"
_REST_BASE = "https://api.github.com"

# 複数トークンをリクエスト毎に分散利用するためのラウンドロビン状態 / Round-robin state to distribute requests across multiple tokens
_TOKEN_LOCK = threading.Lock()
_TOKEN_INDEX = 0


class GitHubApiError(RuntimeError):
    """HTTPステータスとユーザー向けメッセージを保持する GitHub API エラー / GitHub API exception carrying an HTTP status code and a user-facing message."""

    def __init__(self, status_code: int, user_message: str) -> None:
        super().__init__(user_message)
        self.status_code = status_code
        self.user_message = user_message


def get_tokens() -> list[str]:
    """環境変数（GH_TOKENS / GH_TOKEN / GITHUB_TOKEN / GH_TOKEN_1..9）から利用可能なトークンを収集する / Collect tokens from GH_TOKENS, GH_TOKEN, GITHUB_TOKEN, and GH_TOKEN_1..9."""
    tokens: list[str] = []
    seen: set[str] = set()

    def _add(val: str) -> None:
        t = val.strip()
        if t and t not in seen:
            seen.add(t)
            tokens.append(t)

    multi = os.environ.get("GH_TOKENS", "")
    for part in multi.split(","):
        _add(part)

    for key in ("GH_TOKEN", "GITHUB_TOKEN"):
        _add(os.environ.get(key, ""))

    for idx in range(1, 10):
        _add(os.environ.get(f"GH_TOKEN_{idx}", ""))

    return tokens


def _ordered_tokens() -> list[str]:
    """同時リクエスト時の負荷分散のため、開始位置を回転させたトークンリストを返す / Rotate the token list starting offset to balance concurrent requests."""
    global _TOKEN_INDEX
    tokens = get_tokens()
    if len(tokens) <= 1:
        return tokens
    with _TOKEN_LOCK:
        start = _TOKEN_INDEX % len(tokens)
        _TOKEN_INDEX += 1
    return tokens[start:] + tokens[:start]


def _post_graphql(query: str, variables: dict[str, object], timeout: float = 15.0) -> dict:
    """GitHub GraphQL API へリクエストを送信し、レート制限時は別トークンへフォールバックする / Query GitHub GraphQL API and fall back to the next token on rate limits."""
    tokens = _ordered_tokens()
    if not tokens:
        raise GitHubApiError(
            503,
            "GH_TOKEN is not configured on this server. Try ?demo=true or deploy your own Vercel instance.",
        )

    body_bytes = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    last_error: GitHubApiError | None = None

    for token in tokens:
        req = urllib.request.Request(
            _GRAPHQL_URL,
            data=body_bytes,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": _USER_AGENT,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            status = exc.code
            if status in (401, 403, 429):
                msg = (
                    "GitHub API rate limit exceeded. Please try again later or self-host with your own GH_TOKEN."
                    if status in (403, 429)
                    else "GitHub API token was rejected (401 Unauthorized)."
                )
                last_error = GitHubApiError(502 if status == 401 else 429, msg)
                continue
            raise GitHubApiError(502, f"GitHub GraphQL returned HTTP {status}.") from exc
        except urllib.error.URLError as exc:
            raise GitHubApiError(502, "Failed to reach GitHub GraphQL API.") from exc

        payload = json.loads(raw)
        if "errors" in payload and payload["errors"]:
            errors = payload["errors"]
            err_types = {str(e.get("type", "")) for e in errors if isinstance(e, dict)}
            first_msg = str(errors[0].get("message", "Unknown GraphQL error")) if isinstance(errors[0], dict) else str(errors[0])
            if "NOT_FOUND" in err_types:
                raise GitHubApiError(404, f"GitHub user was not found: {variables.get('login', '')}")
            if "RATE_LIMITED" in err_types:
                last_error = GitHubApiError(429, "GitHub GraphQL rate limit reached. Try again later.")
                continue
            raise GitHubApiError(502, f"GitHub GraphQL error: {first_msg}")

        return payload.get("data", {})

    if last_error is not None:
        raise last_error
    raise GitHubApiError(502, "GitHub GraphQL request failed.")


def _get_rest_json(url: str, token: str | None = None, timeout: float = 15.0) -> object:
    """GitHub REST API から JSON を取得する / Fetch and decode JSON from the GitHub REST API."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": _USER_AGENT,
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise GitHubApiError(404, "GitHub user was not found.") from exc
        if exc.code in (403, 429):
            raise GitHubApiError(429, "GitHub REST API rate limit exceeded. Configure GH_TOKEN or use ?demo=true.") from exc
        raise GitHubApiError(502, f"GitHub REST API returned HTTP {exc.code}.") from exc
    except urllib.error.URLError as exc:
        raise GitHubApiError(502, "Failed to reach GitHub REST API.") from exc


def fetch_github_stats(username: str) -> dict[str, int]:
    """GitHub GraphQL API からプロフィール統計（Stars/Commits/PRs/Issues/Contributed）を取得する / Fetch profile statistics (Stars, Commits, PRs, Issues, Contributed) via GraphQL."""
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
        }
        pullRequests(first: 1) {
          totalCount
        }
        issues(first: 1) {
          totalCount
        }
        repositoriesContributedTo(
          first: 1
          contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]
        ) {
          totalCount
        }
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
          nodes {
            stargazerCount
          }
        }
      }
    }
    """
    data = _post_graphql(query, {"login": username})
    user_data = data.get("user")
    if not user_data:
        raise GitHubApiError(404, f"GitHub user not found: {username}")

    contrib = user_data["contributionsCollection"]
    commits = int(contrib["totalCommitContributions"]) + int(contrib["restrictedContributionsCount"])
    stars = sum(int(node["stargazerCount"]) for node in user_data["repositories"]["nodes"] if node)

    return {
        "stars": stars,
        "commits": commits,
        "prs": int(user_data["pullRequests"]["totalCount"]),
        "issues": int(user_data["issues"]["totalCount"]),
        "contributed": int(user_data["repositoriesContributedTo"]["totalCount"]),
    }


def fetch_language_stats(username: str) -> dict[str, int]:
    """GitHub API から非フォークリポジトリの言語別バイト数を取得し合算する / Fetch and sum language byte counts across non-fork owned repositories."""
    if get_tokens():
        return _fetch_langs_graphql(username)
    return _fetch_langs_rest(username)


def _fetch_langs_graphql(username: str) -> dict[str, int]:
    """GraphQL API で所有リポジトリの言語バイト数を一括取得する / Fetch owned repository language byte counts in bulk via GraphQL."""
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
          nodes {
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node {
                  name
                }
              }
            }
          }
        }
      }
    }
    """
    data = _post_graphql(query, {"login": username})
    user_data = data.get("user")
    if not user_data:
        raise GitHubApiError(404, f"GitHub user not found: {username}")

    totals: dict[str, int] = {}
    for repo in user_data["repositories"]["nodes"]:
        if not repo or not repo.get("languages"):
            continue
        for edge in repo["languages"]["edges"]:
            lang_name = str(edge["node"]["name"])
            totals[lang_name] = totals.get(lang_name, 0) + int(edge["size"])
    return totals


def _fetch_langs_rest(username: str) -> dict[str, int]:
    """トークン未設定時のフォールバックとして公開 REST API から言語統計を取得する（上位20件で負荷を抑制） / Fallback to public REST API when no token is configured (capped at top 20 repos)."""
    repos = _get_rest_json(f"{_REST_BASE}/users/{username}/repos?per_page=100&sort=pushed")
    if not isinstance(repos, list):
        return {}

    non_fork_urls = [
        str(repo["languages_url"])
        for repo in repos
        if isinstance(repo, dict) and not repo.get("fork") and repo.get("languages_url")
    ][:20]

    totals: dict[str, int] = {}
    for lang_url in non_fork_urls:
        lang_map = _get_rest_json(lang_url)
        if not isinstance(lang_map, dict):
            continue
        for lang_name, size in lang_map.items():
            totals[str(lang_name)] = totals.get(str(lang_name), 0) + int(size)
    return totals


def fetch_recent_days(username: str, days_count: int = 60) -> list[int]:
    """GitHub GraphQL API から過去 days_count + 1 日分の日別コントリビューション数配列を取得する / Fetch daily contribution counts for the last days_count + 1 days via GraphQL."""
    needed = max(2, days_count + 1)
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    data = _post_graphql(query, {"login": username})
    user_data = data.get("user")
    if not user_data:
        raise GitHubApiError(404, f"GitHub user not found: {username}")

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    days: list[int] = []
    for week in user_data["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for day in week["contributionDays"]:
            if str(day["date"]) <= today_str:
                days.append(int(day["contributionCount"]))
    return days[-needed:] if len(days) >= needed else ([0] * (needed - len(days)) + days)


def fetch_contribution_history(username: str) -> tuple[str, list[tuple[str, int]]]:
    """アカウント作成日と全期間（直近最大15年）の日別コントリビューション数（日付昇順）を取得する / Fetch account creation date and sorted daily contributions (up to the most recent 15 years)."""
    created_query = """
    query($login: String!) {
      user(login: $login) {
        createdAt
      }
    }
    """
    created_data = _post_graphql(created_query, {"login": username})
    user_info = created_data.get("user")
    if not user_info:
        raise GitHubApiError(404, f"GitHub user not found: {username}")

    created_at_str = str(user_info["createdAt"])
    created_date_str = created_at_str[:10]
    now_utc = datetime.now(timezone.utc)
    end_year = now_utc.year
    # サーバーレス実行時間制限（10秒）内に確実に完了するよう最大15年分へ制限する / Cap history at 15 years to finish safely within serverless timeout limits
    start_year = max(int(created_date_str[:4]), end_year - 14)
    today_str = now_utc.strftime("%Y-%m-%d")

    calendar_query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """

    def _fetch_year(year: int) -> list[tuple[str, int]]:
        data = _post_graphql(
            calendar_query,
            {
                "login": username,
                "from": f"{year}-01-01T00:00:00Z",
                "to": f"{year}-12-31T23:59:59Z",
            },
        )
        u = data.get("user")
        if not u:
            return []
        result: list[tuple[str, int]] = []
        weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
        for week in weeks:
            for day in week["contributionDays"]:
                date_str = str(day["date"])
                if date_str <= today_str:
                    result.append((date_str, int(day["contributionCount"])))
        return result

    years = list(range(start_year, end_year + 1))
    day_map: dict[str, int] = {}
    if len(years) <= 1:
        for d_str, count in _fetch_year(years[0]):
            day_map[d_str] = count
    else:
        with ThreadPoolExecutor(max_workers=min(4, len(years))) as pool:
            for entries in pool.map(_fetch_year, years):
                for d_str, count in entries:
                    day_map[d_str] = count

    sorted_days = sorted(day_map.items(), key=lambda item: item[0])
    nonzero_dates = [d for d, count in sorted_days if count > 0]
    effective_start = min(created_date_str, nonzero_dates[0]) if nonzero_dates else created_date_str
    filtered_days = [(d, count) for d, count in sorted_days if d >= effective_start]

    return effective_start, filtered_days
