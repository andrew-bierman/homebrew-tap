from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import sync_rex_tui as s


REAL_FORMULA = (Path(__file__).resolve().parents[1] / "Formula" / "rex-tui.rb").read_text()


def make_sums(digests: dict[str, str] | None = None) -> str:
    if digests is None:
        digests = {
            f"rex-tui-{target}.tar.xz": str(i) * 64
            for i, target in enumerate(s.TARGETS, 1)
        }
    return "\n".join(f"{digest}  {name}" for name, digest in digests.items()) + "\n"


class SyncRexTuiTests(unittest.TestCase):
    def test_release_tag_and_version_parses_stable_release(self):
        release = {"tag_name": "rex-tui-v0.1.5", "draft": False, "prerelease": False}
        self.assertEqual(
            s.release_tag_and_version(release),
            ("rex-tui-v0.1.5", "0.1.5"),
        )

    def test_release_tag_and_version_rejects_draft_prerelease_or_bad_tag(self):
        for bad in (
            {"tag_name": "rex-tui-v0.1.5", "draft": True, "prerelease": False},
            {"tag_name": "rex-tui-v0.1.5", "draft": False, "prerelease": True},
            {"tag_name": "v0.1.5"},
            {"tag_name": "0.1.5"},
            {"tag_name": "rex-tui-v0.1.5-rc.1"},
            {},
        ):
            with self.assertRaises(ValueError):
                s.release_tag_and_version(bad)

    def test_updated_formula_rewrites_real_formula_idempotently(self):
        sums = make_sums()
        updated = s.updated_formula(REAL_FORMULA, "99.0.0", sums)
        self.assertEqual(s.formula_version(updated), "99.0.0")
        self.assertIn('  version "99.0.0"\n', updated)
        for i, target in enumerate(s.TARGETS, 1):
            self.assertIn(
                f'url "https://github.com/andrew-bierman/rex-tui/releases/download/rex-tui-v99.0.0/rex-tui-{target}.tar.xz"',
                updated,
            )
            self.assertIn(f'sha256 "{str(i) * 64}"', updated)
        self.assertIn("class RexTui < Formula\n", updated)
        self.assertIn('libexec.install "rex-tui", "rex-qt-backend"', updated)
        self.assertIn('bin.install_symlink libexec/"rex-tui"', updated)
        self.assertEqual(s.updated_formula(updated, "99.0.0", sums), updated)

    def test_malformed_formula_or_inputs_fail_closed(self):
        valid_sums = make_sums()
        with self.assertRaises(ValueError):
            s.version_parts("0.2.0-beta")
        with self.assertRaises(ValueError):
            s.updated_formula(REAL_FORMULA, "v0.2.0", valid_sums)
        with self.assertRaises(ValueError):
            s.updated_formula(REAL_FORMULA, "0.2.0", "")
        missing_one = make_sums(
            {
                f"rex-tui-{target}.tar.xz": str(i) * 64
                for i, target in enumerate(s.TARGETS[:-1], 1)
            }
        )
        with self.assertRaises(ValueError):
            s.updated_formula(REAL_FORMULA, "0.2.0", missing_one)
        uppercase_digest = make_sums(
            {
                f"rex-tui-{target}.tar.xz": "A" * 64
                for target in s.TARGETS
            }
        )
        with self.assertRaises(ValueError):
            s.updated_formula(REAL_FORMULA, "0.2.0", uppercase_digest)
        with self.assertRaises(ValueError):
            s.formula_version("class RexTui < Formula\nend\n")
        with self.assertRaises(ValueError):
            s.updated_formula(REAL_FORMULA + REAL_FORMULA, "0.2.0", valid_sums)
        missing_target_formula = REAL_FORMULA.replace("x86_64-unknown-linux-gnu", "other-target")
        with self.assertRaises(ValueError):
            s.updated_formula(missing_target_formula, "0.2.0", valid_sums)

    def test_parse_sha256sums_accepts_binary_mode_and_single_space(self):
        sums = "\n".join(
            [
                f"{'1' * 64}  plain.tar.xz",
                f"{'2' * 64} *binary.tar.xz",
                f"{'3' * 64}  *star.tar.xz",
                f"{'4' * 64} single.tar.xz",
                "",
                "garbage",
            ]
        )
        self.assertEqual(
            s.parse_sha256sums(sums),
            {
                "plain.tar.xz": "1" * 64,
                "binary.tar.xz": "2" * 64,
                "star.tar.xz": "3" * 64,
                "single.tar.xz": "4" * 64,
            },
        )

    def test_updated_formula_accepts_binary_mode_checksums(self):
        sums = "\n".join(f"{str(i) * 64} *rex-tui-{t}.tar.xz" for i, t in enumerate(s.TARGETS, 1))
        updated = s.updated_formula(REAL_FORMULA, "0.1.5", sums)
        self.assertIn('sha256 "' + "1" * 64 + '"', updated)

    def test_main_skips_current_updates_newer_and_rejects_downgrade(self):
        base_sums = make_sums({f"rex-tui-{target}.tar.xz": "a" * 64 for target in s.TARGETS})
        base_formula = s.updated_formula(REAL_FORMULA, "0.1.4", base_sums)
        with tempfile.TemporaryDirectory() as tmpdir:
            formula_path = Path(tmpdir) / "rex-tui.rb"
            formula_path.write_text(base_formula)

            with (
                patch.object(s, "FORMULA", formula_path),
                patch.object(s, "latest_release", return_value={"tag_name": "rex-tui-v0.1.4"}),
                patch.object(s, "release_sha256sums") as mock_sums,
            ):
                s.main()
                mock_sums.assert_not_called()
                self.assertEqual(formula_path.read_text(), base_formula)

            next_sums = make_sums()
            with (
                patch.object(s, "FORMULA", formula_path),
                patch.object(s, "latest_release", return_value={"tag_name": "rex-tui-v0.1.5"}),
                patch.object(s, "release_sha256sums", return_value=next_sums) as mock_sums,
            ):
                s.main()
                mock_sums.assert_called_once_with("rex-tui-v0.1.5")
                updated = formula_path.read_text()
                self.assertEqual(s.formula_version(updated), "0.1.5")
                self.assertIn('sha256 "' + "1" * 64 + '"', updated)

            with (
                patch.object(s, "FORMULA", formula_path),
                patch.object(s, "latest_release", return_value={"tag_name": "rex-tui-v0.1.4"}),
                patch.object(s, "release_sha256sums") as mock_sums,
            ):
                with self.assertRaises(ValueError):
                    s.main()
                mock_sums.assert_not_called()


if __name__ == "__main__":
    unittest.main()
