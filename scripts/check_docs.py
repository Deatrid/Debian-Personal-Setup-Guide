#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Validate repository documentation and per-file SPDX metadata."""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
POLICY = "SPDX_POLICY.toml"
PROJECT_LICENSE = "GPL-3.0-only"
LICENSE_SHA256 = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"
GUIDE_PAGE_STEMS = (
    "01-APT-SOURCES",
    "02-SSD-NVME-EXT4",
    "03-AMD-GPU-KERNEL-MESA-BACKPORTS",
    "04-INTEL-ARC-GPU",
    "05-NVIDIA-GPU",
    "06-MULTIMEDIA",
    "07-FLATPAK",
    "08-OPENJDK",
    "09-PC-MONITORING",
)
REQUIRED_GUIDE_DOCUMENTS = {
    f"{stem}.{language}.md"
    for stem in GUIDE_PAGE_STEMS
    for language in ("ru", "en")
} | {
    "GUIDE_VERIFICATION_STATUS.ru.md",
    "GUIDE_VERIFICATION_STATUS.en.md",
}
REQUIRED = {
    "LICENSE", "README.md", "README.en.md",
    "PROJECT_PRINCIPLES.ru.md", "PROJECT_PRINCIPLES.en.md",
    "SPDX_POLICY.ru.md", "SPDX_POLICY.en.md",
    "CI_TRUST_MODEL.ru.md", "CI_TRUST_MODEL.en.md",
    "QUALITY_ASSURANCE.ru.md", "QUALITY_ASSURANCE.en.md", POLICY,
    "PROVENANCE.toml", "scripts/check_provenance.py", "scripts/update_provenance.py",
    "tests/test_provenance.py",
} | REQUIRED_GUIDE_DOCUMENTS
HASH_EXT = {".bash", ".cfg", ".conf", ".desktop", ".env", ".ini", ".py", ".service", ".sh", ".toml", ".yaml", ".yml"}
HTML_EXT = {".htm", ".html", ".md", ".svg", ".xml"}
C_EXT = {".c", ".cc", ".cpp", ".go", ".h", ".hpp", ".java", ".js", ".jsx", ".php", ".rs", ".scss", ".ts", ".tsx"}
CSS_EXT = {".css"}
HASH_NAMES = {".editorconfig", ".gitattributes", ".gitignore", "Dockerfile", "Makefile"}
TAG_RE = re.compile(r"SPDX-([A-Za-z][A-Za-z0-9-]*):\s*(\S(?:.*\S)?)")
ALLOWED_TAGS = {"FileCopyrightText", "License-Identifier", "FileContributor", "FileComment", "FileNotice"}
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def check_required_files(paths: list[str]) -> None:
    """Require the complete bilingual guide and its project policies."""
    for path in sorted(REQUIRED - set(paths)):
        fail(f"required file missing from Git inventory: {path}")


def safe_path(root: Path, path: str) -> Path | None:
    """Resolve a repository-relative path without following symbolic links."""
    relative = PurePosixPath(path)
    if relative.is_absolute() or "\\" in path:
        fail(f"{path}: path is not a safe repository-relative path")
        return None

    candidate = root.joinpath(*relative.parts)
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            fail(f"{path}: symbolic links are not permitted in validated paths")
            return None

    try:
        candidate.resolve(strict=False).relative_to(root.resolve())
    except (OSError, ValueError):
        fail(f"{path}: path escapes the repository or cannot be resolved safely")
        return None
    return candidate


def read(path: str, root: Path | None = None) -> str | None:
    root = ROOT if root is None else root
    source = safe_path(root, path)
    if source is None:
        return None
    try:
        return source.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(f"{path}: not UTF-8 text; use a matching .license sidecar")
    except OSError as error:
        fail(f"{path}: cannot read file: {error}")
    return None


def inventory(root: Path | None = None) -> list[str]:
    root = ROOT if root is None else root
    cmd = ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"cannot inventory Git files: {error}") from error
    return sorted({part.decode(sys.getfilesystemencoding(), "surrogateescape")
                   for part in result.stdout.split(b"\0") if part})


def style(path: str) -> str | None:
    item = Path(path)
    if item.name in HASH_NAMES or item.suffix.lower() in HASH_EXT:
        return "hash"
    if item.suffix.lower() in HTML_EXT:
        return "html"
    if item.suffix.lower() in CSS_EXT:
        return "css"
    if item.suffix.lower() in C_EXT:
        return "c"
    return None


