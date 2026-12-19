#!/usr/bin/env python3
"""Picks the emulator release to install from the GitHub releases list on
standard input (newest first, as the API returns it):

    pick-release.py stable|nightly SUFFIX [NAME] < releases.json

Prints TAG|URL|SHA256|NOTE for the newest release with an asset whose name
ends with SUFFIX (ARMSX2's "Linux-arm64-4K-pages.AppImage", PCSX2's
"-linux-appimage-x64-Qt.AppImage"): the newest stable one, or with "nightly"
the newest of any. SHA256 is empty when GitHub has no digest for the file.
While the emulator (NAME, default ARMSX2) has no stable Linux release,
"stable" takes the newest nightly and says so in NOTE. Exits 1 when there is
no such build at all.
"""
import json
import sys


def pick(releases: list, channel: str, suffix: str, name: str = "ARMSX2") -> str | None:
    builds = []
    for release in releases:
        if release.get("draft"):
            continue
        for asset in release.get("assets", []):
            if asset.get("name", "").endswith(suffix):
                digest = asset.get("digest") or ""
                sha256 = digest.removeprefix("sha256:") if digest.startswith("sha256:") else ""
                builds.append((release, asset["browser_download_url"], sha256))
                break
    stable = [b for b in builds if not b[0].get("prerelease")]
    note = ""
    if channel == "nightly" or not stable:
        if channel != "nightly" and builds:
            note = f"{name} has no stable Linux release yet: taking the newest nightly"
        chosen = builds[0] if builds else None
    else:
        chosen = stable[0]
    if not chosen:
        return None
    return "|".join((chosen[0]["tag_name"], chosen[1], chosen[2], note))


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4) or argv[1] not in ("stable", "nightly") or not argv[2]:
        print(__doc__, file=sys.stderr)
        return 2
    suffix = argv[2]
    # The old form: the page size of ARMSX2's ARM64 build.
    if suffix in ("4K", "16K"):
        suffix = f"Linux-arm64-{suffix}-pages.AppImage"
    line = pick(json.load(sys.stdin), argv[1], suffix, argv[3] if len(argv) == 4 else "ARMSX2")
    if line is None:
        return 1
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
