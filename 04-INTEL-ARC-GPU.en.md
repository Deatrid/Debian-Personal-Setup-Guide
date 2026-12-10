<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 04. Intel Arc discrete GPU graphics stack on Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian edition:** [04. Настройка графического стека дискретных Intel Arc GPU в Debian 13 (Trixie)](04-INTEL-ARC-GPU.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie), amd64 architecture, KDE Plasma  
**Current Debian Stable point release at the date of review:** 13.8 (21 November 2026)  
**Review date:** 2026-12-10  
**License:** GPL-3.0-only

> This page describes how to configure discrete Intel Arc graphics on Debian using the kernel driver `i915` or `xe`, Intel firmware, Mesa, Vulkan and, when needed, VA-API. The official Trixie Backports archive is used for selective updates to the kernel, Mesa and graphics firmware. Third-party repositories and Intel driver installers are not required.

## 1. Purpose and scope

The goal is to configure the graphics stack for a discrete Intel Arc GPU on Debian 13 Trixie while keeping Stable as the system base.

This page covers:

- identifying the GPU model and matching kernel driver;
- installing the `firmware-intel-graphics` package;
- updating the Linux kernel and Mesa through official Trixie Backports;
- OpenGL and Vulkan through Mesa;
- hardware video decoding and encoding through Intel Media Driver and VA-API;
- checking GPU operation and selecting a graphics adapter in multi-GPU systems;
- UEFI settings that are important for optimal Intel Arc operation.

The main focus is on discrete Arc Alchemist (A-Series, DG2) and Battlemage (B-Series, BMG) GPUs. Do not automatically apply conclusions about A770 or B580 to Arc Pro or newer generations. First find the exact PCI ID in Intel's hardware tables and check the required kernel version. Intel's tables distinguish initial support from full support; initial experimental support does not mean that the driver is enabled by default or fully validated.

All administrative commands are run in Konsole from a separate root session obtained with `su -`. Graphical diagnostic utilities such as `vainfo` and `vulkaninfo` are run after leaving the root session, as the regular KDE user.

This page covers the desktop and gaming graphics stack. Intel oneAPI, Level Zero, OpenCL, compute libraries and development tools are outside its scope: they form a separate software stack with their own requirements and installation procedures. Overclocking, voltage changes and VBIOS flashing are also not covered.

## 2. Components of the Intel Arc graphics stack

| Layer | Debian or project component | Purpose |
|---|---|---|
| Kernel driver | `i915` or `xe` | Controls the GPU at the Linux kernel level. The appropriate driver depends on the device generation and model. |
| Kernel and modules | `linux-image-amd64`, `linux-modules-amd64` | Kernel and module metapackages for amd64. The kernel version is particularly important for newer Arc generations. |
| Intel firmware | `firmware-intel-graphics` | Intel binary firmware package from the `non-free-firmware` component. Debian's package contents include, among others, firmware files for DG2 and Battlemage. |
| OpenGL / DRI | `libgl1-mesa-dri` | Mesa DRI modules for hardware-accelerated OpenGL. |
| Vulkan | `mesa-vulkan-drivers` | Mesa Vulkan drivers, including the Intel ANV driver for supported GPUs. |
| VA-API | `intel-media-va-driver` | Intel Media Driver's free-kernel build for hardware video decoding, encoding and processing. |
| Alternative VA-API build | `intel-media-va-driver-non-free` | Intel Media Driver build with additional non-free media-kernel binaries. It is available from the `non-free` component and is not mandatory. |
| PCI diagnostics | `pciutils` | Provides `lspci` for inspecting the device's PCI ID and bound driver. |
| VA-API diagnostics | `vainfo` | Displays the VA-API driver in use and its available profiles. |
| Vulkan diagnostics | `vulkan-tools` | Provides `vulkaninfo` to inspect available Vulkan devices and capabilities. |