def leading_header(content: str, kind: str) -> str | None:
    content = content.removeprefix("\ufeff")
    if kind == "html":
        match = re.match(r"\A\s*<!--(.*?)-->", content, re.S)
        return match.group(1) if match else None
    if kind in {"c", "css"}:
        match = re.match(r"\A\s*/\*(.*?)\*/", content, re.S)
        if match:
            return match.group(1)
        if kind == "css":
            return None
        start = []
        for line in content.splitlines():
            value = line.lstrip()
            if value.startswith("//"):
                start.append(value[2:].lstrip())
            elif start and not value:
                start.append("")
            else:
                break
        return "\n".join(start) if start else None
    if kind == "hash":
        lines, start, index = content.splitlines(), [], 0
        if lines and lines[0].startswith("#!"):
            index = 1
        for line in lines[index:]:
            value = line.lstrip()
            if value.startswith("#"):
                start.append(value[1:].lstrip())
            elif start and not value:
                start.append("")
            else:
                break
        return "\n".join(start) if start else None
    return None


def parse_tags(header: str, path: str) -> dict[str, list[str]]:
    tags: dict[str, list[str]] = {}
    for raw in header.splitlines():
        line = raw.strip().removeprefix("*").strip()
        if "SPDX-" not in line:
            continue
        match = TAG_RE.fullmatch(line)
        if not match:
            fail(f"{path}: malformed SPDX tag: {line}")
            continue
        name, value = match.groups()
        if name not in ALLOWED_TAGS:
            fail(f"{path}: unsupported SPDX tag SPDX-{name}")
            continue
        tags.setdefault(name, []).append(value)
    if not tags.get("FileCopyrightText"):
        fail(f"{path}: missing SPDX-FileCopyrightText")
    if len(tags.get("License-Identifier", [])) != 1:
        fail(f"{path}: exactly one SPDX-License-Identifier is required")
    return tags


def validate_expression(expression: str, path: str) -> None:
    try:
        from license_expression import get_spdx_licensing
        get_spdx_licensing().parse(expression, validate=True, strict=True)
    except ImportError:
        fail(f"{path}: install pinned SPDX parser dependencies from requirements-doc-checks.txt")
    except Exception as error:
        fail(f"{path}: invalid SPDX License Expression {expression!r}: {error}")


def check_tags(tags: dict[str, list[str]], path: str, third_party: dict | None = None) -> None:
    licenses = tags.get("License-Identifier", [])
    if len(licenses) != 1:
        return
    expression = licenses[0]
    expected = third_party["license"] if third_party else PROJECT_LICENSE
    if expression != expected:
        fail(f"{path}: expected SPDX license {expected!r}, found {expression!r}")
    validate_expression(expression, path)
    if third_party and sorted(tags.get("FileCopyrightText", [])) != sorted(third_party["copyright"]):
        fail(f"{path}: SPDX-FileCopyrightText does not match registered third-party notices")


def load_policy(paths: set[str], root: Path | None = None) -> dict[str, dict]:
    raw = read(POLICY, root)
    if raw is None:
        return {}
    try:
        data = tomllib.loads(raw)
    except tomllib.TOMLDecodeError as error:
        fail(f"{POLICY}: invalid TOML: {error}")
        return {}
    if set(data) - {"version", "project_license", "files"}:
        fail(f"{POLICY}: unsupported root keys")
    version = data.get("version")
    if type(version) is not int or version != 1:
        fail(f"{POLICY}: version must be the integer 1")
    if data.get("project_license") != PROJECT_LICENSE:
        fail(f"{POLICY}: project_license must be exactly {PROJECT_LICENSE}")
    entries = data.get("files", {})
    if not isinstance(entries, dict):
        fail(f"{POLICY}: files must be a TOML table")
        return {}
    result: dict[str, dict] = {}
    for path, entry in entries.items():
        item = Path(path)
        if item.is_absolute() or ".." in item.parts or item.as_posix() != path or "\\" in path:
            fail(f"{POLICY}: non-normalized path: {path}")
            continue
        if path.endswith(".license"):
            fail(f"{POLICY}: sidecar metadata files must not have registry entries: {path}")
            continue
        if path not in paths or not isinstance(entry, dict):
            fail(f"{POLICY}: registered path missing from inventory or invalid entry: {path}")
            continue
        kind, reason = entry.get("classification"), entry.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            fail(f"{POLICY}: {path} requires a reason")
            continue
        if kind == "license-text":
            if path != "LICENSE" or set(entry) != {"classification", "reason"}:
                fail(f"{POLICY}: only root LICENSE may use license-text classification")
                continue
            result[path] = entry
            continue
        if kind != "third-party" or set(entry) != {"classification", "reason", "source", "license", "copyright"}:
            fail(f"{POLICY}: invalid third-party entry for {path}")
            continue
        source = urlsplit(entry["source"]) if isinstance(entry["source"], str) else None
        notices = entry["copyright"]
        if not source or source.scheme != "https" or not source.netloc:
            fail(f"{POLICY}: {path} requires an HTTPS source")
            continue
        if not isinstance(entry["license"], str) or not entry["license"].strip():
            fail(f"{POLICY}: {path} requires a license expression")
            continue
        if not isinstance(notices, list) or not notices or any(not isinstance(n, str) or not n.strip() for n in notices):
            fail(f"{POLICY}: {path} requires non-empty copyright notices")
            continue
        validate_expression(entry["license"], f"{POLICY}:{path}")
        result[path] = entry
    if result.get("LICENSE", {}).get("classification") != "license-text":
        fail(f"{POLICY}: root LICENSE requires an explicit license-text entry")
    return result


