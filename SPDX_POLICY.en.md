<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# SPDX Marking Policy

**Status:** normative project policy  
**Authoritative edition:** Russian  
**Russian edition:** [Politika markirovki SPDX](SPDX_POLICY.ru.md)

## 1. Purpose

This policy defines how Debian Personal Setup Guide records authorship and licensing information for repository files. It supplements the project principles and applies to every file included in the repository.

## 2. Inventory

- The checker automatically inventories tracked Git files and non-ignored untracked files.
- Every file must be recognized as project-owned material, third-party material, license text, or an accompanying `.license` metadata file.
- Unknown or unsupported formats are not silently skipped: they require a valid `.license` sidecar or a separate, explicitly justified rule.
- Broad exclusions for entire directories or file extensions are not permitted.

## 3. Project-owned materials

- Every project-owned file must contain `SPDX-FileCopyrightText` and exactly one `SPDX-License-Identifier`.
- Only the exact identifier `GPL-3.0-only` is permitted for project-owned materials.
- The notice must appear in the format's supported leading comment or in an accompanying `<file-path>.license` file.
- Years and author information must reflect actual contributions. Authorship must not be assigned automatically to every file.

## 4. Third-party materials

- Each third-party material must be explicitly registered in `SPDX_POLICY.toml` using its exact path.
- The registration must include an HTTPS source and an explanation of the material's purpose or reason for inclusion.
- The actual `SPDX-FileCopyrightText` and `SPDX-License-Identifier` must be recorded in the file or its `.license` sidecar.
- SPDX License Expressions are validated against the SPDX License List. The project checker does not replace a legal assessment of usage rights and license compatibility.
- Third-party materials must not be represented as project-owned or automatically relicensed under GPL-3.0-only.

## 5. Special files and exceptions

- Files whose formats do not support a recognized comment syntax must have an accompanying `.license` file.
- Every `.license` file must correspond to an existing file; orphan sidecars are errors.
- Exceptions are registered only for exact paths in `SPDX_POLICY.toml`, with a classification and reason; path globs and broad patterns are not permitted.
- A third-party file entry must include `classification = "third-party"`, an HTTPS source, a reason for inclusion, the exact SPDX expression, and the expected copyright notices. These values must match the file metadata or its `.license` sidecar.
- The root `LICENSE` is registered as `license-text`: it contains the complete, unmodified GNU GPL v3 text, whose copyright notices belong to the relevant rights holder. No fictitious Deatrid notice is added to it.

## 6. Automated validation

GitHub Actions installs the version- and SHA-256-pinned dependencies from `requirements-doc-checks.txt`, runs the unit tests, and then checks inventory, file classification, SPDX headers, SPDX License Expressions, localization, Markdown, and the complete root `LICENSE` file against its pinned SHA-256 digest. Local checks require Python 3.11 or newer and a virtual environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --require-hashes --only-binary=:all: -r requirements-doc-checks.txt
python3 -m unittest discover --start-directory tests --verbose
python3 scripts/check_docs.py
```

The checker automates formal policy enforcement, but does not establish legal ownership, verify the truth of a third-party source, or determine license compatibility. Those matters require separate human review.