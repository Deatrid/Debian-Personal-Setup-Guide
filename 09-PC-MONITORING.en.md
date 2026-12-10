<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 09. Monitoring PC resources and gaming performance on Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [09. Мониторинг ресурсов ПК и игровой производительности в Debian 13 (Trixie)](09-PC-MONITORING.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie), amd64, KDE Plasma  
**Current Debian Stable point release at the review date:** 13.8 (21 November 2026)  
**Review date:** 2026-12-10  
**License:** GPL-3.0-only

> This page covers utilities for retrieving hardware information, monitoring system resources, and displaying in-game performance metrics. The main utilities and MangoHud are installed from the official Debian 13 Trixie archive. GOverlay is covered both as a Debian package and as an optional newer upstream release. MangoJuice from Flathub is included as an alternative graphical MangoHud configuration editor.

## 1. Purpose and scope

The following tools are covered:

- **Fastfetch** — a concise summary of the operating system, hardware, and software environment.
- **CPUFetch** — information about the central processing unit.
- **btop** — an interactive monitor for CPU, memory, storage, network activity, and processes.
- **MangoHud** — an on-screen overlay for monitoring Vulkan and OpenGL application performance, including games.
- **GOverlay** — a graphical interface for configuring MangoHud and other gaming overlays.
- **MangoJuice** — an alternative graphical MangoHud settings editor available through Flathub.

Fastfetch and CPUFetch primarily display system and processor information. btop is intended for observing resource usage in real time. MangoHud displays selected metrics directly over a running game.

All APT package-management commands in this guide are run in Konsole from a root session opened with `su -`. User utilities and Steam itself must be run from the regular user account, not as root.

## 2. Prerequisites

Before following this procedure:

- use Debian GNU/Linux 13 Trixie with KDE Plasma;
- complete the first guide page — [configuring official APT sources](01-APT-SOURCES.en.md);
- make sure APT can retrieve package indexes without errors;
- to install MangoJuice or the Flatpak version of MangoHud, first complete [the second guide page — setting up Flatpak and Flathub](02-FLATPAK.en.md).

Open Konsole and obtain a root session:

~~~bash
su -
~~~

Check the Debian release and architecture:

~~~bash
. /etc/os-release
printf 'System: %s\nCodename: %s\nArchitecture: ' "$PRETTY_NAME" "$VERSION_CODENAME"
dpkg --print-architecture
~~~

The expected codename is:

~~~text
trixie
~~~

This guide targets Debian 13 Trixie. If another Debian release is installed, do not apply the package installation commands without separately checking package availability.

## 3. Installing utilities from the official Debian archive

Update the package indexes:

~~~bash
apt update
~~~

Install the main utilities:

~~~bash
apt install fastfetch cpufetch btop mangohud goverlay
~~~

Package purposes:

| Package | Purpose |
|---|---|
| `fastfetch` | Displays a concise summary of the operating system and hardware |
| `cpufetch` | Displays central processor information |
| `btop` | Monitors CPU, memory, storage, network activity, and processes |
| `mangohud` | Vulkan/OpenGL performance overlay |
| `goverlay` | Graphical configuration and preview for MangoHud, vkBasalt, and ReplaySorcery |

All listed packages are available in the official Debian 13 Trixie archive. The GOverlay package also depends on MangoHud, so APT installs it as a required dependency; MangoHud is included explicitly in the command to make the intended package set clear.

### 3.1. Additional information for NVIDIA GPUs

According to the Debian package description, MangoHud requires the `libxnvctrl0` library to retrieve data for NVIDIA GPUs.

If the system uses a discrete or integrated NVIDIA GPU, install it separately:

~~~bash
apt install libxnvctrl0
~~~

This additional package is not required for AMD or Intel GPUs.

## 4. Monitoring from the terminal

After installation, leave the root session:

~~~bash
exit
~~~

Run the following utilities from Konsole as the regular user.

### 4.1. Fastfetch

Displays a concise system summary:

~~~bash
fastfetch
~~~

### 4.2. CPUFetch

Displays information about the central processor:

~~~bash
cpufetch
~~~

### 4.3. btop

Starts the interactive resource monitor:

~~~bash
btop
~~~

btop can display CPU load, memory and storage usage, network activity, and the process list. Press `q` to exit.

## 5. MangoHud: Vulkan and OpenGL gaming overlay

MangoHud is a configurable on-screen overlay for Vulkan and OpenGL applications. It can display frame rate (FPS), frame time (frametime), CPU and GPU load, temperatures, and other available metrics.