The `firmware-intel-graphics` package is in the `non-free-firmware` component. Debian's published package contents include files for DG2 graphics, such as `i915/dg2_...`, and Battlemage, such as `i915/bmg_dmc.bin` and `xe/bmg_...`. Do not confuse this package with Intel CPU microcode: it contains firmware for graphics devices. Mesa's documentation for the Intel ANV Vulkan driver also notes that GuC firmware is required by the 3D stack starting with 12th-generation Intel (Alder Lake-P) and Arc Alchemist products. Use the firmware supplied by Debian; if problems occur, inspect kernel messages about GuC loading.

Mesa and Intel Media Driver have different roles. Mesa provides graphics libraries and Vulkan, while Intel Media Driver is a separate VA-API backend. Installing `mesa-vulkan-drivers` does not install Intel Media Driver and does not replace `intel-media-va-driver`.

## 3. Prerequisites and system checks

Before proceeding, make sure that:

- the official APT sources have been configured as described on the first guide page;
- the system runs Debian 13 with the codename `trixie`;
- the system architecture is `amd64`;
- the official sources provide the `main` and `non-free-firmware` components;
- `apt update` completes without errors;
- APT Preferences contains no unknown or conflicting rules.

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

If a different Debian release or architecture is installed, do not apply the APT rules below without adapting them.

Install the PCI diagnostic utility if it is not already present:

~~~bash
apt install pciutils
~~~

Identify graphics PCI devices and their bound drivers:

~~~bash
LC_ALL=C lspci -nnk | grep -A3 -E 'VGA compatible controller|3D controller|Display controller'
~~~

Find the discrete Intel Arc device in the output. The PCI ID appears in square brackets, for example `[8086:56a0]`. Intel's tables generally use the last four hexadecimal digits of the device ID — `56a0` in this example.

Then inspect Intel devices and their currently bound drivers:

~~~bash
lspci -nnk -d 8086:
~~~

The following lines have different meanings:

- `Kernel driver in use:` — the driver currently controlling the device;
- `Kernel modules:` — modules that may support the device; this line alone does not prove that a module is bound to it.

Match the PCI ID against Intel's official [Supported Hardware](https://dgpu-docs.intel.com/overview/hardware-table.html) table and the relevant [i915 KMD](https://dgpu-docs.intel.com/overview/supported-hardware/i915-driver-gpus.html) or [Xe KMD](https://dgpu-docs.intel.com/legacy/supported-hardware/xe-driver-gpus.html) table.

For common discrete models:

| GPU family | Examples | Kernel driver listed in Intel's tables |
|---|---|---|
| Arc A-Series / Alchemist (DG2) | A770, A750, A580, A380, A310 | `i915` |
| Arc B-Series / Battlemage (BMG) | B580, B570 | `xe` |

This table does not replace checking the PCI ID. Arc Pro product lines and newer generations may have different combinations of architecture, driver and minimum kernel version. Intel's documentation also has separate Ubuntu version columns; these must not be interpreted as a direct Debian compatibility table. For Debian, check the PCI ID, Linux kernel version and actual driver operation on the installed system.

**Do not force-load `i915` or `xe`, and do not use `force_probe` as a universal fix.** Intel notes that devices in the initial-support stage may require `force_probe=PCI_ID`, but such support may remain experimental. Use this parameter only when Intel's table explicitly identifies it as necessary for the exact device and kernel version.

Check the running kernel version:

~~~bash
uname -r
~~~

If the Arc model requires a kernel newer than the one installed from Debian Trixie Stable, use the official Backports archive described below. Do not try to compensate for an outdated kernel by installing random modules from a third-party repository.

## 4. UEFI and Resizable BAR settings

Correct platform firmware settings are important for discrete Intel Arc GPUs, in addition to installing the required packages. Intel identifies Resizable BAR (Re-Size BAR) as a condition for optimal performance with Arc A-Series and B-Series graphics. Intel separately clarifies that an A-Series card can still work without Resizable BAR, but performance will not be optimal.

Check the motherboard manufacturer's documentation and UEFI firmware. For a supported configuration, Intel recommends:

