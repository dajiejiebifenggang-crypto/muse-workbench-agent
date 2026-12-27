import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.actions import ActionError, Desktop, clamp


class TestActions(unittest.TestCase):
    def setUp(self):
        self.d = Desktop(dry_run=True)

    def test_clamp(self):
        self.assertEqual(clamp(99999, 0, 1919), 1919)
        self.assertEqual(clamp(-5, 0, 1919), 0)

    def test_move_click_type(self):
        self.assertEqual(self.d.dispatch({"type": "move", "x": 100, "y": 200})["moved_to"],
                         {"x": 100, "y": 200})
        self.assertEqual(self.d.dispatch({"type": "click"})["clicked"], "left")
        self.assertEqual(self.d.dispatch({"type": "type", "text": "你好"})["typed_chars"], 2)

    def test_rejects_bad_key_and_app(self):
        with self.assertRaises(ActionError):
            self.d.dispatch({"type": "key", "keys": ["__import__"]})
        with self.assertRaises(ActionError):
            self.d.dispatch({"type": "open_app", "name": "cmd.exe"})
        with self.assertRaises(ActionError):
            self.d.dispatch({"type": "shell", "cmd": "rm -rf /"})

    def test_type_length_limit(self):
        with self.assertRaises(ActionError):
            self.d.dispatch({"type": "type", "text": "x" * 2001})

    def test_screenshot_dry_run(self):
        result = self.d.dispatch({"type": "screenshot"})
        self.assertTrue(result["png_base64"])


if __name__ == "__main__":
    unittest.main()
