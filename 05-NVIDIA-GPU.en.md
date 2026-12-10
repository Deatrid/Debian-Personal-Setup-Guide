<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 05. NVIDIA discrete GPU graphics stack on Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [05. Настройка графического стека дискретных NVIDIA GPU в Debian 13 (Trixie)](05-NVIDIA-GPU.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie), `amd64` architecture, KDE Plasma  
**Current Debian Stable point release at the review date:** 13.8 (21 November 2026)  
**Review date:** 2026-12-10  
**License:** GPL-3.0-only

> This page describes the installation and maintenance of Debian's packaged NVIDIA graphics stack: NVIDIA user-space libraries, the kernel module, DKMS module builds, and `GSP` `firmware`. The official `Trixie Backports` archive is used for selectively obtaining driver packages. This procedure does not use the NVIDIA .run installer, third-party repositories, or third-party scripts.

## 1. Purpose and scope

The goal is to configure a discrete NVIDIA GPU on Debian 13 Trixie while keeping Stable as the system foundation and using Debian packages.

This page covers:

- identifying the exact GPU model by PCI ID;
- checking the model against NVIDIA's official supported-products list for the driver branch available in Debian;
- installing the `nvidia-driver` metapackage and a compatible kernel module;
- choosing between the proprietary kernel module and NVIDIA Open Kernel Modules;
- installing and updating `GSP` `firmware`;
- building and installing the kernel module through DKMS;
- kernel-header and `Secure Boot` requirements;
- verifying the driver with `nvidia-smi`;
- selecting the discrete NVIDIA GPU in hybrid systems using `PRIME Render Offload`;
- selectively obtaining NVIDIA driver packages from `Trixie Backports`.

The instructions target Debian 13 `amd64`. At the review date, the NVIDIA package set in Debian Trixie and `Trixie Backports` is based on upstream driver branch **550.163.01**. The Debian Stable package version is 550.163.01-2, while `Trixie Backports` provides 550.163.01-4~bpo13+1. These are different Debian package revisions of the same upstream driver branch, not different driver generations.

**Kernel compatibility limitation at the review date.** Debian Trixie Stable's kernel metapackage points to Linux 6.12.121, while the Trixie Backports metapackage already points to Linux 7.3.4. The `nvidia-open-kernel-dkms` package page states that module builds have been tested up to Linux 6.18. Debian's changelog for proprietary branch `nvidia-graphics-drivers 550.163.01-4` separately records a build fix for Linux 6.17, but does not confirm operation with 7.3.4. Therefore, the official information checked for this page **does not confirm compatibility of driver 550.163.01 with kernel 7.3.4**. Do not install this combination based on assumption. For the package set described here, use the Trixie Stable Linux 6.12.x kernel and headers matching that kernel, or stop until official compatibility is confirmed. An `apt -s` simulation does not test a DKMS build; the final check is a successful module build for the kernel actually running.

**Before installing, match the exact GPU model against NVIDIA's official supported-products list for version 550.163.01.** The presence of `nvidia-driver` in the archive does not guarantee support for every existing or newly released GPU. If your model is absent from that list, do not install this branch by following this page. First find confirmation in NVIDIA's official documentation and check whether a suitable driver version is available in Debian's official archives.

All administrative commands are run in Konsole from a separate root session obtained with su -. Graphical diagnostic applications and PRIME tests must be run after leaving the root session, as the regular KDE user.

This page focuses on the desktop graphics stack. CUDA, cuDNN, NVIDIA Container Toolkit, OpenCL, professional compute software, overclocking, voltage changes, and VBIOS flashing are outside its scope and have separate requirements and procedures.

## 2. Components of the NVIDIA graphics stack

