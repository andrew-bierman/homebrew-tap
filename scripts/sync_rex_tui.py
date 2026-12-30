#!/usr/bin/env python3
"""Keep Formula/rex-tui.rb aligned with the latest published rex-tui GitHub release."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
import re
from typing import Any

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

REPOSITORY = "andrew-bierman/rex-tui"
TAG_PREFIX = "rex-tui-v"
FORMULA = Path(__file__).resolve().parents[1] / "Formula" / "rex-tui.rb"
TARGETS = (
    "aarch64-apple-darwin",
    "x86_64-apple-darwin",
    "aarch64-unknown-linux-gnu",
    "x86_64-unknown-linux-gnu",
)
VERSION_LINE = re.compile(r'^  version "(\d+\.\d+\.\d+)"$', re.MULTILINE)


def version_parts(version: str) -> tuple[int, int, int]:
    return common.parse_semver(version, label="rex-tui version")


def release_tag_and_version(release: Mapping[str, Any]) -> tuple[str, str]:
    return common.extract_release_version(
        release,
        tag_prefix=TAG_PREFIX,
        require_prefix=True,
        label="rex-tui release",
    )


def formula_version(formula: str) -> str:
    return common.extract_single_match(VERSION_LINE, formula, label="rex-tui formula version")


def parse_sha256sums(sums: str) -> dict[str, str]:
    return common.parse_sha256sums(sums)


def updated_formula(formula: str, version: str, sums: str) -> str:
    version_parts(version)
    text = common.replace_single_match(
        VERSION_LINE,
        f'  version "{version}"',
        formula,
        label="rex-tui formula version",
    )
    digests = parse_sha256sums(sums)
    for target in TARGETS:
        asset = f"rex-tui-{target}.tar.xz"
        digest = common.require_sha256(digests, asset)
        pat = re.compile(
            rf'(url "https://github\.com/{re.escape(REPOSITORY)}/releases/download/{re.escape(TAG_PREFIX)})'
            rf'\d+\.\d+\.\d+'
            rf'(/rex-tui-{re.escape(target)}\.tar\.xz"\n\s+sha256 ")[0-9a-f]{{64}}"'
        )
        text = common.replace_single_match(
            pat,
            lambda m, d=digest: f'{m[1]}{version}{m[2]}{d}"',
            text,
            label=f"rex-tui {target} block",
        )
    return text


def get(url: str) -> bytes:
    return common.fetch_bytes(url, user_agent="rex-tui-tap-sync")


def latest_release() -> dict[str, Any]:
    return common.fetch_latest_release(REPOSITORY, user_agent="rex-tui-tap-sync")


def release_sha256sums(tag: str) -> str:
    return get(common.release_download_url(REPOSITORY, tag, "SHA256SUMS")).decode()


def main() -> None:
    formula = FORMULA.read_text()
    current = formula_version(formula)
    tag, latest = release_tag_and_version(latest_release())
    common.ensure_not_downgrade(current, latest, label="rex-tui tap version")
    if latest == current:
        print(f"rex-tui formula already at {current}")
        return
    sums = release_sha256sums(tag)
    common.atomic_write_text(FORMULA, updated_formula(formula, latest, sums))
    print(f"Updated rex-tui formula: {current} -> {latest}")


if __name__ == "__main__":
    main()