The set of available sensors and metrics depends on the hardware, driver, and support for each particular metric.

### 5.1. Launching a game through Steam

For a regular Steam installation that is not a Flatpak application:

1. Open the Steam Library.
2. Select a game and open its Properties.
3. In the General section, find the Launch Options field.
4. Add the following line:

~~~text
mangohud %command%
~~~

Steam will launch the game with MangoHud. To disable the overlay for a particular game, remove this line from that game's launch options.

### 5.2. Launching other applications

For a Vulkan or OpenGL application, MangoHud can be invoked from the command line:

~~~bash
mangohud /path/to/application
~~~

Replace the example with the actual command used to launch the application. The `mangohud` command prefix is documented by the upstream MangoHud project for Vulkan and OpenGL.

## 6. GOverlay: graphical configuration of gaming overlays

GOverlay provides a graphical interface for configuring Vulkan/OpenGL overlays and previewing their appearance. The Debian 13 package supports:

- MangoHud;
- vkBasalt;
- ReplaySorcery.

GOverlay was already installed by the command in section 3. Launch it from the KDE Plasma application menu.

GOverlay can be used to adjust MangoHud settings without manually editing the configuration file. MangoHud itself remains responsible for displaying the metrics.

### 6.1. Installing the latest upstream version

The GOverlay version in the official Debian 13 Trixie archive is **1.0-1**. For a newer version, the developer publishes native **.deb** packages for Debian/Ubuntu as well as AppImage builds on the official Releases page.

At the review date, the latest stable upstream version is **GOverlay 2.0**, released on 24 November 2026. The **goverlay-2.0-x86_64.deb** package is available for the target amd64 architecture.

This is an upstream package, not a package built and maintained by Debian. It replaces the installed GOverlay package with the same package name. No additional APT repository is configured.

Check the system architecture:

~~~bash
dpkg --print-architecture
~~~

The expected value for the file below is:

~~~text
amd64
~~~

Open a root session:

~~~bash
su -
~~~

Update the package indexes and install a download utility:

~~~bash
apt update
apt install curl ca-certificates
~~~

Change to root's home directory and download the official .deb from the project's Releases page:

~~~bash
cd /root
curl --fail --location --proto '=https' --tlsv1.2 \
    --output goverlay-2.0-x86_64.deb \
    https://github.com/benjamimgois/goverlay/releases/download/2.0/goverlay-2.0-x86_64.deb
~~~

Verify the file's SHA-256 before installation. The checksum below corresponds specifically to the official goverlay-2.0-x86_64.deb asset in GitHub Release 2.0:

~~~bash
sha256sum --check <<'EOF'
ffa59049496d143721ffbcf871725f5fe347f1e8c5af64a8c1df95ea8689c928  goverlay-2.0-x86_64.deb
EOF
~~~

Continue only if the result is:

~~~text
goverlay-2.0-x86_64.deb: OK
~~~

Install the local package through APT:

~~~bash
apt install ./goverlay-2.0-x86_64.deb
~~~

APT resolves the package dependencies using the configured Debian sources. The upstream package lists libqt6pas6, libc6, and libx11-6 as dependencies; libqt6pas6 is available from the official Debian Trixie archive.

Check the installed version:

~~~bash
dpkg-query -W goverlay
~~~

The expected version for this build is:

~~~text
goverlay    2.0
~~~

Leave the root session after verification:

~~~bash
exit
~~~

Launch GOverlay from the KDE Plasma application menu as the regular user.

**Maintaining the upstream package:** this .deb does not add the developer's update repository. New GOverlay releases will not arrive automatically through apt upgrade from Debian Stable. To update, repeat the procedure with the new file from the [official Releases page](https://github.com/benjamimgois/goverlay/releases/latest) and verify the checksum published for that asset. Never reuse the old SHA-256 for a different release or file.

To stay with the Debian-maintained build, keep the goverlay package from Trixie. To use a newer upstream build integrated into the system, use the official .deb with this procedure. Do not install multiple GOverlay variants (APT, upstream .deb, and Flatpak) at the same time, to avoid confusing separate application copies and their settings.

### 6.2. Nightly build: the newest development version

In addition to stable releases, the developer publishes a separate **GOverlay Nightly** preview build. It may contain changes that have not yet reached a stable release, so bugs and regressions are possible. For a regular production system, the stable release described in subsection 6.1 is the preferred choice.

At the review date, the current Nightly build was published on 9 December 2026. The **goverlay_3ad29ab53_amd64.deb** file is available for Debian amd64.

To test this preview build, open a root session:

~~~bash
su -
~~~

