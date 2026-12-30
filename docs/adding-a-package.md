# Adding a package to `homebrew-tap`

This guide explains how to add a new Homebrew formula or cask to `andrew-bierman/homebrew-tap`, wire up automated hourly release syncing using [`scripts/tap_sync_common.py`](../scripts/tap_sync_common.py), and cover it with offline tests.

## 1. Choose Formula vs. Cask

- **Formula (`Formula/<name>.rb`)**: CLI tools, TUI apps, or cross-platform macOS + Linux binaries (see `Formula/abacus.rb`, `Formula/rex-tui.rb`, and `Formula/teja.rb`).
- **Cask (`Casks/<name>.rb`)**: Signed macOS `.app` bundles (`.dmg` or `.zip` archives, see `Casks/abacus-app.rb`, `Casks/fantasma.rb`, and `Casks/rex-chat.rb`) or GoReleaser-managed casks (`Casks/lambe.rb`).

## 2. Scaffold the Formula or Cask

Copy the matching starter template and replace every `{{PLACEHOLDER}}` token:

- Formula: [`templates/formula.rb.tmpl`](../templates/formula.rb.tmpl) -> `Formula/<name>.rb`
- Cask: [`templates/cask.rb.tmpl`](../templates/cask.rb.tmpl) -> `Casks/<name>.rb`

### Formula template placeholders

| Placeholder | Example |
| --- | --- |
| `{{CLASS_NAME}}` | `MyTool` (CamelCase matching `Formula/my-tool.rb`) |
| `{{DESC}}` | `Short one-line description` |
| `{{REPO}}` | `andrew-bierman/my-tool` |
| `{{VERSION}}` | `0.1.0` |
| `{{LICENSE}}` | `MIT` or `GPL-3.0-or-later` |
| `{{TAG_PREFIX}}` | `v` (or `<pkg>-v` for monorepos, like `rex-tui-v`) |
| `{{ASSET_DARWIN_ARM64}}` | `my-tool_0.1.0_darwin_arm64.tar.gz` |
| `{{SHA256_DARWIN_ARM64}}` | 64-character lowercase hex SHA-256 |
| `{{ASSET_DARWIN_AMD64}}` | `my-tool_0.1.0_darwin_amd64.tar.gz` |
| `{{SHA256_DARWIN_AMD64}}` | 64-character lowercase hex SHA-256 |
| `{{ASSET_LINUX_ARM64}}` | `my-tool_0.1.0_linux_arm64.tar.gz` |
| `{{SHA256_LINUX_ARM64}}` | 64-character lowercase hex SHA-256 |
| `{{ASSET_LINUX_AMD64}}` | `my-tool_0.1.0_linux_amd64.tar.gz` |
| `{{SHA256_LINUX_AMD64}}` | 64-character lowercase hex SHA-256 |
| `{{BINARY_NAME}}` | `my-tool` |
| `{{VERSION_FLAG}}` | `--version` (or `version`) |

For a single source-tarball formula (like `Formula/teja.rb`), replace the four platform blocks with a single `url` pointing at `https://github.com/<owner>/<repo>/archive/refs/tags/v<version>.tar.gz` and a single `sha256`.

### Cask template placeholders

| Placeholder | Example |
| --- | --- |
| `{{CASK_TOKEN}}` | `my-app` (matches `Casks/my-app.rb`) |
| `{{VERSION}}` | `0.1.0` |
| `{{SHA256}}` | 64-character lowercase hex SHA-256 |
| `{{REPO}}` | `andrew-bierman/my-app` |
| `{{TAG_PREFIX}}` | `v` |
| `{{ASSET_TEMPLATE}}` | `MyApp-#{version}-universal.dmg` (uses Ruby `#{version}` interpolation) |
| `{{APP_NAME}}` | `MyApp` |
| `{{DESC}}` | `Native macOS app for MyApp` |
| `{{MIN_MACOS}}` | `sonoma` or `sequoia` |
| `{{APP_BUNDLE}}` | `MyApp.app` |
| `{{CAVEATS}}` | `Apple silicon only.` |

