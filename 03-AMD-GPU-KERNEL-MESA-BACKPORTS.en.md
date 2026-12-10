<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 03. AMD GPU: configuring and updating the graphics stack on Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [03. Настройка и обновление графического стека AMD GPU в Debian 13 (Trixie)](03-AMD-GPU-KERNEL-MESA-BACKPORTS.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie), amd64 architecture, KDE Plasma  
**Current Debian Stable point release at review date:** 13.8 (21 November 2026)  
**Reviewed:** 2026-12-10  
**License:** GPL-3.0-only

> This page covers the native AMD graphics stack on Debian 13: the `amdgpu` kernel driver, AMD firmware, Mesa libraries, VA-API and Vulkan; it also discusses Intel integrated graphics in hybrid systems. The official Trixie Backports archive is used to selectively obtain newer kernel, Mesa, AMD graphics firmware and, where applicable, Intel graphics firmware. No third-party repositories are required.

## 1. Purpose and scope

The goal is to configure and maintain AMD graphics using Debian packages while keeping Debian 13 Trixie as the system base.

The following parts of the graphics stack are covered:

- the Linux kernel and its built-in `amdgpu` driver;
- the `firmware-amd-graphics` package;
- the `firmware-intel-graphics` package when applicable to an Intel integrated GPU;
- Mesa user-space graphics components;
- VA-API for hardware-accelerated video decoding and other supported video-processing operations;
- Vulkan through Mesa drivers, including RADV;
- selective updates of these components through the official Trixie Backports archive;
- use of Intel or AMD integrated graphics alongside a discrete AMD GPU, including per-application GPU selection.

This procedure targets Debian 13 amd64 and modern AMD GPUs supported by the `amdgpu` kernel driver. The Linux Kernel documentation describes support for GCN, RDNA and CDNA families. Older AMD models may use a different driver, such as `radeon`; therefore, verify the driver actually bound to the hardware.

All administrative commands are run in Konsole from a separate root session started with `su -`. The graphical diagnostic tools `vainfo` and `vulkaninfo` must be run after leaving the root session, as the regular KDE user.

The main part of this page configures the standard graphics stack and does not provide general overclocking or voltage-tuning instructions. The exception is the separate personal experimental profile in section 11.5, explicitly marked for use at the reader's own risk. VBIOS flashing, ROCm and the compute stack are outside the scope; AMDGPU-PRO proprietary user-space drivers are not installed. The procedure uses components supplied by Debian and Mesa.

## 2. Components of the AMD graphics stack

| Layer | Debian package or project component | Purpose |
|---|---|---|
| Kernel driver | `amdgpu` | Manages supported AMD GPUs at the Linux kernel level. It is a kernel module, not a separate Mesa user-space package. |
| Kernel and modules | `linux-image-amd64`, `linux-modules-amd64` | `linux-image-amd64` is the amd64 kernel metapackage in Stable and Backports; the separate `linux-modules-amd64` module metapackage was added in Trixie Backports. |
| AMD firmware | `firmware-amd-graphics` | Binary firmware for AMD/ATI graphics and NPU devices supported by the relevant drivers. |
| Intel firmware (optional) | `firmware-intel-graphics` | Binary firmware for supported Intel integrated GPUs and IPUs. |
| Graphics libraries | Mesa | User-space implementations of graphics APIs and drivers used by applications and the desktop environment. |
| VA-API | `mesa-va-drivers`, `mesa-libgallium` | VA-API support in the applicable Mesa drivers. The package layout depends on the Mesa release. |
| Vulkan | `mesa-vulkan-drivers` | Vulkan drivers provided by Mesa. For supported AMD GPUs, Mesa provides the RADV driver. |
| VA-API diagnostics | `vainfo` | Displays information about the available VA-API driver and supported profiles. |
| Vulkan diagnostics | `vulkan-tools` | Provides the `vulkaninfo` utility for inspecting the available Vulkan configuration. |

The `firmware-amd-graphics` package is built from the `firmware-nonfree` source package and belongs to the `non-free-firmware` archive component. It contains firmware for AMD/ATI graphics and NPU devices supported by the `radeon`, `amdgpu`, `amdxdna` and `r128` drivers. It is not an AMD CPU microcode package or a universal package for every type of AMD firmware.

Mesa packages belong to the `main` component. A standard Debian desktop installation normally already installs many Mesa components as desktop dependencies. There is no need to install every Mesa package manually just to update the stack.

## 3. Prerequisites and system checks

Before continuing:

- configure the official APT sources as described on the first guide page;
- use Debian 13, codenamed `trixie`;
- make sure the main archive includes the `main` component;
- make sure the `non-free-firmware` component is available for AMD graphics firmware;
- if Intel integrated graphics is used, make sure the `firmware-intel-graphics` package is available in `non-free-firmware`;
- ensure that `apt update` completes without errors;
- check that APT Preferences contains no unknown or conflicting rules.

Open Konsole and start a root session:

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

Check whether Trixie Backports is already enabled:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

If an entry already exists, do not create a duplicate. Check its URI, suite, components and `Signed-By` path. The procedure below uses the official Debian archive with the `main` and `non-free-firmware` components.

## 4. Enabling official Trixie Backports

If Trixie Backports is not enabled yet, create a separate deb822 file:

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

The fields are used as follows:

- `main` — the Linux kernel, Mesa and other free Debian packages;
- `non-free-firmware` — the `firmware-amd-graphics` package and, when required for Intel integrated graphics, `firmware-intel-graphics`;
- `trixie-backports` — Backports specifically for Debian 13 Trixie;
- `Signed-By` — the Debian archive keyring file provided by `debian-archive-keyring`.

Source indexes (`deb-src`) are not required for normal installation and updates of binary packages.

Refresh the local indexes:

~~~bash
apt update
~~~

If the command reports an error, fix the source entry or signature-verification problem first. Do not disable archive authentication.

## 5. Selectively raising APT priority

By default, Trixie Backports packages are not intended for automatic bulk upgrades of a stable system. In a typical configuration without a target release, Backports packages receive priority 100, while ordinary Debian versions receive priority 500.

The rules raise priority for binary packages built from the `linux-signed-amd64`, `linux`, and `mesa` source packages, together with the specific AMD firmware binaries and, where applicable, Intel firmware. The entire Backports archive is not made the system target release. All three `src:` rules (`src:linux-signed-amd64:any`, `src:linux:any`, and `src:mesa:any`) are source-package selectors: each matches all binary packages built from its respective source package, not only the metapackages and graphics drivers listed below.

