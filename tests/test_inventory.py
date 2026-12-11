import subprocess
import tempfile
import unittest
from pathlib import Path

from intelligence.__main__ import inventory


class InventoryTests(unittest.TestCase):
    def test_pinned_revision_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*args):
                subprocess.run(["git", "-C", tmp, *args], check=True,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            git("init")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "user.name", "Fixture")
            posts = repo / "posts"
            posts.mkdir()
            (posts / "one.md").write_text("# One", encoding="utf-8")
            (repo / "outside.md").write_text("# Outside", encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "fixture")
            (posts / "untracked.md").write_text("# Untracked", encoding="utf-8")
            result = inventory(repo, "posts")
            self.assertEqual(result["inventoried"], 1)
            self.assertEqual(result["articles"][0]["path"], "posts/one.md")
            self.assertFalse(result["content_scanned"])
            self.assertEqual(len(result["source_sha"]), 40)
            with self.assertRaises(ValueError):
                inventory(repo, "../outside")


if __name__ == "__main__":
    unittest.main()
