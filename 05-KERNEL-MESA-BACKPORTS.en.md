<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 05. Selective Linux kernel, Mesa and AMD firmware updates through Trixie Backports

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [05. Выборочное обновление ядра, Mesa и AMD firmware](05-KERNEL-MESA-BACKPORTS.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie), amd64 architecture, KDE Plasma  
**Reviewed:** 2026-12-09  
**License:** GPL-3.0-only

> This page describes enabling the official Debian Trixie Backports archive and configuring APT so that newer Linux kernel, Mesa and AMD graphics firmware packages can be updated with the ordinary apt upgrade command. Other Backports packages retain their standard low priority.

## 1. Purpose and scope

The goal is to keep Debian 13 Trixie as the system base while selectively using newer Trixie Backports packages for three components:

- Linux kernel — the kernel, its modules, metapackages and related headers;
- Mesa — installed libraries and graphics drivers built from the Mesa source package;
- AMD graphics firmware — the firmware-amd-graphics binary package.

All commands are run in Konsole from a separate root session started with su -.

This procedure targets the amd64 architecture. Debian uses the amd64 architecture name for 64-bit Intel processors as well. On another architecture, the kernel metapackages and APT rules must be checked separately.

This page does not add third-party repositories, move the system to Debian Testing or Unstable, or configure all Backports packages as a source of routine system upgrades.

## 2. Which packages belong to the selected components

APT can match binary packages to the source package from which they were built. This makes it possible to avoid maintaining a long manual list of versioned kernel package names and Mesa libraries.

| Component | Source or binary package | Role in this configuration |
|---|---|---|
| Linux kernel | linux-signed-amd64 | amd64 metapackages and signed images, including linux-image-amd64 |
| Linux kernel | linux | Versioned module and header packages and other kernel binaries |
| Mesa | mesa | Mesa binaries: DRI, EGL, GLX, GBM, Gallium, Vulkan and other components |
| AMD graphics firmware | firmware-amd-graphics | Only the AMD/ATI binary firmware package for supported graphics and NPU chips |

In Debian Trixie Backports, the linux-image-amd64 metapackage is built from linux-signed-amd64 and depends on the corresponding versioned image and the modules metapackage. Versioned linux-modules and linux-headers packages are built from the linux source package. The kernel rule therefore covers both source packages.

Mesa packages are built from the mesa source package. Its binary package set can change, so matching the source package is more practical than maintaining a fixed list of individual libraries. For example, the Backports archive contains libgl1-mesa-dri, libegl-mesa0, libglx-mesa0, libgbm1, mesa-libgallium and mesa-vulkan-drivers.

The firmware-amd-graphics package is built from firmware-nonfree and is in the non-free-firmware component. This configuration pins only the firmware-amd-graphics binary package, not the entire firmware-nonfree source package. It therefore does not raise the priority of NVIDIA, Intel, Realtek or other device firmware.

firmware-amd-graphics contains firmware for supported AMD/ATI graphics and NPU chips. It is not an AMD CPU microcode package or a universal package for every type of AMD firmware.

## 3. How Backports interacts with APT

Debian Backports is intended for installing selected newer packages on a stable system. By default, versions from Backports receive APT priority 100. This does not make the entire archive a normal source of system upgrades.

This procedure raises the priority only for the selected package families. Other Trixie Backports packages retain their standard priority.

| Source or rule | APT priority |
|---|---:|
| Ordinary Debian Trixie versions, when no other target release is configured | 500 |
| Trixie Backports packages by default | 100 |
| Selected package families from Trixie Backports | 990 |

Priority 990 is intentional: APT prefers Backports for the listed components without requiring a target release to be specified on every command. A value below 1000 does not allow APT to automatically downgrade an already installed version.

This rule is not a global authorization for all of Backports. It does not contain Package: *, so other packages from the archive do not receive priority 990.

APT pinning is a powerful mechanism, however. For the selected families this rule deliberately prefers Backports over the ordinary Trixie archive. Therefore, check the actual candidate and the proposed package changes before installation. For Backports fixes, also follow the official Debian Backports announcements.

## 4. Prerequisites

Before continuing:

- configure the official APT sources as described on the first guide page;
- use Debian 13, codenamed trixie;
- make sure the main archive includes the main component;
- make sure the non-free-firmware component is available for AMD graphics firmware;
- ensure that apt update completes without errors;
- check that no unknown or conflicting APT Preferences rules are configured.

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

If another Debian release or architecture is installed, do not apply the kernel rule without adapting it.

Check the existing Backports entries:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

If the source is already enabled, do not create a duplicate entry. Check its URI, suite and components. This procedure uses the official deb.debian.org archive, the trixie-backports suite, and only the main and non-free-firmware components.

## 5. Enabling Trixie Backports