Create a separate APT Preferences file:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-amd-gpu.pref <<'EOF'
Explanation: Prefer Trixie Backports for the AMD graphics stack and optional Intel iGPU firmware.
Package: src:linux-signed-amd64:any src:linux:any src:mesa:any firmware-amd-graphics firmware-intel-graphics
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Set standard permissions:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-amd-gpu.pref
~~~

Rule description:

| Element | Purpose |
|---|---|
| `src:linux-signed-amd64:any` | Binary packages built from the `linux-signed-amd64` source package, including amd64 metapackages and signed kernel images. |
| `src:linux:any` | All binary packages built from the `linux` source package, including versioned kernel images, modules and headers, as well as other binary outputs from that source package. |
| `src:mesa:any` | All binary packages built from the Mesa source package, including installed graphics libraries and drivers. |
| `firmware-amd-graphics` | Only the AMD/ATI graphics and NPU firmware binary package. |
| `firmware-intel-graphics` | Firmware for supported Intel integrated GPUs and IPUs; this package is only needed on systems with applicable Intel hardware. |
| `Pin: release n=trixie-backports` | Restricts the rule to versions from Trixie Backports. |
| `Pin-Priority: 990` | Makes matching Backports versions preferred candidates without automatically permitting a downgrade. |

Both kernel source-package rules are needed: amd64 metapackages and signed images are built from `linux-signed-amd64`, while versioned module and header packages are built from `linux`. The source package names and binary package roles can be checked in Debian Packages.

The `:any` suffix allows matching binary packages of all architectures, including 32-bit Mesa libraries on a 64-bit system.

For firmware, only the specific binary packages `firmware-amd-graphics` and `firmware-intel-graphics` are deliberately specified. The latter is only needed when the system has applicable Intel integrated graphics. Do not replace these package names with `src:firmware-nonfree:any`: that would also raise the priority of unrelated firmware packages built from the same source package.

**Important limitation:** all three source-package selectors have a wider scope than individual binary package names. `src:linux-signed-amd64:any`, `src:linux:any`, and `src:mesa:any` match all binary packages built from their respective source packages, including ancillary packages if installed. This does not upgrade all of Backports, but it may affect components beyond the active graphics driver. Before updating, review the complete transaction and APT candidates for installed packages.

Priorities may differ from typical values if an APT target release is configured or other Preferences rules exist. Always check APT's actual decision with `apt-cache policy`.

## 6. Checking APT candidates

Refresh the indexes after creating the rule:

~~~bash
apt update
~~~

Check available versions of the main packages:

~~~bash
apt-cache policy \
    linux-image-amd64 \
    linux-modules-amd64 \
    linux-headers-amd64 \
    firmware-amd-graphics \
    firmware-intel-graphics \
    mesa-va-drivers \
    mesa-libgallium \
    mesa-vulkan-drivers
~~~

For selected packages, the Trixie Backports version should show the expected priority of 990, provided that the version is present in the archive and no more specific rule overrides it. Also check the `Candidate:` line.

If priorities or candidates differ from expectations, do not continue with installation. Check:

~~~bash
cat /etc/apt/preferences.d/99-trixie-backports-amd-gpu.pref
apt-cache policy
~~~

Make sure that no other rules in `/etc/apt/preferences` or `/etc/apt/preferences.d/` change version selection.

## 7. Installing and updating the main AMD components

### 7.1. Linux kernel

Check whether the metapackage is installed:

~~~bash
dpkg-query -W linux-image-amd64
~~~

If it is missing, install it:

~~~bash
apt install linux-image-amd64
~~~

The `linux-image-amd64` metapackage allows APT to track subsequent kernel releases for amd64. It depends on the corresponding image and module packages. There is no need to install an individual versioned kernel package manually when using this metapackage.

### 7.2. AMD graphics firmware

Check whether the package is installed:

~~~bash
dpkg-query -W firmware-amd-graphics
~~~

If it is missing, install it:

~~~bash
apt install firmware-amd-graphics
~~~

The package is available in the `non-free-firmware` component. With the Preferences rule in place, APT should prefer the appropriate Trixie Backports version.

### 7.3. Kernel headers

Kernel headers are not required for normal operation of the in-kernel `amdgpu` driver. They may be needed to build external kernel modules, for example when using DKMS.

If such modules are required, install the metapackage:

~~~bash
apt install linux-headers-amd64
~~~

### 7.4. Mesa and Vulkan

A normal KDE installation usually already contains the necessary Mesa components. Check package availability with:

~~~bash
apt-cache policy mesa-va-drivers mesa-libgallium mesa-vulkan-drivers
~~~

If the required packages are missing, install the drivers from the configured archives:

~~~bash
apt install mesa-va-drivers mesa-vulkan-drivers
~~~

For later Vulkan diagnostics, install the tools while the root session is still open:

~~~bash
apt install vulkan-tools
~~~

The `src:mesa:any` rule applies to Mesa binary packages, so APT may select the corresponding versions from Trixie Backports.

Do not install the entire Mesa package set manually or pin individual version numbers. The binary package set changes between Mesa releases. Before confirming an installation, review the full list of packages to be installed, upgraded and removed.

## 8. Verifying the AMD kernel driver

The `lspci` utility is provided by the `pciutils` package. If it is not installed, install it:

~~~bash
apt install pciutils
~~~

Display detected AMD PCI devices and their bound driver:

~~~bash
lspci -nnk -d 1002:
~~~

For a supported AMD GPU, expect a line such as:

~~~text
Kernel driver in use: amdgpu
~~~

The line `Kernel modules: amdgpu` indicates an available module, but does not by itself prove that the module is currently managing the device. The important confirmation is `Kernel driver in use`.

If the driver is not bound to the GPU or the kernel log contains firmware-loading errors, inspect the kernel messages:

~~~bash
dmesg | grep -iE 'amdgpu|firmware'
~~~

Do not add kernel parameters to force a switch between `amdgpu` and `radeon` unless they are confirmed to be necessary for the specific GPU model. Driver selection and parameters can differ for older AMD generations.

Check the running kernel version:

~~~bash
uname -r
~~~

### 8.1. Hybrid graphics: an Intel/AMD integrated GPU alongside a discrete AMD GPU

