#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Tests for SPDX header parsing, Git inventory, and file classification."""
from __future__ import annotations

import hashlib
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_docs  # noqa: E402


class HeaderTests(unittest.TestCase):
    def setUp(self) -> None:
        check_docs.ERRORS.clear()

    def test_html_header_and_tags(self) -> None:
        text = "<!--\nSPDX-FileCopyrightText: 2026 Deatrid\nSPDX-License-Identifier: GPL-3.0-only\n-->\n"
        header = check_docs.leading_header(text, "html")
        self.assertIsNotNone(header)
        tags = check_docs.parse_tags(header or "", "a.md")
        self.assertEqual(tags["License-Identifier"], ["GPL-3.0-only"])

    def test_css_requires_block_comment_header(self) -> None:
        self.assertIsNone(check_docs.leading_header(
            "// SPDX-FileCopyrightText: 2026 Deatrid\n"
            "// SPDX-License-Identifier: GPL-3.0-only\n", "css"))
        self.assertIsNotNone(check_docs.leading_header(
            "/*\nSPDX-FileCopyrightText: 2026 Deatrid\n"
            "SPDX-License-Identifier: GPL-3.0-only\n*/\n", "css"))

    def test_shebang_before_hash_header(self) -> None:
        text = "#!/usr/bin/env python3\n# SPDX-FileCopyrightText: 2026 Deatrid\n# SPDX-License-Identifier: GPL-3.0-only\nprint('ok')\n"
        header = check_docs.leading_header(text, "hash")
        self.assertIsNotNone(header)
        self.assertEqual(check_docs.parse_tags(header or "", "a.py")["License-Identifier"], ["GPL-3.0-only"])

    def test_header_after_code_is_not_accepted(self) -> None:
        self.assertIsNone(check_docs.leading_header("print('x')\n# SPDX-License-Identifier: MIT\n", "hash"))

    def test_missing_and_duplicate_required_tags_fail(self) -> None:
        check_docs.parse_tags("SPDX-License-Identifier: GPL-3.0-only", "a.md")
        self.assertTrue(any("missing SPDX-FileCopyrightText" in e for e in check_docs.ERRORS))
        check_docs.ERRORS.clear()
        check_docs.parse_tags(
            "SPDX-FileCopyrightText: 2026 Deatrid\n"
            "SPDX-License-Identifier: GPL-3.0-only\n"
            "SPDX-License-Identifier: MIT", "a.md")
        self.assertTrue(any("exactly one SPDX-License-Identifier" in e for e in check_docs.ERRORS))

    def test_unknown_spdx_tag_fails(self) -> None:
        check_docs.parse_tags(
            "SPDX-FileCopyrightText: 2026 Deatrid\n"
            "SPDX-License-Identifier: GPL-3.0-only\n"
            "SPDX-Unknown: value", "a.md")
        self.assertTrue(any("unsupported SPDX tag" in e for e in check_docs.ERRORS))

    def test_project_license_is_exact(self) -> None:
        check_docs.check_tags({"FileCopyrightText": ["2026 Deatrid"],
                               "License-Identifier": ["GPL-3.0-or-later"]}, "a.md")
        self.assertTrue(any("expected SPDX license 'GPL-3.0-only'" in e for e in check_docs.ERRORS))

    @unittest.skipUnless(importlib.util.find_spec("license_expression"), "pinned SPDX parser is not installed")
    def test_spdx_expression_parser_rejects_unknown_identifier(self) -> None:
        check_docs.ERRORS.clear()
        check_docs.validate_expression("Not-A-Real-License", "a.md")
        self.assertTrue(any("invalid SPDX License Expression" in e for e in check_docs.ERRORS))


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        check_docs.ERRORS.clear()

    def test_all_nine_bilingual_guide_pages_and_register_are_required(self) -> None:
        expected_stems = (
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
        self.assertEqual(check_docs.GUIDE_PAGE_STEMS, expected_stems)
        expected_documents = {
            f"{stem}.{language}.md"
            for stem in expected_stems
            for language in ("ru", "en")
        } | {
            "GUIDE_VERIFICATION_STATUS.ru.md",
            "GUIDE_VERIFICATION_STATUS.en.md",
        }
        self.assertEqual(check_docs.REQUIRED_GUIDE_DOCUMENTS, expected_documents)
        self.assertTrue(expected_documents.issubset(check_docs.REQUIRED))

        check_docs.ERRORS.clear()
        check_docs.check_required_files(sorted(check_docs.REQUIRED - expected_documents))
        missing = {
            error.removeprefix("required file missing from Git inventory: ")
            for error in check_docs.ERRORS
        }
        self.assertEqual(missing, expected_documents)

    def make_root(self, root: Path, extra: str = "") -> None:
        (root / "LICENSE").write_text("GNU GENERAL PUBLIC LICENSE", encoding="utf-8")
        (root / "SPDX_POLICY.toml").write_text(
            "# SPDX-FileCopyrightText: 2026 Deatrid\n"
            "# SPDX-License-Identifier: GPL-3.0-only\n"
            'version = 1\nproject_license = "GPL-3.0-only"\n'
            '[files."LICENSE"]\nclassification = "license-text"\nreason = "unmodified license"\n'
            + extra, encoding="utf-8")

    def scan(self, root: Path, paths: list[str]) -> list[str]:
        with mock.patch.object(check_docs, "ROOT", root):
            check_docs.ERRORS.clear()
            check_docs.check_spdx(paths)
        return list(check_docs.ERRORS)

    def test_git_inventory_uses_explicit_worktree_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "candidate.md").write_text("candidate", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "candidate.md"], check=True)
            self.assertEqual(check_docs.inventory(root), ["candidate.md"])

    def test_git_inventory_is_nul_delimited(self) -> None:
        result = mock.Mock(stdout=b"README.md\0docs/a b.md\0README.md\0")
        with mock.patch.object(check_docs.subprocess, "run", return_value=result) as run:
            self.assertEqual(check_docs.inventory(), ["README.md", "docs/a b.md"])
            self.assertIn("-z", run.call_args.args[0])

    def test_binary_file_uses_license_sidecar(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root)
            (root / "picture.bin").write_bytes(b"\x00\x01")
            (root / "picture.bin.license").write_text(
                "SPDX-FileCopyrightText: 2026 Deatrid\n"
                "SPDX-License-Identifier: GPL-3.0-only\n", encoding="utf-8")
            self.assertEqual(self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "picture.bin", "picture.bin.license"]), [])

    def test_unknown_format_without_sidecar_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root)
            (root / "new.asset").write_bytes(b"binary")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "new.asset"])
            self.assertTrue(any("unsupported format" in e for e in errors))

    def test_sidecar_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root)
            (root / "item.bin").write_bytes(b"binary")
            (root / "metadata.txt").write_text(
                "SPDX-FileCopyrightText: 2026 Deatrid\n"
                "SPDX-License-Identifier: GPL-3.0-only\n", encoding="utf-8")
            (root / "item.bin.license").symlink_to(root / "metadata.txt")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "item.bin", "item.bin.license"])
            self.assertTrue(any("sidecar must be a regular, non-symlink file" in e for e in errors))

    def test_license_text_exception_is_limited_to_root_license(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root,
                '[files."other.txt"]\nclassification = "license-text"\n'
                'reason = "not a root license"\n')
            (root / "other.txt").write_text("not a license", encoding="utf-8")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "other.txt"])
            self.assertTrue(any("only root LICENSE may use license-text classification" in e for e in errors))

    def test_third_party_source_requires_https(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root,
                '[files."vendor/item.bin"]\nclassification = "third-party"\n'
                'reason = "fixture"\nsource = "http://example.org/item"\n'
                'license = "MIT"\ncopyright = ["2024 Example Author"]\n')
            (root / "vendor").mkdir()
            (root / "vendor/item.bin").write_bytes(b"binary")
            (root / "vendor/item.bin.license").write_text(
                "SPDX-FileCopyrightText: 2024 Example Author\n"
                "SPDX-License-Identifier: MIT\n", encoding="utf-8")
            errors = self.scan(root, [
                "LICENSE", "SPDX_POLICY.toml", "vendor/item.bin", "vendor/item.bin.license"])
            self.assertTrue(any("requires an HTTPS source" in e for e in errors))

    def test_policy_version_rejects_boolean(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root)
            policy = root / "SPDX_POLICY.toml"
            policy.write_text(policy.read_text(encoding="utf-8").replace("version = 1", "version = true"), encoding="utf-8")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml"])
            self.assertTrue(any("version must be the integer 1" in e for e in errors))

    def test_policy_cannot_register_sidecar(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root,
                '[files."item.bin.license"]\nclassification = "third-party"\n'
                'reason = "fixture"\nsource = "https://example.org/item"\n'
                'license = "MIT"\ncopyright = ["2024 Example Author"]\n')
            (root / "item.bin.license").write_text(
                "SPDX-FileCopyrightText: 2024 Example Author\nSPDX-License-Identifier: MIT\n", encoding="utf-8")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "item.bin.license"])
            self.assertTrue(any("sidecar metadata files must not have registry entries" in e for e in errors))

    def test_orphan_sidecar_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root)
            (root / "missing.bin.license").write_text(
                "SPDX-FileCopyrightText: 2026 Deatrid\nSPDX-License-Identifier: GPL-3.0-only\n", encoding="utf-8")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "missing.bin.license"])
            self.assertTrue(any("orphan .license sidecar" in e for e in errors))

    @unittest.skipUnless(importlib.util.find_spec("license_expression"), "pinned SPDX parser is not installed")
    def test_third_party_metadata_matches_exact_registry(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_root(root,
                '[files."vendor/item.bin"]\nclassification = "third-party"\n'
                'reason = "fixture"\nsource = "https://example.org/item"\n'
                'license = "MIT"\ncopyright = ["2024 Example Author"]\n')
            (root / "vendor").mkdir()
            (root / "vendor/item.bin").write_bytes(b"x")
            (root / "vendor/item.bin.license").write_text(
                "SPDX-FileCopyrightText: 2024 Example Author\nSPDX-License-Identifier: MIT\n", encoding="utf-8")
            errors = self.scan(root, ["LICENSE", "SPDX_POLICY.toml", "vendor/item.bin", "vendor/item.bin.license"])
            self.assertEqual(errors, [])


class MarkdownTests(unittest.TestCase):
    def setUp(self) -> None:
        check_docs.ERRORS.clear()

    def scan(self, root: Path) -> list[str]:
        paths = sorted(path.relative_to(root).as_posix() for path in root.rglob("*.md"))
        check_docs.ERRORS.clear()
        check_docs.check_markdown(paths, root)
        return list(check_docs.ERRORS)

    def write(self, root: Path, name: str, content: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_localization_pairs_are_discovered_automatically(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "08-OPENJDK.ru.md",
                       "# 08. Установка OpenJDK\n\nАнглийский перевод: [English edition](08-OPENJDK.en.md)\n")
            self.write(root, "08-OPENJDK.en.md",
                       "# 08. Installing OpenJDK\n\nRussian original: [Русская версия](08-OPENJDK.ru.md)\n")
            self.assertEqual(self.scan(root), [])

    def test_missing_translation_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "10-NEW-PAGE.ru.md", "# 10. Новая страница\n")
            errors = self.scan(root)
            self.assertTrue(any("localization pair is incomplete" in error for error in errors))

    def test_missing_local_link_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "guide.md", "# Guide\n\n[Missing page](missing.md)\n")
            errors = self.scan(root)
            self.assertTrue(any("local link target does not exist" in error for error in errors))

    def test_local_link_cannot_escape_repository(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "repository"
            root.mkdir()
            (parent / "outside.md").write_text("# Outside\n", encoding="utf-8")
            self.write(root, "guide.md", "# Guide\n\n[Outside](../outside.md)\n")
            errors = self.scan(root)
            self.assertTrue(any("path escapes the repository" in error for error in errors))

    def test_links_inside_fenced_examples_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fence = chr(96) * 3
            self.write(root, "guide.md", "# Guide\n\n" + fence + "markdown\n[Example](not-a-real-file.md)\n" + fence + "\n")
            self.assertEqual(self.scan(root), [])

    def test_cross_language_link_requires_a_labelled_edition_switch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "page.ru.md", "# Страница\n\n[Another page](other.en.md)\n")
            self.write(root, "page.en.md", "# Page\n")
            self.write(root, "other.ru.md", "# Другая страница\n")
            self.write(root, "other.en.md", "# Other page\n")
            errors = self.scan(root)
            self.assertTrue(any("cross-language link" in error for error in errors))


    def test_mismatched_translation_heading_structure_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "page.ru.md", "# Страница\n\n## 1. Раздел\n")
            self.write(root, "page.en.md", "# Page\n\n## 1. Section\n\n### Extra\n")
            errors = self.scan(root)
            self.assertTrue(any("heading structure does not match" in error for error in errors))

    def test_local_link_through_a_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "repository"
            root.mkdir()
            outside = parent / "outside.md"
            outside.write_text("# Outside\n", encoding="utf-8")
            (root / "linked.md").symlink_to(outside)
            self.write(root, "guide.md", "# Guide\n\n[Linked](linked.md)\n")
            errors = self.scan(root)
            self.assertTrue(any("symbolic link" in error for error in errors))

    def test_local_link_through_a_symlink_directory_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "target/page.md", "# Page\n")
            (root / "linked-dir").symlink_to(root / "target", target_is_directory=True)
            self.write(root, "guide.md", "# Guide\n\n[Page](linked-dir/page.md)\n")
            errors = self.scan(root)
            self.assertTrue(any("symbolic link" in error for error in errors))

    def test_markdown_source_symlink_is_rejected_before_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "repository"
            root.mkdir()
            outside = parent / "outside.md"
            outside.write_text("# Outside\n", encoding="utf-8")
            (root / "guide.md").symlink_to(outside)
            errors = self.scan(root)
            self.assertTrue(any("symbolic link" in error for error in errors))

    def test_readme_pages_switch_languages_and_index_only_their_own_documents(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "README.md",
                       '<p><a href="README.md">Русский</a> · <a href="README.en.md">English (US)</a></p>\n\n'
                       '# Руководство\n\n[Страница](01-GUIDE.ru.md)\n')
            self.write(root, "README.en.md",
                       '<p><a href="README.md">Русский</a> · <a href="README.en.md">English (US)</a></p>\n\n'
                       '# Guide\n\n[Guide](01-GUIDE.en.md)\n')
            self.write(root, "01-GUIDE.ru.md", "# Страница\n")
            self.write(root, "01-GUIDE.en.md", "# Guide\n")
            self.assertEqual(self.scan(root), [])

    def test_russian_landing_page_rejects_english_document_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "README.md",
                       '<a href="README.md">Русский</a> <a href="README.en.md">English (US)</a>\n'
                       '[Страница](01-GUIDE.ru.md) [Wrong edition](01-GUIDE.en.md)\n')
            self.write(root, "README.en.md",
                       '<a href="README.md">Русский</a> <a href="README.en.md">English (US)</a>\n'
                       '[Guide](01-GUIDE.en.md)\n')
            self.write(root, "01-GUIDE.ru.md", "# Страница\n")
            self.write(root, "01-GUIDE.en.md", "# Guide\n")
            errors = self.scan(root)
            self.assertTrue(any("Russian landing page must not link to English documents" in error
                                for error in errors))

    def test_english_landing_page_rejects_russian_document_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "README.md",
                       '<a href="README.md">Русский</a> <a href="README.en.md">English (US)</a>\n'
                       '[Страница](01-GUIDE.ru.md)\n')
            self.write(root, "README.en.md",
                       '<a href="README.md">Русский</a> <a href="README.en.md">English (US)</a>\n'
                       '[Guide](01-GUIDE.en.md) [Wrong edition](01-GUIDE.ru.md)\n')
            self.write(root, "01-GUIDE.ru.md", "# Страница\n")
            self.write(root, "01-GUIDE.en.md", "# Guide\n")
            errors = self.scan(root)
            self.assertTrue(any("English (US) landing page must not link to Russian documents" in error
                                for error in errors))

    def test_readme_language_switch_is_required_on_both_pages(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "README.md",
                       '<a href="README.md">Русский</a>\n[Страница](01-GUIDE.ru.md)\n')
            self.write(root, "README.en.md",
                       '<a href="README.md">Русский</a> <a href="README.en.md">English (US)</a>\n'
                       '[Guide](01-GUIDE.en.md)\n')
            self.write(root, "01-GUIDE.ru.md", "# Страница\n")
            self.write(root, "01-GUIDE.en.md", "# Guide\n")
            errors = self.scan(root)
            self.assertTrue(any("language switch must link to README.en.md" in error
                                for error in errors))

    def test_obsolete_readme_ru_alias_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "README.md", "# Руководство\n")
            self.write(root, "README.en.md", "# Guide\n")
            self.write(root, "README.ru.md", "# Старый псевдоним\n")
            self.write(root, "01-GUIDE.ru.md", "# Страница\n")
            self.write(root, "01-GUIDE.en.md", "# Guide\n")
            errors = self.scan(root)
            self.assertTrue(any("README.ru.md is obsolete" in error for error in errors))

    def test_labelled_switch_to_the_paired_document_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "page.ru.md",
                       "# Страница\n\n**Английская редакция:** [English edition](page.en.md)\n")
            self.write(root, "page.en.md",
                       "# Page\n\n**Russian original:** [Русская редакция](page.ru.md)\n")
            self.assertEqual(self.scan(root), [])


