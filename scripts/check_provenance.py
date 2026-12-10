#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Validate file provenance metadata and SHA-256 digests."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "PROVENANCE.toml"
POLICY = "SPDX_POLICY.toml"
PROJECT_LICENSE = "GPL-3.0-only"
LICENSE_TEXT_SOURCE = "https://www.gnu.org/licenses/gpl-3.0.txt"
SHA256_RE = re.compile(r"[0-9a-f]{64}")
TAG_RE = re.compile(r"SPDX-(FileCopyrightText|License-Identifier):\s*(\S(?:.*\S)?)")
HTML_EXTENSIONS = {".htm", ".html", ".md", ".svg", ".xml"}
HASH_EXTENSIONS = {
    ".bash", ".cfg", ".conf", ".desktop", ".env", ".ini",
    ".py", ".service", ".sh", ".toml", ".yaml", ".yml",
}
HASH_NAMES = {".editorconfig", ".gitattributes", ".gitignore", "Dockerfile", "Makefile"}

REMOTE_RESOURCE_RE = re.compile(r"(?:https?:)?//", re.I)
DATA_MEDIA_RE = re.compile(r"data:(?:image|audio|video)/", re.I)
MARKDOWN_REMOTE_IMAGE_RE = re.compile(
    r"!\[[^\]]*\]\(\s*<?(?:(?:https?:)?//|data:(?:image|audio|video)/)[^\s)>]+",
    re.I,
)
MARKDOWN_IMAGE_REFERENCE_RE = re.compile(
    r"!\[([^\]]*)\](?!\s*\()(?:(?:\s*)\[\s*([^\]]*)\s*\])?",
    re.I,
)
MARKDOWN_REFERENCE_DEFINITION_RE = re.compile(
    r"^[ \t]{0,3}\[([^\]]+)\]:\s*<?((?:https?:)?//[^\s>]+|data:(?:image|audio|video)/[^\s>]+)",
    re.I | re.M,
)
HTML_MEDIA_TAG_RE = re.compile(
    r"<\s*(?:img|image|video|audio|source|iframe|embed|object|picture|use|feimage|track)\b[^>]*>",
    re.I | re.S,
)
MEDIA_ATTRIBUTE_RE = re.compile(
    r"""\b(?:src|srcset|href|xlink:href|poster|data)\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+))""",
    re.I | re.S,
)
CSS_REMOTE_RESOURCE_RE = re.compile(
    r"""(?:url\(\s*['"]?\s*|@import\s+(?:url\(\s*)?['"]?\s*)(?:(?:https?:)?//|data:(?:image|audio|video)/)""",
    re.I,
)


def git_inventory(root: Path) -> list[str]:
    """Return tracked and non-ignored untracked repository files."""
    command = [
        "git", "-C", str(root), "ls-files", "--cached", "--others",
        "--exclude-standard", "-z",
    ]
    try:
        result = subprocess.run(command, check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"cannot inventory Git files: {error}") from error
    return sorted({
        item.decode(sys.getfilesystemencoding(), "surrogateescape")
        for item in result.stdout.split(b"\0") if item
    })


def leading_header(content: str, path: str) -> str | None:
    """Read only the initial comment that may contain SPDX metadata."""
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
            elif header and not value.strip():
                header.append("")
            else:
                break
        return "\n".join(header) if header else None
    return None


def spdx_metadata(path: str, root: Path) -> tuple[list[str], str | None, str | None]:
    """Return copyright notices and license from a file header or its sidecar."""
    source = root / path
    if path.endswith(".license"):
        metadata_text = source.read_text(encoding="utf-8")
    else:
        sidecar = root / f"{path}.license"
        if sidecar.is_file() and not sidecar.is_symlink():
            metadata_text = sidecar.read_text(encoding="utf-8")
        else:
            content = source.read_text(encoding="utf-8")
            header = leading_header(content, path)
            if header is None:
                raise ValueError(f"{path}: no supported SPDX header or .license sidecar")
            metadata_text = header

    copyrights: list[str] = []
    licenses: list[str] = []
    for raw in metadata_text.splitlines():
        line = raw.strip().removeprefix("*").strip()
        match = TAG_RE.fullmatch(line)
        if not match:
            continue
        name, value = match.groups()
        if name == "FileCopyrightText":
            copyrights.append(value)
        else:
            licenses.append(value)
    if not copyrights:
        raise ValueError(f"{path}: missing SPDX-FileCopyrightText")
    if len(licenses) != 1:
        raise ValueError(f"{path}: expected exactly one SPDX-License-Identifier")
    return sorted(copyrights), licenses[0], None


def safe_registry_path(value: object) -> bool:
    if not isinstance(value, str) or not value:
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and ".." not in path.parts
        and path.as_posix() == value
        and "\\" not in value
    )