This subsection is for systems where an Intel or AMD integrated GPU (iGPU) and a discrete AMD GPU (dGPU) are both available. Both adapters can be managed by their respective drivers and used by applications. Having two GPUs does not automatically combine their computing performance: an application normally renders on one selected adapter unless it explicitly supports multi-GPU rendering.

Graphics diagnostics and application-launch commands in this subsection are run as the regular KDE user. If the root session from section 8 is still open, leave it first:

~~~bash
exit
~~~

**1. Identify both graphics devices and their drivers.**

~~~bash
LC_ALL=C lspci -nnk | grep -A3 -E 'VGA compatible controller|3D controller|Display controller'
~~~

For AMD, the expected driver is usually `Kernel driver in use: amdgpu`. For Intel, the driver may be `i915` or `xe`, depending on the GPU generation and support in the running kernel. Check the `Kernel driver in use` line, not only `Kernel modules`.

Do not disable the iGPU in UEFI/BIOS or blacklist `i915`, `xe`, or `amdgpu` if you intend to use the corresponding device. Do not add parameters that force driver selection unless they are known to be necessary for the specific hardware.

**2. Firmware for the integrated GPU.**

- For an AMD iGPU, firmware required by supported devices is included in `firmware-amd-graphics`, which is already covered by this guide.
- For an Intel iGPU, Debian provides the separate `firmware-intel-graphics` package for devices supported by `i915` or `xe`.

Check the APT candidate:

~~~bash
apt-cache policy firmware-intel-graphics
~~~

If the package is required by the installed Intel iGPU, open a root session and install it:

~~~bash
su -
apt install firmware-intel-graphics
exit
~~~

The APT Preferences rule in section 5 includes `firmware-intel-graphics` alongside the AMD firmware package. Therefore, when a suitable version is available and Trixie Backports is enabled, APT can select the Backports version according to the configured priority. Systems without an Intel GPU do not need to install this package.

**3. Mesa user-space graphics drivers.**

There is no need to look for a separate third-party Mesa repository for each GPU. In Debian, `libgl1-mesa-dri` contains Intel DRI modules such as `iris` and `crocus`, and AMD modules such as `radeonsi`. The `mesa-vulkan-drivers` package contains Vulkan ICDs for Intel and AMD, including `intel`, `intel_hasvk` and `radeon`. A single Mesa installation can therefore serve both supported adapters.

Check that the main packages are available:

~~~bash
apt-cache policy libgl1-mesa-dri mesa-vulkan-drivers
~~~

If the required packages are missing, install them in a root session:

~~~bash
su -
apt install libgl1-mesa-dri mesa-vulkan-drivers
exit
~~~

Updates to these packages from Trixie Backports are already covered by the `src:mesa:any` rule in section 5.

**4. Select a GPU for an individual application.**

Mesa provides the `DRI_PRIME` environment variable to select a graphics adapter other than the default GPU. It applies to Mesa OpenGL and Vulkan. The simplest example launches an application on the first detected non-default GPU:

~~~bash
DRI_PRIME=1 application-name
~~~

The value `1` means the first GPU other than the default; it does not guarantee that the selected device is the discrete AMD card. With multiple adapters, a device can also be selected by its PCI address using Mesa's syntax:

~~~bash
DRI_PRIME=pci-0000_03_00_0 application-name
~~~

Replace the example with the target GPU's PCI address in the format described by the Mesa documentation. For Vulkan, `DRI_PRIME` changes the order in which physical devices are enumerated; the `!` suffix exposes only the selected adapter to the application:

~~~bash
env DRI_PRIME='1!' vulkaninfo --summary
~~~

**5. Select a GPU with switcheroo-control (optional).**

Debian 13 Trixie provides the `switcheroo-control` package, which offers a D-Bus service for systems with multiple GPUs and the `switcherooctl` utility. It is not required for the `DRI_PRIME` variable itself: Mesa GPU selection can be used without installing this package.

Install it if you need the service and command-line GPU selection interface:

~~~bash
su -
apt install switcheroo-control
exit
~~~

List the available adapters:

~~~bash
switcherooctl list
~~~

The list shows device identifiers; use the identifier corresponding to the target GPU. For example, if the discrete AMD card has identifier `1`, launch an application on it with:

~~~bash
switcherooctl launch --gpu=1 glxinfo -B
~~~

To inspect Vulkan:

~~~bash
switcherooctl launch --gpu=1 vulkaninfo --summary
~~~

Here, `1` is only an example: use the identifier shown by your own `switcherooctl list` output. `glxinfo` is provided by the `mesa-utils` package. If it is missing, install the package in a root session and leave that session afterwards:

~~~bash
su -
apt install mesa-utils
exit
~~~

`vulkaninfo` is provided by `vulkan-tools`, installed in section 7.4.

**Understand the default behaviour of switcheroo-control.** According to the Debian package description, after installation the service forces systems with both an iGPU and a dGPU to use the integrated GPU by default to save power. Individual applications can be launched on the discrete card with `DRI_PRIME=1` or `switcherooctl launch --gpu=GPU_ID`. When `switcherooctl launch` is used without `--gpu`, it selects the first discrete (non-default) adapter, or the default adapter if there is no discrete GPU. Use `switcherooctl list` to see the devices and their identifiers.

This makes `switcheroo-control` optional, primarily for hybrid laptops. On a desktop where the monitor is normally connected to the discrete graphics card, do not install the service automatically: its default configuration can change which GPU the graphical session uses. If you only need to launch individual applications on another adapter, first consider using Mesa `DRI_PRIME` without this service. Mesa documentation defines the default GPU as the adapter used by Wayland/Xorg or connected to a display; use the PCI address reported by `lspci` when selecting a device by PCI address.

**6. Hardware video decoding is a separate task.**

`DRI_PRIME` selects a GPU for Mesa OpenGL/Vulkan and does not guarantee that VA-API will use the same adapter. This guide covers `mesa-va-drivers` / `mesa-libgallium` for AMD. For supported Intel integrated graphics, Debian provides the separate `intel-media-va-driver` package; its supported platforms and installation are covered in section 9.

## 9. Extended VA-API support

Open Konsole and start a root session to install the VA-API drivers and diagnostic tools:

~~~bash
su -
~~~

VA-API is a hardware-acceleration interface for video processing on Linux. Available operations and profiles depend on the GPU model, the generation of its video engine, the kernel, firmware, Mesa version and the application being used.

