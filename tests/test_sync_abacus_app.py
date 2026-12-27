import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

from scripts.sync_abacus_app import dmg_digest, render, version_parts


class SyncAbacusAppTests(unittest.TestCase):
    def test_no_disk_image_means_no_cask(self):
        sums = ("a" * 64) + "  abacus_0.13.0_darwin_arm64.tar.gz\n"
        self.assertIsNone(dmg_digest("v0.13.0", sums))

    def test_digest_is_for_the_tags_own_image(self):
        sums = ("a" * 64) + "  Abacus-0.14.0-arm64.dmg\n" + ("b" * 64) + "  Abacus-0.13.0-arm64.dmg\n"
        self.assertEqual(dmg_digest("v0.14.0", sums), ("arm64", "a" * 64))

    def test_parses_binary_mode_checksum_line(self):
        sums = ("a" * 64) + " *Abacus-0.19.0-universal.dmg\n"
        self.assertEqual(dmg_digest("v0.19.0", sums), ("universal", "a" * 64))

    def test_universal_image_wins_over_arm64(self):
        sums = ("a" * 64) + "  Abacus-0.19.0-arm64.dmg\n" + ("b" * 64) + "  Abacus-0.19.0-universal.dmg\n"
        self.assertEqual(dmg_digest("v0.19.0", sums), ("universal", "b" * 64))
        self.assertEqual(dmg_digest("v0.19.0", ("b" * 64) + "  Abacus-0.19.0-universal.dmg\n"), ("universal", "b" * 64))

    def test_another_versions_universal_image_is_not_used(self):
        self.assertIsNone(dmg_digest("v0.19.0", ("b" * 64) + "  Abacus-0.18.0-universal.dmg\n"))

    def test_bad_digest_fails_closed(self):
        with self.assertRaises(ValueError):
            dmg_digest("v0.14.0", "nothex  Abacus-0.14.0-arm64.dmg\n")
        with self.assertRaises(ValueError):
            dmg_digest("v0.19.0", "nothex  Abacus-0.19.0-universal.dmg\n")
        with self.assertRaises(ValueError):
            version_parts("0.14.0-rc.1")

    def test_cask_names_the_image_and_app(self):
        cask = render("0.14.0", "c" * 64, "arm64")
        self.assertIn('cask "abacus-app" do', cask)
        self.assertIn('version "0.14.0"', cask)
        self.assertIn('sha256 "' + "c" * 64 + '"', cask)
        self.assertIn("Abacus-#{version}-arm64.dmg", cask)
        self.assertIn('app "Abacus.app"', cask)

    def test_arm64_cask_is_apple_silicon_only(self):
        cask = render("0.18.0", "c" * 64, "arm64")
        self.assertIn("depends_on arch: :arm64", cask)
        self.assertIn("Apple silicon only", cask)

    def test_universal_cask_runs_on_intel_and_apple_silicon(self):
        cask = render("0.19.0", "d" * 64)
        self.assertIn("Abacus-#{version}-universal.dmg", cask)
        self.assertNotIn("depends_on arch", cask)
        self.assertNotIn("Apple silicon only", cask)
        self.assertIn("depends_on macos: :sequoia", cask)
        self.assertIn("auto_updates true", cask)
        self.assertNotIn("arm64", cask)
        self.assertIn("auto_updates true", cask)  # the app updates itself with Sparkle



class CommitCaskWorkflowTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.cask = self.repo / "Casks/abacus-app.rb"
        self.cask.parent.mkdir()
        self.git_bin = shutil.which("git")
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith("GIT_") and key not in {"BASH_ENV", "ENV"}
        }
        self.env.update(HOME=str(self.repo), GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("commit", "--allow-empty", "-qm", "Fixture base")
        self.shim_dir = self.repo / ".git/fixture-bin"
        self.shim_dir.mkdir()
        shim = self.shim_dir / "git"
        shim.write_text(
            '#!/bin/sh\n'
            'if [ "$1" = push ]; then printf "%s\\n" push > .git/fixture-push; exit 0; fi\n'
            'exec "$FIXTURE_GIT" "$@"\n'
        )
        shim.chmod(0o700)

    def git(self, *args):
        return subprocess.check_output(
            [self.git_bin, *args], cwd=self.repo, env=self.env, text=True
        ).strip()

    def commit_step(self):
        workflow = Path(__file__).resolve().parents[1] / ".github/workflows/sync-abacus-app.yml"
        step = re.search(
            r"(?m)^      - name: Commit update when needed\n"
            r"        run: \|\n((?:          [^\n]*\n)+)",
            workflow.read_text(),
        )
        self.assertIsNotNone(step)
        return subprocess.run(
            ["bash", "--noprofile", "--norc", "-e", "-c", textwrap.dedent(step[1])],
            cwd=self.repo,
            env={
                **self.env,
                "PATH": str(self.shim_dir) + os.pathsep + os.environ["PATH"],
                "FIXTURE_GIT": self.git_bin,
            },
            capture_output=True,
            text=True,
            timeout=10,
        )

    def assert_no_update(self, before, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("abacus-app cask is current", result.stdout)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertFalse((self.repo / ".git/fixture-push").exists())

    def assert_only_cask_committed(self, result, unrelated=""):
        self.assertEqual(result.returncode, 0, result.stderr)
        changed = self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD")
        self.assertEqual(changed, "Casks/abacus-app.rb")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), unrelated)
        self.assertTrue((self.repo / ".git/fixture-push").exists())

    def test_missing_untracked_cask_is_noop_with_unrelated_staged_file(self):
        (self.repo / "unrelated").write_text("unrelated")
        self.git("add", "--", "unrelated")
        before = self.git("rev-parse", "HEAD")
        self.assert_no_update(before, self.commit_step())
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "unrelated")

    def test_generated_cask_is_the_only_path_committed(self):
        self.cask.write_text("generated")
        (self.repo / "unrelated").write_text("staged")
        (self.repo / "another").write_text("untracked")
        self.git("add", "--", "unrelated")
        self.assert_only_cask_committed(self.commit_step(), "unrelated")
        self.assertEqual(self.git("ls-files", "--", "another"), "")

    def test_tracked_cask_can_change_or_be_deleted(self):
        self.cask.write_text("first version")
        self.git("add", "--", "Casks/abacus-app.rb")
        self.git("commit", "-qm", "Track cask")
        self.assert_no_update(self.git("rev-parse", "HEAD"), self.commit_step())
        self.cask.write_text("second version")
        self.assert_only_cask_committed(self.commit_step())
        self.assertEqual(self.git("show", "HEAD:Casks/abacus-app.rb"), "second version")
        self.cask.unlink()
        self.assert_only_cask_committed(self.commit_step())
        self.assertEqual(self.git("ls-files", "--", "Casks/abacus-app.rb"), "")

    def test_git_add_error_is_not_ignored(self):
        self.cask.write_text("generated")
        (self.repo / ".git/index.lock").touch()
        before = self.git("rev-parse", "HEAD")
        result = self.commit_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("index.lock", result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertFalse((self.repo / ".git/fixture-push").exists())

    def test_git_index_read_error_is_not_treated_as_untracked(self):
        (self.repo / ".git/index").write_bytes(b"invalid index")
        result = self.commit_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("index", result.stderr)
        self.assertFalse((self.repo / ".git/fixture-push").exists())


if __name__ == "__main__":
    unittest.main()
