#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Tests for append-only archive snapshot validation."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_archives  # noqa: E402


class ArchiveGuardTests(unittest.TestCase):
    def make_repository(self, initial_files: dict[str, bytes]) -> tuple[Path, str]:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.name", "Archive Guard Tests"], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.email", "archive-guard@example.invalid"], check=True)
        for relative_path, content in initial_files.items():
            target = root / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        subprocess.run(["git", "-C", str(root), "add", "--all"], check=True)
        subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "initial snapshot"], check=True)
        base = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        return root, base

    def commit_changes(self, root: Path, message: str = "update tree") -> str:
        subprocess.run(["git", "-C", str(root), "add", "--all"], check=True)
        subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", message], check=True)
        return subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def test_new_snapshot_directory_is_allowed(self) -> None:
        root, base = self.make_repository({
            "ARCHIVE_INDEX.ru.md": b"index",
            "snapshots/snapshot-2026-12-07/MANIFEST.txt": b"manifest",
        })
        (root / "snapshots/snapshot-2026-12-08").mkdir(parents=True)
        (root / "snapshots/snapshot-2026-12-08/MANIFEST.txt").write_bytes(b"new manifest")
        head = self.commit_changes(root)
        self.assertEqual(check_archives.check_append_only(base, head, root), [])

    def test_modifying_published_file_is_rejected(self) -> None:
        root, base = self.make_repository({
            "snapshots/snapshot-2026-12-07/MANIFEST.txt": b"original",
        })
        (root / "snapshots/snapshot-2026-12-07/MANIFEST.txt").write_bytes(b"changed")
        head = self.commit_changes(root)
        errors = check_archives.check_append_only(base, head, root)
        self.assertTrue(any("published snapshot file was modified" in error for error in errors))

    def test_removing_published_file_is_rejected(self) -> None:
        root, base = self.make_repository({
            "snapshots/snapshot-2026-12-07/SHA256SUMS": b"checksum",
        })
        (root / "snapshots/snapshot-2026-12-07/SHA256SUMS").unlink()
        head = self.commit_changes(root)
        errors = check_archives.check_append_only(base, head, root)
        self.assertTrue(any("was removed or moved" in error for error in errors))

    def test_adding_file_to_published_snapshot_is_rejected(self) -> None:
        root, base = self.make_repository({
            "snapshots/snapshot-2026-12-07/MANIFEST.txt": b"manifest",
        })
        (root / "snapshots/snapshot-2026-12-07/extra.txt").write_text("late addition", encoding="utf-8")
        head = self.commit_changes(root)
        errors = check_archives.check_append_only(base, head, root)
        self.assertTrue(any("already published snapshot" in error for error in errors))

    def test_snapshot_files_must_be_nested_under_a_snapshot_name(self) -> None:
        root, base = self.make_repository({"ARCHIVE_INDEX.ru.md": b"index"})
        (root / "snapshots").mkdir()
        (root / "snapshots/loose-file.txt").write_text("invalid layout", encoding="utf-8")
        head = self.commit_changes(root)
        errors = check_archives.check_append_only(base, head, root)
        self.assertTrue(any("snapshots/<name>/" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
