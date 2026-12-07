<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Archive index

This branch is reserved exclusively for archived snapshots of the project's source tree.

## Rules

- The `archives` branch has an independent history and is not merged into `main`.
- Active development and current documentation remain exclusively on `main`.
- Each snapshot is created from a specific immutable tag or pinned commit on `main`.
- Snapshots are stored in separate directories under `snapshots/`.
- Each snapshot includes a compressed source archive, a manifest, and a SHA-256 checksum file.
- Published snapshots are never modified or deleted. Corrections are published as new snapshots.
- The archive checksum and successful extraction are verified before publication.
- GitHub Actions checks that published snapshots are not deleted, moved, or modified and that no files are added to an existing snapshot directory.
- To enforce this before changes are merged, `archives` branch protection must require the `Verify archive snapshot immutability` check and prohibit direct pushes, force pushes, and branch deletion. The workflow alone does not block a direct push.

## Naming

Until the first official release, snapshots use the `snapshot-YYYY-MM-DD` naming pattern. Later releases use their version number, for example `v1.0.0`.

## Snapshot layout

Each snapshot directory must contain:

- a `.tar.xz` archive of the Git-tracked project files;
- `MANIFEST.txt` recording the source tag or commit, full commit SHA, creation date, compression settings, and file inventory;
- `SHA256SUMS` containing checksums.

## Backup limitations

This branch stores versions inside the same GitHub repository. By itself, it is not an independent backup of the repository or account. Periodic backups should also be stored outside GitHub to protect against repository or account loss.

## Current status

The branch and archive index have been initialized. No source snapshots have been published yet. The append-only check runs through GitHub Actions.