def check_spdx(paths: list[str], root: Path | None = None) -> None:
    root = ROOT if root is None else root
    known = set(paths)
    policy = load_policy(known, root)
    sidecars: dict[str, str] = {}
    for path in paths:
        if not path.endswith(".license"):
            continue
        target = path[:-8]
        if target.endswith(".license"):
            fail(f"{path}: nested .license sidecars are not supported")
        elif not target or target not in known:
            fail(f"{path}: orphan .license sidecar")
        else:
            sidecars[target] = path

    for path in paths:
        if path.endswith(".license"):
            continue
        entry = policy.get(path)
        classification = entry.get("classification", "project") if entry else "project"
        if classification == "license-text":
            source = root / path
            if not source.is_file() or source.is_symlink():
                fail(f"{path}: license-text exception must be a regular, non-symlink file")
                continue
            if path in sidecars:
                fail(f"{path}: license-text exception must not have a sidecar")
            continue
        source = root / path
        if not source.is_file() or source.is_symlink():
            fail(f"{path}: not a regular file")
            continue
        sidecar = sidecars.get(path)
        kind = style(path)
        tags = None
        if kind:
            try:
                content = source.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                content = None
            if content is not None:
                header = leading_header(content, kind)
                if header is not None:
                    if sidecar:
                        fail(f"{path}: both inline metadata and sidecar are present")
                    else:
                        tags = parse_tags(header, path)
        if tags is None:
            if not sidecar:
                message = f"unsupported format; add {path}.license" if kind is None else "missing leading SPDX header or sidecar"
                fail(f"{path}: {message}")
                continue
            sidecar_source = root / sidecar
            if not sidecar_source.is_file() or sidecar_source.is_symlink():
                fail(f"{sidecar}: sidecar must be a regular, non-symlink file")
                continue
            metadata = read(sidecar, root)
            if metadata is None:
                continue
            tags = parse_tags(metadata, sidecar)
            metadata_path = sidecar
        else:
            metadata_path = path
        if classification == "third-party":
            if not entry or not entry.get("source"):
                fail(f"{path}: incomplete third-party registry entry")
                continue
            check_tags(tags, metadata_path, entry)
        else:
            check_tags(tags, metadata_path)


def markdown_without_fences(content: str) -> str:
    """Remove comments and fenced examples before inspecting Markdown structure."""
    content = re.sub(
        r"<!--.*?-->",
        lambda match: "\n" * match.group(0).count("\n"),
        content,
        flags=re.S,
    )
    visible: list[str] = []
    in_fence, marker, length = False, None, 0
    fence_pattern = r"^\s{0,3}(" + chr(96) + r"{3,}|~{3,})"
    for line in content.splitlines():
        match = re.match(fence_pattern, line)
        if match:
            token = match.group(1)
            if not in_fence:
                in_fence, marker, length = True, token[0], len(token)
            elif token[0] == marker and len(token) >= length:
                in_fence = False
            visible.append("")
            continue
        visible.append("" if in_fence else line)
    return "\n".join(visible)


def heading_signature(content: str) -> list[tuple[int, str | None]]:
    result: list[tuple[int, str | None]] = []
    for line in markdown_without_fences(content).splitlines():
        match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            number = re.match(r"(\d+)\.", match.group(2))
            result.append((len(match.group(1)), number.group(1) if number else None))
    return result


