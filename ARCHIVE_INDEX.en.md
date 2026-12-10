<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Archive index

This independent branch is reserved exclusively for immutable project snapshots and the minimal tooling required to verify their integrity.

## Rules

- The `archives` branch has an independent history and is never merged into `main`.
- Active development and current documentation remain on `main`; experimental and intermediate branches are preserved here only as separate snapshots.
- Each snapshot is created from the exact Git commit of its source branch. A dedicated `archive-sources/*` technical ref pins that commit; CI checks that the ref resolves to the `Source-Commit` recorded in the manifest. These refs are not working branches.
- Snapshot names include the date and a short source-branch slug so multiple snapshots created on the same day do not collide.
- Snapshots are stored in separate directories under `snapshots/`.
- Each snapshot contains exactly three files: `source.tar.xz`, `MANIFEST.txt`, and `SHA256SUMS`.
- The archive contains every Git-tracked file from the source commit, without an additional top-level directory.
- The manifest records the snapshot name, repository, source branch, pinned ref, full commit SHA, UTC creation timestamp, archive filename, and file count.
- `SHA256SUMS` contains exactly one SHA-256 entry for `source.tar.xz`.
- Before publication, automated checks verify the checksum, safe paths, complete file inventory, file contents and modes, and the TAR/XZ stream without extracting it to disk.
- Published snapshot directories are guarded by the append-only check; ordinary pull requests cannot replace or delete an existing snapshot. Corrections must be published as new snapshots.
- The technical refs under `refs/heads/archive-sources/*` are protected by the active repository ruleset `Protect archive source pins`. Target: Branch. The Target branches / Include pattern is `archive-sources/*` (without the `refs/heads/` prefix; this field matches branch names). Rules: **Restrict updates**, **Restrict deletions**, and **Block force pushes** (non-fast-forward). The bypass-actor list is empty.
- Creation of new uniquely named `archive-sources/*` refs must remain permitted: do not enable **Restrict creations**. Once created, each pin becomes immutable; corrections must use a new ref name.
- The active GitHub ruleset provides ref-level protection; CI independently verifies that each pinned ref resolves to the `Source-Commit` recorded in its manifest. These controls complement one another: the ruleset restricts ref changes, while CI checks the consistency of published snapshots.
- GitHub Actions verifies snapshot immutability, completeness of new snapshots, and licensing metadata for the archive branch.
- Pull Requests use the standard `pull_request` event with `contents: read`, no secrets, and credential persistence disabled.
- Changes to `.github/workflows/**`, `scripts/**`, and `tests/**` require separate manual maintainer review.

## Naming

A single snapshot may use `snapshot-YYYY-MM-DD`. When multiple snapshots are created on the same day, append a branch slug: `snapshot-YYYY-MM-DD-<branch-slug>`. The directory date must match the `Created-UTC` date in the manifest. Official releases continue to use `vMAJOR.MINOR.PATCH`.

## Published snapshots

The original 7 December main snapshot is preserved unchanged:

- Directory: [`snapshots/snapshot-2026-12-07/`](snapshots/snapshot-2026-12-07/)
- `Source-Ref`: `refs/heads/main`
- `Source-Commit`: `c144b701d1aa0fbb463fbdf15d63733b25355e58`
- `Created-UTC`: `2026-12-07T13:17:03Z`
- `File-Count`: `18`
- SHA-256: `1ab0622fca218a9d450491ab426dd8bf9ad4e3f21eff43c75357ffc652418cf7`

New snapshots from 10 December:

