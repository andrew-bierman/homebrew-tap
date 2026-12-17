import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
FORMULA_DIR = ROOT / "Formula"
CASKS_DIR = ROOT / "Casks"
TAP_PREFIX = "andrew-bierman/tap/"


def parse_readme_table(text: str) -> dict[str, dict[str, str]]:
    """Parse the package table from README.md keyed by package name."""
    rows: dict[str, dict[str, str]] = {}
    headers: list[str] | None = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line.startswith("|") or not line.endswith("|"):
            if headers is not None and rows:
                break
            continue

        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if headers is None:
            headers = [cell.lower() for cell in cells]
            continue

        if all(set(cell) <= {"-", ":"} for cell in cells):
            continue

        record = dict(zip(headers, cells))
        name = record["name"].strip("`")
        rows[name] = {
            "kind": record["kind"].strip("`"),
            "install": record.get("install", "").strip("`"),
            "description": record.get("what it is", ""),
        }

    return rows


class ReadmeAuditTest(unittest.TestCase):
    def test_table_matches_formula_and_cask_files(self):
        text = README.read_text()
        rows = parse_readme_table(text)

        formulas = {p.stem: p for p in sorted(FORMULA_DIR.glob("*.rb"))}
        casks = {p.stem: p for p in sorted(CASKS_DIR.glob("*.rb"))}

        self.assertEqual(set(rows.keys()), set(formulas) | set(casks))

        for name, path in formulas.items():
            self.assertIn("< Formula", path.read_text())
            self.assertEqual(rows[name]["kind"], "formula")
            self.assertEqual(
                rows[name]["install"],
                f"brew install {TAP_PREFIX}{name}",
            )

        for name, path in casks.items():
            self.assertIn(f'cask "{name}" do', path.read_text())
            self.assertEqual(rows[name]["kind"], "cask")
            self.assertEqual(
                rows[name]["install"],
                f"brew install --cask {TAP_PREFIX}{name}",
            )

    def test_all_brew_install_commands_match_package_kind(self):
        text = README.read_text()
        formulas = {p.stem for p in FORMULA_DIR.glob("*.rb")}
        casks = {p.stem for p in CASKS_DIR.glob("*.rb")}

        matches = list(
            re.finditer(
                r"brew install(?P<cask_flag>\s+--cask)?\s+andrew-bierman/tap/(?P<name>[A-Za-z0-9_-]+)",
                text,
            )
        )
        self.assertGreater(len(matches), 0)

        for match in matches:
            name = match.group("name")
            has_cask_flag = match.group("cask_flag") is not None
            if name in casks:
                self.assertTrue(
                    has_cask_flag,
                    f"Expected --cask for {name} in: {match.group(0)}",
                )
            elif name in formulas:
                self.assertFalse(
                    has_cask_flag,
                    f"Unexpected --cask for formula {name} in: {match.group(0)}",
                )
            else:
                self.fail(f"Unknown package {name} in README install command")

    def test_ruby_syntax_for_all_formulas_and_casks(self):
        ruby = shutil.which("ruby")
        if ruby is None:
            self.skipTest("ruby is not installed")

        rb_files = sorted(FORMULA_DIR.glob("*.rb")) + sorted(CASKS_DIR.glob("*.rb"))
        self.assertGreater(len(rb_files), 0)
        for path in rb_files:
            result = subprocess.run(
                [ruby, "-c", str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                result.returncode,
                0,
                f"Syntax check failed for {path}: {result.stderr}",
            )


if __name__ == "__main__":
    unittest.main()
