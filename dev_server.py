"""ローカル環境で全エンドポイントとプレビューギャラリーを即座に確認するための開発用HTTPサーバー / Local development HTTP server for previewing all endpoints and the gallery."""

from __future__ import annotations

import argparse
from http.server import ThreadingHTTPServer

from api.index import handler


def main() -> None:
    """ローカル開発サーバーを起動する / Start the local development HTTP server."""
    parser = argparse.ArgumentParser(description="Run local development server for grimoire-readme-cards.")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Listen port (default: 8000)")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Grimoire dev server listening at http://{args.host}:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down dev server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
