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
- Every file must be recognized as project-owned material, third-party material, license text, or an accompanying <code>.license</code> metadata file.
- Unknown or unsupported formats are not silently skipped: they require a valid <code>.license</code> sidecar or a separate, explicitly justified rule.
- Broad exclusions for entire directories or file extensions are not permitted.

## 3. Project-owned materials

- Every project-owned file must contain <code>SPDX-FileCopyrightText</code> and exactly one <code>SPDX-License-Identifier</code>.
- Only the exact identifier <code>GPL-3.0-only</code> is permitted for project-owned materials.
- The notice must appear in the format's supported leading comment or in an accompanying <code>&lt;file-path&gt;.license</code> file.
- Years and author information must reflect actual contributions. Authorship must not be assigned automatically to every file.

## 4. Third-party materials

- Each third-party material must be explicitly registered in <code>SPDX_POLICY.toml</code> using its exact path.
- The registration must include an HTTPS source and an explanation of the material's purpose or reason for inclusion.
- The actual <code>SPDX-FileCopyrightText</code> and <code>SPDX-License-Identifier</code> must be recorded in the file or its <code>.license</code> sidecar.
- SPDX License Expressions are validated against the SPDX License List. The project checker does not replace a legal assessment of usage rights and license compatibility.
- Third-party materials must not be represented as project-owned or automatically relicensed under GPL-3.0-only.
- These requirements also apply to third-party images, diagrams, fonts, audio, video, screenshots, and other binary assets. Public availability at a URL is not, by itself, permission to include an asset.

## 5. Special files and exceptions

- Files whose formats do not support a recognized comment syntax must have an accompanying <code>.license</code> file.
- Every <code>.license</code> file must correspond to an existing file; orphan sidecars are errors.
- Exceptions are registered only for exact paths in <code>SPDX_POLICY.toml</code>, with a classification and reason; path globs and broad patterns are not permitted.
- A third-party file entry must include <code>classification = "third-party"</code>, an HTTPS source, a reason for inclusion, the exact SPDX expression, and the expected copyright notices. These values must match the file metadata or its <code>.license</code> sidecar.
- The root <code>LICENSE</code> is registered as <code>license-text</code>: it contains the complete, unmodified GNU GPL v3 text, whose copyright notices belong to the relevant rights holder. No fictitious Deatrid notice is added to it.

## 6. Provenance registry and integrity verification

- <code>PROVENANCE.toml</code> contains one record for every file in the Git inventory, except for <code>PROVENANCE.toml</code> itself.
- Each record captures the exact path, classification, copyright notices, SPDX license, origin, and SHA-256 digest of the file's actual bytes.
- Project-owned materials use <code>classification = "project-original"</code> and <code>origin = "created-for-project"</code>. For third-party materials, the classification, source, license, and copyright notices must match <code>SPDX_POLICY.toml</code>. The root <code>LICENSE</code> uses the separate <code>license-text</code> classification.
- <code>PROVENANCE.toml</code> carries its own ordinary SPDX notice. It is excluded from its own hash list to avoid recursive self-verification; its contents are anchored by the Git blob ID and the commit containing the repository tree.
- SHA-256 confirms content identity; it does not, by itself, establish authorship, ownership, or permission to use a work. Those facts require attribution, sources, licenses, and change history.
- When a file changes, its digest must be refreshed. After adding or updating provenance records, run <code>python3 scripts/update_provenance.py</code>. The updater does not invent records for new paths: each new file must first receive a reviewed classification, authorship, license, and origin.
- CI fails on missing or extra records, duplicate paths, mismatched SPDX metadata, incorrect classifications, or SHA-256 mismatches.

## 7. Automated validation

GitHub Actions installs the version- and SHA-256-pinned dependencies from <code>requirements-doc-checks.txt</code>, runs unit tests, and validates inventory, file classification, SPDX headers, SPDX License Expressions, localization, Markdown, the root <code>LICENSE</code> against its pinned digest, and the provenance registry.

After installing dependencies, run the following local checks:

    python3 -m unittest discover --start-directory tests --verbose
    python3 scripts/check_docs.py
    python3 scripts/check_provenance.py

After changing file contents, refresh SHA-256 values:

    python3 scripts/update_provenance.py

Missing markings, invalid expressions, unknown formats, unjustified exceptions, incomplete provenance records, or digest mismatches fail validation.

The checker automates formal policy enforcement, but does not establish legal ownership, verify the truth of a third-party source, or determine license compatibility. Those matters require separate human review.
