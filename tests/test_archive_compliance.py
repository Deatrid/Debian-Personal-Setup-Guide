#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Tests for archive-branch licensing and snapshot completeness checks."""

from __future__ import annotations

import hashlib
import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_archive_compliance as compliance  # noqa: E402


class ArchivePolicyTests(unittest.TestCase):
    def test_safe_member_name_rejects_traversal_and_non_normalized_paths(self) -> None:
        for value in ("../outside", "/absolute", "a/../b", "./file", "a//b", "a\\b", ""):
            with self.subTest(value=value):
                self.assertFalse(compliance.safe_member_name(value))
        self.assertTrue(compliance.safe_member_name("docs/README.md"))

    def test_manifest_requires_snapshot_identity_and_utc_date(self) -> None:
        manifest = (
            "Snapshot: snapshot-2026-12-07\n"
            "Source-Repository: Deatrid/Debian-Personal-Setup-Guide\n"
            "Source-Ref: refs/heads/main\n"
            f"Source-Commit: {'a' * 40}\n"
            "Created-UTC: 2026-12-07T12:00:00Z\n"
            "Archive: source.tar.xz\n"
            "File-Count: 1\n"
        )
        values, errors = compliance.parse_manifest(manifest, "snapshot-2026-12-07")
        self.assertEqual(errors, [])
        self.assertIsNotNone(values)

        non_utc = manifest.replace("2026-12-07T12:00:00Z", "2026-12-07T15:00:00+03:00")
        values, errors = compliance.parse_manifest(non_utc, "snapshot-2026-12-07")
        self.assertIsNone(values)
        self.assertTrue(any("Created-UTC" in error for error in errors))

    def test_manifest_accepts_branch_snapshot_with_immutable_pin(self) -> None:
        manifest = (
            "Snapshot: snapshot-2026-12-10-experiment-moonwell-practices-2026-12-10\n"
            "Source-Repository: Deatrid/Debian-Personal-Setup-Guide\n"
            "Source-Ref: refs/heads/archive-sources/experiment-moonwell-practices-2026-12-10\n"
            "Source-Commit: " + "b" * 40 + "\n"
            "Created-UTC: 2026-12-10T08:52:36Z\n"
            "Archive: source.tar.xz\n"
            "File-Count: 40\n"
            "Source-Branch: experiment/moonwell-practices-2026-12-10\n"
        )
        values, errors = compliance.parse_manifest(
            manifest,
            "snapshot-2026-12-10-experiment-moonwell-practices-2026-12-10",
        )
        self.assertEqual(errors, [])
        self.assertEqual(
            values["Source-Branch"],
            "experiment/moonwell-practices-2026-12-10",
        )

    def test_manifest_rejects_mismatched_snapshot_directory_date(self) -> None:
        manifest = (
            "Snapshot: snapshot-2026-12-09-main\n"
            "Source-Repository: Deatrid/Debian-Personal-Setup-Guide\n"
            "Source-Ref: refs/heads/archive-sources/main-2026-12-10\n"
            "Source-Commit: " + "c" * 40 + "\n"
            "Created-UTC: 2026-12-10T08:52:36Z\n"
            "Archive: source.tar.xz\n"
            "File-Count: 40\n"
            "Source-Branch: main\n"
        )
        values, errors = compliance.parse_manifest(manifest, "snapshot-2026-12-09-main")
        self.assertIsNone(values)
        self.assertTrue(any("directory date must match" in error for error in errors))

    def test_branch_source_ref_uses_remote_tracking_namespace_after_checkout(self) -> None:
        self.assertEqual(
            compliance.checkout_ref(
                "refs/heads/archive-sources/experiment-moonwell-practices-2026-12-10"
            ),
            "refs/remotes/origin/archive-sources/experiment-moonwell-practices-2026-12-10",
        )
        self.assertEqual(
            compliance.checkout_ref("refs/tags/archive/snapshot-2026-12-10"),
            "refs/tags/archive/snapshot-2026-12-10",
        )

    def test_snapshot_requires_all_three_artifacts(self) -> None:
        errors = compliance.check_one_snapshot(
            "snapshot-2026-12-07",
            {
                "MANIFEST.txt": "deadbeef:MANIFEST.txt",
                "source.tar.xz": "deadbeef:source.tar.xz",
            },
            Path("."),
        )
        self.assertTrue(any("SHA256SUMS" in error for error in errors))

    def test_tar_contents_are_compared_with_git_source_blobs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            content = b"# archive fixture\n"
            blob_oid = compliance.git_blob_oid(content, root)
            payload = io.BytesIO()
            with tarfile.open(fileobj=payload, mode="w:xz") as archive:
                info = tarfile.TarInfo("README.md")
                info.mode = 0o644
                info.size = len(content)
                archive.addfile(info, io.BytesIO(content))
            errors = compliance.validate_archive_bytes(
                payload.getvalue(),
                {"README.md": ("100644", blob_oid)},
                "snapshot-2026-12-07",
                root,
            )
            self.assertEqual(errors, [])

    def test_tar_rejects_unsafe_symbolic_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            payload = io.BytesIO()
            with tarfile.open(fileobj=payload, mode="w:xz") as archive:
                info = tarfile.TarInfo("docs/link")
                info.type = tarfile.SYMTYPE
                info.linkname = "../../outside"
                archive.addfile(info)
            errors = compliance.validate_archive_bytes(
                payload.getvalue(), {}, "snapshot-2026-12-07", root)
            self.assertTrue(any("unsafe symbolic link" in error for error in errors))

    def test_compressed_archive_size_limit_is_enforced(self) -> None:
        with mock.patch.object(compliance, "MAX_COMPRESSED_ARCHIVE_BYTES", 0):
            errors = compliance.validate_archive_bytes(
                b"x", {}, "snapshot-2026-12-07", Path("."))
        self.assertTrue(any("compressed archive exceeds" in error for error in errors))

    def test_tar_rejects_parent_directory_paths(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            payload = io.BytesIO()
            with tarfile.open(fileobj=payload, mode="w:xz") as archive:
                info = tarfile.TarInfo("../outside")
                info.size = 1
                archive.addfile(info, io.BytesIO(b"x"))
            errors = compliance.validate_archive_bytes(
                payload.getvalue(), {}, "snapshot-2026-12-07", root)
            self.assertTrue(any("unsafe archive path" in error for error in errors))

    def test_independent_archive_branch_has_its_own_license_and_bilingual_index(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Archive Policy Tests"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "archive-policy@example.invalid"], check=True)
            license_bytes = b"fixture license"
            (root / "LICENSE").write_bytes(license_bytes)
            header_ru = (
                "<!--\nSPDX-FileCopyrightText: 2026 Deatrid\n"
                "SPDX-License-Identifier: GPL-3.0-only\n-->\n"
            )
            header_en = header_ru
            (root / "ARCHIVE_INDEX.ru.md").write_text(header_ru + "# Индекс\n\n## Правила\n", encoding="utf-8")
            (root / "ARCHIVE_INDEX.en.md").write_text(header_en + "# Index\n\n## Rules\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "--all"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "fixture"], check=True)
            revision = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "HEAD"],
                check=True, capture_output=True, text=True,
            ).stdout.strip()
            digest = hashlib.sha256(license_bytes).hexdigest()
            with mock.patch.object(compliance, "LICENSE_SHA256", digest):
                self.assertEqual(compliance.check_revision(revision, root), [])


if __name__ == "__main__":
    unittest.main()