| Directory | Source branch | Source-Commit | File-Count | SHA-256 |
|---|---|---|---:|---|
| [`snapshot-2026-12-10-main/`](snapshots/snapshot-2026-12-10-main/) | `main` | `7154bca32ec3cd657b54dda841f1102be6a1070e` | 40 | `8e97888f67b2cfba4dd39dd11db4876cdde164c62fcabc4a76a9765402d5f0a3` |
| [`snapshot-2026-12-10-docs-first-guide-page-apt-sources/`](snapshots/snapshot-2026-12-10-docs-first-guide-page-apt-sources/) | `docs/first-guide-page-apt-sources` | `4fc09f89ba971029e05f6acea3129272a28f1a5d` | 36 | `a61eaa9d702eebe9c59deb487576dbd1d19983be91fd39b44914a5b95f8e273f` |
| [`snapshot-2026-12-10-experiment-moonwell-practices-2026-12-10/`](snapshots/snapshot-2026-12-10-experiment-moonwell-practices-2026-12-10/) | `experiment/moonwell-practices-2026-12-10` | `9a241d0a742e5c1652307527d2fd4fd92d180448` | 40 | `84d7b2e36231a1b0f75c7a63463e779ea0cb743640ec6a024510bfa49d6de289` |
| [`snapshot-2026-12-10-review-guide-pages-01-09-2026-12-10/`](snapshots/snapshot-2026-12-10-review-guide-pages-01-09-2026-12-10/) | `review/guide-pages-01-09-2026-12-10` | `f4eb9d11a6be9ca24d22c8b1eb4ff16153cf71d1` | 36 | `2f29b2cf68e94a97a58b1553d95e1a3e7ec6c2efb87b869d3137e9d72195120e` |
| [`snapshot-2026-12-10-review-guide-publication-2026-12-10/`](snapshots/snapshot-2026-12-10-review-guide-publication-2026-12-10/) | `review/guide-publication-2026-12-10` | `71d7524aef604b69d88b64294e5152c5a6d71c70` | 40 | `c524c2b4d138be684c72462c4da96ccae734557a184204b5d32243e1709df882` |
| [`snapshot-2026-12-10-main-after-archive-infrastructure/`](snapshots/snapshot-2026-12-10-main-after-archive-infrastructure/) | `main` | `b8502ab27249e2bbfbee760d776c36e7b21471a8` | 42 | `1f9f9524ed30e119abc035b41a8f7a21d682419c69eceddd6226d6b3b230d4b6` |
| [`snapshot-2026-12-10-automation-archive-artifact-staging/`](snapshots/snapshot-2026-12-10-automation-archive-artifact-staging/) | `automation/archive-artifact-staging` | `871e796d4082bbcebfa71a7e7f6a3204eae64e8c` | 41 | `e1f8f1cbad824439e3395aceb7fd917beba33489ed413c26218ddf8e98b8bab7` |
| [`snapshot-2026-12-10-automation-archive-integrity-default-branch/`](snapshots/snapshot-2026-12-10-automation-archive-integrity-default-branch/) | `automation/archive-integrity-default-branch` | `34fd261a95d3be408cab160e2b233ff1122dae16` | 42 | `749b201912ce6b3adfe4d038eb331e9ca7fa3adc39facc9bc6f6a2d407b6b083` |
| [`snapshot-2026-12-10-automation-fix-stale-archive-artifact-import/`](snapshots/snapshot-2026-12-10-automation-fix-stale-archive-artifact-import/) | `automation/fix-stale-archive-artifact-import` | `470585077b86301ddcad8348de390e815f097347` | 42 | `eb9ecf52b23792a4886e43c5616ed0e6d8fe2cf1db9cbf45e84418d42855293e` |
| [`snapshot-2026-12-10-automation-fix-archive-pin-remote-ref/`](snapshots/snapshot-2026-12-10-automation-fix-archive-pin-remote-ref/) | `automation/fix-archive-pin-remote-ref` | `bed959cd80f7558f470231aaa06f8ca28db96245` | 42 | `33a041e017577ca3bf934b29c30ad2a2f77ccfae9e445ce804020b1bff713e0b` |
| [`snapshot-2026-12-10-automation-expand-archive-import-allowlist/`](snapshots/snapshot-2026-12-10-automation-expand-archive-import-allowlist/) | `automation/expand-archive-import-allowlist` | `d51db8e1cc39349d82f69ba90dc7f220bd3d62a2` | 42 | `6b0e70116095feb622dcda5c222e4d7eb88e491b5b031f0797edb26a2f609476` |
| [`snapshot-2026-12-10-main-after-allowlist/`](snapshots/snapshot-2026-12-10-main-after-allowlist/) | `main` | `c9e56d74cb29b61ca6521daef12d1bb806b71879` | 42 | `fafc014813958513c767ed444c4d0c49d87c1df3a3e655b5c0ccbd456b28a84c` |
| [`snapshot-2026-12-10-main-after-provenance/`](snapshots/snapshot-2026-12-10-main-after-provenance/) | `main` | `ba896372bd2355638367b48907a3512b474b14f0` | 46 | `eadd0ee53bf25aa5b1961909d660af2dbffa6c1fe479eae96ad1677de9a5cf89` |

