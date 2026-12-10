#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Validate archive-branch licensing and the completeness of every snapshot."""

from __future__ import annotations

import argparse
import hashlib
import io
import lzma
import posixpath
import re
import subprocess
import sys
import tarfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "Deatrid/Debian-Personal-Setup-Guide"
LICENSE_SHA256 = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"
SNAPSHOT_ROOT = "snapshots"
MAX_COMPRESSED_ARCHIVE_BYTES = 256 * 1024 * 1024
MAX_UNCOMPRESSED_ARCHIVE_BYTES = 512 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 10000
REQUIRED_SNAPSHOT_FILES = {"MANIFEST.txt", "SHA256SUMS", "source.tar.xz"}
REQUIRED_MANIFEST_KEYS = {
    "Snapshot", "Source-Repository", "Source-Ref", "Source-Commit",
    "Created-UTC", "Archive", "File-Count",
}
ALLOWED_SPDX_TAGS = {
    "FileCopyrightText", "License-Identifier", "FileContributor",
    "FileComment", "FileNotice",
}
TAG_RE = re.compile(r"SPDX-([A-Za-z][A-Za-z0-9-]*):\s*(\S(?:.*\S)?)")
HASH_EXTENSIONS = {".py", ".sh", ".yml", ".yaml", ".toml", ".cfg", ".conf", ".ini", ".service"}
HTML_EXTENSIONS = {".md", ".html", ".htm", ".xml", ".svg"}
HASH_NAMES = {".gitattributes", ".gitignore", "Dockerfile", "Makefile"}
HEADING_PAIRS = (("ARCHIVE_INDEX.ru.md", "ARCHIVE_INDEX.en.md"),)


def git_output(arguments: list[str], root: Path = ROOT) -> bytes:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            check=True, capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"Git command failed: {error}") from error
    return result.stdout


def git_succeeds(arguments: list[str], root: Path = ROOT) -> bool:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            check=False, capture_output=True,
        )
    except OSError as error:
        raise RuntimeError(f"Git command failed: {error}") from error
    return result.returncode == 0


def tree_entries(revision: str, root: Path = ROOT) -> dict[str, tuple[str, str, str]]:
    raw = git_output(["ls-tree", "-r", "-z", "--full-tree", revision], root)
    entries: dict[str, tuple[str, str, str]] = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        try:
            metadata, encoded_path = record.split(b"\t", 1)
            mode, object_type, object_id = metadata.decode("ascii").split()
        except (ValueError, UnicodeDecodeError) as error:
            raise RuntimeError("Git returned a malformed tree entry") from error
        path = encoded_path.decode(sys.getfilesystemencoding(), "surrogateescape")
        entries[path] = (mode, object_type, object_id)
    return entries


def blob_text(revision: str, path: str, root: Path = ROOT) -> str:
    try:
        return git_output(["show", f"{revision}:{path}"], root).decode("utf-8")
    except UnicodeDecodeError as error:
        raise RuntimeError(f"{path}: expected UTF-8 text") from error


def leading_header(content: str, path: str) -> str | None:
    content = content.removeprefix("\ufeff")
    suffix = Path(path).suffix.lower()
    if suffix in HTML_EXTENSIONS:
        match = re.match(r"\A\s*<!--(.*?)-->", content, re.S)
        return match.group(1) if match else None
    if suffix in HASH_EXTENSIONS or Path(path).name in HASH_NAMES:
        lines = content.splitlines()
        index = 1 if lines and lines[0].startswith("#!") else 0
        header: list[str] = []
        for line in lines[index:]:
            value = line.lstrip()
            if value.startswith("#"):
                header.append(value[1:].lstrip())
            elif header and not value:
                header.append("")
            else:
                break
        return "\n".join(header) if header else None
    return None


