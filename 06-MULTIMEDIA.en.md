<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 06. Extending multimedia support in Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [06. Расширение мультимедийной поддержки](06-MULTIMEDIA.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie) with KDE Plasma  
**Reviewed:** 2026-12-10  
**License:** GPL-3.0-only

> This page describes installing multimedia tools, additional GStreamer plugins, and the PipeWire Bluetooth component from the official Debian 13 repositories. It does not add third-party repositories and is not a generic troubleshooting procedure for GNOME errors.

## 1. Purpose and scope

This page describes how to install additional multimedia components using the standard package management system in Debian 13. All listed applications and plugins are installed from the official Debian repositories.

The resulting setup adds:

- FFmpeg tools for processing, converting, and inspecting audio and video;
- LAME, a separate command-line MP3 encoding application;
- the PipeWire Bluetooth plugin, which depends on a free aptX implementation;
- a set of GStreamer plugins, including additional format support through FFmpeg.

Installing extended multimedia components does not mean that every format will be available in every application. Support depends on the specific plugin, build, application, device, and any applicable format restrictions.

## 2. Prerequisites

### 2.1. Requirements

Before following this procedure:

- use Debian 13, codenamed `trixie`;
- configure the official Debian repositories as described on the first guide page;
- make sure `apt update` completes without errors;
- open Konsole and start a separate root session.

Run:

    su -

Check the release:

    . /etc/os-release
    printf 'System: %s\nCodename: %s\n' "$PRETTY_NAME" "$VERSION_CODENAME"

The expected codename is:

    trixie

If another Debian release is installed, do not apply this page without checking package availability and purpose for that release.

### 2.2. Refreshing APT indexes

Refresh the available package indexes before installing software:

    apt update

This command refreshes local indexes. It does not install software updates or change the versions of already installed packages.

## 3. FFmpeg and MP3

### 3.1. Installing FFmpeg

Install the package from the official Debian archive:

    apt install ffmpeg

The `ffmpeg` package provides several tools:

| Tool | Purpose |
|---|---|
| `ffmpeg` | Converts and processes multimedia files |
| `ffplay` | A simple media player based on FFmpeg |
| `ffprobe` | Inspects multimedia streams and file properties |

The `ffmpeg` package is available directly from the official Debian 13 repository. Installation does not require replacing a package, adding extra repositories, or using a third-party build.

### 3.2. The separate LAME application

To install the LAME command-line application, run:

    apt install lame

The `lame` package contains a user-facing command-line frontend for the `libmp3lame0` MP3 encoding library. It does not replace FFmpeg: it is a separate tool that can be run independently.

Installing `lame` is optional when you do not need the standalone LAME application and the capabilities of FFmpeg and applications using its libraries are sufficient.

## 4. Bluetooth aptX in PipeWire

### 4.1. Bluetooth plugin

On Debian 13, the PipeWire Bluetooth plugin package is named:

    apt install libspa-0.2-bluetooth

This package adds Bluetooth audio-device support to the PipeWire server. One of its direct dependencies is `libfreeaptx0`, a free implementation of aptX. Therefore, there is no need to install a separate package named `pipewire-codec-aptx`: that package name is not used in Debian 13.

### 4.2. When the PipeWire audio stack is not installed

Debian provides a metapackage for a standard desktop PipeWire audio setup:

    apt install pipewire-audio

It depends on the `libspa-0.2-bluetooth` plugin, as well as PipeWire components for ALSA and PulseAudio and the WirePlumber session manager.

When PipeWire is already installed and working, installing the Bluetooth plugin from section 4.1 is sufficient. Do not install a different audio stack blindly: first check which sound server the system already uses.

### 4.3. aptX limitations

The presence of `libfreeaptx0` and the Bluetooth plugin does not guarantee that a connection to a particular headset will use aptX.

Actual codec operation requires compatibility in the Bluetooth audio stack, aptX support in the headset, and successful negotiation of that codec during connection setup. Package installation confirms that the software component is present; it does not identify the codec selected for an active connection.

## 5. Additional GStreamer components

### 5.1. Installing the plugin set

To extend the available GStreamer functionality, install the following packages:

    apt install \
        gstreamer1.0-plugins-base \
        gstreamer1.0-plugins-good \
        gstreamer1.0-plugins-bad \
        gstreamer1.0-plugins-ugly \
        gstreamer1.0-libav \
        gstreamer1.0-tools

Package purposes:

| Package | Purpose |
|---|---|
| `gstreamer1.0-plugins-base` | The base GStreamer plugin set |
| `gstreamer1.0-plugins-good` | A plugin set described by Debian as good quality and distributed under the LGPL |
| `gstreamer1.0-plugins-bad` | Plugins that may lack code review, documentation, tests, a maintainer, or widespread use |
| `gstreamer1.0-plugins-ugly` | Good-quality plugins that may pose distribution problems |
| `gstreamer1.0-libav` | A GStreamer plugin that uses FFmpeg libraries to support additional audio and video formats |
| `gstreamer1.0-tools` | GStreamer utilities, including `gst-inspect-1.0` for inspecting plugins and elements |

The `bad` and `ugly` packages broaden the available component set, but they are not required for every desktop application. Review the package descriptions and the distribution terms applicable to their components. They can be omitted when they are not needed.

## 6. The GStreamer PackageKit component

Debian provides a separate package:

    gstreamer1.0-packagekit

It provides a GStreamer plugin for searching for and installing audio and video codecs through PackageKit.

The `gstreamer1.0-packagekit` package provides a separate GStreamer plugin associated with PackageKit and on-demand codec installation by applications. It is not part of the package set listed here and is not required to install FFmpeg, the PipeWire Bluetooth plugin, or the listed GStreamer plugin sets. It is therefore not installed by this procedure.

Do not automatically remove PackageKit, its components, or desktop-environment packages. If the plugin is already installed and appears to be related to a specific problem, identify the cause and check dependencies first; remove it only after confirming that other packages and applications do not require it.

Installing or omitting this plugin is not a universal fix for GNOME errors. Troubleshooting the desktop environment requires a specific error and its log.

## 7. Verifying the installation

### 7.1. Checking FFmpeg and LAME

Run:

    ffmpeg -version
    lame --version

Both programs should display information about their versions and builds.

### 7.2. Checking GStreamer

Check that the utility is available:

    gst-inspect-1.0 --version

To inspect an element provided by the FFmpeg plugin, run:

    gst-inspect-1.0 avdec_h264

The command should display the element description when that decoder is available in the installed plugin set.

### 7.3. Checking Bluetooth components

Check that the packages are installed:

    dpkg-query -W libspa-0.2-bluetooth libfreeaptx0

This verifies package presence. It does not show which codec is actually used by an active Bluetooth connection.

## 8. Completion criteria

The installation of the selected components is complete when:

- `ffmpeg -version` runs successfully;
- the separate `lame` application is available when required;
- the PipeWire Bluetooth plugin is installed when the system uses PipeWire and Bluetooth audio is required;
- `libfreeaptx0` is present as a dependency of the Bluetooth plugin;
- the required GStreamer plugins are installed;
- `gst-inspect-1.0` runs and can inspect available elements;
- packages were installed from the official Debian repositories.

Do not treat package presence as proof that every application supports every format or that aptX has been selected for a Bluetooth connection.

## 9. Official sources

All links below lead to package pages in the official Debian Trixie repository.

### FFmpeg and MP3

- [ffmpeg — multimedia processing tools](https://packages.debian.org/trixie/ffmpeg)
- [lame — command-line MP3 encoder frontend](https://packages.debian.org/trixie/lame)

### PipeWire and Bluetooth

- [libspa-0.2-bluetooth — PipeWire Bluetooth plugins](https://packages.debian.org/trixie/libspa-0.2-bluetooth)
- [libfreeaptx0 — free aptX implementation](https://packages.debian.org/trixie/libfreeaptx0)
- [pipewire-audio — standard desktop PipeWire set](https://packages.debian.org/trixie/pipewire-audio)

### GStreamer and PackageKit

- [gstreamer1.0-plugins-base](https://packages.debian.org/trixie/gstreamer1.0-plugins-base)
- [gstreamer1.0-plugins-good](https://packages.debian.org/trixie/gstreamer1.0-plugins-good)
- [gstreamer1.0-plugins-bad](https://packages.debian.org/trixie/gstreamer1.0-plugins-bad)
- [gstreamer1.0-plugins-ugly](https://packages.debian.org/trixie/gstreamer1.0-plugins-ugly)
- [gstreamer1.0-libav](https://packages.debian.org/trixie/gstreamer1.0-libav)
- [gstreamer1.0-tools](https://packages.debian.org/trixie/gstreamer1.0-tools)
- [gstreamer1.0-packagekit](https://packages.debian.org/trixie/gstreamer1.0-packagekit)

---

This page covers package installation and basic package-presence checks. Application-specific configuration, playback troubleshooting, and diagnosis of a particular Bluetooth codec are separate topics.

## Applying changes and rebooting

A Debian system reboot is normally not required. After installing or updating multimedia libraries, close and relaunch the applications that use them: already-running processes may continue using libraries loaded before the update.

If KDE Plasma does not detect newly installed PipeWire or Bluetooth components, first log out of the desktop session and log in again. A full system reboot is not a standard requirement for the FFmpeg, LAME, GStreamer, or PipeWire Bluetooth plugin installation covered by this page.

