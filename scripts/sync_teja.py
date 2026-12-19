#!/usr/bin/env python3
"""Keep Formula/teja.rb aligned with the latest published Teja GitHub release."""

import hashlib
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen


REPOSITORY = "andrew-bierman/teja"
FORMULA = Path(__file__).resolve().parents[1] / "Formula" / "teja.rb"
URL_LINE = re.compile(
    rf'^  url "https://github\.com/{re.escape(REPOSITORY)}/archive/refs/tags/v(\d+\.\d+\.\d+)\.tar\.gz"$',
    re.MULTILINE,
)
SHA_LINE = re.compile(r'^  sha256 "([0-9a-f]{64})"$', re.MULTILINE)


def version_parts(version: str) -> tuple[int, int, int]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Invalid Teja version: {version!r}")
    return tuple(map(int, version.split(".")))


def release_tarball(release: dict) -> tuple[str, str]:
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Latest Teja release must not be a draft or prerelease")
    tag = release.get("tag_name", "")
    if not isinstance(tag, str) or not tag.startswith("v"):
        raise ValueError("Latest Teja release has no version tag")
    version = tag[1:]
    version_parts(version)
    url = f"https://github.com/{REPOSITORY}/archive/refs/tags/{tag}.tar.gz"
    return version, url


def formula_version(formula: str) -> str:
    matches = URL_LINE.findall(formula)
    if len(matches) != 1:
        raise ValueError("Teja formula must contain exactly one release tarball URL")
    return matches[0]


def updated_formula(formula: str, version: str, digest: str) -> str:
    version_parts(version)
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Invalid SHA-256 digest")
    if len(URL_LINE.findall(formula)) != 1 or len(SHA_LINE.findall(formula)) != 1:
        raise ValueError("Teja formula must contain one release tarball URL and one SHA-256")
    formula = URL_LINE.sub(
        f'  url "https://github.com/{REPOSITORY}/archive/refs/tags/v{version}.tar.gz"',
        formula,
    )
    return SHA_LINE.sub(f'  sha256 "{digest}"', formula)


def latest_release() -> dict:
    request = Request(
        f"https://api.github.com/repos/{REPOSITORY}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "teja-tap-sync"},
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def tarball_sha256(url: str) -> str:
    digest = hashlib.sha256()
    request = Request(url, headers={"User-Agent": "teja-tap-sync"})
    with urlopen(request, timeout=60) as response:
        while chunk := response.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    formula = FORMULA.read_text()
    current = formula_version(formula)
    latest, tarball_url = release_tarball(latest_release())
    if version_parts(latest) < version_parts(current):
        raise ValueError(f"Tap version {current} is newer than latest release {latest}")
    if latest == current:
        print(f"Teja formula already at {current}")
        return
    digest = tarball_sha256(tarball_url)
    FORMULA.write_text(updated_formula(formula, latest, digest))
    print(f"Updated Teja formula: {current} -> {latest}")


if __name__ == "__main__":
    main()
