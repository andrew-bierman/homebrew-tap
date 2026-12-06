import sys
import unittest
from pathlib import Path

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

    def test_missing_checksum_fails(self):
        with self.assertRaises(ValueError):
            s.updated_formula(OLD, "0.13.0", "")


if __name__ == "__main__":
    unittest.main()
