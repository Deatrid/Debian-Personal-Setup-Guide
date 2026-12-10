<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Practical Verification Register

**Primary edition:** Russian  
**Russian original:** [Реестр статусов практической проверки](GUIDE_VERIFICATION_STATUS.ru.md)  
**Project:** Debian Personal Setup Guide

## Purpose

This register separates editorial documentation review from actual execution of the published commands. A page review date and a successful CI run do not, by themselves, prove that a procedure was executed on Debian or on the specified hardware.

NOT RECORDED means that the repository contains no reproducible record of the procedure being executed or of its test environment. It does not claim that nobody has ever run the commands; it means there is no evidence in the repository from which the result can be independently assessed.

To change a status to PASS, record the execution date, Debian release and architecture, test environment, and the results being checked. For GPU guides, also record the graphics-card model, kernel, and driver; mark hardware features as tested on physical hardware only when that test actually took place.

## Current page status

| Page | Practical execution | Environment and results |
|---|---|---|
| [01. APT sources](01-APT-SOURCES.en.md) | NOT RECORDED | Not recorded |
| [02. NVMe and ext4](02-SSD-NVME-EXT4.en.md) | NOT RECORDED | Not recorded |
| [03. AMD GPU](03-AMD-GPU-KERNEL-MESA-BACKPORTS.en.md) | NOT RECORDED | Not recorded |
| [04. Intel Arc](04-INTEL-ARC-GPU.en.md) | NOT RECORDED | Not recorded |
| [05. NVIDIA GPU](05-NVIDIA-GPU.en.md) | NOT RECORDED | Not recorded |
| [06. Multimedia](06-MULTIMEDIA.en.md) | NOT RECORDED | Not recorded |
| [07. Flatpak and Flathub](07-FLATPAK.en.md) | NOT RECORDED | Not recorded |
| [08. OpenJDK](08-OPENJDK.en.md) | NOT RECORDED | Not recorded |
| [09. PC and gaming monitoring](09-PC-MONITORING.en.md) | NOT RECORDED | Not recorded |

## Updating the register

After practical verification, update the relevant entry in this register and in its English edition. Do not replace NOT RECORDED with PASS unless the environment, executed steps, and expected result are recorded. For hardware-dependent scenarios, state the limits of verification in a virtual machine versus on physical hardware.
