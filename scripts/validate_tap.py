#!/usr/bin/env python3
"""Offline structural validator for this Homebrew tap.

Stdlib-only, no network calls. Checks every Formula/*.rb and Casks/*.rb
for the structural invariants the sync workflows rely on, and cross-checks
README.md against the files on disk. Exit status is 0 when there are no
errors (warnings, e.g. README drift, do not fail the run).
"""

import argparse
import json
import re
import sys
from pathlib import Path

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PLACEHOLDER_DIGESTS = {"0" * 64, "a" * 64, "0123456789abcdef" * 4}
ARTIFACT_STANZAS = (
    "app", "binary", "pkg", "installer", "suite", "artifact", "manpage",
    "font", "prefpane", "quicklook", "screen_saver", "service",
    "keyboard_layout", "color_scheme",
)


def pascal_case(stem: str) -> str:
    """'rex-tui' -> 'RexTui', 'abacus-app' -> 'AbacusApp'."""
    return "".join(part[:1].upper() + part[1:] for part in re.split(r"[-_]", stem) if part)


def is_valid_sha256(value: str) -> bool:
    return bool(SHA256_RE.match(value)) and value not in PLACEHOLDER_DIGESTS


def _quoted(text: str, stanza: str) -> list[str]:
    return re.findall(rf'^\s*{re.escape(stanza)}\s+"([^"]*)"', text, re.MULTILINE)


def _check_common(text: str, errors: list[str], *, what: str) -> None:
    if ":no_check" in text:
        errors.append(f"{what}: :no_check is not allowed; every download needs a sha256")
    for url in _quoted(text, "url"):
        if url.startswith("http://"):
            errors.append(f"{what}: url must use https://, got {url!r}")
        elif not url.startswith("https://"):
            errors.append(f"{what}: url must use https://, got {url!r}")


def _check_sha_values(values: list[str], errors: list[str], *, what: str) -> None:
    for value in values:
        if not SHA256_RE.match(value):
            errors.append(f"{what}: sha256 {value!r} is not 64 lowercase hex characters")
        elif value in PLACEHOLDER_DIGESTS:
            errors.append(f"{what}: sha256 {value!r} is a placeholder, not a real digest")


