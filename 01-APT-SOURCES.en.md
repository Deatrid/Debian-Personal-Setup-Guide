<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 01. Configuring official APT sources in Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [01. Настройка официальных источников APT](01-APT-SOURCES.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie)  
**Reviewed:** 2026-12-10  
**License:** GPL-3.0-only

> This is the first practical page of the guide. It targets a fresh Debian 13 Trixie installation and explains how to configure official Debian network archives. It is not an upgrade guide for moving Debian 12 to Debian 13.

## 1. Purpose and scope

After completing this procedure, APT will retrieve package indexes from the official Debian repositories:

- the main Trixie stable archive;
- the stable-updates archive;
- the security updates archive;
- the main, contrib, non-free, and non-free-firmware components.

All commands are run in Konsole. Administrative commands use a separate root session started with su -. No additional software needs to be installed beforehand.

Check the release codename before applying this page. Do not use this configuration on another Debian release without adapting it.

## 2. What will be configured

### 2.1. Repositories and suites

| Suite | Purpose |
|---|---|
| trixie | Main Debian 13 archive |
| trixie-updates | Stable release updates archive |
| trixie-security | Security updates archive |

The configuration uses the codename trixie rather than the moving alias stable. This pins the system to the Debian release it is intended to follow and prevents an unexpected release change when the meaning of stable changes in the future.

### 2.2. Archive components

| Component | Purpose |
|---|---|
| main | Packages compliant with the Debian Free Software Guidelines (DFSG), without dependencies on packages outside main |
| contrib | Free packages that require software outside the main archive to build or run |
| non-free | Packages that do not comply with the DFSG or have other distribution restrictions |
| non-free-firmware | Firmware packages used to initialize, use, or update hardware |

Enabling a component makes its packages available to APT; it does not automatically install non-free software or firmware.

### 2.3. Configuration format

This page uses the deb822 format, stored in a file with the .sources extension. Each stanza describes an APT source, and stanzas are separated by a blank line.

For new Trixie configurations, Debian documents the debian.sources file. The Types: deb field enables binary packages. Source-package indexes (deb-src) are not included because they are not required for ordinary installation and updating of binary packages.

## 3. Preliminary checks

### 3.1. Entering a root session

Open Konsole and run:

    su -

Enter the root user's password. After a successful login, the command prompt should look similar to:

    root@debian-test-pc:~#

Run all subsequent commands with these root privileges until you leave the root session.

### 3.2. Checking the Debian release

Run:

    . /etc/os-release
    printf 'System: %s\nCodename: %s\n' "$PRETTY_NAME" "$VERSION_CODENAME"

The expected codename for this page is:

    trixie

Continue only when VERSION_CODENAME is trixie. If another Debian release is installed, stop and use instructions intended for that release.

### 3.3. Auditing existing APT sources

Before editing anything, inspect the configured sources:

    grep -RniE 'cdrom:|^[[:space:]]*(deb(-src)?[[:space:]]|Types:|URIs:|Suites:|Components:|Enabled:)' /etc/apt/sources.list /etc/apt/sources.list.d 2>/dev/null || true

On a fresh installation, sources may be stored in:

- /etc/apt/sources.list
- /etc/apt/sources.list.d/*.list
- /etc/apt/sources.list.d/*.sources

The file /etc/apt/sources.list.d/debian.sources may be absent. That is not an error. If it already exists, read it first and make sure it does not contain entries that must be preserved separately.

This procedure uses one set of official Debian network sources. Before continuing, disable duplicate active entries for the same archives so that APT does not obtain identical sources from multiple files.

## 4. Backing up the configuration and disabling installation media

### 4.1. Creating a backup

Create a backup of the current APT source configuration. It saves `/etc/apt/sources.list` (if the file exists) and the entire `/etc/apt/sources.list.d` directory, including all `.list` and `.sources` files:

    BACKUP_DIR="/root/apt-sources-backup-$(date +%Y%m%d-%H%M%S)"
    install -d -m 700 "$BACKUP_DIR"

    if [ -f /etc/apt/sources.list ]; then
        cp -a /etc/apt/sources.list "$BACKUP_DIR/"
    fi

    if [ -d /etc/apt/sources.list.d ]; then
        cp -a /etc/apt/sources.list.d "$BACKUP_DIR/"
    fi

    printf '%s\n' "$BACKUP_DIR"

The backup is stored in a directory under `/root` and also preserves additional source files with non-standard names. Do not delete it until the new configuration has been verified.

### 4.2. Disabling the CD-ROM entry

After installation, the APT configuration may still contain an installation DVD entry, for example:

    deb cdrom:[Debian GNU/Linux 13 ...] trixie contrib main non-free-firmware

When the system is going to retrieve packages from network repositories, disable this entry. Run:

    if [ -f /etc/apt/sources.list ]; then
        sed -i -E '/^[[:space:]]*deb(-src)?[[:space:]]+cdrom:/ s/^/# /' /etc/apt/sources.list
    fi

The command comments out deb cdrom and deb-src cdrom entries in the main sources.list file only. If the audit found a CD-ROM entry in another file, disable that entry there as well.

Check the result:

    cat /etc/apt/sources.list

The DVD entry should begin with the # character. This procedure does not require apt-cdrom add: it uses network archives rather than installing packages from optical media.

## 5. Creating the deb822 configuration

For Debian 13, the official example uses HTTPS addresses for the Debian CDN and a separate security source.

First, make sure the directory exists:

    install -d -m 755 /etc/apt/sources.list.d

Create the file:

    cat > /etc/apt/sources.list.d/debian.sources <<'EOF'
    Types: deb
    URIs: https://deb.debian.org/debian
    Suites: trixie trixie-updates
    Components: main contrib non-free non-free-firmware
    Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp

    Types: deb
    URIs: https://security.debian.org/debian-security
    Suites: trixie-security
    Components: main contrib non-free non-free-firmware
    Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp
    EOF

Set ordinary read permissions for APT:

    chmod 644 /etc/apt/sources.list.d/debian.sources

This command replaces the contents of debian.sources. If that file previously contained additional sources, review and preserve them separately before replacing it.

### 5.1. Checking the keyring file

APT uses a keyring supplied by the debian-archive-keyring package to verify archive signatures.

Check that the file is available:

    if [ -r /usr/share/keyrings/debian-archive-keyring.pgp ]; then
        echo "Debian keyring is available."
    else
        echo "ERROR: Debian keyring is missing or unreadable."
    fi

In Debian 13, filenames with the .gpg extension remain as backward-compatibility paths; canonical keyring filenames use the .pgp extension. This is why the new configuration uses the .pgp path.

Do not disable signature verification or use options that permit installation from untrusted sources.

### 5.2. Meaning of the fields

| Field | Meaning |
|---|---|
| Types | Index type; deb means binary packages |
| URIs | Official archive address |
| Suites | Release and update suites |
| Components | Archive areas |
| Signed-By | Keyring used to verify signatures for this source |

Each stanza starts with Types: and is separated from the next stanza by a blank line. In deb822 fields, multiple values are separated by spaces, not commas.

## 6. Verifying the configuration and updating indexes

### 6.1. Inspecting the resulting file

Run:

    cat /etc/apt/sources.list.d/debian.sources

Compare its contents with section 5. The file should contain two stanzas: the main archive and the security archive.

Inspect all active sources again:

    grep -RniE 'cdrom:|^[[:space:]]*(deb(-src)?[[:space:]]|Types:|URIs:|Suites:|Components:|Enabled:)' /etc/apt/sources.list /etc/apt/sources.list.d 2>/dev/null || true

Make sure the installation DVD is disabled, old duplicate entries are inactive, and network sources point to Trixie.

### 6.2. Updating package indexes

Run:

    apt update

APT should retrieve metadata from the configured official archives and verify its authenticity.

A successful apt update refreshes the local package indexes. This command does not install updates or change installed software versions by itself.

Do not judge the result only by the number of index-download lines: the published indexes may differ between archives and components. What matters is that the command completes successfully and reports no errors that prevent safe updates.

### 6.3. Viewing available updates

After apt update succeeds, you can list packages with available updates:

    apt list --upgradable

This command only displays available updates. Installing system updates is a separate procedure and is outside the scope of this page.

## 7. Completion criteria

The configuration is complete when all of the following are true:

- the system has been confirmed to run Debian 13 Trixie;
- /etc/apt/sources.list.d/debian.sources has been created;
- the main archive uses trixie and trixie-updates;
- the security source uses trixie-security;
- main, contrib, non-free, and non-free-firmware are configured;
- debian-archive-keyring.pgp is available;
- the installation DVD is no longer an active package source;
- apt update finishes without CD-ROM, signature-verification, or configured-repository availability errors.

If APT reports an error, do not proceed with installing updates until its cause has been identified.

## 8. Troubleshooting a CD-ROM source error

A typical sign of a remaining installation-media entry is:

    E: The repository "cdrom://..." does not have a Release file.
    Use apt-cdrom to make APT recognize this CD-ROM.

For this procedure, the usual cause is that the installation medium remains an active source even though the system is expected to use network archives.

Repeat the check:

    grep -Rni 'cdrom:' /etc/apt/sources.list /etc/apt/sources.list.d 2>/dev/null || true

If the active entry is in /etc/apt/sources.list, disable it:

    sed -i -E '/^[[:space:]]*deb(-src)?[[:space:]]+cdrom:/ s/^/# /' /etc/apt/sources.list

If the entry is in another file, disable the corresponding line or stanza there. Then run:

    apt update

Do not work around this error by disabling APT signature verification or marking an unverified source as trusted.

## 9. What this page does not do

This procedure:

- does not upgrade Debian from a previous release;
- does not add Debian Backports;
- does not add third-party repositories;
- does not enable source-package indexes (deb-src);
- does not automatically install packages from non-free or non-free-firmware;
- does not run apt upgrade or apt full-upgrade;
- does not change driver, kernel, KDE Plasma, or hardware settings.

Each of these subjects should be covered in a separate instruction with its own prerequisites and verification steps.

## 10. Official sources

All technical details and configuration examples are checked against primary Debian and APT documentation.

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — information about the target release.
2. [Debian 13 Release Notes — Preparing APT sources files](https://www.debian.org/releases/trixie/release-notes/upgrading.html#preparing-apt-sources-files) — recommended deb822 file, HTTPS addresses, CDN, keyrings, and disabling old sources.
3. [Debian Reference — Chapter 2: Debian package management](https://www.debian.org/doc/manuals/debian-reference/ch02) — archives, suites, components, stable-updates, and package management.
4. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — .list and .sources syntax, deb/deb-src types, and Signed-By.
5. [APT secure(8), Trixie](https://manpages.debian.org/trixie/apt/apt-secure.8.en.html) — APT archive authentication.
6. [Debian Policy — The Debian Archive](https://www.debian.org/doc/debian-policy/ch-archive.html) — normative definitions of main, contrib, non-free, and non-free-firmware.
7. [Debian Security](https://www.debian.org/security/) — official information about security updates.

Debian and APT are independent projects. This page is a Debian Personal Setup Guide document, not official Debian documentation and not an endorsement by the Debian Project.

## Applying changes and rebooting

A system reboot is not required. After changing APT source files, refresh the package indexes with `apt update` (Section 6.2) and make sure the command completes without errors. Subsequent APT operations use the updated configuration without restarting Debian.

