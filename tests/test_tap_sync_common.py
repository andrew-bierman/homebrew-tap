import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import (
    sync_abacus,
    sync_abacus_app,
    sync_fantasma,
    sync_rex_chat,
    sync_rex_tui,
    sync_teja,
    tap_sync_common as common,
)

ROOT = Path(__file__).resolve().parents[1]


class FakeHTTPResponse:
    def __init__(self, payload: bytes) -> None:
        self._stream = io.BytesIO(payload)

    def read(self, size: int = -1) -> bytes:
        return self._stream.read(size)

    def __enter__(self) -> "FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


class GitHubFetchTests(unittest.TestCase):
    def test_url_builders(self):
        self.assertEqual(
            common.latest_release_url("andrew-bierman/abacus"),
            "https://api.github.com/repos/andrew-bierman/abacus/releases/latest",
        )
        self.assertEqual(
            common.release_download_url("andrew-bierman/abacus", "v1.2.3", "SHA256SUMS"),
            "https://github.com/andrew-bierman/abacus/releases/download/v1.2.3/SHA256SUMS",
        )
        self.assertEqual(
            common.tag_tarball_url("andrew-bierman/teja", "v0.4.0"),
            "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.4.0.tar.gz",
        )

    def test_github_headers_with_and_without_token(self):
        self.assertEqual(
            common.github_headers(user_agent="test-agent", env={}),
            {"User-Agent": "test-agent", "Accept": common.GITHUB_API_ACCEPT},
        )
        self.assertEqual(
            common.github_headers(user_agent="test-agent", env={"GITHUB_TOKEN": "tok-123"}),
            {
                "User-Agent": "test-agent",
                "Accept": common.GITHUB_API_ACCEPT,
                "Authorization": "Bearer tok-123",
            },
        )
        self.assertEqual(
            common.github_headers(
                user_agent="test-agent",
                accept=None,
                include_token=False,
                env={"GITHUB_TOKEN": "tok-123"},
            ),
            {"User-Agent": "test-agent"},
        )
        self.assertEqual(
            common.github_headers(
                user_agent="test-agent",
                token="explicit-tok",
                env={"GITHUB_TOKEN": "env-tok"},
            )["Authorization"],
            "Bearer explicit-tok",
        )

    def test_fetch_latest_release_sends_token_and_parses_json(self):
        captured = {}

        def fake_urlopen(request, timeout=None):
            captured["url"] = request.full_url
            captured["headers"] = dict(request.header_items())
            captured["timeout"] = timeout
            return FakeHTTPResponse(json.dumps({"tag_name": "v1.2.3"}).encode())

        with (
            patch.dict(os.environ, {"GITHUB_TOKEN": "secret-token"}, clear=False),
            patch.object(common, "urlopen", side_effect=fake_urlopen),
        ):
            release = common.fetch_latest_release(
                "andrew-bierman/abacus",
                user_agent="abacus-test",
                timeout=15.0,
            )

        self.assertEqual(release, {"tag_name": "v1.2.3"})
        self.assertEqual(
            captured["url"],
            "https://api.github.com/repos/andrew-bierman/abacus/releases/latest",
        )
        self.assertEqual(captured["headers"]["User-agent"], "abacus-test")
        self.assertEqual(captured["headers"]["Accept"], common.GITHUB_API_ACCEPT)
        self.assertEqual(captured["headers"]["Authorization"], "Bearer secret-token")
        self.assertEqual(captured["timeout"], 15.0)

    def test_fetch_latest_release_without_token_omits_auth_header(self):
        captured = {}

        def fake_urlopen(request, timeout=None):
            captured["headers"] = dict(request.header_items())
            return FakeHTTPResponse(b'{"tag_name": "v0.1.0"}')

        with (
            patch.dict(os.environ, {"GITHUB_TOKEN": ""}, clear=False),
            patch.object(common, "urlopen", side_effect=fake_urlopen),
        ):
            release = common.fetch_latest_release("andrew-bierman/fantasma")

        self.assertEqual(release["tag_name"], "v0.1.0")
        self.assertNotIn("Authorization", captured["headers"])

    def test_fetch_latest_release_rejects_non_object_json(self):
        with patch.object(common, "urlopen", return_value=FakeHTTPResponse(b"[]")):
            with self.assertRaises(ValueError):
                common.fetch_latest_release("andrew-bierman/abacus")

    def test_fetch_text_decodes_utf8(self):
        with patch.object(common, "urlopen", return_value=FakeHTTPResponse(b"hello\n")):
            self.assertEqual(common.fetch_text("https://example.invalid/sums"), "hello\n")


