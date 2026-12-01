"""Backup utility for thomo.ART tA-Translator.

Creates timestamped snapshots under backups/ before making changes.
Usage:
    python backup.py [label]
"""

from __future__ import annotations

import os
import re
import shutil
import sys
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUPS_DIR = os.path.join(BASE_DIR, "backups")
VERSION_FILE = os.path.join(BASE_DIR, "version.txt")

INCLUDE_FILES = [
    "server.py",
    "translator.py",
    "win_input.py",
    "popup.py",
    "updater.py",
    "backup.py",
    "bump_version.py",
    "tA-Translator.spec",
    "build_app.bat",
    "start.bat",
    "version.txt",
    "requirements.txt",
    "README.md",
    "app.ico",
]
INCLUDE_DIRS = ["web"]


def _read_version() -> str:
    if os.path.isfile(VERSION_FILE):
        with open(VERSION_FILE, "r", encoding="utf-8") as fh:
            v = fh.read().strip()
            if v:
                return v
    return "0.1"


def create_backup(label: str = "manual") -> str:
    os.makedirs(BACKUPS_DIR, exist_ok=True)
    ver = _read_version()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_label = re.sub(r"[^a-zA-Z0-9_-]+", "_", label.strip()) or "manual"
    dest = os.path.join(BACKUPS_DIR, f"{ts}_v{ver}_{safe_label}")
    os.makedirs(dest, exist_ok=True)

    for fname in INCLUDE_FILES:
        src = os.path.join(BASE_DIR, fname)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(dest, fname))

    for dname in INCLUDE_DIRS:
        src_dir = os.path.join(BASE_DIR, dname)
        if os.path.isdir(src_dir):
            shutil.copytree(src_dir, os.path.join(dest, dname), dirs_exist_ok=True)

    return dest


if __name__ == "__main__":
    lbl = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "manual"
    path = create_backup(lbl)
    print(f"Backup erstellt: {path}")
