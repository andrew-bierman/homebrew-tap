"""Shared helpers for Homebrew tap release-sync scripts."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile
from typing import Any, Final
from urllib.request import Request, urlopen

GITHUB_API_ACCEPT: Final[str] = "application/vnd.github+json"
DEFAULT_USER_AGENT: Final[str] = "homebrew-tap-sync"
DEFAULT_TIMEOUT: Final[float] = 30.0
DEFAULT_STREAM_TIMEOUT: Final[float] = 60.0
HASH_CHUNK_SIZE: Final[int] = 1024 * 1024

SEMVER_RE: Final[re.Pattern[str]] = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
SHA256_RE: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{64}$")
CASK_VERSION_RE: Final[re.Pattern[str]] = re.compile(r'^  version "([^"]+)"', re.MULTILINE)


def latest_release_url(repo: str) -> str:
    """Return the GitHub REST API URL for a repository's latest release."""
    return f"https://api.github.com/repos/{repo}/releases/latest"


def release_download_url(repo: str, tag: str, asset_name: str) -> str:
    """Return the canonical GitHub release download URL for an asset."""
    return f"https://github.com/{repo}/releases/download/{tag}/{asset_name}"


def tag_tarball_url(repo: str, tag: str) -> str:
    """Return the GitHub source archive tarball URL for a git tag."""
    return f"https://github.com/{repo}/archive/refs/tags/{tag}.tar.gz"


