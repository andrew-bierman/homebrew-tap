import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_abacus as s

OLD = (Path(__file__).resolve().parents[1] / "Formula" / "abacus.rb").read_text()
SUMS = "\n".join(f"{str(i) * 64}  abacus_0.13.0_{p}.tar.gz" for i, p in enumerate(s.PLATFORMS, 1))


class SyncAbacus(unittest.TestCase):
    def test_bumps_version_urls_and_digests(self):
        new = s.updated_formula(OLD, "0.13.0", SUMS)
        self.assertIn('v0.13.0/abacus_0.13.0_darwin_arm64', new)
        self.assertNotIn("0.12.1", new)
        self.assertIn("1" * 64, new)
        self.assertEqual(s.updated_formula(new, "0.13.0", SUMS), new)

    def test_parses_binary_mode_checksums_and_scopes_url_rewrite(self):
        binary_sums = "\n".join(
            f"{str(i) * 64} *abacus_0.99.0_{p}.tar.gz" for i, p in enumerate(s.PLATFORMS, 1)
        )
        with_other_url = OLD + '\n  # https://example.com/other/releases/download/v1.0.0/tool.tar.gz\n'
        new = s.updated_formula(with_other_url, "0.99.0", binary_sums)
        self.assertIn("https://example.com/other/releases/download/v1.0.0/tool.tar.gz", new)
        self.assertIn("v0.99.0/abacus_0.99.0_darwin_arm64.tar.gz", new)

    def test_missing_checksum_fails(self):
        with self.assertRaises(ValueError):
            s.updated_formula(OLD, "0.13.0", "")

    def test_main_rejects_downgrade_and_missing_tag_name(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            formula_path = Path(tmpdir) / "abacus.rb"
            formula_path.write_text(s.updated_formula(OLD, "0.99.0", "\n".join(
                f"{str(i) * 64}  abacus_0.99.0_{p}.tar.gz" for i, p in enumerate(s.PLATFORMS, 1)
            )))
            with patch.object(s, "FORMULA", formula_path):
                with patch.object(s, "get", return_value=json.dumps({"tag_name": "v0.13.0"}).encode()):
                    with self.assertRaises(ValueError):
                        s.main()
                with patch.object(s, "get", return_value=json.dumps({}).encode()):
                    with self.assertRaises(ValueError):
                        s.main()


if __name__ == "__main__":
    unittest.main()
