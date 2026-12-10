#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Tests for reproducible archive snapshot construction."""

from __future__ import annotations

import hashlib
import io
import lzma
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_snapshots  # noqa: E402


class SnapshotBuilderTests(unittest.TestCase):
    def test_builds_xz_archive_and_sha256_from_git_commit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Snapshot Builder Tests"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "snapshot-builder@example.invalid"], check=True)

            (root / "README.md").write_bytes(b"# snapshot fixture\n")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "fixture"], check=True)
            source_commit = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

            snapshot_dir = root / "snapshots" / "snapshot-2026-12-10-fixture"
            snapshot_dir.mkdir(parents=True)
            manifest = (
                "Snapshot: snapshot-2026-12-10-fixture\n"
                "Source-Repository: Deatrid/Debian-Personal-Setup-Guide\n"
                "Source-Ref: refs/heads/archive-sources/fixture\n"
                f"Source-Commit: {source_commit}\n"
                "Created-UTC: 2026-12-10T08:52:36Z\n"
                "Archive: source.tar.xz\n"
                "File-Count: 1\n"
                "Source-Branch: fixture\n"
            )
            (snapshot_dir / "MANIFEST.txt").write_text(manifest, encoding="utf-8")

            self.assertTrue(build_snapshots.build_one_snapshot(snapshot_dir, root))
            archive_data = (snapshot_dir / "source.tar.xz").read_bytes()
            sums = (snapshot_dir / "SHA256SUMS").read_text(encoding="ascii")
            digest = hashlib.sha256(archive_data).hexdigest()
            self.assertEqual(sums, f"{digest}  source.tar.xz\n")

            tar_data = lzma.decompress(archive_data)
            with tarfile.open(fileobj=io.BytesIO(tar_data), mode="r:") as archive:
                member = archive.getmember("README.md")
                self.assertEqual(archive.extractfile(member).read(), b"# snapshot fixture\n")

    def test_existing_archive_is_not_replaced_and_checksum_is_verified(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            snapshot_dir = root / "snapshots" / "snapshot-2026-12-10-fixture"
            snapshot_dir.mkdir(parents=True)
            data = b"existing archive bytes"
            (snapshot_dir / "source.tar.xz").write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            (snapshot_dir / "SHA256SUMS").write_text(
                f"{digest}  source.tar.xz\n", encoding="ascii"
            )
            (snapshot_dir / "MANIFEST.txt").write_text(
                "Source-Commit: " + "a" * 40 + "\n", encoding="utf-8"
            )
            before = (snapshot_dir / "source.tar.xz").read_bytes()
            self.assertFalse(build_snapshots.build_one_snapshot(snapshot_dir, root))
            self.assertEqual((snapshot_dir / "source.tar.xz").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
