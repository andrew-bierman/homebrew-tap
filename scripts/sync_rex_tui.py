#!/usr/bin/env python3
"""Keep Formula/rex-tui.rb aligned with the latest published rex-tui GitHub release."""

import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen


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
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Invalid rex-tui version: {version!r}")
    return tuple(map(int, version.split(".")))


def release_tag_and_version(release: dict) -> tuple[str, str]:
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Latest rex-tui release must not be a draft or prerelease")
    tag = release.get("tag_name", "")
    if not isinstance(tag, str) or not tag.startswith(TAG_PREFIX):
        raise ValueError("Latest rex-tui release has no rex-tui-v version tag")
    version = tag.removeprefix(TAG_PREFIX)
    version_parts(version)
    return tag, version


def formula_version(formula: str) -> str:
    matches = VERSION_LINE.findall(formula)
    if len(matches) != 1:
        raise ValueError("rex-tui formula must contain exactly one version")
    return matches[0]


def parse_sha256sums(sums: str) -> dict[str, str]:
    digests: dict[str, str] = {}
    for line in sums.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        digest, sep, name = stripped.partition("  ")
        if not sep:
            continue
        digests[name.lstrip("*").strip()] = digest
    return digests


def updated_formula(formula: str, version: str, sums: str) -> str:
    version_parts(version)
    if len(VERSION_LINE.findall(formula)) != 1:
        raise ValueError("rex-tui formula must contain exactly one version")
    digests = parse_sha256sums(sums)
    text = VERSION_LINE.sub(f'  version "{version}"', formula)
    for target in TARGETS:
        asset = f"rex-tui-{target}.tar.xz"
        digest = digests.get(asset, "")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid or missing SHA-256 digest for {asset}")
        pat = re.compile(
            rf'(url "https://github\.com/{re.escape(REPOSITORY)}/releases/download/{re.escape(TAG_PREFIX)})'
            rf'\d+\.\d+\.\d+'
            rf'(/rex-tui-{re.escape(target)}\.tar\.xz"\n\s+sha256 ")[0-9a-f]{{64}}"'
        )
        text, count = pat.subn(lambda m: f'{m[1]}{version}{m[2]}{digest}"', text)
        if count != 1:
            raise ValueError(f"rex-tui formula must contain exactly one {target} block")
    return text


def get(url: str) -> bytes:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "rex-tui-tap-sync",
    }
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return response.read()


def latest_release() -> dict:
    return json.loads(get(f"https://api.github.com/repos/{REPOSITORY}/releases/latest"))


def release_sha256sums(tag: str) -> str:
    return get(f"https://github.com/{REPOSITORY}/releases/download/{tag}/SHA256SUMS").decode()


def main() -> None:
    formula = FORMULA.read_text()
    current = formula_version(formula)
    tag, latest = release_tag_and_version(latest_release())
    if version_parts(latest) < version_parts(current):
        raise ValueError(f"Tap version {current} is newer than latest release {latest}")
    if latest == current:
        print(f"rex-tui formula already at {current}")
        return
    sums = release_sha256sums(tag)
    FORMULA.write_text(updated_formula(formula, latest, sums))
    print(f"Updated rex-tui formula: {current} -> {latest}")


if __name__ == "__main__":
    main()
