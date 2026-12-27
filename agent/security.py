"""Security primitives: token hashing, consent challenges, rate limiting, audit.

Design rules (see SECURITY.md):
- The pairing token is shown once on the local console and stored only as a hash.
- A control session additionally requires a 6-digit code printed on the local
  console, proving the operator is physically at the machine.
- Typed text and screenshots are never written to the audit log.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import threading
import time
from pathlib import Path


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_token(token: str, expected_hash: str) -> bool:
    if not token or not expected_hash:
        return False
    return hmac.compare_digest(hash_token(token), expected_hash)


def new_pairing_token() -> str:
    return "mw_" + secrets.token_urlsafe(32)


class ConsentManager:
    """Short-lived local-consent challenges and control sessions."""

    def __init__(self, challenge_ttl: float = 120, session_ttl: float = 1800):
        self.challenge_ttl = challenge_ttl
        self.session_ttl = session_ttl
        self._challenges: dict[str, dict] = {}
        self._sessions: dict[str, float] = {}
        self._lock = threading.Lock()

    def create_challenge(self, fixed_code: str | None = None) -> tuple[str, str]:
        challenge_id = secrets.token_urlsafe(16)
        code = fixed_code or f"{secrets.randbelow(1_000_000):06d}"
        with self._lock:
            self._challenges[challenge_id] = {
                "code_hash": hash_token(code),
                "expires": time.time() + self.challenge_ttl,
                "attempts": 0,
            }
        return challenge_id, code

    def confirm(self, challenge_id: str, code: str) -> str | None:
        with self._lock:
            item = self._challenges.get(challenge_id)
            if not item or item["expires"] < time.time():
                self._challenges.pop(challenge_id, None)
                return None
            item["attempts"] += 1
            if item["attempts"] > 5:
                self._challenges.pop(challenge_id, None)
                return None
            if not verify_token(code.strip(), item["code_hash"]):
                return None
            self._challenges.pop(challenge_id, None)
            session = secrets.token_urlsafe(32)
            self._sessions[hash_token(session)] = time.time() + self.session_ttl
            return session

    def valid_session(self, session: str) -> bool:
        if not session:
            return False
        with self._lock:
            expires = self._sessions.get(hash_token(session))
            if not expires or expires < time.time():
                self._sessions.pop(hash_token(session), None)
                return False
            return True

    def revoke_all(self) -> None:
        with self._lock:
            self._sessions.clear()
            self._challenges.clear()


class RateLimiter:
    def __init__(self, limit: int = 120, window: float = 60):
        self.limit = limit
        self.window = window
        self._hits: list[float] = []
        self._lock = threading.Lock()

    def allow(self) -> bool:
        now = time.time()
        with self._lock:
            self._hits = [t for t in self._hits if now - t < self.window]
            if len(self._hits) >= self.limit:
                return False
            self._hits.append(now)
            return True


class AuditLog:
    """Append-only JSONL audit. Never records typed text or image data."""

    def __init__(self, path: Path):
        self.path = path
        self._lock = threading.Lock()
        path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event: str, detail: dict | None = None) -> None:
        safe = {}
        for key, value in (detail or {}).items():
            if key in {"text", "password", "token", "code", "image", "screenshot"}:
                safe[key] = "<redacted>"
            else:
                safe[key] = value
        line = json.dumps(
            {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": event, "detail": safe},
            ensure_ascii=False,
        )
        with self._lock:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    def tail(self, limit: int = 50) -> list[dict]:
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8", errors="ignore").splitlines()
        out = []
        for line in lines[-limit:]:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return out
