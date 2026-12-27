"""Local agent HTTP server.

Run on YOUR OWN computer:
    python -m agent.server            # real mouse/keyboard control
    python -m agent.server --dry-run  # simulate only (safe first run)

Security: binds 127.0.0.1 by default. Pairing token + a 6-digit code printed
on this console are both required before any control action. See SECURITY.md.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.actions import ActionError, Desktop  # noqa: E402
from agent.security import AuditLog, ConsentManager, RateLimiter, hash_token, new_pairing_token, verify_token  # noqa: E402

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))


def _asset_candidates(*parts: str) -> list[Path]:
    """Where a bundled asset may live, in order.

    PyInstaller --add-data layout varies with how the build was invoked
    (repo root vs nested folder), so probe every plausible root, then fall
    back to the copy embedded in agent/_assets.py.
    """
    roots = [ROOT, Path(__file__).resolve().parent.parent,
             Path(sys.executable).resolve().parent, Path.cwd()]
    seen, out = set(), []
    for r in roots:
        c = r.joinpath(*parts)
        if str(c) not in seen:
            seen.add(str(c)); out.append(c)
    return out


def load_index_html() -> bytes:
    for c in _asset_candidates("workbench", "index.html"):
        if c.is_file():
            return c.read_bytes()
    from agent import _assets
    return _assets.index_html()
HOME_DIR = Path.home() / ".muse-workbench"


def load_or_create_token_hash() -> tuple[str, str | None]:
    """Return (token_hash, plaintext_token_if_newly_created)."""
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    cfg = HOME_DIR / "config.json"
    if cfg.exists():
        data = json.loads(cfg.read_text(encoding="utf-8"))
        if data.get("token_hash"):
            return data["token_hash"], None
    token = new_pairing_token()
    cfg.write_text(json.dumps({"token_hash": hash_token(token)}), encoding="utf-8")
    try:
        os.chmod(cfg, 0o600)
    except OSError:
        pass
    return hash_token(token), token


def load_skills() -> list[dict]:
    for c in _asset_candidates("skills", "skills.json"):
        if c.is_file():
            return json.loads(c.read_text(encoding="utf-8"))
    from agent import _assets
    return _assets.skills()


class Agent:
    def __init__(self, dry_run: bool = False, fixed_code: str | None = None):
        self.desktop = Desktop(dry_run=dry_run)
        self.consent = ConsentManager()
        self.limiter = RateLimiter()
        self.audit = AuditLog(HOME_DIR / "audit.jsonl")
        self.token_hash, self.new_token = load_or_create_token_hash()
        self.fixed_code = fixed_code if dry_run else None  # test-only, dry-run only
        self.skills = load_skills()


def make_handler(agent: Agent):
    class Handler(BaseHTTPRequestHandler):
        server_version = "MuseWorkbenchAgent/1.0"

        def log_message(self, *_args):  # keep console clean; audit log has detail
            pass

        def _send(self, status: int, payload: dict):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            # Workbench is a local file / localhost page; no wildcard credential use.
            self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1:8765")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Agent-Token, X-Session-Token")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.end_headers()
            self.wfile.write(body)

        def _body(self) -> dict:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 1_000_000:
                raise ActionError("请求体过大")
            raw = self.rfile.read(length) if length else b"{}"
            return json.loads(raw.decode("utf-8") or "{}")

        def _paired(self) -> bool:
            return verify_token(self.headers.get("X-Agent-Token", ""), agent.token_hash)

        def _session_ok(self) -> bool:
            return agent.consent.valid_session(self.headers.get("X-Session-Token", ""))

        def do_OPTIONS(self):
            self._send(204, {})

        def do_GET(self):
            self.path = urlparse(self.path).path
            if self.path == "/health":
                return self._send(200, {"ok": True, "backend": agent.desktop.backend,
                                        "skills": len(agent.skills)})
            if self.path == "/skills":
                return self._send(200, {"skills": agent.skills})
            if self.path == "/audit":
                if not self._session_ok():
                    return self._send(401, {"error": "需要有效控制会话"})
                return self._send(200, {"audit": agent.audit.tail(50)})
            if self.path in {"/", "/index.html"}:
                data = load_index_html()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            return self._send(404, {"error": "not found"})

        def do_POST(self):
            self.path = urlparse(self.path).path
            try:
                if not agent.limiter.allow():
                    return self._send(429, {"error": "请求太频繁"})
                body = self._body()

                if self.path == "/session/challenge":
                    if not self._paired():
                        agent.audit.record("challenge_denied")
                        return self._send(401, {"error": "配对令牌不对"})
                    challenge_id, code = agent.consent.create_challenge(agent.fixed_code)
                    # The code is shown ONLY on this local console.
                    print(f"\n[同意码] 请在工作台输入：{code}（2 分钟内有效）\n", flush=True)
                    agent.audit.record("challenge_created")
                    return self._send(200, {"challenge_id": challenge_id,
                                            "hint": "同意码已显示在电脑本地窗口"})

                if self.path == "/session/confirm":
                    if not self._paired():
                        return self._send(401, {"error": "配对令牌不对"})
                    session = agent.consent.confirm(str(body.get("challenge_id", "")),
                                                    str(body.get("code", "")))
                    if not session:
                        agent.audit.record("confirm_failed")
                        return self._send(401, {"error": "同意码不对或已过期"})
                    agent.audit.record("session_started")
                    print("[会话] 已授权控制 30 分钟。紧急停止：鼠标甩到屏幕角落，或点工作台「紧急停止」。", flush=True)
                    return self._send(200, {"session_token": session, "expires_in": 1800})

                if self.path == "/stop":
                    if not (self._paired() or self._session_ok()):
                        return self._send(401, {"error": "未授权"})
                    agent.consent.revoke_all()
                    agent.audit.record("emergency_stop")
                    print("[停止] 所有控制会话已撤销。", flush=True)
                    return self._send(200, {"stopped": True})

                if self.path == "/action":
                    if not self._session_ok():
                        return self._send(401, {"error": "需要先完成本地同意码授权"})
                    result = agent.desktop.dispatch(body)
                    detail = {"type": body.get("type")}
                    if body.get("type") == "type":
                        detail["chars"] = len(str(body.get("text", "")))
                    agent.audit.record("action", detail)
                    return self._send(200, {"ok": True, "result": result})

                return self._send(404, {"error": "not found"})
            except ActionError as exc:
                return self._send(400, {"error": str(exc)})
            except Exception as exc:  # never leak internals beyond the message
                agent.audit.record("error", {"message": str(exc)[:200]})
                return self._send(500, {"error": str(exc)})

    return Handler


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Muse Workbench 本地代理（本人授权控制）")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--dry-run", action="store_true", help="只模拟，不真实动鼠标键盘")
    parser.add_argument("--allow-lan", action="store_true",
                        help="允许局域网绑定（危险：必须再套 HTTPS/VPN，见 SECURITY.md）")
    parser.add_argument("--test-code", default=None, help="仅 dry-run 测试用固定同意码")
    args = parser.parse_args(argv)
    try:
        from agent.updater import update_on_start
        update_on_start()
    except Exception:
        pass

    if args.host not in {"127.0.0.1", "localhost", "::1"} and not args.allow_lan:
        print("拒绝：默认只绑 127.0.0.1。局域网访问请显式加 --allow-lan 并阅读 SECURITY.md。")
        return 2

    agent = Agent(dry_run=args.dry_run, fixed_code=args.test_code)
    print("=" * 60)
    print("Muse Workbench 本地代理（本人授权、可随时停止）")
    print(f"工作台：http://127.0.0.1:{args.port}/")
    print(f"后端：{agent.desktop.backend}" + ("（模拟模式，不动真鼠标）" if args.dry_run else ""))
    if agent.new_token:
        print(f"\n配对令牌（只显示这一次，请保存到密码管理器）：\n{agent.new_token}\n")
    else:
        print("配对令牌：已存在（忘了就删 ~/.muse-workbench/config.json 重新生成）")
    print("紧急停止：鼠标甩到屏幕角落 / Ctrl+C / 工作台「紧急停止」")
    print("=" * 60, flush=True)

    server = ThreadingHTTPServer((args.host, args.port), make_handler(agent))
    try:
        import threading, webbrowser
        threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{args.port}/")).start()
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
