<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Archive index

This independent branch is reserved exclusively for immutable project snapshots and the minimal tooling required to verify their integrity.

## Rules

- The `archives` branch has an independent history and is not merged into `main`.
- Active development and current documentation remain exclusively on `main`.
- Each snapshot is created from a specific immutable tag or pinned commit on `main`.
- Snapshots are stored in separate directories under `snapshots/`.
- Each snapshot contains exactly three files: `source.tar.xz`, `MANIFEST.txt`, and `SHA256SUMS`.
- The archive contains every Git-tracked file from the source commit, without an additional top-level directory.
- The manifest records the snapshot name, repository, source ref, full commit SHA, UTC creation timestamp, archive filename, and file count.
- `SHA256SUMS` contains exactly one SHA-256 entry for `source.tar.xz`.
- Before publication, automated checks verify the checksum, safe paths, complete file inventory, file contents and modes, and the TAR/XZ stream without extracting files to disk.
- Published snapshots are never modified or deleted. Corrections are published as new snapshots.
- GitHub Actions verifies snapshot immutability, completeness of new snapshots, and licensing metadata for the archive branch itself.
- Pull Requests use the standard `pull_request` event with `contents: read`, no secrets, and credential persistence disabled.
- Workflows and validators can be changed in the same Pull Request; therefore changes to `.github/workflows/**`, `scripts/**`, and `tests/**` require separate manual review by the maintainer.

## Naming

Until the first official release, snapshots use the `snapshot-YYYY-MM-DD` naming pattern. The directory date must match the `Created-UTC` date in the manifest. Later releases use a `vMAJOR.MINOR.PATCH` version.

## Manifest format

`MANIFEST.txt` uses one `Key: value` entry per line:

- `Snapshot`
- `Source-Repository`
- `Source-Ref` — `refs/heads/main` or a full `refs/tags/...` ref
- `Source-Commit` — the full 40-character commit SHA
- `Created-UTC` — an ISO 8601 timestamp with timezone
- `Archive` — `source.tar.xz`
- `File-Count` — the number of Git files in the source commit

Example:

```text
Snapshot: snapshot-2026-12-07
Source-Repository: Deatrid/Debian-Personal-Setup-Guide
Source-Ref: refs/heads/main
Source-Commit: <full commit SHA>
Created-UTC: 2026-12-07T12:00:00Z
Archive: source.tar.xz
File-Count: 16
```

## Snapshot layout

```text
snapshots/
└── snapshot-YYYY-MM-DD/
    ├── source.tar.xz
    ├── MANIFEST.txt
    └── SHA256SUMS
```

## Licensing and backup limitations

The complete GNU GPL v3 text is present as `LICENSE` at the root of this branch so that the independently maintained archive branch remains self-describing when cloned on its own. Original project materials are distributed under GPL-3.0-only; snapshots retain their own authorship and licensing notices.

This branch stores versions inside the same GitHub repository. By itself, it is not an independent backup of the repository or account. Periodic backups should also be stored outside GitHub to protect against repository or account loss.

## Current status

The branch and archive index have been initialized. No snapshots have been published yet. Append-only and snapshot-completeness checks run through GitHub Actions.
