#!/usr/bin/env python3
"""Write Casks/abacus-app.rb from the latest abacus release, once that release has the Mac disk image.

The cask does not exist in the tap until a release carries Abacus-<version>-arm64.dmg: until then this
script does nothing, so the tap never holds a cask that points at a missing file.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

REPO = "andrew-bierman/abacus"
CASK = Path(__file__).resolve().parents[1] / "Casks" / "abacus-app.rb"
TEMPLATE = '''cask "abacus-app" do
  version "{version}"
  sha256 "{digest}"

  url "https://github.com/andrew-bierman/abacus/releases/download/v#{{version}}/Abacus-#{{version}}-arm64.dmg"
  name "Abacus"
  desc "Native Mac app for the abacus agent-fleet cockpit"
  homepage "https://github.com/andrew-bierman/abacus"

  livecheck do
    url :url
    strategy :github_latest
  end

  # The app updates itself (Sparkle), so brew and the app do not fight over the version.
  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Abacus.app"

  caveats "Apple silicon only. The matching abacus engine is inside the app."
end
'''


def get(url: str) -> bytes:
    headers = {"User-Agent": "abacus-app-tap-sync", "Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as r:
        return r.read()


def version_parts(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"bad version {version!r}")
    return tuple(map(int, version.split(".")))


def dmg_digest(tag: str, sums: str) -> str | None:
    """The sha256 of the tag's disk image, or None when the release has none."""
    name = f"Abacus-{tag.removeprefix('v')}-arm64.dmg"
    for line in sums.splitlines():
        digest, _, file = line.partition("  ")
        if file.strip() == name:
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f"bad checksum for {name}")
            return digest
    return None


def render(version: str, digest: str) -> str:
    version_parts(version)
    return TEMPLATE.format(version=version, digest=digest)


def main() -> None:
    tag = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))["tag_name"]
    version = tag.removeprefix("v")
    version_parts(version)
    sums = get(f"https://github.com/{REPO}/releases/download/{tag}/SHA256SUMS").decode()
    digest = dmg_digest(tag, sums)
    if digest is None:
        print(f"{tag} has no Mac disk image yet; no cask written")
        return
    if CASK.exists():
        current = re.search(r'^  version "([^"]+)"', CASK.read_text(), re.MULTILINE)
        if current and version_parts(current[1]) > version_parts(version):
            raise ValueError(f"cask {current[1]} is newer than latest release {version}")
    CASK.write_text(render(version, digest))
    print(f"abacus-app cask at {version}")


if __name__ == "__main__":
    main()