class LicenseTests(unittest.TestCase):
    def setUp(self) -> None:
        check_docs.ERRORS.clear()

    def test_license_requires_exact_sha256(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            license_path = root / "LICENSE"
            original = (
                b"GNU GENERAL PUBLIC LICENSE\n"
                b"Version 3, 29 June 2007\n"
                b"END OF TERMS AND CONDITIONS\n"
                b"How to Apply These Terms to Your New Programs\n"
            )
            license_path.write_bytes(original)
            expected_hash = hashlib.sha256(original).hexdigest()
            with mock.patch.object(check_docs, "ROOT", root):
                with mock.patch.object(check_docs, "LICENSE_SHA256", expected_hash):
                    check_docs.check_license_text()
                    self.assertEqual(check_docs.ERRORS, [])
                    license_path.write_bytes(original + b"modified")
                    check_docs.check_license_text()
                    self.assertTrue(any("SHA-256 mismatch" in e for e in check_docs.ERRORS))

    def test_license_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "original.txt"
            target.write_text("GNU GENERAL PUBLIC LICENSE", encoding="utf-8")
            (root / "LICENSE").symlink_to(target)
            with mock.patch.object(check_docs, "ROOT", root):
                check_docs.check_license_text()
            self.assertTrue(any("regular, non-symlink file" in e for e in check_docs.ERRORS))


if __name__ == "__main__":
    unittest.main()
