#!/usr/bin/env python3
"""Write Casks/rex-chat.rb from the latest rex-chat release, once that release has Rat.zip.sha256."""

from __future__ import annotations

import json
from pathlib import Path

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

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
    return common.fetch_bytes(url, user_agent="rex-chat-tap-sync")


def version_parts(version: str) -> tuple[int, int, int]:
    return common.parse_semver(version, label="rex-chat version")


def zip_digest(sums: str) -> str | None:
    """Return the sha256 digest for Rat.zip from Rat.zip.sha256, or None when absent."""
    return common.lookup_sha256(sums, "Rat.zip")


def render(version: str, digest: str) -> str:
    version_parts(version)
    common.validate_sha256(digest, label="rex-chat sha256")
    return TEMPLATE.format(version=version, digest=digest)


def main() -> None:
    rel = json.loads(get(common.latest_release_url(REPO)))
    tag, version = common.extract_release_version(
        rel,
        tag_prefix="v",
        require_prefix=False,
        label="rex-chat release",
    )
    sums = get(common.release_download_url(REPO, tag, "Rat.zip.sha256")).decode()
    digest = zip_digest(sums)
    if digest is None:
        print(f"{tag} has no Rat.zip checksum yet; no cask written")
        return
    if CASK.exists():
        current = common.CASK_VERSION_RE.search(CASK.read_text())
        if current:
            common.ensure_not_downgrade(current[1], version, label="rex-chat cask")
    common.atomic_write_text(CASK, render(version, digest), only_if_changed=True)
    print(f"rex-chat cask at {version}")


if __name__ == "__main__":
    main()