| Layer | Debian or project component | Purpose |
|---|---|---|
| Driver metapackage | `nvidia-driver` | Installs a coordinated set of NVIDIA user-space libraries and driver components, together with one supported kernel-module implementation. |
| Proprietary kernel module | `nvidia-kernel-dkms` | Source for the proprietary NVIDIA kernel module; DKMS builds the module for installed kernels. |
| Open kernel module | `nvidia-open-kernel-dkms` | Alternative open kernel-module implementation for supported Turing and newer GPUs. |
| `GSP` `firmware` | `firmware-nvidia-gsp` | Firmware for the GPU System Processor used by supported NVIDIA generations. |
| Kernel headers | `linux-headers-amd64` | `amd64` kernel-header metapackage required by DKMS to build external modules. |
| NVIDIA diagnostics | `nvidia-smi` | NVIDIA System Management Interface command-line utility for viewing GPU and driver status. |
| PCI diagnostics | `pciutils` | Provides `lspci` for identifying a GPU and its bound kernel driver. |
| Module build framework | `dkms` | Infrastructure for dynamically building external modules for installed kernels. |
| Vulkan diagnostics | `vulkan-tools` | Provides `vulkaninfo` and other Vulkan tools. |

`nvidia-driver` is a metapackage. In Debian, it depends on NVIDIA user-space libraries and components, and it allows either `nvidia-kernel-dkms` or `nvidia-open-kernel-dkms` as the kernel-module implementation. These two module variants are mutually exclusive: choose one, not both.

The packages have different responsibilities:

- `nvidia-kernel-dkms` provides the proprietary kernel-module implementation;
- `nvidia-open-kernel-dkms` builds the open kernel-module implementation, while NVIDIA user-space driver components remain binary. For branch 550.163.01, NVIDIA specifically describes open-module use on GeForce and Workstation GPUs as beta quality;
- `firmware-nvidia-gsp` provides GPU System Processor `firmware`;
- `linux-headers-amd64` provides headers needed for DKMS builds;
- `nvidia-smi` provides a diagnostic and management interface for the GPU.

In Debian Stable, `nvidia-driver` is in the `non-free` component. `nvidia-open-kernel-dkms` is published in `contrib`, and `firmware-nvidia-gsp` is in `non-free-firmware`. Therefore, `main` alone is not sufficient for the NVIDIA driver package set.

## 3. Prerequisites and system checks

Pages 03 (AMD GPU) and 04 (Intel Arc) are separate hardware-specific instructions, not mandatory steps for an NVIDIA system. Do not carry their AMD- or Intel-specific driver commands and APT preference rules over to an NVIDIA setup. The common Trixie Backports source may be used, but kernel selection must be assessed separately from the NVIDIA driver version.

Before proceeding, make sure that:

- the official APT sources have been configured according to page 01;
- the system runs Debian 13 with codename `trixie`;
- the system architecture is `amd64`;
- `main`, `contrib`, `non-free`, and `non-free-firmware` are available in the Stable sources;
- `apt update` completes without errors;
- `Trixie Backports` is configured only once;
- there are no unknown or conflicting APT preferences;
- the exact GPU model appears in NVIDIA's official support list for driver 550.163.01.

Open Konsole and obtain a root session:

~~~bash
su -
~~~

Check the release and architecture:

~~~bash
. /etc/os-release
printf 'System: %s\nCodename: %s\nArchitecture: ' "$PRETTY_NAME" "$VERSION_CODENAME"
dpkg --print-architecture
~~~

Expected values:

~~~text
Codename: trixie
Architecture: amd64
~~~

If another Debian release or architecture is installed, do not apply the APT rules below without adapting them.

Install `pciutils` if it is not already installed:

~~~bash
apt install pciutils
~~~

Identify graphics PCI devices and the drivers bound to them:

~~~bash
LC_ALL=C lspci -nnk | grep -A3 -E 'VGA compatible controller|3D controller|Display controller'
~~~

List NVIDIA devices separately:

~~~bash
LC_ALL=C lspci -nnk -d 10de:
~~~

Find the discrete NVIDIA GPU. The square brackets contain the vendor and device PCI IDs, for example [10de:2684]. 10de is NVIDIA's PCI vendor ID; the final four hexadecimal characters identify the device.

Match the exact model and ID against NVIDIA's official list:

[NVIDIA — Supported NVIDIA GPU Products, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/supportedchips.html)

The list identifies supported products and device IDs. Pay attention to NVIDIA's notes on mobile and OEM configurations: a similar GPU name in the list does not always guarantee support for a particular laptop or non-standard board.