def discover_localization_pairs(paths: list[str]) -> list[tuple[str, str]]:
    """Discover every .ru.md/.en.md pair and reject incomplete translations."""
    known = set(paths)
    stems: set[str] = set()
    for path in known:
        # The two root README files are checked as landing pages below,
        # not as an ordinary .ru.md/.en.md document pair.
        if PurePosixPath(path).name.casefold().startswith("readme."):
            continue
        if path.endswith(".ru.md"):
            stems.add(path[:-len(".ru.md")])
        elif path.endswith(".en.md"):
            stems.add(path[:-len(".en.md")])

    pairs: list[tuple[str, str]] = []
    for stem in sorted(stems):
        russian, english = f"{stem}.ru.md", f"{stem}.en.md"
        if russian not in known or english not in known:
            fail(f"{russian} and {english}: localization pair is incomplete")
            continue
        pairs.append((russian, english))
    return pairs


def check_readme_language_routing(paths: list[str], root: Path) -> None:
    """Keep the GitHub landing pages separate and index each locale's documents."""
    known = set(paths)
    canonical_readmes = {"README.md", "README.en.md"}
    legacy_readmes = sorted(
        path for path in known
        if PurePosixPath(path).name.casefold() == "readme.ru.md"
    )

    if not known.intersection(canonical_readmes | {"README.ru.md"}):
        return

    for legacy in legacy_readmes:
        fail(f"{legacy}: use README.md as the Russian landing page; README.ru.md is obsolete")

    for missing in sorted(canonical_readmes - known):
        fail(f"required localized landing page is missing: {missing}")

    localized_documents = {
        path for path in known
        if not PurePosixPath(path).name.casefold().startswith("readme.")
        and (path.endswith(".ru.md") or path.endswith(".en.md"))
    }

    for readme, is_english in (
        ("README.md", False),
        ("README.en.md", True),
    ):
        if readme not in known:
            continue
        content = read(readme, root)
        if content is None:
            continue

        visible = markdown_without_fences(content)
        raw_targets = re.findall(r"\]\(([^)]+)\)", visible)
        raw_targets.extend(
            re.findall(r"""\bhref\s*=\s*["']([^"']+)["']""", visible, flags=re.I)
        )
        targets: set[str] = set()

        for raw_target in raw_targets:
            target = raw_target.strip().strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme in {"http", "https", "mailto"}:
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue

            relative_target = (
                PurePosixPath(readme).parent / PurePosixPath(unquote(parsed.path))
            ).as_posix()
            candidate = safe_path(root, relative_target)
            if candidate is None:
                continue
            try:
                normalized = candidate.resolve(strict=False).relative_to(
                    root.resolve()
                ).as_posix()
            except (OSError, ValueError):
                continue

            if not candidate.is_file():
                fail(f"{readme}: local link target does not exist as a file: {target}")
                continue

            targets.add(normalized)
            if is_english and normalized.endswith(".ru.md"):
                fail(f"{readme}: English (US) landing page must not link to Russian documents: {normalized}")
            elif not is_english and normalized.endswith(".en.md") and normalized != "README.en.md":
                fail(f"{readme}: Russian landing page must not link to English documents: {normalized}")

        for language_page in sorted(canonical_readmes):
            if language_page not in targets:
                fail(f"{readme}: language switch must link to {language_page}")

        expected_suffix = ".en.md" if is_english else ".ru.md"
        missing_documents = sorted(
            path for path in localized_documents
            if path.endswith(expected_suffix) and path not in targets
        )
        for missing in missing_documents:
            fail(f"{readme}: localized document is not listed on its language page: {missing}")