def parse_spdx_header(header: str, path: str) -> list[str]:
    errors: list[str] = []
    tags: dict[str, list[str]] = {}
    for raw in header.splitlines():
        line = raw.strip().removeprefix("*").strip()
        if "SPDX-" not in line:
            continue
        match = TAG_RE.fullmatch(line)
        if not match:
            errors.append(f"{path}: malformed SPDX tag: {line}")
            continue
        name, value = match.groups()
        if name not in ALLOWED_SPDX_TAGS:
            errors.append(f"{path}: unsupported SPDX tag SPDX-{name}")
            continue
        tags.setdefault(name, []).append(value)
    if not tags.get("FileCopyrightText"):
        errors.append(f"{path}: missing SPDX-FileCopyrightText")
    licenses = tags.get("License-Identifier", [])
    if licenses != ["GPL-3.0-only"]:
        errors.append(f"{path}: exactly one SPDX-License-Identifier: GPL-3.0-only is required")
    return errors


def heading_signature(content: str) -> list[tuple[int, str | None]]:
    result: list[tuple[int, str | None]] = []
    fence, marker, length = False, None, 0
    for line in content.splitlines():
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if match:
            token = match.group(1)
            if not fence:
                fence, marker, length = True, token[0], len(token)
            elif token[0] == marker and len(token) >= length:
                fence = False
            continue
        if fence:
            continue
        match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            numbered = re.match(r"(\d+)\.", match.group(2))
            result.append((len(match.group(1)), numbered.group(1) if numbered else None))
    return result


def check_branch_metadata(revision: str, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    entries = tree_entries(revision, root)
    if "LICENSE" not in entries:
        errors.append("LICENSE: complete GPLv3 license text is required in the independent archives branch")
    else:
        license_data = git_output(["show", f"{revision}:LICENSE"], root)
        digest = hashlib.sha256(license_data).hexdigest()
        if digest != LICENSE_SHA256:
            errors.append(f"LICENSE: SHA-256 mismatch; expected {LICENSE_SHA256}, found {digest}")

    for path in sorted(entries):
        if path == "LICENSE" or path.startswith(f"{SNAPSHOT_ROOT}/"):
            continue
        header = leading_header(blob_text(revision, path, root), path)
        if header is None:
            errors.append(f"{path}: unsupported format or missing leading SPDX header")
            continue
        errors.extend(parse_spdx_header(header, path))

    for ru, en in HEADING_PAIRS:
        if ru not in entries or en not in entries:
            errors.append(f"{ru} and {en}: both language editions are required")
            continue
        if heading_signature(blob_text(revision, ru, root)) != heading_signature(blob_text(revision, en, root)):
            errors.append(f"{ru} and {en}: heading structure does not match")
    return errors


def parse_manifest(content: str, folder_name: str) -> tuple[dict[str, str] | None, list[str]]:
    errors: list[str] = []
    values: dict[str, str] = {}
    for number, line in enumerate(content.splitlines(), 1):
        if not line.strip():
            continue
        if ": " not in line:
            errors.append(f"{folder_name}/MANIFEST.txt:{number}: expected 'Key: value'")
            continue
        key, value = line.split(": ", 1)
        if key in values:
            errors.append(f"{folder_name}/MANIFEST.txt:{number}: duplicate key {key}")
        values[key] = value
    allowed_key_sets = (
        REQUIRED_MANIFEST_KEYS,
        REQUIRED_MANIFEST_KEYS | {"Source-Branch"},
    )
    if set(values) not in allowed_key_sets:
        missing = sorted(REQUIRED_MANIFEST_KEYS - set(values))
        extra = sorted(set(values) - (REQUIRED_MANIFEST_KEYS | {"Source-Branch"}))
        if missing:
            errors.append(f"{folder_name}/MANIFEST.txt: missing keys: {', '.join(missing)}")
        if extra:
            errors.append(f"{folder_name}/MANIFEST.txt: unknown keys: {', '.join(extra)}")
    if values.get("Snapshot") != folder_name:
        errors.append(f"{folder_name}/MANIFEST.txt: Snapshot must equal the directory name")
    if values.get("Source-Repository") != REPOSITORY:
        errors.append(f"{folder_name}/MANIFEST.txt: Source-Repository must be {REPOSITORY}")
    if values.get("Archive") != "source.tar.xz":
        errors.append(f"{folder_name}/MANIFEST.txt: Archive must be source.tar.xz")
    source_commit = values.get("Source-Commit", "")
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        errors.append(f"{folder_name}/MANIFEST.txt: Source-Commit must be a full 40-character commit SHA")
    try:
        created = datetime.fromisoformat(values.get("Created-UTC", "").replace("Z", "+00:00"))
        if created.tzinfo is None or created.utcoffset() != timezone.utc.utcoffset(created):
            raise ValueError("UTC timezone is required")
    except ValueError:
        errors.append(f"{folder_name}/MANIFEST.txt: Created-UTC must be an ISO 8601 timestamp with timezone")
        created = None
    date_match = re.fullmatch(
        r"snapshot-(\d{4}-\d{2}-\d{2})(?:-([a-z0-9]+(?:-[a-z0-9]+)*))?",
        folder_name,
    )
    if date_match:
        try:
            folder_date = date.fromisoformat(date_match.group(1))
            if created and created.date() != folder_date:
                errors.append(f"{folder_name}: directory date must match Created-UTC")
        except ValueError:
            errors.append(f"{folder_name}: invalid snapshot date")
    elif not re.fullmatch(r"v\d+\.\d+\.\d+", folder_name):
        errors.append(f"{folder_name}: use snapshot-YYYY-MM-DD or vMAJOR.MINOR.PATCH")
    try:
        file_count = int(values.get("File-Count", ""))
        if file_count < 1:
            raise ValueError("must be positive")
    except ValueError:
        errors.append(f"{folder_name}/MANIFEST.txt: File-Count must be a positive integer")
    source_ref = values.get("Source-Ref", "")
    is_main_ref = source_ref == "refs/heads/main"
    is_archive_pin = bool(re.fullmatch(
        r"refs/heads/archive-sources/[A-Za-z0-9][A-Za-z0-9._/-]*", source_ref
    ))
    is_tag_ref = bool(re.fullmatch(r"refs/tags/[A-Za-z0-9._/-]+", source_ref))
    if not (is_main_ref or is_archive_pin or is_tag_ref):
        errors.append(
            f"{folder_name}/MANIFEST.txt: Source-Ref must be refs/heads/main, "
            "refs/heads/archive-sources/<name>, or a full refs/tags/<name>"
        )
    source_branch = values.get("Source-Branch")
    if source_branch is not None:
        branch_parts = source_branch.split("/")
        if not source_branch or any(part in {"", ".", ".."} for part in branch_parts):
            errors.append(f"{folder_name}/MANIFEST.txt: Source-Branch must be a valid branch name")
        if not is_archive_pin:
            errors.append(f"{folder_name}/MANIFEST.txt: Source-Branch requires an archive-sources pin ref")
    return (values if not errors else None), errors


def safe_member_name(name: str) -> bool:
    if not name or name.startswith("/") or "\\" in name or "\0" in name:
        return False
    if posixpath.normpath(name) != name:
        return False
    parts = name.split("/")
    return all(part not in {"", ".", ".."} for part in parts)


def git_blob_oid(data: bytes, root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "hash-object", "--stdin"],
            input=data, check=True, capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"cannot calculate Git blob ID: {error}") from error
    return result.stdout.decode("ascii").strip()


