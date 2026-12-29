#!/usr/bin/env python3
"""Keep Formula/teja.rb aligned with the latest published Teja GitHub release."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
import re
from typing import Any

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

REPOSITORY = "andrew-bierman/teja"
FORMULA = Path(__file__).resolve().parents[1] / "Formula" / "teja.rb"
URL_LINE = re.compile(
    rf'^  url "https://github\.com/{re.escape(REPOSITORY)}/archive/refs/tags/v(\d+\.\d+\.\d+)\.tar\.gz"$',
    re.MULTILINE,
)
SHA_LINE = re.compile(r'^  sha256 "([0-9a-f]{64})"$', re.MULTILINE)


def version_parts(version: str) -> tuple[int, int, int]:
    return common.parse_semver(version, label="Teja version")


def release_tarball(release: Mapping[str, Any]) -> tuple[str, str]:
    tag, version = common.extract_release_version(
        release,
        tag_prefix="v",
        require_prefix=True,
        label="Teja release",
    )
    return version, common.tag_tarball_url(REPOSITORY, tag)


def formula_version(formula: str) -> str:
    return common.extract_single_match(URL_LINE, formula, label="Teja release tarball URL")


def updated_formula(formula: str, version: str, digest: str) -> str:
    version_parts(version)
    common.validate_sha256(digest)
    formula = common.replace_single_match(
        URL_LINE,
        f'  url "{common.tag_tarball_url(REPOSITORY, f"v{version}")}"',
        formula,
        label="Teja release tarball URL",
    )
    return common.replace_single_match(
        SHA_LINE,
        f'  sha256 "{digest}"',
        formula,
        label="Teja formula sha256",
    )


def latest_release() -> dict[str, Any]:
    return common.fetch_latest_release(
        REPOSITORY,
        user_agent="teja-tap-sync",
        timeout=20.0,
    )


def tarball_sha256(url: str) -> str:
    return common.sha256_from_url(
        url,
        user_agent="teja-tap-sync",
        timeout=60.0,
    )


def main() -> None:
    formula = FORMULA.read_text()
    current = formula_version(formula)
    latest, tarball_url = release_tarball(latest_release())
    common.ensure_not_downgrade(current, latest, label="Teja tap version")
    if latest == current:
        print(f"Teja formula already at {current}")
        return
    digest = tarball_sha256(tarball_url)
    common.atomic_write_text(FORMULA, updated_formula(formula, latest, digest))
    print(f"Updated Teja formula: {current} -> {latest}")


if __name__ == "__main__":
    main()