Each new manifest points to a pin under `refs/heads/archive-sources/*`; that ref must resolve to exactly the listed `Source-Commit`. The original working branch is recorded separately to preserve provenance. The `archive-sources/*` refs are technical pins, not working branches; CI checks that each pin matches its manifest. Until the required ruleset is enabled, protection of the refs themselves remains incomplete. The SHA-256 value in the table is the checksum of `source.tar.xz` and must match the single entry in the corresponding directory's `SHA256SUMS` file. Each `source.tar.xz` is generated directly from the Git tree of its declared `Source-Commit` using `git archive`; local and untracked files are excluded.

## Manifest format

`MANIFEST.txt` uses one `Key: value` entry per line:

- `Snapshot`
- `Source-Repository`
- `Source-Ref` — `refs/heads/main`, `refs/heads/archive-sources/<name>`, or a full `refs/tags/<name>`
- `Source-Commit` — the full 40-character commit SHA
- `Created-UTC` — an ISO 8601 UTC timestamp
- `Archive` — `source.tar.xz`
- `File-Count` — the number of Git files in the source commit
- `Source-Branch` — the original working branch; added for new snapshots

Example:

```text
Snapshot: snapshot-YYYY-MM-DD-experiment-name
Source-Repository: Deatrid/Debian-Personal-Setup-Guide
Source-Ref: refs/heads/archive-sources/experiment-name-YYYY-MM-DD
Source-Commit: <full 40-character commit SHA>
Created-UTC: YYYY-MM-DDTHH:MM:SSZ
Archive: source.tar.xz
File-Count: <number of Git files>
Source-Branch: experiment/name
```

## Snapshot layout

```text
snapshots/
├── snapshot-YYYY-MM-DD-main/
│   ├── source.tar.xz
│   ├── MANIFEST.txt
│   └── SHA256SUMS
└── snapshot-YYYY-MM-DD-experiment-name/
    ├── source.tar.xz
    ├── MANIFEST.txt
    └── SHA256SUMS
```

## Licensing and backup limitations

The complete GNU GPL v3 text is present as `LICENSE` at the root of this branch so that the archive branch remains self-describing when cloned independently. Original project materials are distributed under GPL-3.0-only; snapshots retain their own authorship and licensing notices.

This branch stores versions inside the same GitHub repository. By itself, it is not an independent backup of the repository or account. Periodic backups should also be stored outside GitHub to protect against repository or account loss.

## Current status

The `archives` branch contains one historical snapshot from 7 December and thirteen separate branch-state snapshots from 10 December: five guide states and seven archive-infrastructure and automation states, including the `main` state recorded during this audit. Append-only, snapshot-completeness, source Git-tree equivalence, and branch-licensing checks run through GitHub Actions.

Binary files for new snapshots are built from their manifests and staged into the pull-request branch by a separate, narrowly scoped workflow. The archive-integrity workflow remains read-only; the staging job never writes directly to the protected `archives` branch or executes artifact-provided code. Its read-only workflow definition is also registered on `main`, because GitHub requires the upstream workflow to exist on the default branch for `workflow_run`; the scripts, tests, and snapshots themselves remain only on `archives`.
