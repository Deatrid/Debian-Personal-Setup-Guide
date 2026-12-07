#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Run lightweight consistency checks for the project's documentation."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "LICENSE",
    "README.md",
    "README.ru.md",
    "README.en.md",
    "PROJECT_PRINCIPLES.ru.md",
    "PROJECT_PRINCIPLES.en.md",
)
SPDX_LINES = (
    "SPDX-FileCopyrightText: 2026 Deatrid",
    "SPDX-License-Identifier: GPL-3.0-only",
)
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def read_text(relative_path: str) -> str | None:
    path = ROOT / relative_path
    if not path.is_file():
        fail(f"Required file is missing: {relative_path}")
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(f"File is not valid UTF-8: {relative_path}")
        return None


def heading_signature(content: str) -> list[tuple[int, str | None]]:
    signature: list[tuple[int, str | None]] = []
    in_fence = False

    for line in content.splitlines():
        if re.match(r"^\s{0,3}(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue

        heading_text = match.group(2)
        number_match = re.match(r"(\d+)\.", heading_text)
        number = number_match.group(1) if number_match else None
        signature.append((len(match.group(1)), number))

    return signature


def check_spdx(relative_path: str) -> None:
    content = read_text(relative_path)
    if content is None:
        return
    header = "\n".join(content.splitlines()[:8])
    for required_line in SPDX_LINES:
        if required_line not in header:
            fail(f"{relative_path}: missing SPDX header line: {required_line}")


def check_heading_spacing(relative_path: str, content: str) -> None:
    in_fence = False
    lines = content.splitlines()

    for index, line in enumerate(lines):
        if re.match(r"^\s{0,3}(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if in_fence or not re.match(r"^\s{0,3}#{1,6}\s+", line):
            continue
        if index > 0 and lines[index - 1].strip():
            fail(
                f"{relative_path}:{index + 1}: "
                "a blank line is required before a Markdown heading"
            )


def check_local_links(relative_path: str, content: str) -> None:
    link_pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")

    for target in link_pattern.findall(content):
        target = target.strip().strip("<>")
        if not target or target.startswith(("#", "https://", "http://", "mailto:")):
            continue

        path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path_part:
            continue

        resolved = (ROOT / relative_path).parent / path_part
        if not resolved.is_file():
            fail(f"{relative_path}: local link target does not exist: {target}")


def check_pair(russian_path: str, english_path: str) -> None:
    russian = read_text(russian_path)
    english = read_text(english_path)
    if russian is None or english is None:
        return

    if heading_signature(russian) != heading_signature(english):
        fail(
            f"{russian_path} and {english_path}: "
            "heading levels or numbered sections do not match"
        )


def main() -> int:
    contents: dict[str, str] = {}

    for relative_path in REQUIRED_FILES:
        content = read_text(relative_path)
        if content is not None:
            contents[relative_path] = content

    for relative_path in (
        "README.md",
        "README.ru.md",
        "README.en.md",
        "PROJECT_PRINCIPLES.ru.md",
        "PROJECT_PRINCIPLES.en.md",
    ):
        check_spdx(relative_path)

    for relative_path in (
        "scripts/check_docs.py",
        ".github/workflows/docs-checks.yml",
    ):
        check_spdx(relative_path)

    for relative_path in ROOT.rglob("*.md"):
        if ".git" in relative_path.parts:
            continue
        rel = relative_path.relative_to(ROOT).as_posix()
        content = contents.get(rel)
        if content is None:
            try:
                content = relative_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                fail(f"File is not valid UTF-8: {rel}")
                continue
        check_heading_spacing(rel, content)
        check_local_links(rel, content)

    check_pair("README.ru.md", "README.en.md")
    check_pair("PROJECT_PRINCIPLES.ru.md", "PROJECT_PRINCIPLES.en.md")

    license_text = contents.get("LICENSE", "")
    for marker in (
        "GNU GENERAL PUBLIC LICENSE",
        "Version 3, 29 June 2007",
        "END OF TERMS AND CONDITIONS",
        "How to Apply These Terms to Your New Programs",
    ):
        if marker not in license_text:
            fail(f"LICENSE: expected GNU GPL v3 marker is missing: {marker}")

    if ERRORS:
        print("Documentation checks failed:")
        for error in ERRORS:
            print(f" - {error}")
        return 1

    print("Documentation checks passed.")
    print(f"Validated {len(REQUIRED_FILES)} required files, bilingual pairs, SPDX headers,")
    print("Markdown heading spacing, local links, and GNU GPL v3 markers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
