import unittest
from agent import _assets
from agent.server import load_index_html, load_skills

class AssetsTest(unittest.TestCase):
    def test_embedded_page(self):
        self.assertIn(b"Muse", _assets.index_html())
    def test_embedded_skills(self):
        self.assertGreaterEqual(len(_assets.skills()), 1)
    def test_loaders(self):
        self.assertIn(b"<html", load_index_html().lower())
        self.assertGreaterEqual(len(load_skills()), 1)
if __name__ == "__main__":
    unittest.main()
