import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_tap  # noqa: E402

GOOD_SHA = "a" * 63 + "b"  # valid hex, not a placeholder
OTHER_SHA = "b" * 63 + "c"

FORMULA = '''class RexTui < Formula
  desc "Ratatui terminal workspace client for Rex"
  homepage "https://github.com/andrew-bierman/rex-tui"
  url "https://example.com/rex-tui.tar.gz"
  sha256 "{sha}"
  def install
    bin.install "rex-tui"
  end
  test do
    assert_match version.to_s, shell_output("#{bin}/rex-tui --version")
  end
end
'''

CASK = '''cask "rex-chat" do
  version "0.8.0"
  sha256 "{sha}"
  url "https://example.com/Rat.zip"
  name "Rat"
  desc "Chat with coding agents running in Rex"
  homepage "https://github.com/andrew-bierman/rex-chat"
  app "Rat.app"
end
'''


def write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


class FormulaTest(unittest.TestCase):
    def check(self, text: str, name: str = "rex-tui.rb") -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(Path(tmp), name, text)
            return validate_tap.validate_formula(path, text)

    def test_valid_formula(self):
        self.assertEqual(self.check(FORMULA.replace("{sha}", GOOD_SHA)), [])

    def test_wrong_class_name(self):
        self.assertTrue(self.check(FORMULA.replace("{sha}", GOOD_SHA).replace("RexTui", "Rex")))
        self.assertTrue(self.check(FORMULA.replace("{sha}", GOOD_SHA).replace("RexTui", "rexTui")))

    def test_missing_desc_homepage_install_test(self):
        text = FORMULA.replace("{sha}", GOOD_SHA)
        for stanza in ('  desc "Ratatui terminal workspace client for Rex"\n',
                       '  homepage "https://github.com/andrew-bierman/rex-tui"\n'):
            self.assertTrue(self.check(text.replace(stanza, "")), stanza)
        self.assertTrue(self.check(text.replace("  def install", "  def setup")))
        self.assertTrue(self.check(text.replace("  test do", "  check do")))

    def test_http_url_and_no_check_rejected(self):
        text = FORMULA.replace("{sha}", GOOD_SHA).replace("https://example.com", "http://example.com")
        self.assertTrue(self.check(text))
        self.assertTrue(self.check(FORMULA.replace("{sha}", GOOD_SHA).replace(f'sha256 "{GOOD_SHA}"', "sha256 :no_check")))

    def test_bad_and_placeholder_sha256(self):
        self.assertTrue(self.check(FORMULA.replace("{sha}", "A" * 64)))  # uppercase
        self.assertTrue(self.check(FORMULA.replace("{sha}", "abc")))  # too short
        self.assertTrue(self.check(FORMULA.replace("{sha}", "0" * 64)))  # placeholder
        self.assertTrue(self.check(FORMULA.replace("{sha}", "0123456789abcdef" * 4)))

    def test_url_without_matching_sha256(self):
        text = FORMULA.replace("{sha}", GOOD_SHA) + '  url "https://example.com/extra.tar.gz"\n'
        self.assertTrue(self.check(text))


class CaskTest(unittest.TestCase):
    def check(self, text: str, name: str = "rex-chat.rb") -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(Path(tmp), name, text)
            return validate_tap.validate_cask(path, text)

    def test_valid_cask(self):
        self.assertEqual(self.check(CASK.replace("{sha}", GOOD_SHA)), [])

    def test_token_mismatch_and_missing_stanzas(self):
        self.assertTrue(self.check(CASK.replace("{sha}", GOOD_SHA).replace('cask "rex-chat"', 'cask "rat"')))
        text = CASK.replace("{sha}", GOOD_SHA)
        for stanza in ('  version "0.8.0"\n', '  name "Rat"\n',
                       '  desc "Chat with coding agents running in Rex"\n',
                       '  homepage "https://github.com/andrew-bierman/rex-chat"\n'):
            self.assertTrue(self.check(text.replace(stanza, "")), stanza)

    def test_http_url_no_check_and_bad_sha(self):
        text = CASK.replace("{sha}", GOOD_SHA)
        self.assertTrue(self.check(text.replace("https://example.com", "http://example.com")))
        self.assertTrue(self.check(text.replace(f'sha256 "{GOOD_SHA}"', "sha256 :no_check")))
        self.assertTrue(self.check(CASK.replace("{sha}", "xyz")))

    def test_missing_artifact(self):
        self.assertTrue(self.check(CASK.replace("{sha}", GOOD_SHA).replace('  app "Rat.app"\n', "")))

    def test_inline_arch_sha256(self):
        text = CASK.replace("{sha}", GOOD_SHA).replace(
            f'  sha256 "{GOOD_SHA}"',
            f'  sha256 arm: "{GOOD_SHA}", intel: "{OTHER_SHA}"',
        )
        self.assertEqual(self.check(text), [])
        bad = text.replace(OTHER_SHA, "not-a-digest")
        self.assertTrue(self.check(bad))

    def test_on_arm_on_intel_blocks(self):
        text = CASK.replace("{sha}", GOOD_SHA).replace(
            f'  sha256 "{GOOD_SHA}"\n  url "https://example.com/Rat.zip"',
            f'  on_arm do\n    sha256 "{GOOD_SHA}"\n    url "https://example.com/arm.zip"\n  end\n'
            f'  on_intel do\n    sha256 "{OTHER_SHA}"\n    url "https://example.com/intel.zip"\n  end',
        )
        self.assertEqual(self.check(text), [])
        missing = text.replace(f'    sha256 "{OTHER_SHA}"\n', "")
        self.assertTrue(self.check(missing))


class ReadmeAndCliTest(unittest.TestCase):
    def test_live_tap_is_valid(self):
        report = validate_tap.validate_tap(ROOT)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["warnings"], [])
        self.assertGreater(len(report["checked"]), 0)

    def test_readme_drift_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, "Formula/rex-tui.rb", FORMULA.replace("{sha}", GOOD_SHA))
            write(root, "Casks/rex-chat.rb", CASK.replace("{sha}", GOOD_SHA))
            write(root, "README.md",
                  "| Name | Kind |\n| --- | --- |\n| `rex-tui` | cask |\n")
            warnings = validate_tap.validate_readme(root, [root / "Formula/rex-tui.rb"],
                                                      [root / "Casks/rex-chat.rb"])
            self.assertTrue(any("rex-tui" in w and "cask" in w for w in warnings))
            self.assertTrue(any("rex-chat" in w for w in warnings))

    def test_cli_json_and_exit_code(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate_tap.py"), "--root", str(ROOT), "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], [])


if __name__ == "__main__":
    unittest.main()
