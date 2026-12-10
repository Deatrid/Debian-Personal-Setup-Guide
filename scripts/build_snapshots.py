#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Build missing source.tar.xz files for manifests in the archive branch."""

from __future__ import annotations

import argparse
import hashlib
import lzma
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMIT_RE = re.compile(r"[0-9a-f]{40}")


def git_output(arguments: list[str], root: Path = ROOT) -> bytes:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"Git command failed: {error}") from error
    return result.stdout


def parse_manifest(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        if ": " not in line:
            raise ValueError(f"{path}:{line_number}: expected 'Key: value'")
        key, value = line.split(": ", 1)
        if key in values:
            raise ValueError(f"{path}:{line_number}: duplicate key {key}")
        values[key] = value
    return values


def build_one_snapshot(snapshot_dir: Path, root: Path = ROOT) -> bool:
    """Build a missing archive and checksum. Return True when files were written."""
    manifest_path = snapshot_dir / "MANIFEST.txt"
    values = parse_manifest(manifest_path)
    source_commit = values.get("Source-Commit", "")
    if not COMMIT_RE.fullmatch(source_commit):
        raise ValueError(f"{manifest_path}: Source-Commit must be a full commit SHA")

    archive_path = snapshot_dir / "source.tar.xz"
    sums_path = snapshot_dir / "SHA256SUMS"
    if archive_path.is_file() and sums_path.is_file():
        expected = re.fullmatch(
            r"([0-9a-f]{64})  source\.tar\.xz\n?",
            sums_path.read_text(encoding="ascii"),
        )
        actual = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        if not expected or expected.group(1) != actual:
            raise ValueError(f"{snapshot_dir}: existing source.tar.xz checksum is invalid")
        return False

    git_output(["cat-file", "-e", f"{source_commit}^{{commit}}"], root)
    tree_paths = git_output(
        ["ls-tree", "-r", "--name-only", "-z", source_commit],
        root,
    ).split(b"\0")
    file_count = sum(bool(path) for path in tree_paths)
    try:
        declared_count = int(values.get("File-Count", ""))
    except ValueError as error:
        raise ValueError(f"{manifest_path}: File-Count must be an integer") from error
    if declared_count != file_count:
        raise ValueError(
            f"{manifest_path}: File-Count is {declared_count}, "
            f"but source commit contains {file_count} files"
        )

    tar_data = git_output(["archive", "--format=tar", source_commit], root)
    archive_data = lzma.compress(
        tar_data,
        format=lzma.FORMAT_XZ,
        check=lzma.CHECK_CRC64,
        preset=9 | lzma.PRESET_EXTREME,
    )
    digest = hashlib.sha256(archive_data).hexdigest()

    snapshot_dir.mkdir(parents=True, exist_ok=True)
    archive_path.write_bytes(archive_data)
    sums_path.write_text(f"{digest}  source.tar.xz\n", encoding="ascii")
    print(f"Built {archive_path.relative_to(root)} ({len(archive_data)} bytes)")
    return True


def build_all(root: Path = ROOT) -> int:
    snapshots_root = root / "snapshots"
    manifest_paths = sorted(snapshots_root.glob("*/MANIFEST.txt"))
    if not manifest_paths:
        raise RuntimeError("no snapshot manifests found under snapshots/")
    built = 0
    for manifest_path in manifest_paths:
        built += build_one_snapshot(manifest_path.parent, root)
    print(f"Snapshot archive build complete: {built} archive(s) generated.")
    return built


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build missing source.tar.xz archives from snapshot manifests."
    )
    parser.parse_args()
    try:
        build_all()
    except (RuntimeError, ValueError, OSError) as error:
        print(f"Snapshot archive build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
