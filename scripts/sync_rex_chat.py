#!/usr/bin/env python3
"""Write Casks/rex-chat.rb from the latest rex-chat release, once that release has Rat.zip.sha256."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

REPO = "andrew-bierman/rex-chat"
CASK = Path(__file__).resolve().parents[1] / "Casks" / "rex-chat.rb"
TEMPLATE = '''cask "rex-chat" do
  version "{version}"
  sha256 "{digest}"

  url "https://github.com/andrew-bierman/rex-chat/releases/download/v#{{version}}/Rat.zip"
  name "Rat"
  desc "Chat with coding agents running in Rex"
  homepage "https://github.com/andrew-bierman/rex-chat"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sonoma
  depends_on arch: :arm64

  app "Rat.app"

  caveats "Apple silicon only. Requires Rex and an ACP coding agent on PATH."
end
'''


def get(url: str) -> bytes:
    headers = {"User-Agent": "rex-chat-tap-sync", "Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as r:
        return r.read()


def version_parts(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"bad version {version!r}")
    return tuple(map(int, version.split(".")))


def zip_digest(sums: str) -> str | None:
    """Return the sha256 digest for Rat.zip from Rat.zip.sha256, or None when absent."""
    for line in sums.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) != 2:
            continue
        digest, file = parts
        if file.lstrip("*").strip() == "Rat.zip":
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("bad checksum for Rat.zip")
            return digest
    return None


def render(version: str, digest: str) -> str:
    version_parts(version)
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError(f"bad sha256 {digest!r}")
    return TEMPLATE.format(version=version, digest=digest)


def main() -> None:
    rel = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))
    if rel.get("draft") or rel.get("prerelease"):
        raise ValueError("Latest rex-chat release must not be a draft or prerelease")
    tag = rel.get("tag_name")
    if not isinstance(tag, str) or not tag:
        raise ValueError("Latest rex-chat release has no tag_name")
    version = tag.removeprefix("v")
    version_parts(version)
    sums = get(f"https://github.com/{REPO}/releases/download/{tag}/Rat.zip.sha256").decode()
    digest = zip_digest(sums)
    if digest is None:
        print(f"{tag} has no Rat.zip checksum yet; no cask written")
        return
    if CASK.exists():
        current = re.search(r'^  version "([^"]+)"', CASK.read_text(), re.MULTILINE)
        if current and version_parts(current[1]) > version_parts(version):
            raise ValueError(f"cask {current[1]} is newer than latest release {version}")
    CASK.write_text(render(version, digest))
    print(f"rex-chat cask at {version}")


if __name__ == "__main__":
    main()