def check_document_language_routing(paths: list[str], root: Path) -> None:
    """Allow cross-language links only as a labelled switch to the same document."""
    known = set(paths)
    root_resolved = root.resolve()

    for path in sorted(known):
        if not (path.endswith(".ru.md") or path.endswith(".en.md")):
            continue
        if Path(path).name.casefold().startswith("readme"):
            # README files are indexes and intentionally link to both editions.
            continue

        is_english = path.endswith(".en.md")
        paired_document = (
            path[:-len(".en.md")] + ".ru.md"
            if is_english
            else path[:-len(".ru.md")] + ".en.md"
        )
        content = read(path, root)
        if content is None:
            continue

        visible = markdown_without_fences(content)
        switch_labels = (
            ("russian original", "russian edition", "russian version",
             "русский оригинал", "русская редакция", "русская версия")
            if is_english
            else ("english translation", "english edition", "english version",
                  "английский перевод", "английская редакция", "английская версия")
        )

        for line_number, line in enumerate(visible.splitlines(), start=1):
            for match in re.finditer(r"\]\(([^)]+)\)", line):
                raw_target = match.group(1).strip().strip("<>")
                parsed = urlsplit(raw_target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue

                candidate = (root / path).parent / unquote(parsed.path)
                try:
                    normalized = candidate.resolve(strict=False).relative_to(
                        root_resolved
                    ).as_posix()
                except (OSError, ValueError):
                    # The general Markdown link checker reports escaping paths.
                    continue

                crosses_language = (
                    normalized.endswith(".en.md")
                    if not is_english
                    else normalized.endswith(".ru.md")
                )
                if not crosses_language:
                    continue

                label_start = line.rfind("[", 0, match.start())
                line_prefix = line[
                    :label_start if label_start >= 0 else match.start()
                ].casefold()
                is_explicit_switch = (
                    normalized == paired_document
                    and any(label in line_prefix for label in switch_labels)
                )
                if not is_explicit_switch:
                    edition = "Russian" if is_english else "English"
                    fail(
                        f"{path}:{line_number}: cross-language link to the {edition} "
                        "edition is allowed only as a labelled switch to the paired document"
                    )


def check_markdown(paths: list[str], root: Path | None = None) -> None:
    root = ROOT if root is None else root

    for path in paths:
        if Path(path).suffix.lower() != ".md":
            continue
        content = read(path, root)
        if content is None:
            continue

        visible = markdown_without_fences(content)
        lines = visible.splitlines()
        for index, line in enumerate(lines):
            if not re.match(r"^\s{0,3}#{1,6}\s+", line):
                continue
            if index and lines[index - 1].strip():
                fail(f"{path}:{index + 1}: blank line required before Markdown heading")

        for raw_target in re.findall(r"\]\(([^)]+)\)", visible):
            target = raw_target.strip().strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme in {"http", "https", "mailto"}:
                continue
            if parsed.scheme or parsed.netloc:
                fail(f"{path}: unsupported or protocol-relative link target: {target}")
                continue
            if not parsed.path:
                continue

            relative_target = (
                PurePosixPath(path).parent / PurePosixPath(unquote(parsed.path))
            ).as_posix()
            candidate = safe_path(root, relative_target)
            if candidate is None:
                continue
            if not candidate.is_file():
                fail(f"{path}: local link target does not exist as a file: {target}")

    pairs = discover_localization_pairs(paths)
    check_readme_language_routing(paths, root)
    check_document_language_routing(paths, root)
    for russian, english in pairs:
        left, right = read(russian, root), read(english, root)
        if left is not None and right is not None:
            if heading_signature(left) != heading_signature(right):
                fail(f"{russian} and {english}: heading structure does not match")


def check_license_text(root: Path | None = None) -> None:
    root = ROOT if root is None else root
    path = root / "LICENSE"
    if not path.is_file() or path.is_symlink():
        fail("LICENSE: must be a regular, non-symlink file")
        return
    try:
        content = path.read_bytes()
    except OSError as error:
        fail(f"LICENSE: cannot read file: {error}")
        return
    digest = hashlib.sha256(content).hexdigest()
    if digest != LICENSE_SHA256:
        fail(f"LICENSE: SHA-256 mismatch; expected {LICENSE_SHA256}, found {digest}")
        return
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        fail("LICENSE: expected UTF-8 text")
        return
    for marker in ("GNU GENERAL PUBLIC LICENSE", "Version 3, 29 June 2007", "END OF TERMS AND CONDITIONS", "How to Apply These Terms to Your New Programs"):
        if marker not in text:
            fail(f"LICENSE: missing expected GPL v3 marker: {marker}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate project documentation and SPDX metadata.")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="repository tree to validate (defaults to the validator's own checkout)")
    args = parser.parse_args()
    ERRORS.clear()
    root = args.root.resolve()
    if not root.is_dir():
        print(f"Documentation checks failed: repository path does not exist: {root}", file=sys.stderr)
        return 2
    if sys.version_info < (3, 11):
        print("Documentation checks require Python 3.11 or newer.", file=sys.stderr)
        return 2
    try:
        paths = inventory(root)
    except RuntimeError as error:
        print(f"Documentation checks failed: {error}", file=sys.stderr)
        return 2
    check_required_files(paths)
    check_spdx(paths, root)
    check_markdown(paths, root)
    check_license_text(root)
    if ERRORS:
        print("Documentation checks failed:")
        for error in ERRORS:
            print(f" - {error}")
        return 1
    print(f"Documentation and SPDX checks passed for {len(paths)} Git files.")
    print("Root LICENSE matches the pinned SHA-256 digest.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