- enabling UEFI boot mode;
- disabling CSM / Legacy Boot;
- enabling `Above 4G Decoding`;
- enabling `Re-Size BAR Support` (sometimes called Resizable BAR, Smart Access Memory or another vendor-specific name);
- using up-to-date motherboard firmware that supports Re-Size BAR.

These are BIOS/UEFI settings, not APT settings or a Debian package. Do not change the boot mode blindly: if Debian was installed in Legacy/MBR mode, switching to UEFI without preparing the bootloader may make the system unbootable.

## 5. Enabling official Trixie Backports

If Trixie Backports has already been enabled, do not add the source again. First inspect existing entries:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

If an entry already exists, check its URI, suite, components and `Signed-By` path. Do not create a duplicate.

If Backports has not been enabled, create a separate deb822 file:

~~~bash
cat > /etc/apt/sources.list.d/debian-backports.sources <<'EOF'
Types: deb
URIs: https://deb.debian.org/debian
Suites: trixie-backports
Components: main non-free-firmware
Enabled: yes
Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp
EOF
~~~

Set standard read permissions:

~~~bash
chmod 644 /etc/apt/sources.list.d/debian-backports.sources
~~~

The components are:

- `main` — the Linux kernel, Mesa, Intel Media Driver and other free Debian packages;
- `non-free-firmware` — the `firmware-intel-graphics` package;
- `trixie-backports` — Backports specifically for Debian 13 Trixie;
- `Signed-By` — the Debian archive keyring file supplied by `debian-archive-keyring`.

Source package indexes (`deb-src`) are not required for ordinary installation and updates of binary packages.

Update the local indexes:

~~~bash
apt update
~~~

If the command fails, first correct the source entry or signature verification problem. Do not disable archive authentication.

## 6. Selectively increasing APT priority

By default, Trixie Backports packages are not intended for automatic bulk upgrades of the stable system. In a typical configuration without a target release, Backports versions have priority 100, while versions from the regular Debian archive have priority 500.

The rules raise priority for binary packages built from the `linux-signed-amd64`, `linux`, and `mesa` source packages, together with the specific Intel firmware binary package. The entire Backports archive is not made the system's target release. All three `src:` rules (`src:linux-signed-amd64:any`, `src:linux:any`, and `src:mesa:any`) are source-package selectors: each matches all binary packages built from its respective source package, not only the metapackages and graphics drivers listed below.

Create a separate APT Preferences file:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-intel-arc-gpu.pref <<'EOF'
Explanation: Prefer Trixie Backports for the Intel Arc kernel, Mesa graphics stack, and Intel graphics firmware.
Package: src:linux-signed-amd64:any src:linux:any src:mesa:any firmware-intel-graphics
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Set standard file permissions:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-intel-arc-gpu.pref
~~~

The rule components mean:

| Element | Purpose |
|---|---|
| `src:linux-signed-amd64:any` | Binary packages built from the `linux-signed-amd64` source package, including amd64 kernel metapackages. |
| `src:linux:any` | All binary packages built from the `linux` source package, including versioned kernel images, modules and headers, as well as other binary outputs from that source package. |
| `src:mesa:any` | All binary packages built from the Mesa source package, including DRI, OpenGL, Vulkan and other Mesa components. |
| `firmware-intel-graphics` | Only the specific Intel graphics firmware binary package. |
| `Pin: release n=trixie-backports` | Restricts the rule to versions from Trixie Backports. |
| `Pin-Priority: 990` | Makes matching Backports versions preferred candidates without automatically permitting downgrades. |

Two kernel source selectors are listed: the `linux-image-amd64` metapackage is built from `linux-signed-amd64`, while versioned module and header packages are built from `linux`. The `:any` suffix allows matching binary packages for different architectures, when they are built from the specified source package.

For firmware, the rule deliberately names the `firmware-intel-graphics` binary package rather than the entire `firmware-nonfree` source package. The latter also includes firmware unrelated to Intel Arc.