class VersionAndAssetTests(unittest.TestCase):
    def test_parse_semver_and_downgrade_guard(self):
        self.assertEqual(common.parse_semver("0.22.4"), (0, 22, 4))
        self.assertEqual(common.parse_semver("10.2.30"), (10, 2, 30))
        common.ensure_not_downgrade("1.2.3", "1.2.3")
        common.ensure_not_downgrade("1.2.3", "1.2.10")
        with self.assertRaises(ValueError):
            common.ensure_not_downgrade("1.2.10", "1.2.3")
        for bad in ("v1.0.0", "1.0", "1.0.0-rc.1", "1.0.0 ", "a.b.c", "١.2.3"):
            with self.assertRaises(ValueError):
                common.parse_semver(bad)

    def test_extract_release_version(self):
        self.assertEqual(
            common.extract_release_version({"tag_name": "v2.3.4", "draft": False, "prerelease": False}),
            ("v2.3.4", "2.3.4"),
        )
        self.assertEqual(
            common.extract_release_version(
                {"tag_name": "rex-tui-v0.1.5"},
                tag_prefix="rex-tui-v",
                require_prefix=True,
            ),
            ("rex-tui-v0.1.5", "0.1.5"),
        )
        self.assertEqual(
            common.extract_release_version({"tag_name": "0.9.1"}, require_prefix=False),
            ("0.9.1", "0.9.1"),
        )
        for bad in (
            {"tag_name": "v1.0.0", "draft": True},
            {"tag_name": "v1.0.0", "prerelease": True},
            {"tag_name": "1.0.0"},
            {"tag_name": ""},
            {"tag_name": None},
            {},
            {"tag_name": "v1.0.0-beta.1"},
        ):
            with self.assertRaises(ValueError):
                common.extract_release_version(bad)

    def test_find_and_match_release_asset(self):
        repo = "andrew-bierman/fantasma"
        tag = "v0.4.32"
        url_arm = f"https://github.com/{repo}/releases/download/{tag}/Fantasma-0.4.32-arm64.zip"
        url_uni = f"https://github.com/{repo}/releases/download/{tag}/Fantasma-0.4.32-universal.zip"
        release = {
            "tag_name": tag,
            "assets": [
                {"name": "Fantasma-0.4.32-arm64.zip", "browser_download_url": url_arm},
                {"name": "Fantasma-0.4.32-universal.zip", "browser_download_url": url_uni},
            ],
        }
        asset = common.find_release_asset(release, "Fantasma-0.4.32-arm64.zip", repo=repo)
        self.assertEqual(asset["browser_download_url"], url_arm)

        matched = common.match_first_release_asset(
            release,
            ("Fantasma-0.4.32-universal.zip", "Fantasma-0.4.32-arm64.zip"),
            repo=repo,
        )
        self.assertIsNotNone(matched)
        self.assertEqual(matched[0], "Fantasma-0.4.32-universal.zip")
        self.assertEqual(matched[1]["browser_download_url"], url_uni)

        self.assertIsNone(common.match_first_release_asset(release, ("missing.zip",), repo=repo))

        bad_url_release = {
            "tag_name": tag,
            "assets": [
                {"name": "Fantasma-0.4.32-arm64.zip", "browser_download_url": "https://evil.invalid/a.zip"}
            ],
        }
        with self.assertRaises(ValueError):
            common.find_release_asset(bad_url_release, "Fantasma-0.4.32-arm64.zip", repo=repo)

        dup_release = {
            "tag_name": tag,
            "assets": [
                {"name": "Fantasma-0.4.32-arm64.zip", "browser_download_url": url_arm},
                {"name": "Fantasma-0.4.32-arm64.zip", "browser_download_url": url_arm},
            ],
        }
        with self.assertRaises(ValueError):
            common.find_release_asset(dup_release, "Fantasma-0.4.32-arm64.zip", repo=repo)

    def test_extract_and_replace_single_match(self):
        pat = re.compile(r'^  version "([^"]+)"$', re.MULTILINE)
        sample = 'cask "x" do\n  version "1.0.0"\nend\n'
        self.assertEqual(common.extract_single_match(pat, sample, label="version"), "1.0.0")
        self.assertEqual(
            common.replace_single_match(pat, '  version "2.0.0"', sample, label="version"),
            'cask "x" do\n  version "2.0.0"\nend\n',
        )
        with self.assertRaises(ValueError):
            common.extract_single_match(pat, 'cask "x" do\nend\n', label="version")
        with self.assertRaises(ValueError):
            common.extract_single_match(pat, sample + sample, label="version")
        with self.assertRaises(ValueError):
            common.replace_single_match(pat, '  version "2.0.0"', sample + sample, label="version")