Make sure curl is installed, then download the current Nightly file:

~~~bash
apt update
apt install curl ca-certificates
cd /root
curl --fail --location --proto '=https' --tlsv1.2 \
    --output goverlay_3ad29ab53_amd64.deb \
    https://github.com/benjamimgois/goverlay/releases/download/nightly/goverlay_3ad29ab53_amd64.deb
~~~

Verify the checksum for this exact build:

~~~bash
sha256sum --check <<'EOF'
fc4f048f154bb4eb9c852216e6e2d33cc03472c7ef1bfe41e1ba5fe92696494b  goverlay_3ad29ab53_amd64.deb
EOF
~~~

Continue only if the result is:

~~~text
goverlay_3ad29ab53_amd64.deb: OK
~~~

Install the package:

~~~bash
apt install ./goverlay_3ad29ab53_amd64.deb
dpkg-query -W goverlay
~~~

Leave the root session after verification:

~~~bash
exit
~~~

Launch the application as the regular user.

**Important:** Nightly is a preview build, not a stable release, and it changes as new builds are published. The filename and SHA-256 change with each build. For the next update, open the [official GOverlay Nightly page](https://github.com/benjamimgois/goverlay/releases/tag/nightly), choose the current amd64 .deb, and verify the SHA-256 published for that asset. Never reuse an old checksum for a new file. Do not use Nightly merely to obtain a larger version number on a main working system when predictability and stability matter more.


## 7. MangoJuice — an alternative graphical MangoHud editor

MangoJuice is a separate application for editing MangoHud settings. Its upstream project describes it as an alternative to GOverlay for configuring MangoHud.

Unlike GOverlay, MangoJuice does not replace MangoHud itself: the overlay must be installed separately. This guide has already installed MangoHud from APT.

MangoJuice is distributed through Flathub rather than as a Debian Trixie package. If Flathub has already been configured system-wide by following the second guide page, open a root session:

~~~bash
su -
~~~

Install the application in the system-wide Flatpak installation:

~~~bash
flatpak install --system flathub io.github.radiolamp.mangojuice
~~~

Leave the root session after installation:

~~~bash
exit
~~~

Launch MangoJuice from the KDE Plasma application menu as the regular user.

**Choose one graphical editor according to your preference.** GOverlay is available directly from the official Debian archive; MangoJuice is installed separately through Flathub. There is no need to install both editors.

## 8. When Steam is installed as a Flatpak

The launch option described in section 5 is intended for a regular Steam installation. For the Flatpak version of Steam, MangoHud must also be available inside the Flatpak environment.

Make sure Flathub is configured according to the second guide page. Then open a root session:

~~~bash
su -
~~~

Install the MangoHud layer for Flatpak Vulkan applications:

~~~bash
flatpak install --system flathub org.freedesktop.Platform.VulkanLayer.MangoHud
~~~

Leave the root session:

~~~bash
exit
~~~

As the regular user, run the command provided in the official MangoHud instructions to enable the overlay for all Flatpak Steam games:

~~~bash
flatpak override --user --env=MANGOHUD=1 com.valvesoftware.Steam
~~~

This setting defines an environment variable for Flatpak Steam and the processes it launches. The MangoHud documentation describes `MANGOHUD=1` as a way to enable the Vulkan layer; do not treat it as a universal method for enabling an OpenGL overlay in every Flatpak application.

## 9. Support for 32-bit applications on amd64

In some cases, MangoHud is also required by 32-bit applications. The upstream MangoHud documentation specifically lists the `mangohud:i386` package for Debian.

First check whether the i386 foreign architecture is already enabled:

~~~bash
dpkg --print-foreign-architectures
~~~

If `i386` is already listed, there is no need to add it again. If it is absent, open a root session:

~~~bash
su -
~~~

Add the architecture and update the package indexes:

~~~bash
dpkg --add-architecture i386
apt update
~~~

Install the 32-bit MangoHud package:

~~~bash
apt install mangohud:i386
~~~

Leave the root session when finished:

~~~bash
exit
~~~

Do not add i386 without a reason: this step is only needed when applications actually require the 32-bit MangoHud library. Debian 13 supports i386 on amd64 as a secondary architecture for running 32-bit software.

## 10. Verifying the result

Check which package versions are installed and which sources APT offers:

~~~bash
apt-cache policy fastfetch cpufetch btop mangohud goverlay
~~~

Check that the main commands are available:

~~~bash
command -v fastfetch cpufetch btop mangohud goverlay
~~~

Then launch Fastfetch, CPUFetch, and btop. To test MangoHud, use a game or application that supports Vulkan/OpenGL.

A metric missing from the overlay does not necessarily indicate an installation problem: availability of temperatures, clock speeds, power consumption, and other sensors depends on the hardware model, driver, and the implementation of support in MangoHud.

## 11. Completion criteria

The setup is complete when:

- Fastfetch, CPUFetch, btop, and MangoHud are installed from the official Debian Trixie archive;
- GOverlay is installed either from the Debian archive or from an official upstream release after SHA-256 verification;
- Fastfetch and CPUFetch display system and processor information;
- btop starts and displays system load;
- MangoHud starts with a selected game or application;
- MangoHud settings can be changed through GOverlay or, when preferred, MangoJuice;
- for Flatpak Steam, the corresponding Vulkan layer is installed and the per-user override is applied;
- the 32-bit package is installed only when genuinely required.

This procedure does not add third-party APT repositories, install GPU drivers, or change the kernel or graphics-stack configuration. AMD, Intel Arc, and NVIDIA driver configuration is covered on separate guide pages.

## 12. Official documentation and sources

### Debian 13 Trixie

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — release information and the current Debian Stable point release.
2. [Debian Packages — fastfetch](https://packages.debian.org/trixie/fastfetch) — availability and description of Fastfetch.
3. [Debian Packages — cpufetch](https://packages.debian.org/trixie/cpufetch) — availability and description of CPUFetch.
4. [Debian Packages — btop](https://packages.debian.org/trixie/btop) — description of btop resource-monitor features.
5. [Debian Packages — mangohud](https://packages.debian.org/trixie/mangohud) — MangoHud description and the note about `libxnvctrl0` for NVIDIA.
6. [Debian Packages — goverlay](https://packages.debian.org/trixie/goverlay) — GOverlay supported overlays and dependencies.
7. [Debian Packages — libxnvctrl0](https://packages.debian.org/trixie/libxnvctrl0) — NVIDIA NV-CONTROL library.
8. [Debian Wiki — Multiarch HOWTO](https://wiki.debian.org/Multiarch/HOWTO) — the i386 foreign architecture on amd64 systems.

### Upstream projects and Flatpak

9. [MangoHud — official repository and README](https://github.com/flightlessmango/MangoHud) — Debian installation, Vulkan/OpenGL application launch, Steam launch option, Flatpak Vulkan Layer, and i386 support.
10. [GOverlay — official repository](https://github.com/benjamimgois/goverlay) — purpose and features of the graphical overlay configurator.
11. [MangoJuice — official repository](https://github.com/radiolamp/mangojuice) — application purpose and its positioning as a GOverlay alternative.
12. [MangoJuice — Flathub](https://flathub.org/en/apps/io.github.radiolamp.mangojuice) — application listing and Flatpak ID.
13. [Flatpak Command Reference](https://docs.flatpak.org/en/latest/flatpak-command-reference.html) — the `--system` system-wide installation and `--user` per-user override options.
14. [GOverlay — official 2.0 release](https://github.com/benjamimgois/goverlay/releases/tag/2.0) — upstream release published on 24 November 2026, with amd64 and aarch64 builds.
15. [GitHub API — latest GOverlay release metadata](https://api.github.com/repos/benjamimgois/goverlay/releases/latest) — latest version, asset names, and published SHA-256 digests.
16. [GOverlay — Debian package control](https://github.com/benjamimgois/goverlay/blob/3ad29ab53e98b083d9c4935cf82a78536c372919/packaging/deb/control) — dependencies of the official upstream .deb package.
17. [Debian Packages — libqt6pas6 in Trixie](https://packages.debian.org/trixie/libqt6pas6) — availability of the libqt6pas6 dependency in the official Debian archive.
18. [APT manual page for Debian Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — APT package-management command reference.
19. [GOverlay — official Nightly release](https://github.com/benjamimgois/goverlay/releases/tag/nightly) — preview builds and their checksums.

Debian, KDE Plasma, Flatpak, Flathub, MangoHud, GOverlay, and MangoJuice are independent projects. This page is a Debian Personal Setup Guide project document, not official documentation from those projects and not a statement of their endorsement.

## Applying changes and rebooting

A system reboot is not required. After installing or updating Fastfetch, CPUFetch, btop, MangoHud, GOverlay, or MangoJuice, launch the relevant applications again.

To make a game or another application load updated libraries and MangoHud settings, close it completely and launch it again. If Steam was running while overlay components were updated, exit Steam completely and reopen it. Restart the KDE Plasma session only when you changed settings that are applied at user login.

