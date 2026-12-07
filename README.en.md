<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Debian Personal Setup Guide Archive

**Language:** [Русский](README.md) · English

The `archives` branch is reserved for **immutable archival snapshots** of the project's primary `main` branch.

Each snapshot records the exact contents of a specific Git commit on `main`. This preserves a defined project state and makes it possible to verify later that the archive matches its source commit.

## How an archive is structured

Each snapshot is stored in its own directory under `snapshots/` and contains three files:

- `source.tar.xz` — an archive of all Git-tracked files from the source commit;
- `MANIFEST.txt` — the source repository, commit SHA, creation date, and file count;
- `SHA256SUMS` — the archive's checksum.

## Branch rules

- `archives` has an independent history and is not merged into `main`.
- Active development and current documentation remain on `main`.
- Each snapshot is created from a specific commit on `main`.
- Published snapshots must not be modified, extended, or deleted. Corrections and later project states are published as separate snapshots.
- GitHub Actions checks the immutability of previously published snapshots, the completeness of new snapshots, checksums, and equivalence with the source Git tree.

## First published snapshot

**[snapshot-2026-12-07](snapshots/snapshot-2026-12-07/)**

- Source branch: `main`
- Source commit: [`c144b701d1aa0fbb463fbdf15d63733b25355e58`](https://github.com/Deatrid/Debian-Personal-Setup-Guide/commit/c144b701d1aa0fbb463fbdf15d63733b25355e58)
- Created: `2026-12-07T13:17:03Z`
- Files: `18`

## Detailed documentation

- [Archive index — rules, manifest format, and snapshot layout](ARCHIVE_INDEX.en.md)
- [Индекс архивов — русская версия](ARCHIVE_INDEX.ru.md)

## Backup limitation

The `archives` branch is part of the same GitHub repository as `main`. It preserves project versions, but **it is not an independent backup** of the repository or account. Keep additional copies outside GitHub to protect against their loss.

## License

Original project materials are distributed under [GNU GPL-3.0-only](LICENSE). Snapshot contents retain their own authorship and licensing notices.