def visible_document_content(content: str) -> str:
    """Remove comments, fenced examples, and inline code before media inspection."""
    content = re.sub(r"<!--.*?-->", "", content, flags=re.S)
    visible: list[str] = []
    in_fence = False
    fence_marker: str | None = None
    fence_length = 0
    backtick = chr(96)
    fence_pattern = r"^\s{0,3}(" + backtick + r"{3,}|~{3,})"
    for line in content.splitlines():
        match = re.match(fence_pattern, line)
        if match:
            token = match.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = token[0]
                fence_length = len(token)
            elif token[0] == fence_marker and len(token) >= fence_length:
                in_fence = False
                fence_marker = None
                fence_length = 0
            visible.append("")
            continue
        visible.append("" if in_fence else line)
    content = "\n".join(visible)
    inline_code_pattern = r"(?<!" + backtick + r")" + backtick + r"+[^\n]*?" + backtick + r"+(?!"+ backtick + r")"
    return re.sub(inline_code_pattern, "", content)


def check_remote_embeds(paths: list[str], root: Path) -> list[str]:
    """Reject remote or inline data-URI media so assets remain local and auditable."""
    errors: list[str] = []
    document_extensions = {".md", ".html", ".htm", ".svg", ".xml", ".css", ".scss"}
    for path in paths:
        if Path(path).suffix.lower() not in document_extensions:
            continue
        try:
            content = (root / path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        content = visible_document_content(content)

        remote_markdown_image = bool(MARKDOWN_REMOTE_IMAGE_RE.search(content))
        if not remote_markdown_image:
            definitions = {
                " ".join(match.group(1).casefold().split()): match.group(2)
                for match in MARKDOWN_REFERENCE_DEFINITION_RE.finditer(content)
            }
            for match in MARKDOWN_IMAGE_REFERENCE_RE.finditer(content):
                label = match.group(2) or match.group(1)
                target = definitions.get(" ".join(label.casefold().split()), "")
                if REMOTE_RESOURCE_RE.search(target) or DATA_MEDIA_RE.search(target):
                    remote_markdown_image = True
                    break
        if remote_markdown_image:
            errors.append(
                f"{path}: remote or inline Markdown images are not permitted; add a locally stored, attributed asset"
            )

        remote_html_media = False
        for tag in HTML_MEDIA_TAG_RE.findall(content):
            for attribute in MEDIA_ATTRIBUTE_RE.finditer(tag):
                value = next((item for item in attribute.groups()[1:] if item is not None), "")
                if REMOTE_RESOURCE_RE.search(value) or DATA_MEDIA_RE.search(value):
                    remote_html_media = True
                    break
            if remote_html_media:
                break
        if remote_html_media:
            errors.append(
                f"{path}: remote or inline embedded media is not permitted; add a locally stored, attributed asset"
            )

        if CSS_REMOTE_RESOURCE_RE.search(content):
            errors.append(
                f"{path}: remote or inline CSS media resources are not permitted; add a locally stored, attributed asset"
            )
    return errors


def validate(root: Path = ROOT) -> list[str]:
    """Return all provenance and content-integrity violations."""
    errors: list[str] = []
    registry_path = root / REGISTRY
    policy_path = root / POLICY
    if not registry_path.is_file() or registry_path.is_symlink():
        return [f"{REGISTRY}: required regular file is missing"]
    if not policy_path.is_file() or policy_path.is_symlink():
        return [f"{POLICY}: required regular file is missing"]

    try:
        paths = git_inventory(root)
    except RuntimeError as error:
        return [str(error)]
    if REGISTRY not in paths:
        errors.append(f"{REGISTRY}: registry must be present in Git inventory")
    errors.extend(check_remote_embeds(paths, root))

    try:
        registry = tomllib.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        return [f"{REGISTRY}: cannot parse registry: {error}"]

    required_root_keys = {
        "version", "algorithm", "coverage", "self_integrity", "files",
    }
    if set(registry) != required_root_keys:
        errors.append(f"{REGISTRY}: root keys must be exactly {sorted(required_root_keys)}")
    if registry.get("version") != 1 or type(registry.get("version")) is not int:
        errors.append(f"{REGISTRY}: version must be integer 1")
    if registry.get("algorithm") != "SHA-256":
        errors.append(f"{REGISTRY}: algorithm must be SHA-256")
    if registry.get("coverage") != "all Git-inventoried files except PROVENANCE.toml":
        errors.append(f"{REGISTRY}: coverage declaration is incorrect")
    if registry.get("self_integrity") != "PROVENANCE.toml is anchored by its Git blob and containing commit; recursive self-hashing is excluded.":
        errors.append(f"{REGISTRY}: self_integrity declaration is incorrect")

    try:
        policy = tomllib.loads(policy_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        return errors + [f"{POLICY}: cannot parse policy: {error}"]
    if policy.get("project_license") != PROJECT_LICENSE:
        errors.append(f"{POLICY}: project_license must be {PROJECT_LICENSE}")
    policy_files = policy.get("files", {})
    if not isinstance(policy_files, dict):
        return errors + [f"{POLICY}: files must be a TOML table"]

    records = registry.get("files")
    if not isinstance(records, list):
        return errors + [f"{REGISTRY}: files must be an array of tables"]

    expected_paths = set(paths) - {REGISTRY}
    records_by_path: dict[str, dict] = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"{REGISTRY}: files[{index}] must be a table")
            continue
        allowed_keys = {"path", "classification", "copyright", "license", "origin", "sha256", "source"}
        if set(record) - allowed_keys:
            errors.append(f"{REGISTRY}: files[{index}] has unsupported fields")
        path = record.get("path")
        if not safe_registry_path(path):
            errors.append(f"{REGISTRY}: files[{index}] has an unsafe or invalid path")
            continue
        if path in records_by_path:
            errors.append(f"{REGISTRY}: duplicate path entry: {path}")
            continue
        records_by_path[path] = record

    listed_paths = set(records_by_path)
    for missing in sorted(expected_paths - listed_paths):
        errors.append(f"{REGISTRY}: missing provenance entry for {missing}")
    for extra in sorted(listed_paths - expected_paths):
        errors.append(f"{REGISTRY}: entry references a file outside Git inventory: {extra}")

    if [r.get("path") for r in records if isinstance(r, dict)] != sorted(
        r.get("path") for r in records if isinstance(r, dict) and isinstance(r.get("path"), str)
    ):
        errors.append(f"{REGISTRY}: file entries must be sorted by path")

    for path in sorted(expected_paths & listed_paths):
        record = records_by_path[path]
        source = root / path
        if not source.is_file() or source.is_symlink():
            errors.append(f"{path}: provenance applies only to regular, non-symlink files")
            continue

        digest = record.get("sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            errors.append(f"{path}: sha256 must be 64 lowercase hexadecimal characters")
        else:
            actual = hashlib.sha256(source.read_bytes()).hexdigest()
            if actual != digest:
                errors.append(f"{path}: SHA-256 mismatch; expected {digest}, found {actual}")

        classification = record.get("classification")
        copyright_text = record.get("copyright")
        license_id = record.get("license")
        origin = record.get("origin")
        if not isinstance(copyright_text, list) or not copyright_text or any(
            not isinstance(item, str) or not item.strip() for item in copyright_text
        ):
            errors.append(f"{path}: copyright must be a non-empty array of notices")
            continue
        if not isinstance(license_id, str) or not license_id.strip():
            errors.append(f"{path}: license must be a non-empty SPDX expression")
            continue

        policy_entry = policy_files.get(path)
        expected_class = (
            policy_entry.get("classification")
            if isinstance(policy_entry, dict) else "project-original"
        )
        if classification != expected_class:
            errors.append(f"{path}: classification must be {expected_class!r}, found {classification!r}")
            continue

        if classification == "license-text":
            if path != "LICENSE":
                errors.append(f"{path}: only root LICENSE may use license-text classification")
                continue
            if origin != "official-license-text" or record.get("source") != LICENSE_TEXT_SOURCE:
                errors.append(f"{path}: LICENSE origin and official source must be recorded")
            if license_id != "GPL-3.0-only":
                errors.append(f"{path}: LICENSE record must identify GPL-3.0-only text")
            if copyright_text != ["2007 Free Software Foundation, Inc."]:
                errors.append(f"{path}: LICENSE copyright notice must identify the Free Software Foundation")
            continue

        try:
            actual_copyright, actual_license, _ = spdx_metadata(path, root)
        except (OSError, UnicodeDecodeError, ValueError) as error:
            errors.append(str(error))
            continue

        if sorted(copyright_text) != actual_copyright:
            errors.append(f"{path}: provenance copyright does not match SPDX metadata")
        if license_id != actual_license:
            errors.append(f"{path}: provenance license does not match SPDX metadata")

        if classification == "third-party":
            if not isinstance(policy_entry, dict):
                errors.append(f"{path}: third-party file must have a SPDX_POLICY.toml entry")
                continue
            if origin != "external-source" or record.get("source") != policy_entry.get("source"):
                errors.append(f"{path}: third-party origin/source does not match SPDX_POLICY.toml")
            if license_id != policy_entry.get("license"):
                errors.append(f"{path}: third-party license does not match SPDX_POLICY.toml")
            if sorted(copyright_text) != sorted(policy_entry.get("copyright", [])):
                errors.append(f"{path}: third-party copyright does not match SPDX_POLICY.toml")
        else:
            if classification != "project-original":
                errors.append(f"{path}: unsupported classification {classification!r}")
            if origin != "created-for-project":
                errors.append(f"{path}: project-original origin must be created-for-project")
            if record.get("source") is not None:
                errors.append(f"{path}: project-original records must not claim an external source")
            if license_id != PROJECT_LICENSE:
                errors.append(f"{path}: project-original license must be {PROJECT_LICENSE}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Provenance validation failed:")
        for error in errors:
            print(f" - {error}")
        return 1
    print("Provenance validation passed: every Git-inventoried file has matching metadata and SHA-256.")
    print("PROVENANCE.toml self-integrity is anchored by its Git blob and containing commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