For an Intel iGPU that requires VA-API, Debian provides the `intel-media-va-driver` package (`25.2.3+dfsg1-1` in Trixie). The Debian package page describes it as a driver for Intel GEN8+ graphics and lists several platforms, including Broadwell through Ice Lake. The corresponding upstream Intel Media Driver tag, `intel-media-25.2.3`, also lists Tiger Lake, Rocket Lake, Alder Lake-S/P/N and Raptor Lake-S/P. Do not infer support from the package summary alone: check the upstream table for the installed version and inspect the actual profiles with `vainfo`.

~~~bash
apt-cache policy intel-media-va-driver
apt install intel-media-va-driver
~~~

Install this package only when the Intel iGPU is within the listed support scope and Intel VA-API is required. Skip this step on systems without a supported Intel iGPU.

**Optional Intel Media Driver full-feature build.** Intel upstream distinguishes between the Free Kernel Build and the Full Feature Build. Debian provides them as two packages: `intel-media-va-driver` from `main` is the build with free media kernels; `intel-media-va-driver-non-free` from the `non-free` component is the build with additional closed-source media-kernel binaries and a fuller set of hardware-engine features. This is not required for AMD graphics or for every Intel iGPU.

If you deliberately choose the Full Feature Build, add the `non-free` component to the `Components` field of the active Debian Trixie Stable source entries (keep `main` and `non-free-firmware`), then refresh the indexes and check the package:

~~~bash
apt update
apt-cache policy intel-media-va-driver-non-free
~~~

Install it only if you understand the licensing implications of the closed-source media kernels and specifically need this build:

~~~bash
apt install intel-media-va-driver-non-free
~~~

This guide does not enable the `non-free` component by default. Do not add it just for an AMD GPU or when the free `intel-media-va-driver` build is sufficient. After choosing a driver, inspect the actual supported profiles with `vainfo`.

For Mesa on Debian Trixie, the package is:

~~~bash
apt install mesa-va-drivers
~~~

For diagnostics, install the package providing `vainfo`:

~~~bash
apt install vainfo
~~~

Do not confuse the package names:

- `vainfo` is the Debian binary package that installs the `vainfo` command;
- `libva-utils` is the source package from which `vainfo` is built.

### Trixie Backports package transition

In the regular Debian 13 archive, `mesa-va-drivers` provides VA-API support for the applicable Gallium drivers and depends on `mesa-libgallium`.

In Trixie Backports, `mesa-va-drivers` is a transitional package that moves older installations to `mesa-libgallium`. In the current Backports branch, `mesa-libgallium` provides the shared Mesa driver infrastructure. APT should resolve this dependency automatically. Do not manually transfer package names from another distribution or install arbitrary Mesa packages.

After installation, leave the root session:

~~~bash
exit
~~~

Then, in the regular KDE user session, run:

~~~bash
vainfo
~~~

The utility displays the detected VA-API driver and supported profiles and entry points. The output may include decoding profiles and, when supported by the hardware and driver, encoding profiles.

Successful `vainfo` output confirms that VA-API is available through the selected driver. It does not by itself guarantee that every application uses hardware acceleration or supports every codec. Also check the hardware-acceleration settings of the specific application.

## 10. Checking Vulkan

The `mesa-vulkan-drivers` package installs Mesa's Vulkan drivers, and `vulkan-tools` provides the `vulkaninfo` command. These packages are installed with root privileges in section 7.4. If they are already installed, there is no need to install them again. Run `vulkaninfo` as the regular KDE user, not from a root session.

Run `vulkaninfo` as the regular user, not from the root session:

~~~bash
vulkaninfo --summary
~~~

RADV is a Mesa user-space Vulkan driver for supported AMD GPUs based on GCN and RDNA architectures. In the device list, check that the expected AMD GPU and available Vulkan driver are shown.

The presence of `vulkaninfo` and detection of the device confirm the basic Vulkan configuration, but do not replace testing the specific game or application.

## 11. Managing an AMD GPU with CoreCtrl

CoreCtrl is a graphical application for controlling computer hardware and creating application profiles. In Debian 13 Trixie, the `corectrl` package is available directly from the official Debian Stable archive. No third-party repository or Trixie Backports entry is required to install it.

### 11.1. Install from Debian Stable

Open Konsole and start a root session:

~~~bash
su -
~~~

Refresh the package indexes and install the package:

~~~bash
apt update
apt install corectrl
~~~

Review the proposed dependencies and package changes before confirming. Check the available version with:

~~~bash
apt-cache policy corectrl
~~~

### 11.2. Authorize the CoreCtrl privileged helper

CoreCtrl uses a helper process with root privileges. By default, polkit may ask for the user's password when the helper starts. The CoreCtrl project documents a polkit rule that allows the active local user in a specified group to start the helper.

To avoid granting this permission to every system administrator, create a dedicated system group named `corectrl` and add only the intended user account to it.

In the root session, specify the regular account used to log in to KDE (replace the example value with your actual username):

~~~bash
addgroup --system corectrl
adduser USERNAME corectrl
~~~

Create the polkit rule:

~~~bash
cat > /etc/polkit-1/rules.d/90-corectrl.rules <<'EOF'
polkit.addRule(function(action, subject) {
    if ((action.id == "org.corectrl.helper.init" ||
         action.id == "org.corectrl.helperkiller.init") &&
        subject.local == true &&
        subject.active == true &&
        subject.isInGroup("corectrl")) {
        return polkit.Result.YES;
    }
});
EOF
~~~

Set the file permissions:

~~~bash
chmod 644 /etc/polkit-1/rules.d/90-corectrl.rules
~~~

Leave the root session:

~~~bash
exit
~~~

Log out of the KDE session completely and log in again so the new supplementary group is included in the session. Verify group membership with:

~~~bash
id
~~~

The output should include the `corectrl` group.

**Security note:** this rule allows members of the group to start the privileged CoreCtrl helper without entering a password again when the specified conditions are met. Do not add unrelated accounts to this group. If permanent authorization is not needed, do not create the rule; use the normal polkit authentication prompt instead.

### 11.3. Additional AMDGPU features with ppfeaturemask

This parameter is not required to install CoreCtrl or use it normally. According to the Linux kernel documentation, `amdgpu.ppfeaturemask` overrides the mask of available power-management features; the default uses the current set of stable features.

The CoreCtrl project documents `amdgpu.ppfeaturemask=0xffffffff` as a way to expose additional AMD GPU controls. This overrides the mask and is not a universal recommendation for every GPU. Use it only if specific CoreCtrl controls are unavailable, you understand the implications, and you are prepared to verify system stability. Do not enable it automatically as part of the base installation.

