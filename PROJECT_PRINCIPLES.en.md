<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Project Principles

**Project:** Debian Personal Setup Guide  
**Repository owner:** [@Deatrid](https://github.com/Deatrid)  
**Language edition:** English (translation)  
**Authoritative Russian edition:** [PROJECT_PRINCIPLES.ru.md](PROJECT_PRINCIPLES.ru.md)  
**License of original project materials:** GNU GPL v3 only (GPL-3.0-only)  
**Status:** Foundational document  
**Version:** 1.1  
**Date:** 2026-12-07

> This is the separate English edition of the project principles. The Russian edition is authoritative; this translation must preserve the same meaning and remain technically and legally accurate.

---

## Purpose

This document establishes the five binding principles of Debian Personal Setup Guide. All instructions, scripts, configurations, examples, and other project materials must be developed and published in accordance with them.

## 1. Clean-room principle

The project applies the Clean Room principle as a method of independent development and documentation.

- Original materials are created independently, based on research, technical requirements, observations, and practical verification.
- Copying, importing, or adapting another party's source code, closed implementations, or protected materials is prohibited unless there is a lawful basis and the required permissions.
- Consulting official documentation, licenses, public technical information, and observable software behaviour is permitted. Findings must be expressed independently, sources must be identified, and verified facts must be distinguished from assumptions.
- Commands, configurations, and procedures must be independently verified. The presence of a command in a third-party guide does not by itself establish that it is correct or safe.
- Third-party text, images, diagrams, files, and code excerpts may be included only after checking usage rights, license terms, and attribution requirements.
- Sources and verification results should be recorded for significant technical decisions.

In this project, the term Clean Room describes a working method. It is not, by itself, a legal certification and does not guarantee that third-party rights have been respected.

## 2. A pragmatic preference for free and open-source software

The project prefers free and open-source software but does not impose artificial restrictions that prevent hardware from working or remove functionality the user needs.

- By default, preference is given to free and open-source software, open standards, and Debian packages.
- Proprietary drivers, microcode, firmware, and other closed components are acceptable when genuinely required for device operation, compatibility, security, or required functionality.
- Each closed component must be clearly identified. Where possible, the guide should state its purpose, manufacturer or source, package and version, acquisition method, and applicable license or terms of use.
- Closed binaries and firmware must not be added to the repository or redistributed by the project without the necessary rights and permissions.
- The project license does not replace or modify the licenses of third-party software, firmware, drivers, trademarks, or other components.

The goal is to make the system as free as reasonably practical while being honest about unavoidable hardware and licensing constraints.

## 3. Separate Russian and English document editions

Each project document that is intended to be available in both languages must be published as two separate files.

- The Russian edition is the primary, source, and authoritative version.
- The English edition is a separate translation of the Russian edition and must be complete, accurate, and up to date.
- Markdown documents use the consistent filename pattern `<document-name>.ru.md` and `<document-name>.en.md`. For example: `PROJECT_PRINCIPLES.ru.md` and `PROJECT_PRINCIPLES.en.md`.
- Each language edition must be a standalone document and carry its own authorship and license notices.
- Commands, paths, package names, options, versions, warnings, and technical requirements must have the same meaning in both editions. Commands and software identifiers must not be translated.
- Content changes must be reflected in both editions as part of the same project change, preferably in the same pull request.
- A document is not considered fully published if either required language edition is missing, outdated, or contains unverified discrepancies.
- Any temporary translation gap must be clearly disclosed. An incomplete localization must not be presented as current documentation.

## 4. Authorship, copyright ownership, and attribution

Project materials must clearly identify authorship, the relevant copyright holder, and the applicable license.

- Repository owner and project maintainer: **@Deatrid**.
- Original materials must carry copyright information and an SPDX identifier where the file format supports it.
- Files that support comments should use a format-appropriate notice, for example:

  SPDX-FileCopyrightText: 2026 Deatrid  
  SPDX-License-Identifier: GPL-3.0-only

- If a file format does not support comments, authorship and license information must be recorded in accompanying metadata or a licensing register.
- Third-party materials must not be represented as the property of the repository owner. Their author, source, license, and required notices must be preserved.
- Copyright in a third-party contributor's work does not automatically transfer to the repository owner. Contribution terms must ensure that the project has the rights needed to distribute and modify contributions under the chosen license. Assignment of exclusive rights requires a separate explicit agreement.
- Names, logos, and materials belonging to Debian, Linux, KDE, hardware manufacturers, and other organizations remain the property of their respective rights holders.

Git history, copyright notices, licenses, and attribution must make it possible to identify the origin of materials and the history of their changes.

## 5. Project license — GNU General Public License version 3

Original materials whose authors or copyright holders have the right to distribute them under these terms and which are included in the project on that basis are published under the **GNU General Public License version 3**.

- SPDX identifier: **GPL-3.0-only**.
- GPL-3.0-only means version 3 specifically; it does not automatically permit use under later versions.
- The license applies to original texts, instructions, scripts, configuration examples, and other copyrightable project materials unless a specific material is expressly identified otherwise.
- The repository root must contain the complete, unmodified text of GNU GPL v3 in a file named LICENSE.
- Every original file must carry an authorship and SPDX license notice appropriate to its format or have an unambiguous entry in the licensing register.
- Third-party materials may be included only after checking license compatibility and complying with all rights-holder requirements.
- GPLv3 does not transfer ownership of third-party code, drivers, firmware, documentation, or other materials to the project, and it does not change their original licenses.

The project license applies only to materials that the relevant authors or copyright holders are entitled to distribute under these terms. It cannot automatically relicense Debian packages, proprietary vendor components, or third-party documentation.