def source_tree(revision: str, folder_name: str, root: Path) -> tuple[dict[str, tuple[str, str]], list[str]]:
    try:
        entries = tree_entries(revision, root)
    except RuntimeError as error:
        return {}, [f"{folder_name}: cannot inspect source commit {revision}: {error}"]
    result: dict[str, tuple[str, str]] = {}
    errors: list[str] = []
    for path, (mode, object_type, object_id) in entries.items():
        if object_type != "blob" or mode not in {"100644", "100755", "120000"}:
            errors.append(f"{folder_name}: unsupported Git entry in source tree: {path}")
            continue
        result[path] = (mode, object_id)
    return result, errors


def validate_archive_bytes(data: bytes, expected: dict[str, tuple[str, str]], folder_name: str, root: Path) -> list[str]:
    """Inspect a TAR/XZ stream without extracting files or retaining all headers."""
    errors: list[str] = []
    if len(data) > MAX_COMPRESSED_ARCHIVE_BYTES:
        return [f"{folder_name}/source.tar.xz: compressed archive exceeds the 256 MiB safety limit"]
    if len(expected) > MAX_ARCHIVE_ENTRIES:
        return [f"{folder_name}/source.tar.xz: source tree exceeds the 10,000-file safety limit"]

    actual_files: set[str] = set()
    seen_names: set[str] = set()
    total_size = 0
    entry_count = 0
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r|xz") as archive:
            for member in archive:
                entry_count += 1
                if entry_count > MAX_ARCHIVE_ENTRIES * 2:
                    errors.append(f"{folder_name}/source.tar.xz: archive contains too many entries")
                    break

                raw_name = member.name[:-1] if member.isdir() and member.name.endswith("/") else member.name
                if not safe_member_name(raw_name):
                    errors.append(f"{folder_name}/source.tar.xz: unsafe archive path: {member.name!r}")
                    continue
                if raw_name in seen_names:
                    errors.append(f"{folder_name}/source.tar.xz: duplicate archive path: {raw_name}")
                    continue
                seen_names.add(raw_name)

                if member.isdir():
                    continue
                if not (member.isfile() or member.issym()):
                    errors.append(f"{folder_name}/source.tar.xz: unsupported archive entry type: {member.name}")
                    continue

                if member.issym():
                    target = member.linkname
                    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(raw_name), target))
                    if not target or target.startswith("/") or "\\" in target or resolved == ".." or resolved.startswith("../"):
                        errors.append(f"{folder_name}/source.tar.xz: unsafe symbolic link: {raw_name} -> {target}")
                        continue
                    content = target.encode("utf-8", "surrogateescape")
                else:
                    if member.size < 0 or member.size > MAX_COMPRESSED_ARCHIVE_BYTES:
                        errors.append(f"{folder_name}/source.tar.xz: invalid or oversized member: {raw_name}")
                        continue
                    total_size += member.size
                    if total_size > MAX_UNCOMPRESSED_ARCHIVE_BYTES:
                        errors.append(f"{folder_name}/source.tar.xz: uncompressed data exceeds the 512 MiB safety limit")
                        break
                    stream = archive.extractfile(member)
                    if stream is None:
                        errors.append(f"{folder_name}/source.tar.xz: cannot read file: {raw_name}")
                        continue
                    content = stream.read()
                    if len(content) != member.size:
                        errors.append(f"{folder_name}/source.tar.xz: truncated file data: {raw_name}")
                        continue

                actual_files.add(raw_name)
                expected_entry = expected.get(raw_name)
                if expected_entry is None:
                    continue
                mode, expected_oid = expected_entry
                if mode == "120000":
                    if not member.issym():
                        errors.append(f"{folder_name}/source.tar.xz: {raw_name} must remain a symbolic link")
                        continue
                else:
                    if not member.isfile() or member.issym():
                        errors.append(f"{folder_name}/source.tar.xz: {raw_name} must be a regular file")
                        continue
                    executable = bool(member.mode & 0o111)
                    if executable != (mode == "100755"):
                        errors.append(f"{folder_name}/source.tar.xz: executable mode mismatch: {raw_name}")
                if git_blob_oid(content, root) != expected_oid:
                    errors.append(f"{folder_name}/source.tar.xz: content does not match source commit: {raw_name}")

    except (OSError, tarfile.TarError, EOFError, lzma.LZMAError) as error:
        errors.append(f"{folder_name}/source.tar.xz: invalid or unreadable XZ/TAR archive: {error}")

    for path in sorted(set(expected) - actual_files):
        errors.append(f"{folder_name}/source.tar.xz: missing source file: {path}")
    for path in sorted(actual_files - set(expected)):
        errors.append(f"{folder_name}/source.tar.xz: unexpected file: {path}")
    return errors

