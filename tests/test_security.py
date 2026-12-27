import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.security import AuditLog, ConsentManager, hash_token, verify_token


class TestSecurity(unittest.TestCase):
    def test_token_hash_verify(self):
        self.assertTrue(verify_token("mw_secret", hash_token("mw_secret")))
        self.assertFalse(verify_token("mw_wrong", hash_token("mw_secret")))
        self.assertFalse(verify_token("", hash_token("mw_secret")))

    def test_consent_flow(self):
        cm = ConsentManager()
        cid, code = cm.create_challenge(fixed_code="123456")
        self.assertIsNone(cm.confirm(cid, "000000"))
        session = cm.confirm(cid, "123456")
        self.assertTrue(session and cm.valid_session(session))
        cm.revoke_all()
        self.assertFalse(cm.valid_session(session))

    def test_consent_attempt_limit(self):
        cm = ConsentManager()
        cid, _ = cm.create_challenge(fixed_code="123456")
        for _ in range(6):
            self.assertIsNone(cm.confirm(cid, "999999"))
        self.assertIsNone(cm.confirm(cid, "123456"))

    def test_audit_redacts_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = AuditLog(Path(tmp) / "audit.jsonl")
            log.record("action", {"type": "type", "text": "my-password"})
            content = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8")
            self.assertNotIn("my-password", content)
            self.assertIn("<redacted>", content)


if __name__ == "__main__":
    unittest.main()
