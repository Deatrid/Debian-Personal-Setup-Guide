#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Refresh SHA-256 values in the reviewed PROVENANCE.toml registry."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "PROVENANCE.toml"


def inventory(root: Path) -> list[str]:
    command = [
        "git", "-C", str(root), "ls-files", "--cached", "--others",
        "--exclude-standard", "-z",
    ]
    try:
        result = subprocess.run(command, check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"cannot inventory Git files: {error}") from error
    return sorted({
        item.decode(sys.getfilesystemencoding(), "surrogateescape")
        for item in result.stdout.split(b"\0") if item
    })


def update(root: Path = ROOT) -> bool:
    path = root / REGISTRY
    text = path.read_text(encoding="utf-8")
    registry = tomllib.loads(text)
    records = registry.get("files")
    if not isinstance(records, list):
        raise ValueError(f"{REGISTRY}: files must be an array of tables")

    tracked = set(inventory(root)) - {REGISTRY}
    registered: dict[str, str] = {}
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get("path"), str):
            raise ValueError(f"{REGISTRY}: every file record requires a path")
        item_path = record["path"]
        if item_path in registered:
            raise ValueError(f"{REGISTRY}: duplicate path entry: {item_path}")
        if item_path not in tracked:
            raise ValueError(f"{REGISTRY}: registered path is not in Git inventory: {item_path}")
        if not (root / item_path).is_file() or (root / item_path).is_symlink():
            raise ValueError(f"{item_path}: only regular files can be hashed")
        registered[item_path] = hashlib.sha256((root / item_path).read_bytes()).hexdigest()

    missing = sorted(tracked - set(registered))
    if missing:
        raise ValueError(
            "Add explicit provenance records before updating hashes for: " + ", ".join(missing)
        )

    lines = text.splitlines()
    current_path: str | None = None
    seen: set[str] = set()
    for index, line in enumerate(lines):
        path_match = re.fullmatch(r'path = "([^"]+)"', line)
        if path_match:
            current_path = path_match.group(1)
        elif line.startswith("sha256 = "):
            if current_path is None or current_path not in registered:
                raise ValueError(f"{REGISTRY}:{index + 1}: sha256 appears outside a file record")
            if current_path in seen:
                raise ValueError(f"{REGISTRY}: duplicate sha256 field for {current_path}")
            lines[index] = f'sha256 = "{registered[current_path]}"'
            seen.add(current_path)
    if seen != set(registered):
        absent = sorted(set(registered) - seen)
        raise ValueError("Missing sha256 fields for: " + ", ".join(absent))

    updated = "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    if updated == text:
        print("Provenance hashes are already current.")
        return False
    path.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Updated SHA-256 values for {len(registered)} files in {REGISTRY}.")
    return True


if __name__ == "__main__":
    try:
        update()
    except (OSError, RuntimeError, ValueError, tomllib.TOMLDecodeError) as error:
        print(f"Provenance hash update failed: {error}", file=sys.stderr)
        sys.exit(1)
