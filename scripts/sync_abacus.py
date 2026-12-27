#!/usr/bin/env python3
"""Keep Formula/abacus.rb aligned with the latest abacus GitHub release."""

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

REPO = "andrew-bierman/abacus"
FORMULA = Path(__file__).resolve().parents[1] / "Formula" / "abacus.rb"
PLATFORMS = ("darwin_arm64", "darwin_amd64", "linux_arm64", "linux_amd64")


def get(url: str) -> bytes:
    headers = {"User-Agent": "abacus-tap-sync", "Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as r:
        return r.read()


def version_parts(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"bad version {version!r}")
    return tuple(map(int, version.split(".")))


def parse_sha256sums(sums: str) -> dict[str, str]:
    digests = {}
    for line in sums.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) != 2:
            continue
        digest, name = parts
        digests[name.lstrip("*").strip()] = digest
    return digests


def updated_formula(text: str, version: str, sums: str) -> str:
    version_parts(version)
    digests = parse_sha256sums(sums)
    for plat in PLATFORMS:
        name = f"abacus_{version}_{plat}.tar.gz"
        digest = digests.get(name, "")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"no checksum for {name}")
        pat = re.compile(rf'(url "[^"]*abacus_)[^"]*(_{plat}\.tar\.gz"\n\s+sha256 ")[0-9a-f]{{64}}"')
        text, n = pat.subn(lambda m: f'{m[1]}{version}{m[2]}{digest}"', text)
        if n != 1:
            raise ValueError(f"formula has no {plat} block")
    return re.sub(
        rf"(https://github\.com/{re.escape(REPO)}/releases/download/v)[\d.]+/",
        rf"\g<1>{version}/",
        text,
    )


def main() -> None:
    rel = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))
    if rel.get("draft") or rel.get("prerelease"):
        raise ValueError("Latest abacus release must not be a draft or prerelease")
    tag = rel.get("tag_name")
    if not isinstance(tag, str) or not tag:
        raise ValueError("Latest abacus release has no tag_name")
    version = tag.removeprefix("v")
    version_parts(version)
    old = FORMULA.read_text()
    current = re.findall(
        rf"https://github\.com/{re.escape(REPO)}/releases/download/v(\d+\.\d+\.\d+)/",
        old,
    )
    if current and version_parts(current[0]) > version_parts(version):
        raise ValueError(f"abacus formula {current[0]} is newer than latest release {version}")
    sums = get(f"https://github.com/{REPO}/releases/download/{tag}/SHA256SUMS").decode()
    new = updated_formula(old, version, sums)
    if new != old:
        FORMULA.write_text(new)


if __name__ == "__main__":
    main()