**Important limitation:** all three source-package selectors have a wider scope than individual binary package names. `src:linux-signed-amd64:any`, `src:linux:any`, and `src:mesa:any` match all binary packages built from their respective source packages, including ancillary packages if installed. This does not upgrade all of Backports, but it may affect components beyond the active graphics driver. Before updating, review the complete APT transaction and candidates for installed packages.

The `intel-media-va-driver` package is deliberately not included in this rule. It is installed separately for VA-API, and the availability of a Backports version must be checked in APT's actual output. Do not raise the priority of all packages from `intel-media-driver` or `firmware-nonfree` without checking which binary packages would be affected.

Priorities may differ if an APT target release or other Preferences rules are configured. Check APT's actual decision with `apt-cache policy`.

## 7. Checking APT candidates

Update the package indexes after creating the rule:

~~~bash
apt update
~~~

Check available versions of the main components:

~~~bash
apt-cache policy \
    linux-image-amd64 \
    linux-modules-amd64 \
    linux-headers-amd64 \
    firmware-intel-graphics \
    libgl1-mesa-dri \
    mesa-vulkan-drivers \
    intel-media-va-driver \
    intel-media-va-driver-non-free
~~~

For the kernel, Mesa and `firmware-intel-graphics`, a Trixie Backports version should have the expected priority of 990 when it is published in the archive and is not overridden by a more specific rule. Also check the `Candidate:` line.

In APT's output, check:

- the installed version;
- versions available from Stable and Backports;
- the priority assigned to each source;
- the version selected as the `Candidate`.

If priorities or candidates differ from what is expected, do not proceed with installation. Check the rule and the overall policy:

~~~bash
cat /etc/apt/preferences.d/99-trixie-backports-intel-arc-gpu.pref
apt-cache policy
~~~

Make sure that no other rules in `/etc/apt/preferences` or `/etc/apt/preferences.d/` alter version selection.

## 8. Installing and updating the main Intel Arc components

Before installation, simulate the proposed transaction:

~~~bash
apt -s install \
    linux-image-amd64 \
    linux-modules-amd64 \
    firmware-intel-graphics \
    libgl1-mesa-dri \
    mesa-vulkan-drivers \
    vulkan-tools \
    pciutils
~~~

Simulation does not install packages. Read the list of packages to be installed, upgraded, replaced or removed. If the plan is correct, run the installation:

~~~bash
apt install \
    linux-image-amd64 \
    linux-modules-amd64 \
    firmware-intel-graphics \
    libgl1-mesa-dri \
    mesa-vulkan-drivers \
    vulkan-tools \
    pciutils
~~~

The main packages serve the following purposes:

- `linux-image-amd64` — a metapackage that allows APT to track subsequent amd64 kernel releases;
- `linux-modules-amd64` — the amd64 kernel modules metapackage; in Backports it is associated with the matching kernel release;
- `firmware-intel-graphics` — Intel binary graphics firmware;
- `libgl1-mesa-dri` — Mesa modules for accelerated graphics;
- `mesa-vulkan-drivers` — Mesa Vulkan drivers;
- `vulkan-tools` — Vulkan diagnostic tools;
- `pciutils` — the `lspci` command.

A standard KDE installation already includes some Mesa components as dependencies of the graphical environment. Do not manually install every Mesa package just to update it: APT should resolve the dependencies of the selected metapackages and graphics components. Always inspect the complete transaction before confirming installation.

### 8.1. Kernel headers

Kernel headers are not required for the normal operation of the in-tree `i915` and `xe` drivers. They may be needed to build external modules, for example when using DKMS.

If such modules are actually used, install the metapackage:

~~~bash
apt install linux-headers-amd64
~~~

Do not install kernel headers solely for Mesa or the in-kernel Intel Arc driver.

## 9. Checking the kernel driver and firmware loading

After installing the updated kernel and firmware, reboot the computer:

~~~bash
reboot
~~~

After Debian has started, open Konsole and obtain a root session:

~~~bash
su -
~~~

Check the running kernel version:

~~~bash
uname -r
~~~

Repeat the check of Intel devices:

~~~bash
LC_ALL=C lspci -nnk -d 8086:
~~~

The discrete Arc GPU should show a `Kernel driver in use:` line with the driver matching Intel's hardware table. For Alchemist this is usually `i915`; for Battlemage it is `xe`. If the expected driver is not bound, do not proceed to configure VA-API and Vulkan until the cause is understood.

Inspect messages from the current boot related to graphics and firmware:

~~~bash
journalctl -b -k | grep -iE 'i915|xe|firmware|drm'
~~~

Look for firmware-loading errors, GPU initialization errors and driver failures. The mere presence of messages containing a module name does not guarantee successful initialization; assess the complete messages and compare them with the exact device model.

Inspect the available DRM devices:

~~~bash
ls -l /dev/dri/
ls -l /dev/dri/by-path/
~~~

A `renderD*` device node is used by user-space applications for rendering and hardware acceleration. On a multi-GPU system, determine which PCI address corresponds to each render node: the symbolic links in `/dev/dri/by-path/` help match a device to its PCI address.

If the driver does not work:

1. check the exact PCI ID and the required kernel version in Intel's table again;
2. check whether `firmware-intel-graphics` is installed and whether firmware for the GPU is available;
3. inspect the current boot log;
4. check whether kernel boot parameters or module configuration prevent the device from being initialized.

Do not manually copy individual firmware files into system directories or download them from random repositories. Do not add multiple conflicting kernel parameters for `i915` and `xe`.

## 10. Extended VA-API support

VA-API is a Linux interface for hardware-accelerated video processing. Intel Media Driver provides a user-space driver for hardware video decoding, encoding and processing. Available profiles and operations depend on the specific GPU, media engine generation, firmware, kernel, Media Driver version and application.

Debian 13 Trixie provides the following package:

~~~bash
apt-cache policy intel-media-va-driver
~~~

Install the free-kernel build of Intel Media Driver and the diagnostic utility:

~~~bash
apt install intel-media-va-driver vainfo
~~~

Debian's `intel-media-va-driver` package is the Free Kernel Build of Intel Media Driver. The upstream documentation for `intel-media-25.2.3` lists Alchemist (DG2) and Battlemage (BMG) among its supported platforms. Debian Trixie provides package version `25.2.3+dfsg1-1`. Support for a GPU generation does not mean that every codec and mode is available on every model: check the actual `vainfo` output.

Leave the root session:

~~~bash
exit
~~~

In the regular KDE user session, check VA-API:

~~~bash
vainfo
~~~

To explicitly select Intel Media Driver for a one-time test, run:

~~~bash
LIBVA_DRIVER_NAME=iHD vainfo
~~~

Do not add `LIBVA_DRIVER_NAME=iHD` to global environment variables without a specific need: it forces Intel Media Driver and may be undesirable for applications that need another VA-API driver.

On systems with multiple GPUs, make sure that you are checking the intended device. A plain `vainfo` invocation may select the default render node; to diagnose a specific card, use its corresponding `/dev/dri/renderD*` node after matching its PCI address against `/dev/dri/by-path/` and the options supported by the installed `vainfo` version.

### 10.1. Optional Intel Media Driver build with non-free media kernels

Intel upstream distinguishes two Media Driver builds:

- **Free Kernel Build** — open media kernels; Debian provides it as `intel-media-va-driver` from the `main` component;
- **Full Feature Build** — includes additional non-free binary media kernels; Debian provides it as `intel-media-va-driver-non-free` from the `non-free` component.

The Full Feature Build is not required for normal operation of the graphics stack, Mesa, OpenGL or Vulkan. It is a separate VA-API driver option. Before using it, review the licensing terms for the non-free components and check which features are actually needed by your GPU and applications.