The following procedure is for systems using GRUB 2 and Debian's standard tools.

In the root session, open the GRUB configuration:

~~~bash
editor /etc/default/grub
~~~

Find the `GRUB_CMDLINE_LINUX_DEFAULT` line and append the parameter inside the existing quotes without removing other parameters. For example:

~~~bash
GRUB_CMDLINE_LINUX_DEFAULT="quiet amdgpu.ppfeaturemask=0xffffffff"
~~~

Do not add a second `GRUB_CMDLINE_LINUX_DEFAULT` line if one already exists.

**Note about `cat`:** do not use `cat >> /etc/default/grub` to add this parameter. That command appends a new line to the end of the file and may create a duplicate variable definition. The command `cat > /etc/default/grub` overwrites the entire file, so it must not be used with only the fragment shown above: the other GRUB settings would be lost. You can use `cat /etc/default/grub` to display the file.

To change the existing standard single-line setting without an interactive editor, you can use `sed`. First make a backup, then run these commands in the root session:

~~~bash
cp -a /etc/default/grub /etc/default/grub.bak

sed -i '/^GRUB_CMDLINE_LINUX_DEFAULT="/{
    /amdgpu\.ppfeaturemask=/! s/"$/ amdgpu.ppfeaturemask=0xffffffff"/
}' /etc/default/grub
~~~

Check the modified line:

~~~bash
grep -n '^GRUB_CMDLINE_LINUX_DEFAULT=' /etc/default/grub
~~~

This method is intended for the standard single-line setting with double quotes. If the line uses a different format, edit the file manually while preserving all existing parameters. Do not run the command again before checking the result.

Save the file and regenerate the GRUB configuration using Debian's command:

~~~bash
update-grub
~~~

Reboot:

~~~bash
reboot
~~~

After logging in to KDE, verify that the parameter was passed to the kernel:

~~~bash
grep -o 'amdgpu.ppfeaturemask=[^ ]*' /proc/cmdline
~~~

Expected output fragment:

~~~text
amdgpu.ppfeaturemask=0xffffffff
~~~

If the parameter does not appear, do not add it repeatedly in several places. Check that the system actually boots through GRUB, that you edited the active `/etc/default/grub` setting, and that `update-grub` completed without errors.

To undo the change, remove only `amdgpu.ppfeaturemask=0xffffffff` from `GRUB_CMDLINE_LINUX_DEFAULT`, run `update-grub` again, and reboot.

### 11.4. Start CoreCtrl automatically in KDE Plasma

KDE Plasma uses the XDG Autostart mechanism for user applications. For the current user, the file belongs in `~/.config/autostart/`. Create it as the regular KDE user, not from a root session.

Leave the root session if it is still open, then run the following in the regular user's Konsole:

~~~bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/org.corectrl.CoreCtrl.desktop <<'EOF'
[Desktop Entry]
Name=CoreCtrl
Exec=corectrl --minimize-systray
TryExec=corectrl
Icon=corectrl
Terminal=false
Type=Application
StartupNotify=true
EOF
~~~

The `--minimize-systray` option starts CoreCtrl minimized to the system tray when available, or minimized to the taskbar. For a normal launch with the window open, change the `Exec` line to:

~~~ini
Exec=corectrl
~~~

A `.desktop` file in the autostart directory does not need to be made executable with `chmod +x`; it is an application launch entry processed by the desktop environment. The `X-GNOME-Autostart-enabled` key is not required by the standard XDG Autostart mechanism and is not used here.

CoreCtrl should start automatically at the next KDE Plasma login. If CoreCtrl was already added through System Settings → Autostart, make sure there is not a second entry that would launch it again.

### 11.5. Personal experimental profile: GIGABYTE Radeon RX 9070 XT GAMING OC 16G

> **WARNING — USE AT YOUR OWN RISK.** This is a personal experimental profile for one specific graphics card, the GIGABYTE Radeon RX 9070 XT GAMING OC 16G. It is not a configuration recommended by AMD, GIGABYTE, Debian, or CoreCtrl. Changing the power limit, clocks, voltage, or fan controls can cause instability, rendering errors, driver resets, overheating, or loss of data in running workloads. These values do not guarantee a target temperature, Xwayland stability, unchanged performance, or a particular service life. Apply only controls explicitly exposed for this GPU by the installed driver and tool version. Keep a way to restore the defaults.

This section records the owner's personal approach. The values are not universal recommendations for other Radeon models; even identical GPU models can behave differently because of silicon variation, VBIOS, cooling, case airflow, driver versions, and workloads.

| Parameter | Personal value | Note |
|---|---:|---|
| Target power profile | `3D_FULL_SCREEN` | Preferred for a gaming 3D profile. This is a power-management heuristics profile, not a guarantee of permanently maximum clocks or minimum latency. |
| Power limit | `313 W` | Personal target. Set it only if it is within the range reported by the driver for this card. Do not automatically describe it as “−5% TBP”. |
| Voltage offset | `−75 mV` | Personal experimental value; use it only if the installed driver and tool actually expose voltage-offset control for this GPU. Do not confuse it with a frequency offset. |
| Maximum memory frequency | `1283 MHz` | Personal experimental value; treat it as an overclock, not as a guaranteed stock frequency. |
| Minimum memory frequency | `97 MHz` | Preferred personal idle value, provided it is available and stable. |
| Alternative minimum memory frequency | `512 MHz` | A possible experimental alternative, not a guaranteed safe setting. A higher minimum can increase idle power consumption and heat. |

**How to interpret 313 W.** AMD specifies a Typical Board Power of 304 W for the reference Radeon RX 9070 XT. GIGABYTE's published specifications for this exact board model do not list a separate TBP value. Therefore, `313 W` in this profile should be understood as the owner's selected power limit, not as a verified “−5% of TBP”. It is approximately 3% above the 304 W reference figure; for 313 W to be 5% below the baseline, that baseline would need to be about 329.5 W. Do not treat the manufacturer's TBP as interchangeable with `power1_cap`: the kernel exposes `power1_cap` as the driver-selected power cap, and the available range depends on the GPU and firmware.

You can inspect the values exposed by the driver before setting a limit. Run as the regular user:

~~~bash
for file in /sys/class/drm/card*/device/hwmon/hwmon*/power1_cap{,_min,_max}; do
    [ -r "$file" ] || continue
    awk -v file="$file" '{ printf "%s: %.1f W\n", file, $1 / 1000000 }' "$file"