**Do not continue if the device is absent from the 550.163.01 list or if its identifier is uncertain.** Do not infer support for one GPU family from another merely because both use a GeForce or RTX name.

Check the running kernel:

~~~bash
uname -r
~~~

If the kernel was previously updated through `Trixie Backports`, first confirm that the system is actually running the installed kernel version. DKMS needs headers matching the kernel in use.

## 4. Enabling the Debian archive components

### 4.1. Check the Stable APT sources

The `nvidia-driver` package is in `non-free`, the open kernel module is in `contrib`, and `GSP` `firmware` is in `non-free-firmware`.

Inspect the active sources:

~~~bash
grep -RniE '^(Components:|deb[[:space:]])' /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

The `main` Trixie Stable archive must provide all four components:

~~~text
main contrib non-free non-free-firmware
~~~

If any component is missing, return to page 01 and correct the official Trixie source. Do not create duplicate entries.

### 4.2. Extending an existing `Trixie Backports` source

On earlier guide pages, Backports may have been enabled with `main` and `non-free-firmware`. NVIDIA additionally requires `contrib` and `non-free`.

Check the existing entry:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

If the previously created file `/etc/apt/sources.list.d/debian-backports.sources` is used, open it:

~~~bash
nano /etc/apt/sources.list.d/debian-backports.sources
~~~

Change the existing Components field to:

~~~text
Components: main contrib non-free non-free-firmware
~~~

Preserve the other source fields: Types, URIs, Suites, Enabled, and Signed-By. Do not create a second `Trixie Backports` source if a suitable entry already exists.

If Backports has not yet been enabled, create the file:

~~~bash
cat > /etc/apt/sources.list.d/debian-backports.sources <<'EOF'
Types: deb
URIs: https://deb.debian.org/debian
Suites: trixie-backports
Components: main contrib non-free non-free-firmware
Enabled: yes
Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp
EOF
~~~

Set standard read permissions:

~~~bash
chmod 644 /etc/apt/sources.list.d/debian-backports.sources
~~~

Update the APT indexes:

~~~bash
apt update
~~~

If signature verification fails, do not disable archive authentication and do not use trusted=yes. Fix the source or the debian-archive-keyring package first.

## 5. Selectively increasing APT priority for NVIDIA packages

APT's default policy is not intended to automatically upgrade the entire system from Backports. This procedure increases the priority only for the NVIDIA driver package set.

Create a separate preference rule:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-nvidia-gpu.pref <<'EOF'
Explanation: Prefer Trixie Backports for the NVIDIA graphics driver and its open kernel module.
Package: src:nvidia-graphics-drivers:any nvidia-open-kernel-dkms
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Set standard read permissions:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-nvidia-gpu.pref
~~~

The rule works as follows:

| Element | Purpose |
|---|---|
| src:nvidia-graphics-drivers:any | Matches binary packages built from the nvidia-graphics-drivers source package, including `nvidia-driver`, `nvidia-kernel-dkms`, and `firmware-nvidia-gsp`. |
| `nvidia-open-kernel-dkms` | Selects the open DKMS module separately, as it is built from its own source package. |
| Pin: release n=`trixie-backports` | Limits the rule to versions from `Trixie Backports`. |
| Pin-Priority: 990 | Makes matching Backports versions preferred candidates without allowing automatic downgrades of installed versions. |

The :any suffix allows the rule to match binary packages of any architecture. This matters for package sets that may include libraries for more than one architecture.

The rule deliberately does not use Package: * and does not make all of `Trixie Backports` the system's target release. Do not broaden the rule to all `non-free` or `contrib` packages, or to unrelated source packages.

Any APT preferences previously created for the kernel and its headers must remain separate from NVIDIA package preferences. Do not remove them to install NVIDIA: DKMS must build the module for the kernel that the system is running.

## 6. Checking APT candidates

Update the indexes after creating the rule:

~~~bash
apt update
~~~

Check available versions and candidates:

