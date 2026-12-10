<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Debian Personal Setup Guide Archive

**Language:** [Русский](README.md) · English

The `archives` branch preserves **verifiable snapshots of selected project states** for Debian Personal Setup Guide. It contains not only states of the primary `main` branch, but also selected experimental, intermediate, review, and automation branches that record important stages of guide development and archive-infrastructure work.

This branch has an independent history and is never merged into `main`. Current development and documentation remain on `main`.

## Current contents

**13 published snapshots**

The archive contains one historical snapshot from 7 December and twelve snapshots from 10 December 2026:

| State group | Count |
|---|---:|
| Historical `main` state from 7 December | 1 |
| Guide states: primary, experimental, and review branches | 5 |
| Archive-infrastructure and automation states, including two `main` states | 7 |
| **Total** | **13** |

The [archive index](ARCHIVE_INDEX.en.md) lists every source branch, commit SHA, file count, and SHA-256 checksum.

The latest saved `main` snapshot in this series is commit `c9e56d74cb29b61ca6521daef12d1bb806b71879` (`snapshot-2026-12-10-main-after-allowlist`). After that snapshot, `main` received a separate archive-artifact importer change in commit `38347d58fe41a26714b8d11f7060161476f92170`; this later state is not included in the current snapshot series.

## Snapshot contents

Each snapshot is stored in its own directory under `snapshots/` and contains exactly three files:

- `source.tar.xz` — an archive of the Git-tracked files from the source commit;
- `MANIFEST.txt` — the snapshot name, source repository and branch, full commit SHA, UTC creation time, and file count;
- `SHA256SUMS` — the single SHA-256 checksum for `source.tar.xz`.

The archive is generated directly from the Git tree of the specified commit. Untracked local files are not included.

## Rules and integrity checks

- Published snapshot directories are append-only: they must not be modified, extended, or deleted. A later state or a correction is published as a separate snapshot.
- Each manifest refers to a technical `archive-sources/*` ref to keep the source commit reachable. The ref must resolve to the exact `Source-Commit` recorded in the manifest.
- GitHub Actions checks snapshot completeness, checksums, safe paths, file types and modes, and exact content equivalence with the source Git tree. It also checks file licensing and prevents changes to previously published snapshots.
- The archive-integrity workflow runs with `contents: read` permission. A separate, narrowly scoped workflow stages validated binary artifacts only into the review branch of a pull request; it does not write directly to the protected `archives` branch.
- The `main` and `archives` branches are protected by GitHub rulesets. A separate active ruleset, `Protect archive source pins`, protects `archive-sources/*` by restricting updates, preventing deletions, and blocking force pushes. Its bypass-actor list is empty; creation of new uniquely named pins remains allowed. CI additionally verifies that each ref matches the `Source-Commit` recorded in its manifest.

## Historical snapshot

The first preserved state of the primary branch:

**[snapshot-2026-12-07](snapshots/snapshot-2026-12-07/)**

- Source branch: `main`
- Source commit: [`c144b701d1aa0fbb463fbdf15d63733b25355e58`](https://github.com/Deatrid/Debian-Personal-Setup-Guide/commit/c144b701d1aa0fbb463fbdf15d63733b25355e58)
- Created: `2026-12-07T13:17:03Z`
- Files: `18`

## Documentation and source project

- [Archive index in English](ARCHIVE_INDEX.en.md) — complete snapshot list, manifests, checksums, and rules.
- [Индекс архивов на русском языке](ARCHIVE_INDEX.ru.md) — Russian edition of the index.
- [Project primary branch](https://github.com/Deatrid/Debian-Personal-Setup-Guide/tree/main) — current development and documentation.

## Backup limitation

The `archives` branch is part of the same GitHub repository as `main`. It preserves separate project versions, but **it is not an independent backup** of the repository or account. Keep additional copies outside GitHub to protect against their loss.

## License

Original project materials are distributed under [GNU GPL-3.0-only](LICENSE). Snapshot contents retain their own authorship and licensing notices.
