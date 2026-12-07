#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Ensure published archive snapshots are append-only."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_ROOT = "snapshots"


def git_output(arguments: list[str], root: Path) -> bytes:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"Git command failed: {error}") from error
    return result.stdout


def snapshot_entries(revision: str, root: Path = ROOT) -> dict[str, tuple[str, str, str]]:
    """Return path -> (mode, object type, object ID) for a revision's snapshots tree."""
    if revision and all(character == "0" for character in revision):
        return {}
    git_output(["rev-parse", "--verify", f"{revision}^{{commit}}"], root)
    raw = git_output(
        ["ls-tree", "-r", "-z", "--full-tree", revision, "--", f"{SNAPSHOT_ROOT}/"],
        root,
    )
    entries: dict[str, tuple[str, str, str]] = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        try:
            metadata, encoded_path = record.split(b"\t", 1)
            mode, object_type, object_id = metadata.decode("ascii").split()
        except (ValueError, UnicodeDecodeError) as error:
            raise RuntimeError("Git returned a malformed tree entry") from error
        path = encoded_path.decode(sys.getfilesystemencoding(), "surrogateescape")
        entries[path] = (mode, object_type, object_id)
    return entries


def check_append_only(base: str, head: str, root: Path = ROOT) -> list[str]:
    """Reject changes, removals, moves, or additions inside published snapshots."""
    previous = snapshot_entries(base, root)
    current = snapshot_entries(head, root)
    errors: list[str] = []

    previous_snapshot_names: set[str] = set()
    for path in previous:
        parts = path.split("/")
        if len(parts) < 3 or parts[0] != SNAPSHOT_ROOT or not parts[1]:
            errors.append(f"invalid published snapshot path: {path}")
            continue
        previous_snapshot_names.add(parts[1])

    for path, original_entry in previous.items():
        current_entry = current.get(path)
        if current_entry is None:
            errors.append(f"published snapshot file was removed or moved: {path}")
        elif current_entry != original_entry:
            errors.append(f"published snapshot file was modified: {path}")

    for path in current.keys() - previous.keys():
        parts = path.split("/")
        if len(parts) < 3 or parts[0] != SNAPSHOT_ROOT or not parts[1]:
            errors.append(f"snapshot files must be stored under snapshots/<name>/: {path}")
        elif parts[1] in previous_snapshot_names:
            errors.append(f"new file added to an already published snapshot: {path}")

    return errors


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: check_archives.py <base-commit> <head-commit>", file=sys.stderr)
        return 2
    try:
        errors = check_append_only(sys.argv[1], sys.argv[2])
    except RuntimeError as error:
        print(f"Archive integrity check failed: {error}", file=sys.stderr)
        return 2
    if errors:
        print("Archive integrity check failed:")
        for error in errors:
            print(f" - {error}")
        return 1
    print("Published archive snapshots are unchanged; new snapshot paths are append-only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