def validate_formula(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    what = str(path)
    match = re.search(r"^class\s+(\w+)\s*<\s*Formula", text, re.MULTILINE)
    expected = pascal_case(path.stem)
    if not match:
        errors.append(f"{what}: missing 'class {expected} < Formula'")
    elif match.group(1) != expected:
        errors.append(f"{what}: class {match.group(1)} should be {expected} for {path.name}")
    for stanza in ("desc", "homepage"):
        if not _quoted(text, stanza):
            errors.append(f"{what}: missing {stanza}")
    urls = _quoted(text, "url")
    shas = _quoted(text, "sha256")
    if not urls:
        errors.append(f"{what}: no url")
    if not shas:
        errors.append(f"{what}: no sha256")
    elif len(urls) != len(shas):
        errors.append(f"{what}: {len(urls)} url(s) but {len(shas)} sha256(s); each url needs a matching sha256")
    _check_common(text, errors, what=what)
    _check_sha_values(shas, errors, what=what)
    if not re.search(r"^\s*def install\b", text, re.MULTILINE):
        errors.append(f"{what}: missing 'def install'")
    if not re.search(r"^\s*test do\b", text, re.MULTILINE):
        errors.append(f"{what}: missing 'test do'")
    return errors


def _arch_blocks(text: str) -> list[tuple[str, str]]:
    """Return (kind, body) for each on_arm/on_intel block, by indentation."""
    lines = text.splitlines()
    blocks: list[tuple[str, str]] = []
    i = 0
    while i < len(lines):
        match = re.match(r"^(\s*)on_(arm|intel)\s+do\b", lines[i])
        if not match:
            i += 1
            continue
        indent = len(match.group(1))
        body: list[str] = []
        i += 1
        while i < len(lines):
            line = lines[i]
            if len(line) - len(line.lstrip()) <= indent and line.strip() == "end":
                break
            body.append(line)
            i += 1
        blocks.append((match.group(2), "\n".join(body)))
    return blocks


def validate_cask(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    what = str(path)
    if not re.search(rf'^cask\s+"{re.escape(path.stem)}"\s+do\b', text, re.MULTILINE):
        errors.append(f"{what}: missing 'cask \"{path.stem}\" do'")
    if not _quoted(text, "version"):
        errors.append(f"{what}: missing version")
    for stanza in ("name", "desc", "homepage"):
        if not _quoted(text, stanza):
            errors.append(f"{what}: missing {stanza}")
    urls = _quoted(text, "url")
    if not urls:
        errors.append(f"{what}: no url")
    _check_common(text, errors, what=what)
    # sha256: single, per-arch blocks, or inline `sha256 arm: ..., intel: ...`.
    shas = _quoted(text, "sha256")
    inline: list[str] = []
    for line in text.splitlines():
        if re.match(r"^\s*sha256\s+(?:arm|intel):", line):
            inline.extend(re.findall(r'"([^"]+)"', line))
    if not shas and not inline:
        errors.append(f"{what}: no sha256")
    _check_sha_values(shas + inline, errors, what=what)
    for kind, body in _arch_blocks(text):
        if not _quoted(body, "sha256"):
            errors.append(f"{what}: on_{kind} block has no sha256")
        if not _quoted(body, "url"):
            errors.append(f"{what}: on_{kind} block has no url")
    if not any(re.search(rf"^\s*{re.escape(a)}\b", text, re.MULTILINE) for a in ARTIFACT_STANZAS):
        errors.append(f"{what}: no install artifact (app, binary, pkg, ...)")
    return errors


def _readme_kinds(text: str) -> dict[str, str]:
    """Parse the README package table: token -> kind ('formula'/'cask')."""
    kinds: dict[str, str] = {}
    headers: list[str] | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if headers is None:
            headers = [cell.lower() for cell in cells]
            continue
        if all(set(cell) <= {"-", ":"} for cell in cells):
            continue
        record = dict(zip(headers, cells))
        if "name" in record and "kind" in record:
            kinds[record["name"].strip("`")] = record["kind"].strip("`").lower()
    return kinds


def validate_readme(root: Path, formulas: list[Path], casks: list[Path]) -> list[str]:
    readme = root / "README.md"
    if not readme.is_file():
        return [f"{readme}: missing README.md"]
    kinds = _readme_kinds(readme.read_text())
    warnings: list[str] = []
    for path, expected in [(p, "formula") for p in formulas] + [(p, "cask") for p in casks]:
        if path.stem not in kinds:
            warnings.append(f"README.md: no entry for {path.stem} ({expected})")
        elif kinds[path.stem] != expected:
            warnings.append(
                f"README.md: {path.stem} listed as {kinds[path.stem]!r}, expected {expected!r}"
            )
    return warnings


def validate_tap(root: Path) -> dict[str, object]:
    formulas = sorted((root / "Formula").glob("*.rb"))
    casks = sorted((root / "Casks").glob("*.rb"))
    errors: list[str] = []
    for path in formulas:
        errors.extend(validate_formula(path, path.read_text()))
    for path in casks:
        errors.extend(validate_cask(path, path.read_text()))
    warnings = validate_readme(root, formulas, casks)
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "checked": [str(p) for p in formulas + casks],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Formula/ and Casks/ offline.")
    parser.add_argument("--root", type=Path, default=None,
                        help="tap root (default: parent of scripts/)")
    parser.add_argument("--json", action="store_true", help="emit JSON report")
    args = parser.parse_args(argv)
    root = args.root or Path(__file__).resolve().parents[1]
    report = validate_tap(root)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for error in report["errors"]:  # type: ignore[union-attr]
            print(f"error: {error}")
        for warning in report["warnings"]:  # type: ignore[union-attr]
            print(f"warning: {warning}")
        print(f"{len(report['checked'])} file(s) checked, "
              f"{len(report['errors'])} error(s), {len(report['warnings'])} warning(s)")  # type: ignore[arg-type]
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
