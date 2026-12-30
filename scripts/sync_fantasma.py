#!/usr/bin/env python3
"""Keep the Fantasma cask aligned with its latest published GitHub release."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
import re
from typing import Any

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

REPOSITORY = "andrew-bierman/fantasma"
CASK = Path(__file__).resolve().parents[1] / "Casks" / "fantasma.rb"
VERSION_LINE = re.compile(r'^  version "(\d+\.\d+\.\d+)"$', re.MULTILINE)
SHA_LINE = re.compile(r'^  sha256 "([0-9a-f]{64})"$', re.MULTILINE)


def version_parts(version: str) -> tuple[int, int, int]:
    return common.parse_semver(version, label="Fantasma version")


def release_asset(release: Mapping[str, Any]) -> tuple[str, str]:
    tag, version = common.extract_release_version(
        release,
        tag_prefix="v",
        require_prefix=True,
        label="Fantasma release",
    )
    filename = f"Fantasma-{version}-arm64.zip"
    asset = common.find_release_asset(
        release,
        filename,
        repo=REPOSITORY,
        tag=tag,
        label="Fantasma release",
    )
    return version, str(asset["browser_download_url"])


def cask_version(cask: str) -> str:
    return common.extract_single_match(VERSION_LINE, cask, label="Fantasma cask version")


def updated_cask(cask: str, version: str, digest: str) -> str:
    version_parts(version)
    common.validate_sha256(digest)
    cask = common.replace_single_match(
        VERSION_LINE,
        f'  version "{version}"',
        cask,
        label="Fantasma cask version",
    )
    return common.replace_single_match(
        SHA_LINE,
        f'  sha256 "{digest}"',
        cask,
        label="Fantasma cask sha256",
    )


def latest_release() -> dict[str, Any]:
    return common.fetch_latest_release(
        REPOSITORY,
        user_agent="fantasma-tap-sync",
        timeout=20.0,
    )


def asset_sha256(url: str) -> str:
    return common.sha256_from_url(
        url,
        user_agent="fantasma-tap-sync",
        timeout=60.0,
    )


def main() -> None:
    cask = CASK.read_text()
    current = cask_version(cask)
    latest, asset_url = release_asset(latest_release())
    common.ensure_not_downgrade(current, latest, label="Fantasma tap version")
    if latest == current:
        print(f"Fantasma cask already at {current}")
        return
    digest = asset_sha256(asset_url)
    common.atomic_write_text(CASK, updated_cask(cask, latest, digest))
    print(f"Updated Fantasma cask: {current} -> {latest}")


if __name__ == "__main__":
    main()
