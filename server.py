"""Zero-dependency HTTP server for Previous Year Question Analyzer."""

from __future__ import annotations

import json
import mimetypes
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict
from urllib.parse import urlparse

from app.analyzer import analyze_questions
from app.config import AppConfig, load_config


STATIC_DIR = Path(__file__).resolve().parent / "static"


def _make_handler(config: AppConfig) -> type[BaseHTTPRequestHandler]:
    class AnalyzerRequestHandler(BaseHTTPRequestHandler):
        server_version = "PYQAnalyzer/1.0"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            if config.debug:
                sys.stderr.write(f"[server] {self.address_string()} - {format % args}\n")

        def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _send_static(self, rel_path: str) -> None:
            if rel_path in ("", "/"):
                target = STATIC_DIR / "index.html"
            else:
                target = (STATIC_DIR / rel_path.lstrip("/")).resolve()

            # Prevent directory traversal
            try:
                target.relative_to(STATIC_DIR.resolve())
            except ValueError:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Access denied."})
                return

            if not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Resource not found."})
                return

            content_type, _ = mimetypes.guess_type(str(target))
            if not content_type:
                content_type = "application/octet-stream"
            if content_type.startswith("text/") or content_type in (
                "application/javascript",
                "application/json",
                "image/svg+xml",
            ):
                content_type += "; charset=utf-8"

            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/api/health":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "status": "ok",
                        "config": config.public_dict(),
                    },
                )
                return

            if path.startswith("/api/"):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
                return

            self._send_static(path)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path != "/api/analyze":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
                return

            raw_length = self.headers.get("Content-Length", "0")
            try:
                content_length = int(raw_length)
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid Content-Length header."})
                return

            max_bytes = config.max_input_chars * 4 + 4096
            if content_length <= 0:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Request body cannot be empty."})
                return
            if content_length > max_bytes:
                self._send_json(
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                    {"error": f"Request payload exceeds maximum allowed size ({config.max_input_chars:,} characters)."},
                )
                return

            try:
                body = self.rfile.read(content_length)
                payload = json.loads(body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Request body must be valid JSON."})
                return

            if not isinstance(payload, dict):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "JSON body must be an object."})
                return

            raw_text = payload.get("questions", "")
            if not isinstance(raw_text, str):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Field 'questions' must be a string."})
                return

            if not raw_text.strip():
                self._send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Please paste at least one past exam question to analyze."},
                )
                return

            if len(raw_text) > config.max_input_chars:
                self._send_json(
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                    {"error": f"Input exceeds the {config.max_input_chars:,} character limit."},
                )
                return

            raw_top_n = payload.get("topN", config.default_top_n)
            try:
                top_n = int(raw_top_n)
            except (TypeError, ValueError):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Field 'topN' must be an integer."})
                return
            top_n = max(1, min(top_n, config.max_top_n))

            topic_hints = payload.get("topicHints", "")
            if not isinstance(topic_hints, str):
                topic_hints = ""

            try:
                result = analyze_questions(
                    raw_text,
                    top_n=top_n,
                    topic_hints=topic_hints,
                    max_questions=config.max_questions,
                )
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            except Exception:
                self._send_json(
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    {"error": "An unexpected error occurred while analyzing questions."},
                )
                return

            self._send_json(HTTPStatus.OK, result)

    return AnalyzerRequestHandler


def main() -> None:
    config = load_config()
    handler_cls = _make_handler(config)
    server = ThreadingHTTPServer((config.host, config.port), handler_cls)
    print(f"{config.app_name} running at http://{config.host}:{config.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
