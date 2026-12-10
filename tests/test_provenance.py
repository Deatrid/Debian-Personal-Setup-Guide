#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Deatrid
# SPDX-License-Identifier: GPL-3.0-only
"""Tests for provenance inventory, metadata, and digest validation."""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_provenance  # noqa: E402


class ProvenanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.readme = (
            "<!--\n"
            "SPDX-FileCopyrightText: 2026 Test Author\n"
            "SPDX-License-Identifier: GPL-3.0-only\n"
            "-->\n\n# Test\n"
        )
        self.policy = (
            "# SPDX-FileCopyrightText: 2026 Test Author\n"
            "# SPDX-License-Identifier: GPL-3.0-only\n\n"
            'version = 1\nproject_license = "GPL-3.0-only"\n'
        )
        (self.root / "README.md").write_text(self.readme, encoding="utf-8")
        (self.root / "SPDX_POLICY.toml").write_text(self.policy, encoding="utf-8")
        self.write_registry()
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_registry(self, records: list[dict] | None = None) -> None:
        if records is None:
            records = []
            for path, content in (
                ("README.md", self.readme),
                ("SPDX_POLICY.toml", self.policy),
            ):
                records.append({
                    "path": path,
                    "classification": "project-original",
                    "copyright": ["2026 Test Author"],
                    "license": "GPL-3.0-only",
                    "origin": "created-for-project",
                    "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                })
        lines = [
            "# SPDX-FileCopyrightText: 2026 Test Author",
            "# SPDX-License-Identifier: GPL-3.0-only",
            "",
            "version = 1",
            'algorithm = "SHA-256"',
            'coverage = "all Git-inventoried files except PROVENANCE.toml"',
            'self_integrity = "PROVENANCE.toml is anchored by its Git blob and containing commit; recursive self-hashing is excluded."',
            "",
        ]
        if not records:
            lines.append("files = []")
        for record in records:
            lines.extend([
                "[[files]]",
                f'path = "{record["path"]}"',
                f'classification = "{record["classification"]}"',
                f'copyright = ["{record["copyright"][0]}"]',
                f'license = "{record["license"]}"',
                f'origin = "{record["origin"]}"',
                f'sha256 = "{record["sha256"]}"',
                "",
            ])
        (self.root / "PROVENANCE.toml").write_text("\n".join(lines), encoding="utf-8")

    def test_valid_complete_registry_passes(self) -> None:
        self.assertEqual(check_provenance.validate(self.root), [])

    def test_changed_file_fails_digest_check(self) -> None:
        (self.root / "README.md").write_text(self.readme + "Changed\n", encoding="utf-8")
        errors = check_provenance.validate(self.root)
        self.assertTrue(any("SHA-256 mismatch" in error for error in errors))

    def test_missing_file_record_fails(self) -> None:
        self.write_registry(records=[])
        errors = check_provenance.validate(self.root)
        self.assertTrue(any("missing provenance entry for README.md" in error for error in errors))

    def test_duplicate_path_fails(self) -> None:
        registry = tomllib.loads((self.root / "PROVENANCE.toml").read_text(encoding="utf-8"))
        records = registry["files"]
        self.write_registry(records=[records[0], records[0], records[1]])
        errors = check_provenance.validate(self.root)
        self.assertTrue(any("duplicate path entry" in error for error in errors))

    def test_spdx_mismatch_fails(self) -> None:
        registry = tomllib.loads((self.root / "PROVENANCE.toml").read_text(encoding="utf-8"))
        records = registry["files"]
        records[0]["copyright"] = ["Someone else"]
        self.write_registry(records=records)
        errors = check_provenance.validate(self.root)
        self.assertTrue(any("does not match SPDX metadata" in error for error in errors))

    def test_remote_markdown_image_is_rejected(self) -> None:
        remote_image = self.readme + "\n![remote asset](https://example.invalid/image.png)\n"
        (self.root / "README.md").write_text(remote_image, encoding="utf-8")
        errors = check_provenance.validate(self.root)
        self.assertTrue(any("remote or inline Markdown images are not permitted" in error for error in errors))

    def test_remote_html_media_is_rejected(self) -> None:
        remote_media = self.readme + '\n<video controls><source src="https://example.invalid/demo.mp4"></video>\n'
        (self.root / "README.md").write_text(remote_media, encoding="utf-8")
        errors = check_provenance.validate(self.root)
        self.assertTrue(any("remote or inline embedded media is not permitted" in error for error in errors))


    def test_remote_markdown_reference_image_is_rejected(self) -> None:
        markdown = (
            self.readme
            + "\n![diagram][remote-diagram]\n"
            + "\n[remote-diagram]: https://example.invalid/diagram.svg\n"
        )
        (self.root / "README.md").write_text(markdown, encoding="utf-8")
        errors = check_provenance.check_remote_embeds(["README.md"], self.root)
        self.assertTrue(any("remote or inline Markdown images are not permitted" in error for error in errors))

    def test_remote_html_srcset_is_rejected(self) -> None:
        markup = self.readme + (
            '\n<picture><source srcset="/local.webp 1x, '
            'https://example.invalid/remote.webp 2x"></picture>\n'
        )
        (self.root / "README.md").write_text(markup, encoding="utf-8")
        errors = check_provenance.check_remote_embeds(["README.md"], self.root)
        self.assertTrue(any("remote or inline embedded media is not permitted" in error for error in errors))

    def test_remote_svg_use_reference_is_rejected(self) -> None:
        markup = self.readme + (
            '\n<svg><use href="https://example.invalid/sprite.svg#symbol"></use></svg>\n'
        )
        (self.root / "README.md").write_text(markup, encoding="utf-8")
        errors = check_provenance.check_remote_embeds(["README.md"], self.root)
        self.assertTrue(any("remote or inline embedded media is not permitted" in error for error in errors))

    def test_remote_css_background_is_rejected(self) -> None:
        css = self.root / "theme.css"
        css.write_text(
            "/* local stylesheet */\n"
            ".hero { background-image: url('https://example.invalid/background.webp'); }\n",
            encoding="utf-8",
        )
        errors = check_provenance.check_remote_embeds(["theme.css"], self.root)
        self.assertTrue(any("remote or inline CSS media resources are not permitted" in error for error in errors))

    def test_inline_data_uri_media_is_rejected(self) -> None:
        markup = self.readme + '\n<img src="data:image/png;base64,AAAA">\n'
        (self.root / "README.md").write_text(markup, encoding="utf-8")
        errors = check_provenance.check_remote_embeds(["README.md"], self.root)
        self.assertTrue(any("remote or inline embedded media is not permitted" in error for error in errors))

    def test_media_examples_inside_code_blocks_are_ignored(self) -> None:
        fence = chr(96) * 3
        example = (
            self.readme
            + "\n"
            + fence
            + "html\n<img src='https://example.invalid/example.png'>\n"
            + fence
            + "\n"
            + "Inline example: `![remote](https://example.invalid/inline.png)`\n"
        )
        (self.root / "README.md").write_text(example, encoding="utf-8")
        errors = check_provenance.check_remote_embeds(["README.md"], self.root)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
