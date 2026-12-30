#!/usr/bin/env python3
"""Write Casks/abacus-app.rb from the latest abacus release, once that release has the Mac disk image.

A release carries one disk image: Abacus-<version>-universal.dmg (Apple silicon and Intel) from 0.19.0 on, or
Abacus-<version>-arm64.dmg (Apple silicon only) before that. The universal image wins when both exist. The cask does
not exist in the tap until a release carries an image: until then this script does nothing, so the tap never holds a
cask that points at a missing file.
"""

from __future__ import annotations

import json
from pathlib import Path

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

REPO = "andrew-bierman/abacus"
CASK = Path(__file__).resolve().parents[1] / "Casks" / "abacus-app.rb"
TEMPLATE = '''cask "abacus-app" do
  version "{version}"
  sha256 "{digest}"

  url "https://github.com/andrew-bierman/abacus/releases/download/v#{{version}}/Abacus-#{{version}}-{kind}.dmg"
  name "Abacus"
  desc "Native Mac app for the abacus agent-fleet cockpit"
  homepage "https://github.com/andrew-bierman/abacus"

  livecheck do
    url :url
    strategy :github_latest
  end

  # The app updates itself (Sparkle), so brew and the app do not fight over the version.
  auto_updates true
{arch}  depends_on macos: :sequoia

  app "Abacus.app"

  caveats "{caveat}"
end
'''

# The disk image kinds, newest first. Only the Apple silicon one needs an architecture line.
KINDS = {
    "universal": ("", "The matching abacus engine is inside the app."),
    "arm64": ("  depends_on arch: :arm64\n", "Apple silicon only. The matching abacus engine is inside the app."),
}


def get(url: str) -> bytes:
    return common.fetch_bytes(url, user_agent="abacus-app-tap-sync")


def version_parts(version: str) -> tuple[int, int, int]:
    return common.parse_semver(version, label="abacus-app version")


def dmg_digest(tag: str, sums: str) -> tuple[str, str] | None:
    """(kind, sha256) of the tag's disk image, preferring the universal one, or None when the release has none."""
    digests = common.parse_sha256sums(sums)
    version = tag.removeprefix("v")
    for kind in KINDS:
        name = f"Abacus-{version}-{kind}.dmg"
        digest = common.lookup_sha256(digests, name)
        if digest is not None:
            return kind, digest
    return None


def render(version: str, digest: str, kind: str = "universal") -> str:
    version_parts(version)
    common.validate_sha256(digest, label="abacus-app sha256")
    arch, caveat = KINDS[kind]
    return TEMPLATE.format(version=version, digest=digest, kind=kind, arch=arch, caveat=caveat)


def main() -> None:
    rel = json.loads(get(common.latest_release_url(REPO)))
    tag, version = common.extract_release_version(
        rel,
        tag_prefix="v",
        require_prefix=False,
        label="abacus release",
    )
    sums = get(common.release_download_url(REPO, tag, "SHA256SUMS")).decode()
    found = dmg_digest(tag, sums)
    if found is None:
        print(f"{tag} has no Mac disk image yet; no cask written")
        return
    kind, digest = found
    if CASK.exists():
        current = common.CASK_VERSION_RE.search(CASK.read_text())
        if current:
            common.ensure_not_downgrade(current[1], version, label="abacus-app cask")
    common.atomic_write_text(CASK, render(version, digest, kind), only_if_changed=True)
    print(f"abacus-app cask at {version} ({kind})")


if __name__ == "__main__":
    main()
