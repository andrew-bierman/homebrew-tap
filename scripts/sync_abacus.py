#!/usr/bin/env python3
"""Keep Formula/abacus.rb aligned with the latest abacus GitHub release."""

from __future__ import annotations

import json
from pathlib import Path
import re

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

REPO = "andrew-bierman/abacus"
FORMULA = Path(__file__).resolve().parents[1] / "Formula" / "abacus.rb"
PLATFORMS = ("darwin_arm64", "darwin_amd64", "linux_arm64", "linux_amd64")


def get(url: str) -> bytes:
    return common.fetch_bytes(url, user_agent="abacus-tap-sync")


def version_parts(version: str) -> tuple[int, int, int]:
    return common.parse_semver(version, label="abacus version")


def parse_sha256sums(sums: str) -> dict[str, str]:
    return common.parse_sha256sums(sums)


def updated_formula(text: str, version: str, sums: str) -> str:
    version_parts(version)
    digests = parse_sha256sums(sums)
    for plat in PLATFORMS:
        name = f"abacus_{version}_{plat}.tar.gz"
        digest = common.require_sha256(digests, name)
        pat = re.compile(rf'(url "[^"]*abacus_)[^"]*(_{plat}\.tar\.gz"\n\s+sha256 ")[0-9a-f]{{64}}"')
        text = common.replace_single_match(
            pat,
            lambda m, d=digest: f'{m[1]}{version}{m[2]}{d}"',
            text,
            label=f"abacus {plat} block",
        )
    return re.sub(
        rf"(https://github\.com/{re.escape(REPO)}/releases/download/v)[\d.]+/",
        rf"\g<1>{version}/",
        text,
    )


def main() -> None:
    rel = json.loads(get(common.latest_release_url(REPO)))
    tag, version = common.extract_release_version(
        rel,
        tag_prefix="v",
        require_prefix=False,
        label="abacus release",
    )
    old = FORMULA.read_text()
    current = re.findall(
        rf"https://github\.com/{re.escape(REPO)}/releases/download/v(\d+\.\d+\.\d+)/",
        old,
    )
    if current:
        common.ensure_not_downgrade(current[0], version, label="abacus formula")
    sums = get(common.release_download_url(REPO, tag, "SHA256SUMS")).decode()
    new = updated_formula(old, version, sums)
    common.atomic_write_text(FORMULA, new, only_if_changed=True)


if __name__ == "__main__":
    main()
