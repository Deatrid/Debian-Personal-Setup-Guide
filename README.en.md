<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

<p align="center">
  <a href="README.md">🇷🇺 Русский</a> ·
  <a href="README.en.md"><strong>🇺🇸 English (US)</strong></a>
</p>

# Debian Personal Setup Guide

Debian Personal Setup Guide is a personal project to develop a practical and verifiable guide for installing and configuring **Debian Stable with KDE Plasma**.

Russian is the project's primary language. This English (US) edition is maintained separately and preserves the same technical requirements and procedures.

## About the project

The goal is to build a structured guide in which actions, commands, and settings are explained, verified, and supported by source references. The material should help readers understand not only what to do, but also why a step is needed, what a command changes, and how to verify the result.

## Goals and approach

- Present instructions in stages, with clear prerequisites and success criteria.
- Verify commands, configurations, and procedures before publication; distinguish confirmed facts from assumptions.
- Prefer free and open-source software and Debian packages where practical, while clearly identifying proprietary components that may be necessary.
- Cite relevant primary sources and identify versions and limitations whenever they affect the result.
- Maintain separate Russian and English editions with matching technical content.

## Current status

The practical guide currently contains pages 01–09 for Debian 13 Trixie: configuring official APT sources, maintaining ext4 on an NVMe SSD, configuring AMD, discrete Intel Arc, and NVIDIA graphics stacks, extending multimedia support, setting up Flatpak and Flathub, installing and selecting OpenJDK versions, and monitoring PC resources and gaming performance with Fastfetch, CPUFetch, btop, and MangoHud. Further steps are added after research, practical command verification, and cross-checking against primary sources.

## Practical guide

- [01. Configuring official APT sources in Debian 13 (Trixie)](01-APT-SOURCES.en.md)
- [02. Optimizing and maintaining ext4 on an NVMe SSD in Debian 13 (Trixie)](02-SSD-NVME-EXT4.en.md)
- [03. AMD GPU: configuring and updating the graphics stack on Debian 13 (Trixie)](03-AMD-GPU-KERNEL-MESA-BACKPORTS.en.md)
- [04. Intel Arc discrete GPU graphics stack on Debian 13 (Trixie)](04-INTEL-ARC-GPU.en.md)
- [05. NVIDIA discrete GPU graphics stack on Debian 13 (Trixie)](05-NVIDIA-GPU.en.md)
- [06. Extending multimedia support in Debian 13 (Trixie)](06-MULTIMEDIA.en.md)
- [07. Setting up Flatpak and Flathub on Debian 13 (Trixie)](07-FLATPAK.en.md)
- [08. Installing and selecting OpenJDK versions on Debian 13 (Trixie)](08-OPENJDK.en.md)
- [09. Monitoring PC resources and gaming performance on Debian 13 (Trixie)](09-PC-MONITORING.en.md)

## Project documents

- [Project Principles](PROJECT_PRINCIPLES.en.md)
- [SPDX Marking Policy](SPDX_POLICY.en.md)
- [CI Trust Model](CI_TRUST_MODEL.en.md)
- [Guide Quality Assurance](QUALITY_ASSURANCE.en.md)
- [GNU GPL v3 license text](LICENSE)

## License

Original project materials are distributed under **GNU General Public License version 3 only**, without automatic permission to use later versions — SPDX: `GPL-3.0-only`. The complete license text is in [LICENSE](LICENSE). Third-party materials, where lawfully used, remain subject to their own licenses and rights-holder terms.

## Important note

Debian and KDE are independent projects. This repository is not official documentation of the Debian Project or KDE Project and does not claim their endorsement or affiliation.
