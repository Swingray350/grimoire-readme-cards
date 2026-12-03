"""Vercel Python Serverless Function 用の単一エントリポイント / Single entrypoint for Vercel Python Serverless Functions."""

from __future__ import annotations

import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

# Vercel 上でリポジトリルートの grimoire パッケージを解決できるよう探索パスへ追加する / Add repository root to sys.path so Vercel resolves the grimoire package
_ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from grimoire.router import dispatch_request  # noqa: E402


class handler(BaseHTTPRequestHandler):
    """全 /api/* および / リクエストを処理する BaseHTTPRequestHandler サブクラス / BaseHTTPRequestHandler subclass handling all /api/* and / requests."""

    def _handle(self, send_body: bool) -> None:
        parsed = urlparse(self.path)
        status, headers, body = dispatch_request(parsed.path, parsed.query)
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if send_body:
            self.wfile.write(body)

    def do_GET(self) -> None:
        """GET リクエストに対して SVG またはプレビュー HTML を返す / Serve SVG or preview HTML for GET requests."""
        self._handle(send_body=True)

    def do_HEAD(self) -> None:
        """HEAD リクエストに対してヘッダーのみを返す / Serve response headers only for HEAD requests."""
        self._handle(send_body=False)

    def log_message(self, format: str, *args: object) -> None:
        """サーバーレス環境での不要な標準エラーアクセスログ出力を抑制する / Suppress noisy stderr access logging in serverless runtime."""
        return
