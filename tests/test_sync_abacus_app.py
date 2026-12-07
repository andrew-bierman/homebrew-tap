import unittest

from scripts.sync_abacus_app import dmg_digest, render, version_parts


class SyncAbacusAppTests(unittest.TestCase):
    def test_no_disk_image_means_no_cask(self):
        sums = ("a" * 64) + "  abacus_0.13.0_darwin_arm64.tar.gz\n"
        self.assertIsNone(dmg_digest("v0.13.0", sums))

    def test_digest_is_for_the_tags_own_image(self):
        sums = ("a" * 64) + "  Abacus-0.14.0-arm64.dmg\n" + ("b" * 64) + "  Abacus-0.13.0-arm64.dmg\n"
        self.assertEqual(dmg_digest("v0.14.0", sums), "a" * 64)

    def test_bad_digest_fails_closed(self):
        with self.assertRaises(ValueError):
            dmg_digest("v0.14.0", "nothex  Abacus-0.14.0-arm64.dmg\n")
        with self.assertRaises(ValueError):
            version_parts("0.14.0-rc.1")

    def test_cask_names_the_image_and_app(self):
        cask = render("0.14.0", "c" * 64)
        self.assertIn('cask "abacus-app" do', cask)
        self.assertIn('version "0.14.0"', cask)
        self.assertIn('sha256 "' + "c" * 64 + '"', cask)
        self.assertIn("Abacus-#{version}-arm64.dmg", cask)
        self.assertIn('app "Abacus.app"', cask)


if __name__ == "__main__":
    unittest.main()