~~~bash
apt-cache policy \
    nvidia-driver \
    nvidia-kernel-dkms \
    nvidia-open-kernel-dkms \
    firmware-nvidia-gsp \
    nvidia-smi \
    linux-image-amd64 \
    linux-headers-amd64
~~~

At the review date, the official package pages report these driver versions:

| Archive | Debian package version |
|---|---|
| Debian 13 Stable | 550.163.01-2 |
| Debian 13 `Trixie Backports` | 550.163.01-4~bpo13+1 |

This is a snapshot for the review date, not a version to enter manually into an install command. Use the local `apt-cache policy` output before installing.

For the NVIDIA packages, check:

- the currently installed version;
- versions published in Stable and Backports;
- the priority assigned to each source;
- the APT-selected Candidate;
- consistency between the driver, DKMS module, and `GSP` `firmware` versions.

If Backports is not the candidate with the expected priority, do not continue. Inspect the preference rule:

~~~bash
cat /etc/apt/preferences.d/99-trixie-backports-nvidia-gpu.pref
apt-cache policy
~~~

Make sure that other files in /etc/apt/preferences and /etc/apt/preferences.d/ do not override version selection.

## 7. Kernel headers and DKMS preparation

NVIDIA modules are installed as external kernel modules. DKMS builds them for the installed Linux kernel and can rebuild them when new kernel headers are installed.

First check the kernel actually running and the metapackage candidates:

~~~bash
uname -r
apt-cache policy linux-image-amd64 linux-headers-amd64
~~~

Do not install `linux-headers-amd64` automatically just because the metapackage is absent: with Trixie Backports preferred, it may select Linux 7.3.4 headers that do not match the current Stable 6.12.x kernel.

Check the headers for the running kernel specifically:

~~~bash
dpkg-query -W "linux-headers-$(uname -r)"
apt-cache policy "linux-headers-$(uname -r)"
~~~

If the headers are missing, first verify that APT offers headers with the same ABI version from the appropriate archive. Then simulate installing that exact package:

~~~bash
apt -s install "linux-headers-$(uname -r)"
~~~

Only install the matching header package after reviewing the simulation. Do not substitute headers for a different kernel version.

Check DKMS:

~~~bash
dkms status
~~~

An empty result may simply mean that no external DKMS modules have been installed yet. After installing the driver, a record for NVIDIA and the relevant kernel should appear.

Kernel headers are not required for the graphics API itself, but they are required to build the external NVIDIA module. When updating the kernel through `Trixie Backports`, keep the kernel, its headers, and the NVIDIA module versions consistent.

If APT Preferences still contains `src:linux:any` rules from the AMD or Intel Arc pages, check whether they select Linux 7.3.4 from Backports. Those rules were created for specific graphics stacks and should not automatically be carried over to an NVIDIA configuration. If the kernel Candidate is 7.3.4, do not continue with driver 550.163.01 until compatibility is officially confirmed.

## 8. Choosing and installing the NVIDIA kernel module

### 8.1. Proprietary kernel module — standard option

NVIDIA's proprietary kernel module supports the listed Maxwell, Pascal, Volta, Turing, and newer GPU architectures, provided the exact device is included in the selected driver version's support list.

Simulate the installation:

~~~bash
apt -s install nvidia-driver nvidia-smi
~~~

Carefully review the proposed changes:

- packages to be installed and upgraded;
- the `nvidia-driver` version;
- the selected `nvidia-kernel-dkms` implementation;
- installation of `firmware-nvidia-gsp`;
- any packages that may be removed or replaced.

If the plan is as expected, install:

~~~bash
apt install nvidia-driver nvidia-smi
~~~

`nvidia-driver` pulls in the corresponding user-space libraries and driver components. `firmware-nvidia-gsp` is installed as part of the required dependency chain when needed by the relevant driver package.

### 8.2. NVIDIA open kernel module — alternative option