def github_headers(
    *,
    user_agent: str = DEFAULT_USER_AGENT,
    accept: str | None = GITHUB_API_ACCEPT,
    token: str | None = None,
    include_token: bool = True,
    env: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Build HTTP headers for GitHub API or release requests."""
    headers: dict[str, str] = {"User-Agent": user_agent}
    if accept:
        headers["Accept"] = accept
    resolved_token = token
    if resolved_token is None and include_token:
        source_env = os.environ if env is None else env
        resolved_token = source_env.get("GITHUB_TOKEN")
    if resolved_token:
        headers["Authorization"] = f"Bearer {resolved_token}"
    return headers


def fetch_bytes(
    url: str,
    *,
    user_agent: str = DEFAULT_USER_AGENT,
    accept: str | None = GITHUB_API_ACCEPT,
    timeout: float = DEFAULT_TIMEOUT,
    token: str | None = None,
    include_token: bool = True,
) -> bytes:
    """Fetch raw bytes from ``url`` using ``urllib.request.urlopen``."""
    headers = github_headers(
        user_agent=user_agent,
        accept=accept,
        token=token,
        include_token=include_token,
    )
    request = Request(url, headers=headers)
    with urlopen(request, timeout=timeout) as response:
        return response.read()


def fetch_text(
    url: str,
    *,
    user_agent: str = DEFAULT_USER_AGENT,
    accept: str | None = GITHUB_API_ACCEPT,
    timeout: float = DEFAULT_TIMEOUT,
    token: str | None = None,
    include_token: bool = True,
    encoding: str = "utf-8",
) -> str:
    """Fetch UTF-8 (or specified encoding) text from ``url``."""
    return fetch_bytes(
        url,
        user_agent=user_agent,
        accept=accept,
        timeout=timeout,
        token=token,
        include_token=include_token,
    ).decode(encoding)


def fetch_latest_release(
    repo: str,
    *,
    user_agent: str = DEFAULT_USER_AGENT,
    timeout: float = DEFAULT_TIMEOUT,
    token: str | None = None,
) -> dict[str, Any]:
    """Fetch and parse the latest GitHub release JSON object for ``repo``."""
    raw = fetch_bytes(
        latest_release_url(repo),
        user_agent=user_agent,
        accept=GITHUB_API_ACCEPT,
        timeout=timeout,
        token=token,
        include_token=True,
    )
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object for latest release of {repo}")
    return data


def parse_semver(version: str, *, label: str = "version") -> tuple[int, int, int]:
    """Parse a strict ``MAJOR.MINOR.PATCH`` version string into an integer triple."""
    if not isinstance(version, str) or not SEMVER_RE.fullmatch(version):
        raise ValueError(f"Invalid {label}: {version!r}")
    major, minor, patch = (int(part) for part in version.split("."))
    return major, minor, patch


def extract_release_version(
    release: Mapping[str, Any],
    *,
    tag_prefix: str = "v",
    require_prefix: bool = True,
    reject_draft: bool = True,
    reject_prerelease: bool = True,
    label: str = "release",
) -> tuple[str, str]:
    """Validate a GitHub release payload and return ``(tag_name, semver)``."""
    if reject_draft and release.get("draft"):
        raise ValueError(f"Latest {label} must not be a draft")
    if reject_prerelease and release.get("prerelease"):
        raise ValueError(f"Latest {label} must not be a prerelease")
    tag = release.get("tag_name")
    if not isinstance(tag, str) or not tag:
        raise ValueError(f"Latest {label} has no tag_name")
    if require_prefix and tag_prefix and not tag.startswith(tag_prefix):
        raise ValueError(f"Latest {label} tag {tag!r} must start with {tag_prefix!r}")
    version = tag.removeprefix(tag_prefix) if tag_prefix else tag
    parse_semver(version, label=f"{label} version")
    return tag, version


def ensure_not_downgrade(current: str, candidate: str, *, label: str = "package") -> None:
    """Raise ``ValueError`` if ``candidate`` is older than ``current``."""
    if parse_semver(candidate, label=f"{label} release version") < parse_semver(
        current, label=f"{label} current version"
    ):
        raise ValueError(f"{label} {current} is newer than latest release {candidate}")


def find_release_asset(
    release: Mapping[str, Any],
    filename: str,
    *,
    repo: str | None = None,
    tag: str | None = None,
    label: str = "release",
) -> dict[str, Any]:
    """Return the unique release asset matching ``filename`` (and canonical URL if ``repo`` is given)."""
    assets = release.get("assets", [])
    if not isinstance(assets, list):
        raise ValueError(f"Latest {label} assets must be a list")
    matches = [
        asset
        for asset in assets
        if isinstance(asset, Mapping) and asset.get("name") == filename
    ]
    if len(matches) != 1:
        raise ValueError(f"Latest {label} must contain exactly one asset named {filename}")
    asset = dict(matches[0])
    if repo is not None:
        resolved_tag = tag if tag is not None else release.get("tag_name")
        if not isinstance(resolved_tag, str) or not resolved_tag:
            raise ValueError(f"Latest {label} has no tag_name for asset verification")
        expected_url = release_download_url(repo, resolved_tag, filename)
        if asset.get("browser_download_url") != expected_url:
            raise ValueError(
                f"Latest {label} asset {filename} has unexpected download URL: "
                f"{asset.get('browser_download_url')!r}"
            )
    return asset


def match_first_release_asset(
    release: Mapping[str, Any],
    filenames: Sequence[str],
    *,
    repo: str | None = None,
    tag: str | None = None,
    label: str = "release",
) -> tuple[str, dict[str, Any]] | None:
    """Return ``(filename, asset)`` for the first candidate present in ``release``, or ``None``."""
    assets = release.get("assets", [])
    if not isinstance(assets, list):
        raise ValueError(f"Latest {label} assets must be a list")
    for filename in filenames:
        matches = [
            asset
            for asset in assets
            if isinstance(asset, Mapping) and asset.get("name") == filename
        ]
        if not matches:
            continue
        return filename, find_release_asset(release, filename, repo=repo, tag=tag, label=label)
    return None


def validate_sha256(digest: str, *, label: str = "SHA-256 digest") -> str:
    """Validate that ``digest`` is a 64-character lowercase hexadecimal SHA-256 string."""
    if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
        raise ValueError(f"Invalid {label}: {digest!r}")
    return digest


def parse_sha256sums(sums: str) -> dict[str, str]:
    """Parse ``SHA256SUMS`` text (standard text mode and GNU binary ``*`` mode)."""
    digests: dict[str, str] = {}
    for line in sums.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) != 2:
            continue
        digest, name = parts
        digests[name.lstrip("*").strip()] = digest
    return digests


def lookup_sha256(sums: str | Mapping[str, str], filename: str) -> str | None:
    """Look up and validate ``filename`` in ``sums``; return ``None`` when absent."""
    digests = parse_sha256sums(sums) if isinstance(sums, str) else sums
    digest = digests.get(filename)
    if digest is None:
        return None
    return validate_sha256(digest, label=f"checksum for {filename}")


def require_sha256(sums: str | Mapping[str, str], filename: str) -> str:
    """Look up and validate ``filename`` in ``sums``; raise ``ValueError`` if missing or invalid."""
    digest = lookup_sha256(sums, filename)
    if digest is None:
        raise ValueError(f"No checksum for {filename}")
    return digest


def sha256_from_url(
    url: str,
    *,
    user_agent: str = DEFAULT_USER_AGENT,
    timeout: float = DEFAULT_STREAM_TIMEOUT,
    chunk_size: int = HASH_CHUNK_SIZE,
    token: str | None = None,
    include_token: bool = False,
) -> str:
    """Stream ``url`` and return its lowercase hexadecimal SHA-256 digest."""
    digest = hashlib.sha256()
    headers = github_headers(
        user_agent=user_agent,
        accept=None,
        token=token,
        include_token=include_token,
    )
    request = Request(url, headers=headers)
    with urlopen(request, timeout=timeout) as response:
        while chunk := response.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def extract_single_match(pattern: re.Pattern[str], text: str, *, label: str) -> str:
    """Extract the sole capture group match for ``pattern`` in ``text``."""
    matches = pattern.findall(text)
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {label}, found {len(matches)}")
    match = matches[0]
    if not isinstance(match, str):
        raise ValueError(f"Pattern for {label} must capture a single string group")
    return match


def replace_single_match(
    pattern: re.Pattern[str],
    replacement: str | Callable[[re.Match[str]], str],
    text: str,
    *,
    label: str,
) -> str:
    """Substitute ``pattern`` in ``text``, requiring exactly one replacement."""
    updated, count = pattern.subn(replacement, text)
    if count != 1:
        raise ValueError(f"Expected exactly one {label}, found {count}")
    return updated


def atomic_write_text(
    path: Path,
    content: str,
    *,
    encoding: str = "utf-8",
    only_if_changed: bool = False,
) -> bool:
    """Atomically write ``content`` to ``path`` via a same-directory temp file and ``os.replace``.

    Returns ``True`` if the file was written, or ``False`` when ``only_if_changed`` is set and
    ``path`` already has identical content.
    """
    if only_if_changed and path.exists() and path.read_text(encoding=encoding) == content:
        return False

    path.parent.mkdir(parents=True, exist_ok=True)
    existing_mode: int | None = None
    if path.exists():
        existing_mode = stat.S_IMODE(path.stat().st_mode)

    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding=encoding) as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, existing_mode if existing_mode is not None else 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return True
