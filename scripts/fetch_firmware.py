#!/usr/bin/env python3
"""Fetch and cache the latest GameTiger-full.uf2 release from GitHub.

Usage:
    python3 scripts/fetch_firmware.py                 # Downloads latest release if not cached
    python3 scripts/fetch_firmware.py --force         # Re-downloads latest release
    python3 scripts/fetch_firmware.py --tag v0.9.0    # Downloads a specific release tag
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = WEB_ROOT / ".cache"
REPO = "GameTiger-console/firmware"
ASSET_NAME = "GameTiger-full.uf2"


def get_release_asset_url(tag: str | None = None) -> tuple[str, str]:
    api_url = (
        f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"
        if tag
        else f"https://api.github.com/repos/{REPO}/releases/latest"
    )
    req = urllib.request.Request(
        api_url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "GameTiger-web"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    release_tag = data["tag_name"]
    for asset in data.get("assets", []):
        if asset["name"] == ASSET_NAME:
            return release_tag, asset["browser_download_url"]
    raise RuntimeError(f"Asset {ASSET_NAME} not found in release {release_tag}")


def ensure_firmware(
    firmware: Path | None = None,
    tag: str | None = None,
    force: bool = False,
) -> Path:
    """Return a path to GameTiger-full.uf2, downloading the latest release if needed."""
    if firmware:
        path = Path(firmware).expanduser().resolve()
        if not path.is_file():
            raise SystemExit(f"Firmware file not found: {path}")
        return path

    env_fw = os.environ.get("GAMETIGER_FIRMWARE")
    if env_fw:
        path = Path(env_fw).expanduser().resolve()
        if not path.is_file():
            raise SystemExit(f"GAMETIGER_FIRMWARE not found: {path}")
        return path

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = CACHE_DIR / (f"GameTiger-full-{tag}.uf2" if tag else ASSET_NAME)
    if cached.is_file() and not force:
        return cached

    # Prefer `gh` CLI when available (handles auth/rate-limits cleanly), fallback to urllib.
    if shutil.which("gh"):
        cmd = ["gh", "release", "download"]
        if tag:
            cmd.append(tag)
        cmd += ["-R", REPO, "-p", ASSET_NAME, "-O", str(cached), "--clobber"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and cached.is_file():
            print(f"Downloaded {ASSET_NAME} to {cached}")
            return cached

    release_tag, url = get_release_asset_url(tag)
    print(f"Downloading {ASSET_NAME} ({release_tag}) from {url}...")
    tmp = cached.with_suffix(".uf2.tmp")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(cached)
    print(f"Saved to {cached}")
    return cached


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Specific firmware release tag (default: latest)")
    parser.add_argument("--force", action="store_true", help="Re-download even if cached")
    args = parser.parse_args()
    path = ensure_firmware(tag=args.tag, force=args.force)
    print(path)


if __name__ == "__main__":
    main()