class Sha256Tests(unittest.TestCase):
    def test_validate_parse_lookup_and_require_sha256(self):
        d1 = "a" * 64
        d2 = "b" * 64
        sums = f"{d1}  plain.tar.gz\n{d2} *binary.dmg\nbadhex  broken.zip\ngarbage\n"

        parsed = common.parse_sha256sums(sums)
        self.assertEqual(parsed["plain.tar.gz"], d1)
        self.assertEqual(parsed["binary.dmg"], d2)
        self.assertEqual(common.lookup_sha256(sums, "plain.tar.gz"), d1)
        self.assertEqual(common.lookup_sha256(sums, "binary.dmg"), d2)
        self.assertIsNone(common.lookup_sha256(sums, "missing.tar.gz"))
        self.assertEqual(common.require_sha256(parsed, "binary.dmg"), d2)

        with self.assertRaises(ValueError):
            common.lookup_sha256(sums, "broken.zip")
        with self.assertRaises(ValueError):
            common.require_sha256(sums, "missing.tar.gz")
        with self.assertRaises(ValueError):
            common.validate_sha256("A" * 64)

    def test_sha256_from_url_streams_chunks_without_forwarding_env_token(self):
        payload = b"homebrew-tap-chunk-" * 100
        expected = hashlib.sha256(payload).hexdigest()
        captured = {}

        def fake_urlopen(request, timeout=None):
            captured["headers"] = dict(request.header_items())
            captured["timeout"] = timeout
            return FakeHTTPResponse(payload)

        with (
            patch.dict(os.environ, {"GITHUB_TOKEN": "do-not-leak"}, clear=False),
            patch.object(common, "urlopen", side_effect=fake_urlopen),
        ):
            digest = common.sha256_from_url(
                "https://github.com/andrew-bierman/fantasma/releases/download/v0.1.0/a.zip",
                user_agent="fantasma-test",
                timeout=45.0,
                chunk_size=17,
            )

        self.assertEqual(digest, expected)
        self.assertEqual(captured["headers"], {"User-agent": "fantasma-test"})
        self.assertEqual(captured["timeout"], 45.0)


