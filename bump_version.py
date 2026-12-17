"""Version manager and bumper for thomo.ART tA-Translator.

Increments version by 0.1 on each bump.
Usage:
    python bump_version.py --bump       # Increments by 0.1 (e.g. 0.1 -> 0.2)
    python bump_version.py --set 0.1    # Sets specific version
    python bump_version.py --sync       # Syncs current version across project files
    python bump_version.py              # Defaults to --bump
"""

from __future__ import annotations

import argparse
import os
import re
from decimal import Decimal

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VERSION_FILE = os.path.join(BASE_DIR, "version.txt")
SERVER_FILE = os.path.join(BASE_DIR, "server.py")
HTML_FILE = os.path.join(BASE_DIR, "web", "index.html")
README_FILE = os.path.join(BASE_DIR, "README.md")


def read_version() -> str:
    if os.path.isfile(VERSION_FILE):
        with open(VERSION_FILE, "r", encoding="utf-8") as fh:
            v = fh.read().strip()
            if v:
                return v
    return "0.1"


def write_version(ver: str) -> None:
    with open(VERSION_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ver + "\n")


def bump_version_str(ver: str) -> str:
    try:
        current = Decimal(ver)
    except Exception:
        current = Decimal("0.1")
    new_ver = current + Decimal("0.1")
    return f"{new_ver:.1f}"


def update_server_py(ver: str) -> None:
    if not os.path.isfile(SERVER_FILE):
        return
    with open(SERVER_FILE, "r", encoding="utf-8") as fh:
        content = fh.read()
    content = re.sub(r'APP_VERSION\s*=\s*"[^"]*"', f'APP_VERSION = "{ver}"', content, count=1)
    with open(SERVER_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def update_html(ver: str) -> None:
    if not os.path.isfile(HTML_FILE):
        return
    with open(HTML_FILE, "r", encoding="utf-8") as fh:
        content = fh.read()
    content = re.sub(
        r"<title>.*?</title>",
        f"<title>thomo.ART tA-Translator v{ver}</title>",
        content,
        count=1,
    )
    content = re.sub(
        r'<span class="brand-badge"[^>]*id="brandVersion"[^>]*>.*?</span>',
        f'<span class="brand-badge" id="brandVersion">v{ver}</span>',
        content,
        count=1,
    )
    with open(HTML_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def update_readme(ver: str) -> None:
    if not os.path.isfile(README_FILE):
        return
    with open(README_FILE, "r", encoding="utf-8") as fh:
        content = fh.read()
    content = re.sub(
        r"^# thomo\.ART tA-Translator \(v[^)]*\)",
        f"# thomo.ART tA-Translator (v{ver})",
        content,
        count=1,
        flags=re.MULTILINE,
    )
    with open(README_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def sync_all(ver: str) -> None:
    write_version(ver)
    update_server_py(ver)
    update_html(ver)
    update_readme(ver)
    print(f"Version synchronisiert auf v{ver}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Version bumper for tA-Translator")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--bump", action="store_true", help="Increment version by 0.1")
    group.add_argument("--set", type=str, metavar="VER", help="Set explicit version (e.g. 0.1)")
    group.add_argument("--sync", action="store_true", help="Sync current version across files")
    args = parser.parse_args()

    if args.set:
        sync_all(f"{Decimal(args.set):.1f}")
    elif args.sync:
        sync_all(read_version())
    else:
        new_ver = bump_version_str(read_version())
        sync_all(new_ver)


if __name__ == "__main__":
    main()
