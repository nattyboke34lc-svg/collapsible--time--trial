"""Local dashboard server. Binds to loopback only; not exposed to the internet."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from .store import Store
from .agents import load_agents
from .orchestrator import Orchestrator

DASHBOARD = Path(__file__).resolve().parents[1] / "dashboard" / "index.html"
store = Store()
orchestrator = Orchestrator(store)

class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        raw = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            raw = DASHBOARD.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif path == "/api/agents":
            self.send_json(load_agents())
        elif path == "/api/tasks":
            self.send_json(store.tasks())
        elif path == "/api/memory":
            self.send_json(store.memories())
        elif path == "/api/audit":
            self.send_json(store.audit())
        else:
            self.send_json({"error":"Not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            if path == "/api/tasks":
                title = str(payload.get("title", "")).strip()
                if not title:
                    return self.send_json({"error":"Task title is required"}, 400)
                department = str(payload.get("department", "ceo")).lower()
                allowed = {a["id"] for a in load_agents()} | set(["marketing","growth","content","finance","budget","cost","operations","execution","process","technology","engineering","code","vision","mission","governance","risk","oversight"])
                if department not in allowed:
                    return self.send_json({"error":"Unknown department"}, 400)
                task = store.add_task(title, str(payload.get("description","")), department)
                return self.send_json(task, 201)
            if path == "/api/run":
                if payload.get("task_id") is not None:
                    return self.send_json(orchestrator.run_task(int(payload["task_id"])))
                return self.send_json(orchestrator.run_all_pending())
            return self.send_json({"error":"Not found"}, 404)
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            return self.send_json({"error":str(exc)}, 400)

    def log_message(self, fmt, *args):
        print("[Company OS] " + fmt % args)

def main():
    parser = argparse.ArgumentParser(description="Nexaful Company OS local dashboard")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (keep 127.0.0.1 for local-only use)")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.host not in ("127.0.0.1", "localhost"):
        parser.error("For safety, this prototype only supports localhost.")
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Nexaful Company OS running at http://{args.host}:{args.port}")
    print("Local-only prototype. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Company OS.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
