from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import sync_teja as s


REAL_FORMULA = (Path(__file__).resolve().parents[1] / "Formula" / "teja.rb").read_text()


class SyncTejaTests(unittest.TestCase):
    def setUp(self):
        self.formula = (
            'class Teja < Formula\n'
            '  url "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.3.0.tar.gz"\n'
            '  sha256 "' + "a" * 64 + '"\n'
            'end\n'
        )

    def test_release_tarball_builds_tag_archive_url(self):
        release = {"tag_name": "v0.3.1", "draft": False, "prerelease": False}
        self.assertEqual(
            s.release_tarball(release),
            ("0.3.1", "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.3.1.tar.gz"),
        )

    def test_release_tarball_rejects_draft_prerelease_or_bad_tag(self):
        for bad in (
            {"tag_name": "v0.3.1", "draft": True, "prerelease": False},
            {"tag_name": "v0.3.1", "draft": False, "prerelease": True},
            {"tag_name": "0.3.1"},
            {"tag_name": "v0.3.1-rc.1"},
            {},
        ):
            with self.assertRaises(ValueError):
                s.release_tarball(bad)

    def test_updated_formula_rewrites_real_formula_url_and_sha_idempotently(self):
        updated = s.updated_formula(REAL_FORMULA, "0.4.0", "b" * 64)
        self.assertEqual(s.formula_version(updated), "0.4.0")
        self.assertIn(
            '  url "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.4.0.tar.gz"',
            updated,
        )
        self.assertIn('  sha256 "' + "b" * 64 + '"', updated)
        self.assertIn("class Teja < Formula\n", updated)
        self.assertIn('bin.install_symlink libexec/"bin/teja"', updated)
        self.assertEqual(s.updated_formula(updated, "0.4.0", "b" * 64), updated)

    def test_malformed_formula_or_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            s.version_parts("0.4.0-beta")
        with self.assertRaises(ValueError):
            s.updated_formula(self.formula, "v0.4.0", "b" * 64)
        with self.assertRaises(ValueError):
            s.updated_formula(self.formula, "0.4.0", "bad")
        with self.assertRaises(ValueError):
            s.updated_formula(self.formula, "0.4.0", "B" * 64)
        with self.assertRaises(ValueError):
            s.updated_formula(self.formula + self.formula, "0.4.0", "b" * 64)
        with self.assertRaises(ValueError):
            s.formula_version('class Teja < Formula\nend\n')
        with self.assertRaises(ValueError):
            s.updated_formula(
                'class Teja < Formula\n'
                '  url "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.3.0.tar.gz"\n'
                'end\n',
                "0.4.0",
                "b" * 64,
            )

    def test_main_skips_current_updates_newer_and_rejects_downgrade(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            formula_path = Path(tmpdir) / "teja.rb"
            formula_path.write_text(self.formula)

            with (
                patch.object(s, "FORMULA", formula_path),
                patch.object(s, "latest_release", return_value={"tag_name": "v0.3.0"}),
                patch.object(s, "tarball_sha256") as mock_sha,
            ):
                s.main()
                mock_sha.assert_not_called()
                self.assertEqual(formula_path.read_text(), self.formula)

            with (
                patch.object(s, "FORMULA", formula_path),
                patch.object(s, "latest_release", return_value={"tag_name": "v0.3.2"}),
                patch.object(s, "tarball_sha256", return_value="c" * 64) as mock_sha,
            ):
                s.main()
                mock_sha.assert_called_once_with(
                    "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.3.2.tar.gz"
                )
                self.assertEqual(s.formula_version(formula_path.read_text()), "0.3.2")
                self.assertIn('  sha256 "' + "c" * 64 + '"', formula_path.read_text())

            with (
                patch.object(s, "FORMULA", formula_path),
                patch.object(s, "latest_release", return_value={"tag_name": "v0.3.1"}),
                patch.object(s, "tarball_sha256") as mock_sha,
            ):
                with self.assertRaises(ValueError):
                    s.main()
                mock_sha.assert_not_called()


if __name__ == "__main__":
    unittest.main()