**Blocking limitation for the currently published Debian packages (checked 10 December 2026).** Do not install the option below using the current Trixie Stable or Trixie Backports candidates. The `nvidia-open-kernel-dkms` versions `550.163.01-2` (Stable) and `550.163.01-4~bpo13+1` (Backports) are among the versions affected by Debian bug [#1143204](https://bugs.debian.org/cgi-bin/bugreport.cgi?bug=1143204): the DKMS build fails against `6.12.100+deb13-amd64` because of the `pci_resize_resource` API change. This can leave kernel packages unconfigured and cause an APT/DPKG upgrade to fail.

The fix was uploaded in source package `nvidia-open-gpu-kernel-modules` version `550.163.01-4.1` (Debian Unstable), but the Trixie Stable and Trixie Backports package pages still list the affected versions as of this review. Therefore, **skip installation of `nvidia-open-kernel-dkms`** until `apt-cache policy nvidia-open-kernel-dkms` offers the fixed build from an archive appropriate for the system. Do not add Unstable solely to obtain this fix. This limitation applies specifically to the open DKMS module; it is not evidence that the proprietary `nvidia-kernel-dkms` has the same defect.

NVIDIA provides an open kernel-module implementation for GPUs based on **Turing and newer** architectures. It is not intended for Maxwell, Pascal, or Volta GPUs.

It is important to distinguish the two parts of the driver:

- the open-source part is the kernel module;
- user-space libraries and the remaining driver components stay binary and are provided by NVIDIA packages in Debian.

Therefore, `nvidia-open-kernel-dkms` is not a fully open-source replacement for the entire `nvidia-driver` package set.

If the exact GPU is supported by the open variant and you deliberately choose it, simulate this alternative plan:

~~~bash
apt -s install nvidia-driver nvidia-open-kernel-dkms nvidia-smi
~~~

Verify that APT selects `nvidia-open-kernel-dkms` as the kernel-module implementation and does not attempt to install the mutually exclusive `nvidia-kernel-dkms` at the same time.

If the simulation shows a valid dependency set, install:

~~~bash
apt install nvidia-driver nvidia-open-kernel-dkms nvidia-smi
~~~

Do not manually install `nvidia-kernel-dkms` together with `nvidia-open-kernel-dkms`. Only one implementation should be selected.

### 8.3. After installation

Check DKMS status:

~~~bash
dkms status
~~~

The output should contain an NVIDIA entry for the kernel against which the module was built. If the build failed, do not proceed to desktop configuration. First check the header/kernel match, kernel version, and DKMS build log.

If `Secure Boot` is disabled, reboot after the module has built successfully so that the system starts with the NVIDIA module loaded:

~~~bash
reboot
~~~

If `Secure Boot` is enabled, do not reboot at this point. Continue to Section 9 first: if MOK import is required, reboot after running `mokutil --import`; that same reboot also allows the NVIDIA module to load. If no new import is needed, perform one reboot after completing Section 9.

## 9. `Secure Boot` and DKMS module signing

On UEFI systems with `Secure Boot` enabled, an external kernel module must have a signature trusted by the `firmware`. Modules shipped directly in Debian kernel packages are signed separately; a locally built NVIDIA DKMS module also needs a valid signature and a trusted key.

If `mokutil` is not installed yet, install it from the official Debian archive:

~~~bash
apt install mokutil
~~~

Check `Secure Boot` status:

~~~bash
mokutil --sb-state
~~~

If `Secure Boot` is disabled, no additional `MOK` enrollment is required to load the module.

If `Secure Boot` is enabled, Debian's DKMS setup provides a Machine Owner Key (`MOK`) mechanism. The keys may be generated automatically during the first DKMS module build. For diagnostics, inspect the key files:

~~~bash
ls -l /var/lib/dkms/mok.*
~~~

If the public certificate `/var/lib/dkms/mok.pub` exists, first check whether it is enrolled:

~~~bash
mokutil --test-key /var/lib/dkms/mok.pub
~~~

This command checks whether the key is present in the enrolled MOK list. If the key is already enrolled, do not import it again: finish this section and perform one reboot before checking the driver in Section 10. If the key is not enrolled yet, request its import:

~~~bash
mokutil --import /var/lib/dkms/mok.pub
~~~

See [mokutil(1), Debian Trixie](https://manpages.debian.org/trixie/mokutil/mokutil.1.en.html) for the command options.

Set a one-time password for the enrollment procedure and reboot. In the EFI `MOK` Manager screen, select the key enrollment operation (Enroll `MOK`), confirm the import, and enter the password set when running `mokutil`.

After booting, check the enrolled keys:

~~~bash
mokutil --list-enrolled
~~~

You can also inspect the module signature:

~~~bash
modinfo -F signer nvidia
~~~

If the key is not generated, cannot be imported, or the module does not load, stop and consult Debian DKMS and `Secure Boot` documentation. Do not disable `Secure Boot` as a universal workaround and do not bypass module-signature verification.

## 10. Verifying the installed driver

After rebooting, open Konsole as the regular KDE user. Graphical and user-space diagnostic commands should not be run from a root session.

Check the kernel version:

~~~bash
uname -r
~~~

Check the driver bound to the NVIDIA GPU:

~~~bash
LC_ALL=C lspci -nnk -d 10de:
~~~

For a device managed by the NVIDIA driver, the expected line is:

~~~text
Kernel driver in use: nvidia
~~~

Check that the NVIDIA driver is operational:

~~~bash
nvidia-smi
~~~

The command should detect the GPU and display its driver version and status.

You can also check the module version:

~~~bash
modinfo -F version nvidia
~~~

To inspect DKMS status and the current-boot kernel log, return to a root session:

~~~bash
su -
dkms status
journalctl -k -b | grep -Ei 'nvidia|NVRM|nouveau|firmware|dkms'
exit
~~~

If `nvidia-smi` reports that it cannot communicate with the driver, check:

- the NVIDIA module status in `dkms` status;
- whether the headers match the running kernel;
- current-boot messages from `journalctl` -k -b;
- `Secure Boot` status and `MOK` enrollment;
- support for the exact model in the installed driver version.

Do not remove system packages or add arbitrary kernel parameters merely because one diagnostic command failed.

## 11. Hybrid graphics: an integrated GPU together with a discrete NVIDIA GPU

If the system has both Intel or AMD integrated graphics and a discrete NVIDIA GPU, one adapter can remain the primary desktop device while NVIDIA is used for selected applications.

NVIDIA documents this mechanism as `PRIME Render Offload`. A graphics application is launched with the required environment variables.

### 11.1. Vulkan and EGL

For Vulkan and EGL applications, set:

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 application-name
~~~

To test with vkcube (from `vulkan-tools`):

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 vkcube
~~~

### 11.2. OpenGL through GLX

For GLX applications, also select the NVIDIA GLX vendor:

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia glxinfo -B
~~~

The glxinfo utility is provided by `mesa-utils`. If required, install it from the official Debian archive:

~~~bash
su -
apt install mesa-utils
exit
~~~

### 11.3. Selecting NVIDIA in Vulkan device enumeration

If a Vulkan application should prefer only the NVIDIA GPU, NVIDIA documents an additional variable:

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 __VK_LAYER_NV_optimus=NVIDIA_only vulkan-application-name
~~~

Set these variables only for the specific applications that should run on NVIDIA. Do not add them globally to /etc/environment or force all applications to use the discrete GPU without a reason.

On a system with a single discrete NVIDIA GPU connected as the primary adapter, `PRIME Render Offload` may not be needed.

## 12. Routine system updates

After installing the driver, update package indexes and installed packages normally:

~~~bash
su -
apt update
apt upgrade
~~~

Review the proposed updates before confirming. If the kernel or NVIDIA driver is updated, verify that the corresponding headers and DKMS module will also be installed or rebuilt.

When a full upgrade is needed, simulate it first:

~~~bash
apt -s full-upgrade
~~~

full-upgrade can remove installed packages, so do not use it without reviewing the proposed changes. If the plan is correct, run:

~~~bash
apt full-upgrade
~~~

Check DKMS status after the update:

~~~bash
dkms status
~~~

After installing a new kernel, reboot to start that kernel and the NVIDIA module built for it.

Do not disable `Trixie Backports` after package installation expecting an automatic return to Stable versions: removing a source does not downgrade already installed packages.

## 13. Limitations and completion criteria

Keep the following limitations in mind:

- Debian Stable and `Trixie Backports` may contain different Debian revisions of the same upstream driver; always check the actual candidate using `apt-cache policy`.
- At the review date, the official `nvidia-driver` package for Trixie and `Trixie Backports` is based on upstream branch 550.163.01. GPU support must be checked against NVIDIA's official list for that exact version.
- Support for a newly released GPU cannot be inferred from support for an earlier generation or a similarly named product.
- The proprietary and open kernel-module variants are mutually exclusive. Do not install both DKMS packages at the same time.
- NVIDIA's open kernel module targets Turing and newer, but the currently published `nvidia-open-kernel-dkms` versions in Trixie Stable/Backports are affected by Debian bug #1143204 on Linux 6.12.100+deb13; see the blocking warning in Section 8.2. The fixed 550.163.01-4.1 version was uploaded to Unstable and must become available from an archive suitable for the system before using this option.
- DKMS builds depend on matching kernel headers. After switching to another kernel, the module must be built for that kernel.
- When `Secure Boot` is enabled, the DKMS module must be signed by a key trusted by the `firmware`. Do not disable `Secure Boot` merely to bypass an error.
- `GSP` `firmware` is a separate `firmware` package; it is not CPU microcode.
- `nvidia-smi` checks availability of the NVIDIA management interface and GPU detection, but does not replace practical testing of KDE, games, and graphics applications.
- In hybrid configurations, `PRIME Render Offload` is set per application. Do not force all applications to use the discrete GPU.
- NVIDIA VDPAU and VA-API are different hardware-video interfaces. The NVIDIA package stack described here includes `nvidia-vdpau-driver`; VA-API procedures for AMD and Intel cannot automatically be applied to NVIDIA.
- Do not run the NVIDIA .run installer on top of Debian packages and do not mix the packaged driver with installation from a third-party repository.
- Do not add a global Package: * rule for `Trixie Backports` or make Backports the system-wide target release just to install the GPU driver.

The configuration is complete when:

- Debian 13 Trixie and `amd64` have been confirmed;
- the exact NVIDIA GPU has been identified by PCI ID and found in the official support list for the relevant driver version;
- the Stable sources contain `main`, `contrib`, `non-free`, and `non-free-firmware`;
- `Trixie Backports` is enabled without duplicate entries and with the required components;
- the APT preference rule is restricted to NVIDIA packages;
- `apt-cache policy` shows the expected versions and candidates;
- `nvidia-driver` and exactly one DKMS kernel-module variant are installed;
- matching headers for the running kernel are installed;
- `dkms` status reports a successful NVIDIA module build for the running kernel;
- when `Secure Boot` is enabled, the module signature is trusted and the `MOK` key is enrolled;
- `lspci` -nnk reports Kernel driver in use: nvidia;
- `nvidia-smi` detects the expected GPU model;
- after updates and reboot, the system boots with the expected kernel and a working driver.

## 14. Official sources

At the review date, the current Debian Stable release is Debian 13 Trixie, point release 13.8, published on 21 November 2026.

### Debian, APT, and Backports

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — official Debian 13 release information.
2. [Updated Debian 13: 13.8 released](https://www.debian.org/News/2026/20261121.en.html) — Debian Project announcement for Debian 13.8.
3. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — purpose, priorities, and use of Backports.
4. [APT preferences(5), Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — APT priorities, matching binaries by source package with src:, and the :any suffix.
5. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — APT source configuration and deb822 format.
6. [APT(8), Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — package update and management commands.

### NVIDIA packages in Debian

7. [Debian Packages — nvidia-driver, Trixie Stable](https://packages.debian.org/trixie/amd64/nvidia-driver) — NVIDIA driver metapackage and dependencies in Stable.
8. [Debian Packages — nvidia-driver, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-driver) — metapackage version and coordinated dependencies in Backports.
9. [Debian Packages — nvidia-kernel-dkms, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-kernel-dkms) — proprietary NVIDIA DKMS kernel module.
10. [Debian Packages — nvidia-open-kernel-dkms, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-open-kernel-dkms) — open NVIDIA DKMS kernel module, header requirements, and supported GPU generations.
11. [Debian Packages — firmware-nvidia-gsp, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/firmware-nvidia-gsp) — GPU System Processor firmware package.
12. [Debian Packages — nvidia-smi, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-smi) — NVIDIA System Management Interface command-line utility.
13. [Debian Packages — linux-headers-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-headers-amd64) — amd64 kernel-header metapackage; at the review date it depends on Linux 7.3.4 headers.
14. [Debian Packages — linux-image-amd64, Trixie Stable](https://packages.debian.org/trixie/amd64/linux-image-amd64) — Stable kernel metapackage and Linux 6.12.x.
15. [Debian Packages — linux-image-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64) — Backports kernel metapackage and Linux 7.3.4.
16. [Debian Changelog — nvidia-graphics-drivers 550.163.01-4~bpo13+1](https://metadata.ftp-master.debian.org/changelogs/non-free/n/nvidia-graphics-drivers/nvidia-graphics-drivers_550.163.01-4~bpo13%2B1_changelog) — records the kernel-module build compatibility patch for Linux 6.17.
17. [Debian Packages — nvidia-open-kernel-dkms, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-open-kernel-dkms) — package description, including its stated tested kernel version limit of Linux 6.18.
18. [Debian Packages — pciutils, Trixie](https://packages.debian.org/trixie/amd64/pciutils) — package providing `lspci`.
19. [Debian Packages — dkms, Trixie](https://packages.debian.org/trixie/dkms) — dynamic kernel-module build framework.
20. [Debian Manpages — dkms(8), Trixie](https://manpages.debian.org/trixie/dkms/dkms.8.en.html) — `dkms status`, `dkms autoinstall`, and MOK handling.

### Official NVIDIA documentation

21. [NVIDIA — Supported NVIDIA GPU Products, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/supportedchips.html) — supported models and PCI IDs for the reviewed driver branch.
22. [NVIDIA — Open Linux Kernel Modules, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/kernel_open.html) — differences between proprietary and open modules, limitations, and GPU-generation support.
23. [NVIDIA — PRIME Render Offload, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/primerenderoffload.html) — official environment variables for running OpenGL, Vulkan, and EGL applications on a discrete NVIDIA GPU.

### DKMS and `Secure Boot` on Debian

24. [Debian Administrator’s Handbook — Compiling a Kernel: DKMS and Secure Boot](https://www.debian.org/doc/manuals/debian-handbook/sect.kernel-compilation.en.html) — external module builds, signing, and MOK enrollment.
25. [Debian Wiki — SecureBoot](https://wiki.debian.org/SecureBoot) — Secure Boot, MOK, and DKMS module signing on Debian.
26. [Debian Packages — mokutil, Trixie](https://packages.debian.org/trixie/mokutil) — Machine Owner Key management utility.
27. [Debian Bug #1143204 — nvidia-open-kernel-dkms fails with Linux 6.12.100](https://bugs.debian.org/cgi-bin/bugreport.cgi?bug=1143204) — affected Stable/Backports versions and the 550.163.01-4.1 fix.

---

Debian, NVIDIA, and the Linux Kernel are independent projects. This page is a Debian Personal Setup Guide resource; it is not official Debian Project or NVIDIA documentation and does not claim their endorsement or affiliation.

## Applying changes and rebooting

Do not perform two consecutive reboots when one is sufficient:

- If `Secure Boot` is disabled, the reboot in Section 8.3 after a successful DKMS module build is sufficient.
- If `Secure Boot` is enabled and the key is not already enrolled (check with `mokutil --test-key` in Section 9), skip the reboot in Section 8.3, run `mokutil --import`, and reboot once. Confirm key enrollment in the EFI MOK Manager. This same reboot also allows the installed NVIDIA module to load.
- If the MOK key is already enrolled and no new import is needed, perform one reboot after completing the checks in Section 9 and before checking the driver in Section 10.

For later updates that install a new kernel or NVIDIA module, reboot after the corresponding DKMS build succeeds so the module can be loaded for the active kernel. MOK enrollment and loading signed modules are documented in the [Debian Wiki — SecureBoot](https://wiki.debian.org/SecureBoot).