def checkout_ref(source_ref: str) -> str:
    """Map a manifest branch pin to the remote-tracking ref created by checkout."""
    prefix = "refs/heads/archive-sources/"
    if source_ref.startswith(prefix):
        return "refs/remotes/origin/" + source_ref.removeprefix("refs/heads/")
    return source_ref

def check_one_snapshot(folder_name: str, files: dict[str, str], root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    if set(files) != REQUIRED_SNAPSHOT_FILES:
        missing = sorted(REQUIRED_SNAPSHOT_FILES - set(files))
        extra = sorted(set(files) - REQUIRED_SNAPSHOT_FILES)
        if missing:
            errors.append(f"{folder_name}: missing required files: {', '.join(missing)}")
        if extra:
            errors.append(f"{folder_name}: unexpected files: {', '.join(extra)}")
        return errors

    try:
        manifest = git_output(["show", files["MANIFEST.txt"]], root).decode("utf-8")
    except (RuntimeError, UnicodeDecodeError) as error:
        errors.append(f"{folder_name}/MANIFEST.txt: cannot read manifest: {error}")
        return errors
    values, manifest_errors = parse_manifest(manifest, folder_name)
    errors.extend(manifest_errors)
    if values is None:
        return errors

    source_commit = values["Source-Commit"]
    if not git_succeeds(["cat-file", "-e", f"{source_commit}^{{commit}}"], root):
        errors.append(f"{folder_name}: Source-Commit is not present in the Git object database")
        return errors

    source_ref = values["Source-Ref"]
    if source_ref == "refs/heads/main":
        try:
            main_head = git_output(["rev-parse", "--verify", "refs/remotes/origin/main^{commit}"], root).decode("ascii").strip()
            if not git_succeeds(["merge-base", "--is-ancestor", source_commit, main_head], root):
                errors.append(f"{folder_name}: Source-Commit is not an ancestor of origin/main")
        except RuntimeError as error:
            errors.append(f"{folder_name}: cannot verify origin/main: {error}")
    else:
        try:
            pinned_commit = git_output(
                ["rev-parse", "--verify", f"{checkout_ref(source_ref)}^{{commit}}"], root
            ).decode("ascii").strip()
            if pinned_commit != source_commit:
                errors.append(f"{folder_name}: Source-Ref does not resolve to Source-Commit")
        except RuntimeError:
            errors.append(f"{folder_name}: Source-Ref does not resolve to a commit")

    try:
        file_count = int(values["File-Count"])
    except ValueError:
        return errors
    expected, tree_errors = source_tree(source_commit, folder_name, root)
    errors.extend(tree_errors)
    if file_count != len(expected):
        errors.append(f"{folder_name}/MANIFEST.txt: File-Count does not match the source tree ({len(expected)})")

    try:
        sums = git_output(["show", files["SHA256SUMS"]], root).decode("ascii")
    except (RuntimeError, UnicodeDecodeError) as error:
        errors.append(f"{folder_name}/SHA256SUMS: cannot read checksum file: {error}")
        return errors
    checksum_match = re.fullmatch(r"([0-9a-f]{64})  source\.tar\.xz\n?", sums)
    if not checksum_match:
        errors.append(f"{folder_name}/SHA256SUMS: expected exactly one SHA-256 entry for source.tar.xz")
        return errors
    archive_data = git_output(["show", files["source.tar.xz"]], root)
    actual_digest = hashlib.sha256(archive_data).hexdigest()
    if checksum_match.group(1) != actual_digest:
        errors.append(f"{folder_name}/SHA256SUMS: checksum mismatch for source.tar.xz")
    errors.extend(validate_archive_bytes(archive_data, expected, folder_name, root))
    return errors


def check_revision(revision: str, root: Path = ROOT) -> list[str]:
    errors = check_branch_metadata(revision, root)
    try:
        entries = tree_entries(revision, root)
    except RuntimeError as error:
        return errors + [f"cannot inspect archive branch revision {revision}: {error}"]
    snapshots: dict[str, dict[str, str]] = {}
    for path, (_mode, object_type, object_id) in entries.items():
        if not path.startswith(f"{SNAPSHOT_ROOT}/"):
            continue
        parts = path.split("/")
        if len(parts) != 3 or not parts[1] or object_type != "blob":
            errors.append(f"invalid snapshot layout: {path}")
            continue
        snapshots.setdefault(parts[1], {})[parts[2]] = f"{revision}:{path}"
    for name, files in sorted(snapshots.items()):
        errors.extend(check_one_snapshot(name, files, root))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate archive branch metadata and published snapshots.")
    parser.add_argument("revision", help="archive branch commit to validate")
    args = parser.parse_args()
    try:
        errors = check_revision(args.revision)
    except RuntimeError as error:
        print(f"Archive compliance check failed: {error}", file=sys.stderr)
        return 2
    if errors:
        print("Archive compliance check failed:")
        for error in errors:
            print(f" - {error}")
        return 1
    print("Archive branch licensing and all published snapshots passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
