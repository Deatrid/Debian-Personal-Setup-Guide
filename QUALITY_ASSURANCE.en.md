<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Guide Quality Assurance

**Status:** normative editorial and technical policy  
**Primary edition:** Russian  
**Russian original:** [Контроль качества руководства](QUALITY_ASSURANCE.ru.md)

## 1. Purpose

This document defines how the Debian Personal Setup Guide verifies technical accuracy, command safety, procedural order, and consistency between language editions.

Quality assurance has several layers. Passing an automated check does not replace verification against official sources, execution in a suitable environment, or a manual review of the instructions.

## 2. Verification layers

### 2.1. Source and technical-claim review

- Priority is given to official documentation from Debian, APT, KDE, hardware vendors, and the developers of the software being discussed.
- A source must support the specific claim next to which it is cited. A project's home page is not an adequate substitute for the relevant manual, reference page, or release notes.
- When behavior depends on the Debian release, package, kernel, or hardware, the applicable conditions and review date are recorded.
- Confirmed facts, personal recommendations, and results of the author's own testing are stated separately.
- Outdated or unavailable documentation must not be presented as current evidence. Any inability to verify a claim is stated explicitly.

### 2.2. Command and configuration review

Before publication, review:

- execution context: regular user or root session started with su -, working directory, and required privileges;
- shell syntax, quoting, variables, substitutions, redirections, and error handling;
- exact package, repository, file, option, and path names for the target Debian release;
- the actual effect of each command, including file changes or deletion, package installation, and boot or network configuration changes;
- prerequisites, backups, repeatability, and recovery procedure;
- expected output or another verifiable indication of successful completion.

A command is not considered safe merely because it appears in a third-party guide. Potentially destructive actions require an explicit warning and an explanation of their consequences.

### 2.3. Procedure and sequence review

Where applicable, each practical page should identify the target system, prerequisites, action sequence, verification commands, success criteria, and steps to take when something fails.

A reboot, new login session, or service restart is specified only when it is actually required to apply the particular change. When it is not required, the page may state that explicitly in its conclusion. Do not add the same reboot instruction to every guide page.

Dependent changes are ordered so that an intermediate result can be checked before proceeding to the next stage.

### 2.4. Localization review

The Russian edition is authoritative. The English edition must preserve the same technical contract:

- commands, configuration blocks, package names, options, and paths must match;
- warnings, limitations, prerequisites, and success criteria must not be lost in translation;
- numbering and heading hierarchy must remain consistent;
- links to the paired language edition must be clearly labelled.

A translation must not independently change a technical decision or introduce unsupported information.

### 2.5. Automated repository checks

Local tests exercise the validator itself with both valid and invalid fixtures. The validation script checks the Git tree, SPDX notices, license text, Markdown links, and translation pairs. An explicit required-file inventory includes all nine guide pages in both languages and both editions of the practical verification register, so removing a page together with its translation cannot bypass the completeness check.

CI repeats the automated checks on the minimum declared and an additional Python version. A successful CI run confirms only that these checks passed in the revision being tested. It does not prove that every Debian command is correct, every external source is current, or the guide is compatible with all hardware.

### 2.6. Practical and manual verification

Commands should be tested in an environment matching the target Debian release as far as practical. A test result must distinguish between a virtual machine, a test installation, and physical hardware.

A virtual-machine test can confirm syntax and some behavior, but it does not prove that a driver, firmware, GPU, monitor, power-management feature, or other hardware-dependent function works on a physical system.

A manual review checks clarity, missing steps, logical action order, adequate diagnostic guidance, and whether readers can identify when they should stop.

### 2.7. Recording practical verification results

Each practical page must have a record of its execution status, test date, and verification environment. Record the Debian release and architecture and, where relevant, the hardware model, kernel, and driver versions. For hardware-dependent instructions, explicitly state whether the feature was tested on physical hardware.

The editorial review date for sources is not the date on which commands were executed. Commands must not be described as tested merely because a review date appears in the page header or CI passed.

The [practical verification register](GUIDE_VERIFICATION_STATUS.en.md) uses NOT RECORDED when the repository contains no reproducible execution record or test-environment details. This does not mean that verification definitely never happened; it means that its result cannot be confirmed from repository materials. Use NOT RUN when execution was not performed and BLOCKED when a specific obstacle prevented it.

Use PASS only when the tested environment and expected result are recorded. FAIL records an executed check that found an error. Hardware-dependent features must not be described as confirmed to work on physical hardware unless they were tested there.

## 3. Verification statuses

Use the following labels for significant changes and checks:

- **PASS** — the check was performed and the result meets its criteria.
- **FAIL** — the check was performed and a nonconformity was found.
- **BLOCKED** — the check could not be completed because of a stated blocker.
- **NOT RUN** — the check was not performed.
- **NOT RECORDED** — the repository contains no verifiable execution record or test-environment details; this does not prove that execution never took place.

A check that was not performed cannot be marked PASS. The absence of an error message does not prove successful execution when the relevant command or scenario was never run.

## 4. Page acceptance criteria

A practical page is ready for publication when:

1. Its purpose, target system, and scope are defined.
2. Technical claims are supported by relevant primary sources.
3. Commands and configurations have been checked for syntax and expected behavior; test-environment limitations are stated.
4. Necessary prerequisites, result verification, and material risks are described.
5. The Russian and English editions agree in content and structure.
6. Internal links, SPDX notices, and automated checks pass.
7. The practical verification status and execution environment are documented; unperformed checks and known limitations are not concealed.

## 5. Limitations

This policy defines a quality-assurance process; it is not a certification of security, compatibility, or successful operation of Debian on every system.

The automated validator does not understand the meaning of every technical recommendation. CI does not execute guide commands on physical hardware. Verification against official documentation does not guarantee that a procedure fits every configuration. Technical review and honest disclosure of limitations therefore remain mandatory.