Create a separate deb822 file:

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

Field descriptions:

| Field | Purpose |
|---|---|
| Types: deb | Retrieve binary package indexes |
| URIs | Use the official Debian archive |
| Suites | Enable Trixie Backports only |
| Components: main | Access to the kernel and Mesa |
| Components: non-free-firmware | Access to AMD graphics firmware |
| Signed-By | Verify signatures using the keyring from debian-archive-keyring |

Source indexes (deb-src) are not required for normal installation and updates of binary packages. If the existing system already uses another valid path to the Debian keyring, do not change it only to match this example.

## 6. Selectively raising APT priority

Create a separate preferences file:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-selected.pref <<'EOF'
Package: src:linux-signed-amd64:any src:linux:any src:mesa:any firmware-amd-graphics
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Set standard permissions:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-selected.pref
~~~

Rule explanation:

- src:linux-signed-amd64:any — binary packages built from linux-signed-amd64 for all architectures;
- src:linux:any — binary packages built from linux, including versioned modules and headers;
- src:mesa:any — binary packages built from the Mesa source package, including libraries and drivers for additional architectures;
- firmware-amd-graphics — only the specific AMD graphics firmware binary package;
- Pin: release n=trixie-backports — the rule applies only to versions from Trixie Backports;
- Pin-Priority: 990 — selected Backports versions become preferred candidates.

The :any suffix matters on Multi-Arch systems, for example when 32-bit Mesa libraries are installed on a 64-bit system. It allows the rule to match binary packages of any architecture.

Do not replace the source package names with approximations or use src:firmware-nonfree:any: that rule would extend the elevated priority to other firmware built from the same source package.

The rule changes version selection; it does not install every binary package built from a source package. APT upgrades packages that are already installed and installs only additional packages required to satisfy the dependencies of the selected upgrades.

## 7. Updating indexes and checking priorities

Refresh the local APT indexes:

~~~bash
apt update
~~~

Check the available versions of the selected packages:

~~~bash
apt-cache policy \
    linux-image-amd64 \
    linux-modules-amd64 \
    linux-headers-amd64 \
    libgl1-mesa-dri \
    libegl-mesa0 \
    libglx-mesa0 \
    libgbm1 \
    mesa-vulkan-drivers \
    firmware-amd-graphics
~~~

For versions from Trixie Backports, the selected packages should show priority 990. Also check the Candidate line: it should identify the expected version.

To check an unrelated package, you can inspect for example:

~~~bash
apt-cache policy bash
~~~

If a version of this package exists in Trixie Backports, it should retain the ordinary priority 100 rather than 990.

If the results differ from expectations, do not continue with installation. Check the files in /etc/apt/preferences.d/ and /etc/apt/sources.list.d/, as well as the other APT settings.

## 8. Installation and normal updates

### 8.1. Checking for the kernel metapackage and AMD firmware

Check whether the packages are installed:

~~~bash
dpkg-query -W linux-image-amd64 firmware-amd-graphics
~~~

If linux-image-amd64 is missing, install the metapackage:

~~~bash
apt install linux-image-amd64
~~~

It allows APT to track subsequent kernel releases for the amd64 architecture.

If firmware-amd-graphics is not installed and AMD graphics firmware is required, install the package:

~~~bash
apt install firmware-amd-graphics
~~~

With the Preferences rule in place, APT should select the preferred versions of these packages from Trixie Backports. Before confirming, review the list of packages to be installed, upgraded and removed.

### 8.2. Kernel headers

Not every user needs kernel headers. They may be required to build external kernel modules, for example with DKMS.

If such modules are used, check whether the metapackage is installed:

~~~bash
dpkg-query -W linux-headers-amd64
~~~

Install it when needed:

~~~bash
apt install linux-headers-amd64
~~~

After installation, both the metapackage and the versioned headers will be covered by the selected APT policy.

### 8.3. Mesa

A standard Debian desktop installation normally already contains the required Mesa libraries. Do not install the entire Mesa package set merely to update it: first check installed packages and available candidates with apt-cache policy.

The src:mesa:any rule applies to binary packages built from the Mesa source package. It covers installed graphics libraries and drivers, for example DRI, EGL, GLX, GBM, Gallium and Vulkan. The binary package set changes between Mesa versions, so the list in section 7 is for verification and is not a mandatory list to install manually.

### 8.4. Normal system upgrades

After configuring the source and Preferences, refresh the indexes and run the normal upgrade:

~~~bash
apt update
apt upgrade
~~~

The apt upgrade command installs available upgrades of packages already installed. It may install new packages if required by dependencies, but it does not remove existing packages. This allows selected kernel versions and their new dependencies to be upgraded without repeatedly specifying -t trixie-backports.