Check Ruby syntax right away:

```sh
ruby -c Formula/<name>.rb   # or Casks/<name>.rb
```

## 3. Add a Sync Script Using `scripts/tap_sync_common.py`

Create `scripts/sync_<pkg>.py` (underscores in the filename, matching existing scripts) and import helpers from `tap_sync_common`:

```python
if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common
```

This import pattern ensures the script works both when executed directly (`python3 scripts/sync_<pkg>.py`) and when imported by unit tests (`from scripts import sync_<pkg>`).

### Shared helpers available in `scripts/tap_sync_common.py`

| Helper | Purpose |
| --- | --- |
| `fetch_latest_release(repo, user_agent=...)` | Fetches `releases/latest` JSON with optional `GITHUB_TOKEN` bearer auth. |
| `fetch_bytes(url, ...)` / `fetch_text(url, ...)` | Fetches raw bytes or UTF-8 text with timeout and token headers. |
| `extract_release_version(release, tag_prefix="v", ...)` | Rejects drafts/prereleases, checks tag prefix, validates strict `X.Y.Z` semver, returns `(tag, version)`. |
| `ensure_not_downgrade(current, candidate, label=...)` | Fails closed if the latest release version is older than the tap version. |
| `find_release_asset(release, filename, repo=..., tag=...)` | Finds a unique asset and verifies its canonical GitHub `browser_download_url`. |
| `match_first_release_asset(release, filenames, ...)` | Picks the first matching asset in priority order (for example universal before arm64). |
| `parse_sha256sums(sums)` / `lookup_sha256(...)` / `require_sha256(...)` | Parses text and binary (`*`) `SHA256SUMS` files and validates lowercase 64-hex digests. |
| `sha256_from_url(url, user_agent=...)` | Streams a release asset or tag tarball and computes its SHA-256 without forwarding `GITHUB_TOKEN`. |
| `extract_single_match(...)` / `replace_single_match(...)` | Fails closed unless a regex matches exactly once. |
| `atomic_write_text(path, content, only_if_changed=True)` | Writes via a same-directory temp file, `fsync`, permission preservation, and `os.replace`. |

### Pattern A: Releases with `SHA256SUMS` (preferred)

When the upstream release publishes `SHA256SUMS` (or `<asset>.sha256`), avoid downloading the full archive in CI. Fetch the checksum file and validate digests with `require_sha256` or `lookup_sha256`:

```python
#!/usr/bin/env python3
"""Keep Casks/my-app.rb aligned with the latest my-app GitHub release."""

from __future__ import annotations

from pathlib import Path
import re

if __package__:
    from . import tap_sync_common as common
else:
    import tap_sync_common as common

REPO = "andrew-bierman/my-app"
CASK = Path(__file__).resolve().parents[1] / "Casks" / "my-app.rb"
VERSION_LINE = re.compile(r'^  version "(\d+\.\d+\.\d+)"$', re.MULTILINE)
SHA_LINE = re.compile(r'^  sha256 "([0-9a-f]{64})"$', re.MULTILINE)


def updated_cask(text: str, version: str, digest: str) -> str:
    common.parse_semver(version, label="my-app version")
    common.validate_sha256(digest, label="my-app sha256")
    text = common.replace_single_match(VERSION_LINE, f'  version "{version}"', text, label="version")
    return common.replace_single_match(SHA_LINE, f'  sha256 "{digest}"', text, label="sha256")


def main() -> None:
    old = CASK.read_text()
    current = common.extract_single_match(VERSION_LINE, old, label="my-app cask version")
    rel = common.fetch_latest_release(REPO, user_agent="my-app-tap-sync")
    tag, latest = common.extract_release_version(rel, tag_prefix="v", label="my-app release")
    common.ensure_not_downgrade(current, latest, label="my-app cask")
    if latest == current:
        print(f"my-app cask already at {current}")
        return
    sums = common.fetch_text(
        common.release_download_url(REPO, tag, "SHA256SUMS"),
        user_agent="my-app-tap-sync",
    )
    digest = common.require_sha256(sums, f"MyApp-{latest}-universal.dmg")
    common.atomic_write_text(CASK, updated_cask(old, latest, digest), only_if_changed=True)
    print(f"Updated my-app cask: {current} -> {latest}")


if __name__ == "__main__":
    main()
```

