import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from agent import ProviderError, generate_resilient
from tools import github_status, local_status, github_issues, github_prs, github_workflows

ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
SESSIONS = {}


class AgentHandler(BaseHTTPRequestHandler):
    def _send(self, status, payload, content_type="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            configured = [
                "openai" if os.getenv("OPENAI_API_KEY") else None,
                "claude" if os.getenv("ANTHROPIC_API_KEY") else None,
                "github" if os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN") else None,
            ]
            return self._send(200, {"ok": True, "providers": [p for p in configured if p]})
        if self.path in ("/", "/index.html"):
            index = STATIC_DIR / "index.html"
            return self._send(200, index.read_bytes(), "text/html; charset=utf-8")
        return self._send(404, {"error": "Not found"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
        except (json.JSONDecodeError, ValueError):
            return self._send(400, {"error": "Invalid JSON"})

        if self.path == "/api/chat":
            message = str(data.get("message", "")).strip()
            if not message:
                return self._send(400, {"error": "message is required"})
            session_id = str(data.get("session_id", "default"))[:128]
            history = SESSIONS.setdefault(session_id, [])
            try:
                result = generate_resilient(data.get("provider"), message, data.get("model"), history[-20:])
                history.extend([
                    {"role": "user", "content": message},
                    {"role": "assistant", "content": result["response"]},
                ])
                del history[:-40]
                return self._send(200, result)
            except ProviderError as exc:
                return self._send(502, {"error": str(exc)})

        if self.path == "/api/github/status":
            ok, output = github_status()
            return self._send(200 if ok else 503, {"ok": ok, "output": output})

        if self.path == "/api/local/status":
            ok, output = local_status()
            return self._send(200 if ok else 503, {"ok": ok, "output": output})

        if self.path == "/api/github/issues":
            ok, output = github_issues()
            return self._send(200 if ok else 503, {"ok": ok, "output": output})

        if self.path == "/api/github/prs":
            ok, output = github_prs()
            return self._send(200 if ok else 503, {"ok": ok, "output": output})

        if self.path == "/api/github/workflows":
            ok, output = github_workflows()
            return self._send(200 if ok else 503, {"ok": ok, "output": output})

        return self._send(404, {"error": "Not found"})

    def log_message(self, format, *args):
        return


def run(host="127.0.0.1", port=8080):
    server = ThreadingHTTPServer((host, port), AgentHandler)
    print(f"SI AI Agent listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run(
        host=__import__("os").getenv("HOST", "127.0.0.1"),
        port=int(__import__("os").getenv("PORT", "8080")),
    )