done
~~~

These files report values in microwatts. If the range is not exposed, does not include `313 W`, or the control interface is unavailable, do not try to bypass the limit.

**Undervolting limitation.** The AMDGPU documentation describes the `vo` voltage-offset interface for a named list of ASIC families and some later SMU13 ASICs; this does not by itself confirm that the interface is available on RDNA 4 / RX 9070 XT. CoreCtrl 1.5.0 separately added *frequency offset* for RX 9000 with Linux 6.14 or later. That is not the same as a `−75 mV` voltage offset. Debian 13 Trixie's Stable package is CoreCtrl `1.4.3+ds-2`. Therefore, `−75 mV` is recorded here as a personal target value, not as a verified instruction for the Trixie CoreCtrl package. If no separate voltage control is exposed, leave voltage management at its default and do not try to write the value through undocumented interfaces.

**Memory frequency limitation.** The kernel documentation states that for GDDR6 the effective memory clock is twice the memory-controller clock, and the data rate is eight transfers per effective clock. If `1283 MHz` is the memory-controller clock, it corresponds to approximately `20,528 MT/s` (about `20.5 Gbps`). GIGABYTE specifies `20 Gbps` memory speed for this model; therefore, `1283 MHz` may represent a small overclock relative to the published specification. This does not prove Xwayland or gaming stability. Check the actual frequency using the same interface and do not confuse the controller clock with the effective GDDR6 data rate.

**Fan curve.** If CoreCtrl and the driver expose a manual curve for this card, the personal anchor points, ordered by increasing temperature, are:

| Sensor temperature | Fan speed |
|---:|---:|
| 45 °C | 30% |
| 60 °C | 45% |
| 70 °C | 55% |
| 80 °C | 70% |
| 90 °C | 90% |

Intended Zero RPM setting: enabled, with a stop temperature of `40 °C`. The temperature points refer to the sensor used by the selected control interface; do not assume this is specifically the Junction/Hotspot sensor. This curve is not guaranteed to keep Hotspot within 80–85 °C. Actual results depend on workload, ambient temperature, case airflow, and cooling capacity.

**Zero RPM and CoreCtrl compatibility.** The kernel documentation describes separate fan-curve and Zero RPM interfaces, but their availability depends on the GPU and driver. The CoreCtrl changelog specifically lists fan-stop and stop-temperature controls for AMD RX 7000; this does not confirm the same feature for RX 9000. If the Zero RPM toggle or manual curve is missing or does not apply on the RX 9070 XT, leave the factory automatic fan control enabled. Do not force an unsupported setting through arbitrary sysfs files.

Validate the profile gradually: record the original values, change one parameter at a time, and test after each change. Check idle, the KDE desktop, Xwayland applications, games, video playback, and resume from suspend. Monitor GPU temperature and available sensors, actual power, clocks, visual artifacts, freezes, and GPU reset messages in the kernel log. If errors, artifacts, freezes, driver resets, or unusual temperatures occur, disable the last changed setting and restore the defaults.

### 11.6. Alternative GPU management application: LACT

