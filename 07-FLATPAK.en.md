<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 07. Setting up Flatpak and Flathub on Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [07. Подключение Flatpak и Flathub](07-FLATPAK.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie) with KDE Plasma  
**Reviewed:** 2026-12-10  
**License:** GPL-3.0-only

> This is the seventh practical page of the guide. It describes installing Flatpak from the official Debian archive, adding Flathub as a system-wide Flatpak remote, and integrating Flatpak with KDE Discover. Installing individual applications is outside this procedure's scope.

## 1. Purpose and scope

This procedure configures Flatpak support on Debian 13 with KDE Plasma.

Two packages from the Debian repositories are installed:

- `flatpak` — the infrastructure for installing and managing Flatpak applications;
- `plasma-discover-backend-flatpak` — the component that adds Flatpak support to KDE Discover.

Flathub is then added separately as a remote Flatpak application repository. Flathub is not an APT package archive and is not added to Debian's APT source configuration.

All administrative commands are run in Konsole from a separate root session started with `su -`.

## 2. Prerequisites

Before following this procedure:

- use Debian GNU/Linux 13 (Trixie) with KDE Plasma;
- complete the first guide page — [configuring the official APT sources](01-APT-SOURCES.en.md);
- make sure APT can retrieve package indexes from the configured repositories;
- ensure that the system has network access for connecting to Flathub.

Do not use this procedure on other Debian releases without separately checking package availability and command compatibility.

### 2.1. Entering a root session

Open Konsole and run:

    su -

Enter the root user's password. Run all subsequent administrative commands in this root session.

### 2.2. Checking the Debian release

Run:

    . /etc/os-release
    printf 'System: %s\nCodename: %s\n' "$PRETTY_NAME" "$VERSION_CODENAME"

The expected release codename for this page is:

    trixie

If `VERSION_CODENAME` is different, stop and check the instructions for the installed Debian release.

## 3. Installing Flatpak and the KDE Discover component

First, refresh the local package indexes:

    apt update

If the command reports package-index retrieval or signature-verification errors, resolve the APT source problem first. Do not continue while configured sources are unverified or unavailable.

Install Flatpak and the KDE Discover integration component:

    apt install flatpak plasma-discover-backend-flatpak

Package purposes:

| Package | Purpose |
|---|---|
| `flatpak` | The deployment and management framework for Flatpak desktop applications |
| `plasma-discover-backend-flatpak` | The Flatpak backend for KDE Discover |

APT resolves the selected packages' dependencies automatically. GNOME Software and its Flatpak plugin are not required for KDE Plasma.

## 4. Checking existing system Flatpak remotes

Before adding Flathub, inspect the list of system-wide remotes:

    flatpak remotes --system --show-details

If a remote named `flathub` is already present, check its URL. The command `flatpak remotes --system --show-details` displays the URL of the repository itself, not the URL of the `.flatpakrepo` file used when adding the remote. The expected URL for standard Flathub is:

    https://dl.flathub.org/repo/

Do not add a second remote with the same name or change an existing remote until you have determined why its address differs.

## 5. Adding Flathub

If the system-wide `flathub` remote has not already been configured, run:

    flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo

Command options:

| Option | Purpose |
|---|---|
| `remote-add` | Adds a Flatpak remote repository |
| `--system` | Modifies the system-wide Flatpak configuration, available to all users |
| `--if-not-exists` | Avoids an error when a remote with that name already exists |
| `flathub` | The local name assigned to the remote |
| URL | The official Flathub repository configuration file |

A `.flatpakrepo` file contains the information needed to configure a remote repository, including its GPG key. This procedure does not use options that disable signature verification.

Important: `--if-not-exists` does not correct the URL of an existing remote. This is why the current configuration should be checked before adding Flathub.

## 6. Verifying the result

Check the installed Flatpak version:

    flatpak --version

Then inspect the system-wide remotes:

    flatpak remotes --system --show-details

The list should contain a remote named:

    flathub

The remote's URL should match:

    https://dl.flathub.org/repo/

If the remote is missing or its URL differs, do not proceed to installing applications until the configuration has been checked.

## 7. Completing the KDE Plasma setup

Leave the root session:

    exit

Restart the system. A restart is included in Flathub's official Debian setup instructions as the final setup step.

After signing in to KDE Plasma, open Discover. Flatpak integration and the configured Flathub catalogue should be available there.

## 8. Keeping APT and Flatpak separate

APT and Flatpak are different software distribution and management mechanisms.

- The `flatpak` and `plasma-discover-backend-flatpak` packages are installed through APT from Debian repositories.
- Flathub is configured inside Flatpak and does not modify `/etc/apt/sources.list` or `/etc/apt/sources.list.d/`.
- Having Flathub configured in Flatpak does not make its applications Debian packages or mean that they are maintained by the Debian Project.
- The scope of a remote and the scope used to install applications are separate settings. This page explicitly configures the remote at system level.

When choosing an application, consider its origin and the permissions it requests. Using Flatpak does not remove the need to assess the publisher's trustworthiness and an application's access permissions.

## 9. What this page does not do

This procedure:

- does not install individual Flatpak applications;
- does not add third-party APT repositories;
- does not add additional Flatpak remotes;
- does not change application permissions;
- does not install GNOME Software;
- does not upgrade the entire system with `apt upgrade` or `apt full-upgrade`.

Installing and verifying individual applications, managing permissions, and maintaining Flatpak applications should be documented separately.

## 10. Official sources

Technical information and commands are checked against Debian, Flatpak, and Flathub documentation.

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — information about the target Debian release.
2. [Debian package: flatpak (Trixie)](https://packages.debian.org/trixie/flatpak) — the Flatpak package in the official Debian archive.
3. [Debian package: plasma-discover-backend-flatpak (Trixie)](https://packages.debian.org/trixie/plasma-discover-backend-flatpak) — the purpose and dependencies of the KDE Discover backend.
4. [Flathub — Debian setup](https://flathub.org/en/setup/Debian) — the official procedure for installing Flatpak, the KDE backend, adding Flathub, and restarting.
5. [Flatpak documentation — Using Flatpak](https://docs.flatpak.org/en/latest/using-flatpak.html) — adding and listing remotes, the purpose of the `.flatpakrepo` file, and the `--if-not-exists` option.
6. [Flatpak Command Reference](https://docs.flatpak.org/en/latest/flatpak-command-reference.html) — reference for the `remote-add` and `remotes` options, including `--system`.
7. [Debian Manpages — flatpak-remote-add(1), Trixie](https://manpages.debian.org/trixie/flatpak/flatpak-remote-add.1.en.html) and [flatpak-remotes(1), Trixie](https://manpages.debian.org/trixie/flatpak/flatpak-remotes.1.en.html) — manual pages for the Flatpak commands in Debian 13.

Debian, Flatpak, KDE, and Flathub are independent projects. This page is a Debian Personal Setup Guide document, not official documentation of these projects and not an endorsement by them.

## Rebooting and completing setup

This procedure includes one system restart in Section 7. It follows Flathub's official Debian setup instructions, which require a restart to complete the setup after installing Flatpak and adding Flathub. Perform this restart once after completing the listed steps.

There is no need to reboot after installing each individual Flatpak application. After logging back into KDE Plasma, verify Flatpak integration in Discover and check that Flathub is listed.