This guide's default APT configuration does not enable the `non-free` component. If you deliberately choose the Full Feature Build, add `non-free` to the `Components` field of the existing Debian Trixie Stable sources while preserving `main` and `non-free-firmware`. Then update the indexes and check the package:

~~~bash
apt update
apt-cache policy intel-media-va-driver-non-free
~~~

Only after checking the available version and understanding the licensing terms should you install it:

~~~bash
apt install intel-media-va-driver-non-free
~~~

Do not install both Media Driver builds at the same time without understanding how they replace one another. Choose one option and check the actual profiles again with `vainfo` after installation.

## 11. Checking Vulkan and selecting a GPU

The `mesa-vulkan-drivers` package provides Mesa Vulkan drivers, while `vulkan-tools` provides `vulkaninfo`. Run it as the regular KDE user, not from the root session.

~~~bash
vulkaninfo --summary
~~~

Find Intel Arc in the device list and verify that the expected Vulkan device is available. The presence of the device in `vulkaninfo` confirms basic Vulkan discovery, but does not replace testing a specific game or application.

### 11.1. Systems with multiple graphics adapters

If the system has both an Intel iGPU and a discrete Arc GPU, both can be available at the same time. Having two GPUs does not combine their compute power: an application usually uses the selected graphics adapter unless it specifically implements multi-GPU operation.

If the monitor is connected to Arc and it is the default GPU, a separate adapter selection is usually unnecessary for regular applications.

Mesa provides the `DRI_PRIME` environment variable to select a GPU other than the default one. Example: launch an application on the first detected non-default GPU:

~~~bash
DRI_PRIME=1 application-name
~~~

The value `1` means the first GPU other than the default GPU. It does not guarantee that this is the discrete Arc card if the system has multiple adapters.

A more precise method is to specify the device's PCI address in Mesa's syntax. Get the address from `lspci`, then replace the example with the actual value:

~~~bash
DRI_PRIME=pci-0000_03_00_0 application-name
~~~

In this example, `0000:03:00.0` is only a placeholder address. Do not copy it without checking your own system.

For Vulkan, the enumeration order of physical devices can be changed or the visible device list can be restricted to the selected adapter:

~~~bash
env DRI_PRIME='1!' vulkaninfo --summary
~~~

Here `1` is an example index for a non-default GPU, and `!` asks Mesa to expose only the selected device to the Vulkan application. If there are multiple GPUs, first make sure the index corresponds to the Arc card.

`DRI_PRIME` applies to Mesa OpenGL and Vulkan. It does not guarantee selection of the same adapter for VA-API: a video application may use a separate render node or its own acceleration settings.

## 12. Routine system updates

Package installation and update commands require root privileges. Open Konsole and obtain a root session:

~~~bash
su -
~~~

After configuring the Backports source and APT Preferences, update the indexes and install available upgrades:

~~~bash
apt update
apt upgrade
~~~

With the selected APT policy, newer versions of installed kernel, Mesa and `firmware-intel-graphics` packages may be upgraded from Trixie Backports without specifying `-t trixie-backports` in every command.

If some packages are held back, first find out why and run only a simulation of the full upgrade:

~~~bash
apt -s full-upgrade
~~~

Check every proposed package removal, replacement and dependency change. If the plan is clear and acceptable, the full upgrade can be run separately:

~~~bash
apt full-upgrade
~~~

The `full-upgrade` command may remove installed packages, so do not use it without reviewing the proposed plan.

After a kernel update, reboot the system to start the new kernel. After a Mesa update, restart graphical applications or the KDE user session so that they load the updated libraries.

## 13. Limitations and completion criteria

Keep the following limitations in mind:

- Trixie Backports does not receive the same level of testing as the Debian stable archive; Backports are maintained on a best-effort basis.
- Intel Arc support depends on the exact model, PCI ID, GPU generation, kernel driver and kernel version. The Arc name alone does not guarantee identical requirements across generations.
- Intel's tables distinguish initial and full support. Do not treat experimental support as equivalent to fully enabled and validated support.
- `firmware-intel-graphics`, the `i915` or `xe` kernel driver, Mesa and Intel Media Driver are related but independent parts of the graphics stack.
- The `src:mesa:any` rule raises priority for all Mesa binary packages, not only Intel components.
- The presence of firmware or a VA-API driver does not guarantee support for every codec, profile or mode on a particular GPU model.
- Having Vulkan tools and detecting a device do not replace testing applications and games.
- Resizable BAR is a platform UEFI setting for optimal performance; it cannot be enabled by installing a Debian package.
- Disabling Backports in the APT sources does not automatically return installed packages to versions from the main Trixie archive.
- Do not add a global `Package: *` rule for Backports or make Trixie Backports the system's target release just to update the GPU.
- Do not use third-party driver repositories, universal installation scripts or arbitrary firmware builds instead of Debian packages.

The setup is complete when:

- Debian 13 Trixie and amd64 architecture have been confirmed;
- the installed Intel Arc GPU has been identified by PCI ID;
- the supported kernel driver and required Linux kernel version have been checked;
- the official APT sources include `main` and `non-free-firmware`;
- Trixie Backports is enabled without duplicate entries;
- the Preferences rule is limited to the kernel, Mesa and the specific `firmware-intel-graphics` binary package;
- `apt-cache policy` shows the expected candidates and priorities;
- `firmware-intel-graphics` is installed;
- `lspci -nnk` shows the expected bound `i915` or `xe` driver;
- the current boot log contains no unresolved GPU initialization or required firmware loading errors;
- `vulkaninfo --summary` detects the expected Vulkan device;
- `vainfo` shows an available Intel VA-API driver and actual profiles, when hardware video acceleration is required;
- after updating and rebooting, the system runs the expected kernel.

## 14. Official sources

At the date of review, the current Debian Stable release is Debian 13 Trixie, point release 13.8 from 21 November 2026.