Do not use apt -t trixie-backports upgrade for routine maintenance: it sets Backports as the target release for the operation and therefore goes beyond the selective rule described on this page.

If apt upgrade leaves individual packages unupgraded, first investigate why and run only a simulation of the full upgrade:

~~~bash
apt -s full-upgrade
~~~

Review every proposed removal and dependency change. If APT's proposed solution is undesirable, do not confirm the operation. If the plan is understood and acceptable, the full upgrade can be run separately:

~~~bash
apt full-upgrade
~~~

full-upgrade can remove installed packages. It is not a command for unconditional automatic maintenance.

## 9. Verification after updating

After a kernel and firmware update, reboot the system to load the new kernel and use the corresponding firmware.

Check the running kernel version:

~~~bash
uname -r
~~~

Check installed package versions:

~~~bash
dpkg-query -W \
    linux-image-amd64 \
    linux-modules-amd64 \
    linux-headers-amd64 \
    libgl1-mesa-dri \
    libegl-mesa0 \
    libglx-mesa0 \
    libgbm1 \
    mesa-vulkan-drivers \
    firmware-amd-graphics
~~~

If some packages are not installed, dpkg-query may report them separately. This does not mean that the entire update verification failed.

To list available upgrades:

~~~bash
apt list --upgradable
~~~

Recheck candidates with apt-cache policy when needed. A new package version in the APT index does not prove that the running kernel or an application is already using it: uname -r reports the running kernel, and graphical applications should be restarted after their Mesa libraries are updated.

## 10. Limitations and maintenance

Debian Backports does not undergo the same amount of testing as the stable archive. The co-installability of all Backports packages is not tested, and packages are supported on a best-effort basis. This is why the rule is limited to three selected components and their necessary dependencies.

Keep the following limitations in mind:

- firmware-amd-graphics is for supported AMD/ATI graphics and NPU chips; having the package does not guarantee support for every device or GPU feature;
- updating Mesa does not replace the kernel or firmware, and vice versa: these are related but separate graphics-stack components;
- the src:mesa rule affects all installed binary packages built from the Mesa source package, not only OpenGL or Vulkan;
- priority 990 deliberately prefers Backports for the selected families. Check candidates and the proposed transaction before updating;
- disabling the Backports source file does not by itself restore package versions to those from Trixie;
- do not add a global Pin for Package: * and do not set Trixie Backports as the target release for the entire system.

For Backports update and problem announcements, use the official Debian Backports channels. When dependency errors occur, do not disable APT signature verification and do not use options that permit installing untrusted packages.

## 11. Completion criteria

The configuration is complete when:

- Debian 13 Trixie and the amd64 architecture are confirmed;
- Trixie Backports is enabled in a separate deb822 file;
- the main and non-free-firmware components are enabled;
- APT successfully refreshes its indexes;
- a separate Preferences rule raises priority only for linux-signed-amd64, linux, mesa and firmware-amd-graphics from Trixie Backports;
- selected versions show the expected priority 990 in apt-cache policy;
- unrelated Backports packages have not received priority 990;
- the apt upgrade simulation does not propose unexpected removals;
- after the update and reboot, the system boots with the new kernel.

## 12. Official sources

1. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — purpose of Backports, enabling the source, default priority 100, selective installation and compatibility warnings.
2. [Debian Backports — Announcements](https://lists.debian.org/debian-backports-announce/) — official announcements about Backports updates.
3. [APT preferences(5), Debian Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — Package matching, source package matching through src:, the :any suffix, Pin, Pin-Priority and APT priorities.
4. [APT sources.list(5), Debian Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — deb822 .sources format, suites, components and Signed-By.
5. [APT(8), Debian Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — behavior of apt upgrade and apt full-upgrade.
6. [linux-image-amd64 in Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64) — linux-signed-amd64 source package and dependencies of the amd64 kernel metapackage.
7. [linux-headers-amd64 in Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-headers-amd64) — kernel headers metapackage.
8. [Versioned linux-modules package in Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-modules-7.3.4%2Bdeb13-amd64) — an example of a versioned modules package built from the linux source package.
9. [Mesa source package in Trixie Backports](https://packages.debian.org/trixie-backports/source/mesa) — binary packages built from the mesa source package.
10. [firmware-amd-graphics in Trixie Backports](https://packages.debian.org/trixie-backports/firmware-amd-graphics) — package purpose, firmware-nonfree source and non-free-firmware component.
11. [Debian Policy — The Debian Archive](https://www.debian.org/doc/debian-policy/ch-archive.html) — normative information about Debian archive components.

Package versions in the Backports archive change. Use the local apt-cache policy output after apt update to make installation decisions rather than relying on version numbers preserved in this guide.

---

Debian and APT are independent projects. This page is material from Debian Personal Setup Guide and is not official Debian Project documentation or a Debian Project recommendation.
