#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Regression tests for privileged GitHub Actions workflow boundaries."""

from __future__ import annotations

from pathlib import Path
import unittest


class WorkflowGuardTests(unittest.TestCase):
    def test_archive_staging_requires_successful_integrity_run(self) -> None:
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/stage-archive-binaries.yml").read_text(
            encoding="utf-8"
        )
        job_start = workflow.index("  stage-binaries:")
        condition_end = workflow.index("    runs-on:", job_start)
        condition = workflow[job_start:condition_end]

        self.assertIn("github.event.workflow_run.conclusion == 'success'", condition)
        self.assertIn(
            "github.event.workflow_run.head_repository.id == github.repository_id",
            condition,
        )
        self.assertIn(
            "startsWith(github.event.workflow_run.head_branch, 'review/archive-snapshots-')",
            condition,
        )


if __name__ == "__main__":
    unittest.main()