### Debian and APT

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — information about the current release and supported architectures.
2. [Updated Debian 13: 13.8 released](https://www.debian.org/News/2026/20261121.en.html) — the Debian Project's official announcement of Debian 13.8.
3. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — the purpose of Backports, priority policy and limitations.
4. [APT preferences(5), Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — APT priorities, binary package matching by source package with `src:` and the `:any` suffix.
5. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — deb822 format and APT source fields.
6. [APT(8), Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — behavior of the `apt upgrade` and `apt full-upgrade` commands.

### Intel Arc support and kernel drivers

7. [Intel Xe GPU Software — Supported Hardware](https://dgpu-docs.intel.com/overview/hardware-table.html) — identify the exact GPU by PCI ID, architecture, driver and kernel version.
8. [Intel — i915 KMD Driver GPUs](https://dgpu-docs.intel.com/overview/supported-hardware/i915-driver-gpus.html) — GPUs supported by the `i915` kernel driver and initial/full support information.
9. [Intel — Xe KMD Driver GPUs](https://dgpu-docs.intel.com/legacy/supported-hardware/xe-driver-gpus.html) — GPUs supported by the `xe` kernel driver and kernel version requirements.
10. [Linux Kernel Documentation — Intel i915](https://docs.kernel.org/gpu/i915.html) — documentation for the Intel i915 kernel driver.
11. [Linux Kernel Documentation — Intel Xe](https://docs.kernel.org/gpu/xe/) — documentation for the Intel Xe kernel driver.

### Debian firmware and graphics libraries

12. [Debian Packages — firmware-intel-graphics, Trixie](https://packages.debian.org/trixie/firmware-intel-graphics) — Intel graphics firmware package and archive component.
13. [Debian Packages — firmware-intel-graphics, Trixie Backports](https://packages.debian.org/trixie-backports/firmware-intel-graphics) — Intel firmware package in Backports.
14. [Debian AppStream — firmware-intel-graphics](https://appstream.debian.org/trixie/non-free-firmware/metainfo/firmware-intel-graphics.html) — package metadata and hardware identifiers and firmware files, including DG2 and Battlemage.
15. [Debian Packages — libgl1-mesa-dri, Trixie](https://packages.debian.org/trixie/libgl1-mesa-dri) — Mesa DRI modules for accelerated graphics.
16. [Debian Packages — libgl1-mesa-dri, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/libgl1-mesa-dri) — Mesa DRI version in Backports.
17. [Debian Packages — mesa-vulkan-drivers, Trixie](https://packages.debian.org/trixie/mesa-vulkan-drivers) — Mesa Vulkan drivers in Stable.
18. [Debian Packages — mesa-vulkan-drivers, Trixie Backports](https://packages.debian.org/trixie-backports/mesa-vulkan-drivers) — Mesa Vulkan drivers in Backports.

### VA-API and diagnostics

19. [Debian Packages — intel-media-va-driver, Trixie](https://packages.debian.org/trixie/intel-media-va-driver) — free Intel VA-API driver from the `main` component.
20. [Intel Media Driver — README, release intel-media-25.2.3](https://github.com/intel/media-driver/blob/intel-media-25.2.3/README.md) — supported platforms, including DG2/Alchemist and BMG/Battlemage, and the differences between Free Kernel Build and Full Feature Build.
21. [Debian Packages — intel-media-va-driver-non-free, Trixie](https://packages.debian.org/trixie/intel-media-va-driver-non-free) — alternative Full Feature Build in the `non-free` component.
22. [Debian Packages — vainfo, Trixie](https://packages.debian.org/trixie/vainfo) — VA-API diagnostic utility.
23. [Debian Packages — vulkan-tools, Trixie](https://packages.debian.org/trixie/vulkan-tools) — Vulkan tools, including `vulkaninfo`.
24. [Debian Packages — pciutils, Trixie](https://packages.debian.org/trixie/pciutils) — package providing `lspci`.
25. [Mesa Documentation — ANV](https://docs.mesa3d.org/drivers/anv.html) — documentation for Mesa's Intel Vulkan driver and GuC firmware runtime requirements for the listed generations.

### UEFI and Resizable BAR settings

26. [Intel — Arc A-Series Desktop Quick Start Guide](https://www.intel.com/content/www/us/en/support/articles/000091128/graphics/intel-arc-dedicated-graphics-family.html) — platform configuration, UEFI, Above 4G Decoding and Re-Size BAR for A-Series.
27. [Intel — Arc B-Series Desktop Quick Start Guide](https://www.intel.com/content/www/us/en/support/articles/000091128/graphics/intel-arc-discrete-graphics-family.html) — B-Series platform requirements, including Re-Size BAR enabled.
28. [Intel — Do You Need a Resizable BAR to Use Intel Arc A-Series Graphics?](https://www.intel.com/content/www/us/en/support/articles/000092416/graphics.html) — clarification of A-Series operation without Resizable BAR and its effect on optimal performance.

### Kernel packages in Backports

29. [Debian Packages — linux-image-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64) — Linux kernel metapackage for amd64.
30. [Debian Packages — linux-modules-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-modules-amd64) — kernel modules metapackage for amd64.

---

This page describes the standard Intel Arc graphics stack using Debian packages. Separate compute APIs, optimization for specific games, power profiles and fine-tuning of individual applications are outside the scope of this stage of the guide.

## Applying changes and rebooting

This procedure already includes a reboot after installing the kernel and graphics firmware in Section 9. Perform it once after package installation, then verify the active kernel and driver binding. No additional reboot is needed after the VA-API and Vulkan checks unless you installed further system components that require a new boot.

If you changed UEFI settings in Section 4, such as enabling Above 4G Decoding or Re-Size BAR, save the firmware settings and restart the computer so the motherboard firmware can apply them. This is a separate UEFI-level action; the reboot in Section 9 is for activating the installed kernel and updated graphics firmware.

If only user-space Mesa libraries were updated, with no kernel or firmware changes, a full system reboot is normally unnecessary. Restart the applications that use the graphics stack.