### Pattern B: Releases without `SHA256SUMS`

Verify the asset via `find_release_asset` (or build a source tarball URL with `tag_tarball_url`), then stream its checksum with `sha256_from_url`. See `scripts/sync_fantasma.py` and `scripts/sync_teja.py` for complete examples.

## 4. Write Offline Unit Tests

Add `tests/test_sync_<pkg>.py` using Python's built-in `unittest` module (no external dependencies, no live network calls):

- Test version/tag validation (drafts, prereleases, bad tag prefixes, non-semver versions fail closed).
- Test checksum parsing (including GNU binary-mode `*` lines and rejecting malformed/uppercase/missing digests).
- Test idempotency (`updated_*(updated_*(fixture, ...), ...) == updated_*(fixture, ...)`).
- Test `main()` with mocked network functions (`unittest.mock.patch`), verifying:
  - current version is a no-op,
  - newer version rewrites the file atomically,
  - older version raises `ValueError` without touching disk.

## 5. Add a GitHub Actions Sync Workflow

Create `.github/workflows/sync-<pkg>.yml` following the existing workflows:

```yaml
name: Sync my-app cask

on:
  pull_request:
    paths:
      - .github/workflows/sync-my-app.yml
      - scripts/sync_my_app.py
      - tests/test_sync_my_app.py
  push:
    branches: [main]
    paths:
      - .github/workflows/sync-my-app.yml
      - scripts/sync_my_app.py
      - tests/test_sync_my_app.py
  schedule:
    - cron: '11 * * * *'
  workflow_dispatch:

concurrency:
  group: my-app-cask-sync
  cancel-in-progress: false

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 -m unittest discover -s tests -v

  sync:
    if: github.event_name != 'pull_request'
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
      - name: Update cask from latest release
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: python3 scripts/sync_my_app.py
      - name: Commit update when needed
        run: |
          git add Casks/my-app.rb
          if git diff --cached --quiet; then
            echo "my-app cask is current"
            exit 0
          fi
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git commit --only -m "Update my-app cask from latest release" -- Casks/my-app.rb
          git push || { git pull --rebase origin main && git push; }
```

Notes:
- Pick an unused prime minute for `cron` so hourly sync jobs do not collide on `main` (existing minutes: `17`, `23`, `41`, `47`, `53`).
- Always use `git commit --only ... -- <target-path>` and `git push || { git pull --rebase origin main && git push; }` to handle concurrent sync pushes cleanly.
- If the cask file may not exist until the first release ships an asset, follow the `git ls-files` pattern in `.github/workflows/sync-abacus-app.yml`.

## 6. Update `README.md`

Add a row to the package table in [`README.md`](../README.md). `tests/test_readme.py` enforces that:

- Every file in `Formula/*.rb` and `Casks/*.rb` appears in the `README.md` table (and vice versa).
- The `Kind` column matches (`formula` vs `cask`).
- The `Install` column uses `brew install andrew-bierman/tap/<name>` for formulae and `brew install --cask andrew-bierman/tap/<name>` for casks.

## 7. Verify Locally Before Opening a PR

```sh
python3 -m unittest discover -s tests -v
python3 -m py_compile scripts/*.py tests/*.py
for f in Formula/*.rb Casks/*.rb; do ruby -c "$f"; done
git diff --check
```

For local Homebrew validation (optional, requires Homebrew installed locally):

```sh
brew style Formula/<name>.rb   # or Casks/<name>.rb
```
