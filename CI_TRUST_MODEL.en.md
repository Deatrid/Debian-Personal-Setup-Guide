<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# CI Trust Model

## Purpose

This document defines the trust boundaries of automated checks in Debian Personal Setup Guide. It supplements the project principles and does not replace manual review of changes.

## Events and permissions

- Pull requests use the standard `pull_request` event, not the privileged `pull_request_target` event.
- Push validation runs on `main`, `spdx-*`, `docs/**`, `review/**`, and `experiment/**`, in addition to pull requests targeting `main`.
- The matrix validates Python 3.11 and 3.14. The final `Validate project documentation` job exposes a stable required status and succeeds only when every matrix job succeeds.
- The final job name is coupled to the `main` branch ruleset; changing it requires a coordinated update to the required check and a separate verification.
- The workflow receives `contents: read` permission only.
- Repository secrets are not used.
- `actions/checkout` is pinned to a full commit SHA, and `persist-credentials` is disabled.
- Python dependencies are pinned by version and SHA-256; installation is restricted to prebuilt wheel packages.
- Checks do not publish releases, modify branches, or write data to the repository.

## Trust boundary

The `pull_request` event validates the pull request's merge result against its target branch. The workflow, tests, and validation scripts can be changed in the same pull request that they validate.

Therefore, a successful CI run confirms only that the validation mechanism present in the tested revision completed successfully. By itself, that status does not prove the validator or workflow remained independently trusted.

This is an explicit trust boundary for a personal project: the maintainer is responsible for reviewing CI infrastructure changes before they are merged. The current CI must not be described as an independent attestation of its own validation code.

## Staging validated archive artifacts

- The separate `Stage reviewed archive binaries` workflow is triggered by `workflow_run` only after `Archive snapshot integrity` concludes successfully. Failed or cancelled validation runs must not start the privileged job.
- Its `contents: write` job is limited to staging validated binary files into the matching open PR review branch. It does not write directly to `archives` or `main`.
- Code from the PR branch and artifact contents are not executed. The archive workflow first validates manifests, source pins, SHA-256, TAR/XZ safety, and equivalence with the Git source tree; the staging workflow rechecks artifact structure and source-input immutability.

## Changes requiring separate attention

The following files and file groups are CI- and licensing-sensitive:

- `.github/workflows/**`;
- `scripts/check_docs.py`;
- `scripts/check_archives.py` and other validation scripts;
- `tests/**`;
- `SPDX_POLICY.toml`;
- `requirements-doc-checks.txt`.

Changes to these files should be isolated in a narrowly scoped pull request. Before merging, the maintainer must manually compare the diff with the target branch and confirm that checks, token permissions, action and dependency pinning, and error handling have not been weakened.

## Future hardening

If external maintainers join the project or independent validation becomes necessary, use a separate trusted validation mechanism, such as a GitHub App or service that publishes a required status from its own trusted context. Merely renaming a GitHub Actions job or switching to a privileged event does not provide that guarantee.