class AtomicWriteTests(unittest.TestCase):
    def test_atomic_write_creates_preserves_mode_and_leaves_no_temp_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            target = root / "nested" / "example.rb"
            wrote = common.atomic_write_text(target, "first\n")
            self.assertTrue(wrote)
            self.assertEqual(target.read_text(), "first\n")
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)
            self.assertEqual(list(target.parent.iterdir()), [target])

            target.chmod(0o640)
            self.assertFalse(common.atomic_write_text(target, "first\n", only_if_changed=True))
            self.assertTrue(common.atomic_write_text(target, "second\n", only_if_changed=True))
            self.assertEqual(target.read_text(), "second\n")
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o640)
            self.assertEqual(list(target.parent.iterdir()), [target])

    def test_atomic_write_cleans_up_temp_file_on_replace_failure(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "cask.rb"
            target.write_text("original\n")
            with patch.object(common.os, "replace", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    common.atomic_write_text(target, "updated\n")
            self.assertEqual(target.read_text(), "original\n")
            self.assertEqual(list(target.parent.iterdir()), [target])


class ByteIdenticalFixtureTests(unittest.TestCase):
    def test_abacus_formula_fixture_is_byte_identical(self):
        text = (ROOT / "Formula" / "abacus.rb").read_text()
        version = re.search(r"releases/download/v(\d+\.\d+\.\d+)/", text)[1]
        digests = re.findall(r'abacus_[^"]+_(darwin_arm64|darwin_amd64|linux_arm64|linux_amd64)\.tar\.gz"\n\s+sha256 "([0-9a-f]{64})"', text)
        self.assertEqual(len(digests), 4)
        sums = "\n".join(f"{sha}  abacus_{version}_{plat}.tar.gz" for plat, sha in digests) + "\n"
        self.assertEqual(sync_abacus.updated_formula(text, version, sums), text)

    def test_abacus_app_cask_fixture_is_byte_identical(self):
        text = (ROOT / "Casks" / "abacus-app.rb").read_text()
        version = re.search(r'^  version "([^"]+)"$', text, re.MULTILINE)[1]
        sha = re.search(r'^  sha256 "([0-9a-f]{64})"$', text, re.MULTILINE)[1]
        kind = "arm64" if "-arm64.dmg" in text else "universal"
        self.assertEqual(sync_abacus_app.render(version, sha, kind), text)

    def test_fantasma_cask_fixture_is_byte_identical(self):
        text = (ROOT / "Casks" / "fantasma.rb").read_text()
        version = sync_fantasma.cask_version(text)
        sha = re.search(r'^  sha256 "([0-9a-f]{64})"$', text, re.MULTILINE)[1]
        self.assertEqual(sync_fantasma.updated_cask(text, version, sha), text)

    def test_rex_chat_cask_fixture_is_byte_identical(self):
        text = (ROOT / "Casks" / "rex-chat.rb").read_text()
        version = re.search(r'^  version "([^"]+)"$', text, re.MULTILINE)[1]
        sha = re.search(r'^  sha256 "([0-9a-f]{64})"$', text, re.MULTILINE)[1]
        self.assertEqual(sync_rex_chat.render(version, sha), text)

    def test_rex_tui_formula_fixture_is_byte_identical(self):
        text = (ROOT / "Formula" / "rex-tui.rb").read_text()
        version = sync_rex_tui.formula_version(text)
        digests = re.findall(r'/rex-tui-([^"/]+)\.tar\.xz"\n\s+sha256 "([0-9a-f]{64})"', text)
        self.assertEqual(len(digests), 4)
        sums = "\n".join(f"{sha}  rex-tui-{target}.tar.xz" for target, sha in digests) + "\n"
        self.assertEqual(sync_rex_tui.updated_formula(text, version, sums), text)

    def test_teja_formula_fixture_is_byte_identical(self):
        text = (ROOT / "Formula" / "teja.rb").read_text()
        version = sync_teja.formula_version(text)
        sha = re.search(r'^  sha256 "([0-9a-f]{64})"$', text, re.MULTILINE)[1]
        self.assertEqual(sync_teja.updated_formula(text, version, sha), text)


class TemplateValidationTests(unittest.TestCase):
    def _assert_valid_ruby(self, rendered: str, filename: str) -> None:
        self.assertNotRegex(rendered, r"\{\{[^}]+\}\}", f"Unresolved placeholder in {filename}")
        ruby = shutil.which("ruby")
        if ruby is None:
            self.skipTest("ruby is not installed")
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / filename
            path.write_text(rendered)
            result = subprocess.run([ruby, "-c", str(path)], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, f"ruby -c failed for {filename}: {result.stderr}")

    def test_formula_template_renders_valid_ruby(self):
        template = (ROOT / "templates" / "formula.rb.tmpl").read_text()
        replacements = {
            "{{CLASS_NAME}}": "SampleTool",
            "{{DESC}}": "Sample CLI tool",
            "{{REPO}}": "andrew-bierman/sample-tool",
            "{{VERSION}}": "0.1.0",
            "{{LICENSE}}": "MIT",
            "{{TAG_PREFIX}}": "v",
            "{{ASSET_DARWIN_ARM64}}": "sample-tool_0.1.0_darwin_arm64.tar.gz",
            "{{SHA256_DARWIN_ARM64}}": "1" * 64,
            "{{ASSET_DARWIN_AMD64}}": "sample-tool_0.1.0_darwin_amd64.tar.gz",
            "{{SHA256_DARWIN_AMD64}}": "2" * 64,
            "{{ASSET_LINUX_ARM64}}": "sample-tool_0.1.0_linux_arm64.tar.gz",
            "{{SHA256_LINUX_ARM64}}": "3" * 64,
            "{{ASSET_LINUX_AMD64}}": "sample-tool_0.1.0_linux_amd64.tar.gz",
            "{{SHA256_LINUX_AMD64}}": "4" * 64,
            "{{BINARY_NAME}}": "sample-tool",
            "{{VERSION_FLAG}}": "--version",
        }
        rendered = template
        for token, value in replacements.items():
            self.assertIn(token, template)
            rendered = rendered.replace(token, value)
        self._assert_valid_ruby(rendered, "sample-tool.rb")

    def test_cask_template_renders_valid_ruby(self):
        template = (ROOT / "templates" / "cask.rb.tmpl").read_text()
        replacements = {
            "{{CASK_TOKEN}}": "sample-app",
            "{{VERSION}}": "0.1.0",
            "{{SHA256}}": "a" * 64,
            "{{REPO}}": "andrew-bierman/sample-app",
            "{{TAG_PREFIX}}": "v",
            "{{ASSET_TEMPLATE}}": "SampleApp-#{version}-universal.dmg",
            "{{APP_NAME}}": "SampleApp",
            "{{DESC}}": "Sample macOS app",
            "{{MIN_MACOS}}": "sequoia",
            "{{APP_BUNDLE}}": "SampleApp.app",
            "{{CAVEATS}}": "Sample caveats.",
        }
        rendered = template
        for token, value in replacements.items():
            self.assertIn(token, template)
            rendered = rendered.replace(token, value)
        self._assert_valid_ruby(rendered, "sample-app.rb")


if __name__ == "__main__":
    unittest.main()
