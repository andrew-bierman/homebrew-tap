import unittest

from scripts.sync_rex_chat import render, version_parts, zip_digest


class SyncRexChatTests(unittest.TestCase):
    def test_missing_rat_zip_returns_none(self):
        self.assertIsNone(zip_digest(("a" * 64) + "  other.zip\n"))

    def test_parses_rat_zip_digest(self):
        digest = "a" * 64
        self.assertEqual(zip_digest(f"{digest}  Rat.zip\n"), digest)
        self.assertEqual(zip_digest(f"{digest} *Rat.zip\n"), digest)

    def test_bad_digest_fails_closed(self):
        with self.assertRaises(ValueError):
            zip_digest("nothex  Rat.zip\n")
        with self.assertRaises(ValueError):
            version_parts("0.5.0-rc.1")
        with self.assertRaises(ValueError):
            render("0.5.0", "nothex")

    def test_render_cask_fields(self):
        digest = "b" * 64
        cask = render("0.5.0", digest)
        self.assertIn('cask "rex-chat" do', cask)
        self.assertIn('version "0.5.0"', cask)
        self.assertIn(f'sha256 "{digest}"', cask)
        self.assertIn("releases/download/v#{version}/Rat.zip", cask)
        self.assertIn("depends_on macos: :sonoma", cask)
        self.assertIn("depends_on arch: :arm64", cask)
        self.assertIn('app "Rat.app"', cask)


if __name__ == "__main__":
    unittest.main()