[LACT (Linux GPU Control Application)](https://github.com/ilya-zlobintsev/LACT) is an independent project for monitoring and configuring AMD, NVIDIA, and Intel GPUs. It is similar to CoreCtrl in its purpose, but it is a separate application with its own graphical interface and system service, `lactd`.

LACT features include GPU information, monitoring of temperatures, clocks and power with historical charts, power-limit configuration, GPU and VRAM clock controls, fan curves, and AMD undervolting through a voltage offset. The availability of individual controls depends on the GPU, firmware, and kernel version; a feature listed by the project is not guaranteed to be available on every card.

**Installation on Debian 13 Trixie.** The upstream project provides a separate `.deb` package built for Debian 13. This is a package released by the LACT authors through GitHub Releases, not an instruction to add a third-party APT repository. At the time of review, the latest stable release is `v0.10.1`; the amd64 package is named `lact-0.10.1-0.amd64.debian-13.deb`. Check the releases page before downloading because the version and asset name may change.

Download the Debian 13 package from the [official LACT Releases page](https://github.com/ilya-zlobintsev/LACT/releases) and verify its SHA-256 against the value published for the same asset in the release. The published checksum for version `v0.10.1` is:

~~~text
44f25c6e95ad6d0fb869b36ae10c593bb22b7d021cd3f1f282cc677ed883248d
~~~

Verify the downloaded file:

~~~bash
sha256sum lact-0.10.1-0.amd64.debian-13.deb
~~~

Do not install the package if the checksum does not match. After verification, open a root session with `su -` and install the local package, replacing the example with its actual absolute path:

~~~bash
apt install /absolute/path/to/lact-0.10.1-0.amd64.debian-13.deb
~~~

The upstream project requires the LACT system service to be running before it can apply settings. Enable and start it in the root session:

~~~bash
systemctl enable --now lactd
~~~

Then open LACT from the KDE Plasma application menu. If the GUI cannot connect to the service, inspect the access settings in `/etc/lact/config.yaml`: upstream provides the `admin_user` and `admin_group` options. Do not add the user to privileged groups unnecessarily; use only the access method appropriate for the system.

**RX 9000 / RDNA 4 notes.** The upstream hardware support table lists clock configuration, power-limit configuration, and fan control for RDNA 4 (RX 9000); power-state control is marked as unknown. It also specifies Linux kernel 6.14 or newer and corresponding firmware versions. Zero RPM configuration requires kernel 6.15 or newer. These are generation-level notes, not a guarantee that every VBIOS and board variant has been tested.

The regular Debian 13 Trixie kernel is based on Linux 6.12, so it does not meet the upstream minimum for all listed RDNA 4 features. A newer kernel is available in Trixie Backports; before using LACT, check the actually running kernel with `uname -r` and verify the installed firmware version. Zero RPM also requires kernel 6.15+.

**Enabling Overdrive.** Clock and voltage configuration, power limits above the default, and fan control on RDNA 3+ may require an extended `ppfeaturemask` in the AMDGPU driver. LACT provides an **Enable Overclocking** button for this: according to the upstream documentation, it creates a setting in `/etc/modprobe.d` and rebuilds the initramfs; the developer states that this method has been tested on the default Debian setup. If it fails or the system uses a non-standard initramfs configuration, upstream offers the alternative kernel parameter `amdgpu.ppfeaturemask=0xffffffff`.

This guide already documents the kernel-parameter method in section 11.3. Avoid creating multiple independent `ppfeaturemask` settings unnecessarily: choose one method and verify the boot configuration and driver operation after the change.

CoreCtrl and LACT can be treated as alternative tools. Do not configure the same controls simultaneously in both applications: they access the same driver, so applying profiles from both may overwrite settings. Choose one application as the primary tool for day-to-day GPU management.

## 12. Normal system upgrades

Package installation and system upgrades require root privileges. Since the VA-API and Vulkan diagnostic commands in the previous sections were run as the regular user, open Konsole and start a root session again:

~~~bash
su -
~~~

After configuring the Backports source and APT Preferences, refresh the indexes and run the normal upgrade:

~~~bash
apt update
apt upgrade
~~~

With the selected APT policy, newer versions of installed kernel, Mesa and AMD graphics firmware packages can be updated from Trixie Backports without specifying `-t trixie-backports` on every command.

`apt upgrade` does not remove installed packages. If individual packages remain unupgraded, first investigate why and run only a simulation of the full upgrade:

~~~bash
apt -s full-upgrade
~~~

Review every proposed removal, package replacement and dependency change. If the plan is understood and acceptable, run the full upgrade separately:

~~~bash
apt full-upgrade
~~~

`full-upgrade` can remove installed packages, so never use it without reviewing the proposed transaction.

After a kernel update, reboot to start the new kernel. After a Mesa update, restart graphical applications or the user graphical session so that they load the updated libraries.

## 13. Limitations and completion criteria

Keep the following limitations in mind:

- Backports does not undergo the same amount of testing as the Debian stable archive; the co-installability of all Backports packages is not tested, and support is provided on a best-effort basis.
- The `src:mesa:any` rule raises the priority of all Mesa binary packages, not only AMD-specific components.
- `firmware-amd-graphics`, the `amdgpu` kernel driver and Mesa libraries are related but independent parts of the graphics stack.
- Having the firmware package does not guarantee support for every GPU model or every hardware feature.
- VA-API profiles and Vulkan capabilities depend on the hardware and software-stack versions;
- the availability of `intel-media-va-driver` depends on the Intel GPU generation, and actual VA-API profiles must be checked with `vainfo`;
- having multiple GPUs does not guarantee that every application automatically uses the intended adapter.
- Disabling the Backports source does not automatically restore installed package versions to those from the main Trixie archive.
- Do not add a global `Package: *` Backports rule or set Trixie Backports as the target release for the entire system just to update the GPU.

The configuration is complete when:

- Debian 13 Trixie and the amd64 architecture are confirmed;
- official APT sources include `main` and `non-free-firmware`;
- Trixie Backports is enabled without duplicate entries;
- the Preferences rule is limited to the kernel, Mesa and the specific AMD and, where applicable, Intel firmware binary packages;
- `apt-cache policy` shows the expected candidates and priorities;
- `firmware-amd-graphics` is installed when required by the AMD GPU;
- `firmware-intel-graphics` is installed when required by an Intel iGPU;
- `lspci -nnk` reports the expected kernel driver for the supported AMD GPU;
- `vainfo` detects a VA-API driver and displays supported profiles, if hardware acceleration is available for the model;
- `vulkaninfo --summary` detects the expected Vulkan device, when Vulkan is used;
- after updating and rebooting, the system runs the expected kernel.

## 14. Official sources

At the review date, Debian 13 Trixie is the current stable release, and its latest point release is 13.8. Point releases do not change the release codename and are applied through up-to-date official Debian mirrors.

1. [Debian Wiki — GraphicsCard](https://wiki.debian.org/GraphicsCard) — overview of AMD graphics drivers on Debian: Mesa, the kernel driver and the firmware package.
2. [Linux Kernel Documentation — drm/amdgpu](https://docs.kernel.org/gpu/amdgpu/index.html) — official documentation for the AMDGPU kernel driver and supported GPU architectures.
3. [Debian Packages — firmware-amd-graphics, Trixie](https://packages.debian.org/trixie/firmware-amd-graphics) — package purpose, source package and archive component.
4. [Debian Packages — firmware-amd-graphics, Trixie Backports](https://packages.debian.org/trixie-backports/firmware-amd-graphics) — the firmware package in Backports.
5. [Debian Packages — linux-image-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64), [linux-modules-amd64](https://packages.debian.org/trixie-backports/amd64/linux-modules-amd64), [linux-headers-amd64](https://packages.debian.org/trixie-backports/amd64/linux-headers-amd64) — purpose of the kernel metapackages and their source package.
6. [Debian Packages — mesa-va-drivers, Trixie](https://packages.debian.org/trixie/amd64/mesa-va-drivers) — Mesa VA-API support in the stable archive.
7. [Debian Packages — mesa-va-drivers, Trixie Backports](https://packages.debian.org/trixie-backports/mesa-va-drivers) and [mesa-libgallium, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/mesa-libgallium) — transition of the VA-API package to the shared Mesa infrastructure.
8. [Debian Wiki — HardwareVideoAcceleration](https://wiki.debian.org/HardwareVideoAcceleration) — information about VA-API and hardware video acceleration on Debian.
9. [Debian Packages — vainfo](https://packages.debian.org/trixie/vainfo) — purpose of the `vainfo` diagnostic program.
10. [Debian Packages — mesa-vulkan-drivers](https://packages.debian.org/trixie/mesa-vulkan-drivers) — Mesa Vulkan driver package.
11. [Mesa Documentation — RADV](https://docs.mesa3d.org/drivers/radv.html) — Mesa user-space Vulkan driver for AMD GCN/RDNA GPUs.
12. [Debian Packages — vulkan-tools](https://packages.debian.org/trixie/vulkan-tools) — package providing the `vulkaninfo` utility.
13. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — purpose of Backports, default priorities, installation procedure and limitations.
14. [APT preferences(5), Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — APT priorities, source-package matching through `src:` and the `:any` suffix.
15. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — deb822 format and APT source fields.
16. [APT(8), Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — behavior of `apt upgrade` and `apt full-upgrade`.
17. [Debian Releases](https://www.debian.org/releases/) — confirmation that Debian 13 Trixie is the current stable release.
18. [Updated Debian 13: 13.8 released](https://www.debian.org/News/2026/20261121) — Debian Project announcement of the Debian 13.8 point release on 21 November 2026.

19. [Debian Packages — corectrl, Trixie Stable](https://packages.debian.org/trixie/amd64/corectrl) — availability of CoreCtrl in the official Debian Stable archive and package dependencies.
20. [CoreCtrl — Setup](https://gitlab.com/corectrl/corectrl/-/wikis/Setup) — upstream instructions for the polkit helper and the `amdgpu.ppfeaturemask` parameter.
21. [Linux Kernel Documentation — AMDGPU Module Parameters](https://docs.kernel.org/gpu/amdgpu/module-parameters.html) — purpose of the `ppfeaturemask` parameter and its default value.
22. [update-grub(8), Debian Trixie](https://manpages.debian.org/trixie/grub2-common/update-grub.8.en.html) — purpose of Debian's `update-grub` command.
23. [XDG Autostart Specification](https://specifications.freedesktop.org/autostart/latest/) — user autostart directory and processing of `.desktop` files.
24. [Desktop Entry Specification](https://specifications.freedesktop.org/desktop-entry/latest/) — desktop entry file format and application launch keys.
25. [AMD — Radeon RX 9070 XT specifications](https://www.amd.com/en/products/graphics/desktops/radeon/9000-series/amd-radeon-rx-9070XT.html) — reference TBP of 304 W and memory speed up to 20 Gbps.
26. [GIGABYTE — Radeon RX 9070 XT GAMING OC 16G specifications](https://www.gigabyte.com/ca/Graphics-Card/GV-R9070XTGAMING-OC-16GD/sp) — specifications for the exact graphics card model.
27. [CoreCtrl — Changelog](https://gitlab.com/corectrl/corectrl/-/blob/master/CHANGELOG.md) — CoreCtrl releases and upstream notes for selected RX 7000/RX 9000 features.
28. [Linux Kernel Documentation — GPU Power/Thermal Controls and Monitoring](https://docs.kernel.org/gpu/amdgpu/thermal.html) — hwmon interfaces, GDDR6 memory-controller clock conversion, power caps, power profiles, fan curves, and Zero RPM.
29. [LACT — Installation and Usage](https://github.com/ilya-zlobintsev/LACT) — Debian 13 package, daemon requirements, feature overview and service configuration.
30. [LACT — Hardware Support](https://github.com/ilya-zlobintsev/LACT/blob/master/docs/Hardware-Support.md) — upstream compatibility matrix for AMD RDNA4/RX 9000 and kernel requirements for fan control and Zero RPM.
31. [LACT — Overclocking on AMD](https://github.com/ilya-zlobintsev/LACT/blob/master/docs/Overclocking-(AMD).md) — upstream instructions for enabling AMDGPU Overdrive and ppfeaturemask.
32. [LACT v0.10.1 Release](https://github.com/ilya-zlobintsev/LACT/releases/tag/v0.10.1) — Debian 13 amd64 package name and published SHA-256 checksum.
33. [Debian Packages — switcheroo-control, Trixie](https://packages.debian.org/trixie/amd64/switcheroo-control) — package description of the default integrated-GPU selection behaviour on dual-GPU systems.
34. [Debian Sources — switcherooctl(1), switcheroo-control 2.6-3](https://sources.debian.org/src/switcheroo-control/2.6-3/docs/switcherooctl.xml/) — `list` and `launch` commands and GPU identifier selection.
35. [Mesa Documentation — Environment Variables](https://docs.mesa3d.org/envvars.html) — `DRI_PRIME` syntax for OpenGL/Vulkan and PCI-address GPU selection.
36. [Debian Packages — libgl1-mesa-dri file list, Trixie amd64](https://packages.debian.org/trixie/amd64/libgl1-mesa-dri/filelist) — Intel and AMD Mesa DRI modules in the same package.
37. [Debian Packages — mesa-vulkan-drivers file list, Trixie amd64](https://packages.debian.org/trixie/amd64/mesa-vulkan-drivers/filelist) — Intel and Radeon Vulkan ICDs in the same package.
38. [Debian Packages — firmware-intel-graphics, Trixie](https://packages.debian.org/trixie/amd64/firmware-intel-graphics) — firmware for Intel iGPUs and IPUs supported by i915/xe and the listed drivers.
39. [Debian Packages — firmware-intel-graphics, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/firmware-intel-graphics) — Intel graphics firmware package in Backports.
40. [Debian Packages — intel-media-va-driver, Trixie](https://packages.debian.org/trixie/amd64/intel-media-va-driver) — Debian package version, GEN8+ description and listed platforms.
41. [Intel Media Driver — Supported Platforms, intel-media-25.2.3](https://github.com/intel/media-driver/tree/intel-media-25.2.3) — upstream compatibility table for Intel GPU generations in the release corresponding to the Debian Trixie package.
42. [Debian Packages — intel-media-va-driver-non-free, Trixie](https://packages.debian.org/trixie/amd64/intel-media-va-driver-non-free) — separate Full Feature Build package in the `non-free` component.
43. [Intel Media Driver — Build Types, intel-media-25.2.3](https://github.com/intel/media-driver/blob/intel-media-25.2.3/README.md) — upstream distinction between the Free Kernel Build and Full Feature Build.

Package versions in Debian and Backports change. Before installing, use the local `apt-cache policy` output after a successful `apt update` rather than relying on package versions in examples or third-party instructions.

---

Debian, the Linux Kernel and Mesa are independent projects. This page is material from Debian Personal Setup Guide and is not official documentation or an endorsement by those projects.

## Applying changes and rebooting

Whether a reboot is needed depends on which components APT actually installed or upgraded:

- **A new Linux kernel:** reboot once after completing all steps to start running the new kernel. After logging in, check the active version with `uname -r`.
- **Mesa and other user-space graphics libraries only:** a full system reboot is normally unnecessary. Close and relaunch applications and games that use the graphics stack. If needed, log out of KDE Plasma and log in again.
- **An upgrade of `firmware-amd-graphics`:** a reboot is recommended after a GPU firmware update so the driver and device can be initialized again with the updated firmware files. This can be combined with the reboot required after a kernel update.
- **Changing the GRUB parameter `amdgpu.ppfeaturemask` in Section 11.3:** a reboot is required because the parameter is passed to the kernel at boot. The `reboot` command in that section already applies all pending changes; do not perform a second reboot for the same set of updates.

Do not reboot after every package. When both the kernel and GPU firmware are updated, finish the remaining steps on this page and perform one combined reboot.

