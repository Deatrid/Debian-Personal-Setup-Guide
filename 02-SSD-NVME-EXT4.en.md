<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 02. Optimizing and maintaining ext4 on an NVMe SSD in Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [02. Оптимизация и обслуживание ext4 на NVMe SSD](02-SSD-NVME-EXT4.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie) with KDE Plasma  
**Storage device:** NVMe SSD in the M.2 form factor  
**Filesystem:** ext4  
**Reviewed:** 2026-12-10  
**License:** GPL-3.0-only

> This is the second practical page of the guide. It targets an existing Debian 13 Trixie installation with ext4 on an NVMe SSD. Its purpose is to inspect the configuration, enable suitable drive maintenance, and avoid settings that have no demonstrated benefit or alter data-safety guarantees.

## 1. Purpose and scope

This procedure covers a typical Debian 13 desktop system with KDE Plasma, where the root filesystem is ext4 on an NVMe SSD.

All administrative commands are run in Konsole from a separate root session obtained with `su -`.

This page does not cover:

- partitioning a new drive or resizing existing partitions;
- describing, comparing, or configuring other filesystems;
- configuring RAID, LUKS, LVM, or other stacked storage layers;
- updating firmware for a specific SSD model;
- guaranteeing a performance increase without measurements.

**Important:** M.2 is a form factor. An M.2 connector alone does not confirm that a drive uses the NVMe protocol. Check the device type before following this procedure.

## 2. Prerequisites

Before starting:

- use Debian GNU/Linux 13 (Trixie);
- configure the official APT sources as described on [the first guide page](01-APT-SOURCES.en.md);
- confirm that the system partition uses ext4;
- make a backup of important data.

### 2.1. Entering a root session

Open Konsole and run:

    su -

Enter the root user's password. Run all subsequent administrative commands in this session.

### 2.2. Checking the Debian release

Run:

    cat /etc/os-release

The expected release codename for this page is:

    VERSION_CODENAME=trixie

If a different Debian release is installed, stop and check that the commands and sources match its documentation.

## 3. Checking the drive and filesystem

### 3.1. Inventory of disks and partitions

Run:

    lsblk -e7 -o NAME,PATH,MODEL,SIZE,TYPE,TRAN,ROTA,FSTYPE,FSVER,UUID,MOUNTPOINTS

Inspect the root filesystem:

    findmnt -T / -o SOURCE,TARGET,FSTYPE,OPTIONS

Inspect the filesystem containing the home directory:

    findmnt -T /home -o SOURCE,TARGET,FSTYPE,OPTIONS

The command for `/home` shows the actual filesystem even when no separate home partition was created.

In the `lsblk` output, pay attention to:

| Field | Purpose |
|---|---|
| MODEL | Device model |
| TRAN | Device transport; NVMe devices are expected to show `nvme` |
| ROTA | Rotational-device indicator; an SSD is expected to show `0` |
| FSTYPE | Filesystem type |
| MOUNTPOINTS | Mount points |

Confirm that the system partition is `ext4` and that the drive is actually detected as NVMe.

### 3.2. Checking discard support

Run:

    lsblk -D

The command displays discard parameters for devices in the block stack. The granularity and maximum request size help determine whether discard is exposed through the relevant storage layers.

If an intermediate layer, such as a controller, RAID, or encryption layer, does not support discard, the presence of an NVMe SSD lower in the stack does not by itself guarantee that TRIM will work for the filesystem.

Do not change storage settings based on this output alone.

## 4. Installing NVMe diagnostic tools

Installing additional utilities is optional. To inspect NVMe and SMART information, the following packages are available from the official Debian archive:

    apt update
    apt install nvme-cli smartmontools

Their purposes are:

| Package | Purpose |
|---|---|
| `nvme-cli` | Utilities for managing and diagnosing NVMe devices |
| `smartmontools` | Tools for retrieving SMART and other drive diagnostic information |

If the required commands are already available, reinstalling the packages is unnecessary.

## 5. Checking drive health

### 5.1. Detecting NVMe devices

Run:

    nvme list

Identify the controller name. The examples below use `/dev/nvme0`; the name may differ on another system.

### 5.2. Retrieving the NVMe health log

Run:

    nvme smart-log /dev/nvme0

You can also retrieve extended information with smartmontools:

    smartctl -x /dev/nvme0

Pay attention to the following fields when reported by the device:

- Critical Warning — controller critical warnings;
- Temperature — drive temperature;
- Available Spare and Available Spare Threshold — available spare capacity and its threshold;
- Percentage Used — the drive's estimate of endurance used;
- Data Units Written — the amount of data written, in NVMe units;
- Media and Data Integrity Errors — recorded media and data-integrity errors.

Do not set universal temperature or endurance thresholds for every model. Compare the values with the documentation for the specific SSD. A single SMART value does not replace backups or an overall assessment of the drive.

## 6. Checking and configuring /etc/fstab

Inspect the current configuration:

    cat /etc/fstab

Check the options actually applied to the root filesystem:

    findmnt -no SOURCE,FSTYPE,OPTIONS /

For a separate `/home` partition:

    findmnt -no SOURCE,FSTYPE,OPTIONS /home

If `/home` is not a separate partition, use the result of `findmnt -T /home` from the previous section.

### 6.1. Default relatime behavior

The Linux kernel uses `relatime` behavior by default unless a different option is specified. It updates the last-access time only under certain conditions, rather than on every file read.

Therefore, a typical Debian desktop system does not need `noatime` added solely for the sake of an SSD.

The `noatime` option completely disables updates to the last-access time. Consider it only when there is a specific reason and you understand its possible effect on programs that use atime.

**Baseline recommendation:** keep the current ext4 mount options, including the filesystem error-handling option supplied by the installer, if present. Do not rewrite the entire partition entry just to add several extra options.

### 6.2. Options not to add without justification

Do not use the following as a universal optimization profile:

| Option | Why it is excluded from the baseline profile |
|---|---|
| `discard` | Periodic TRIM can be handled with `fstrim.timer`; continuous discard is not required |
| `commit=600` | It increases the ext4 journal transaction commit interval beyond the standard value and changes the consequences of sudden power loss |
| `data=writeback` | It changes the ordering of data and metadata writes and the related guarantees |
| `barrier=0` | It disables write barriers involved in preserving operation ordering |

Do not change the ext4 journaling mode, commit interval, or write barriers for a presumed speed increase without separate measurements and an assessment of the data-safety consequences.

### 6.3. If /etc/fstab is changed

Before editing, create a backup:

    cp -a /etc/fstab "/etc/fstab.bak.$(date +%Y%m%d-%H%M%S)"

You can open the file with:

    nano /etc/fstab

Preserve the existing UUIDs, mount points, filesystem types, and options that are unrelated to the specific justified change.

After saving, verify the configuration:

    findmnt --verify --verbose

Reload the systemd configuration:

    systemctl daemon-reload

This makes systemd process the configuration again and generate the corresponding mount and swap units. It does not, by itself, remount filesystems that are already mounted. Changed options take effect after a remount or the next boot.

Editing `fstab` is not required for the baseline procedure on this page.

## 7. Periodic TRIM

TRIM allows a filesystem to inform the underlying device about blocks that are no longer in use.

For a typical Debian system, periodic TRIM is preferable to a permanent `discard` option in `/etc/fstab`.

### 7.1. Checking the timer

Inspect its state:

    systemctl status fstrim.timer --no-pager

Check its schedule:

    systemctl list-timers --all fstrim.timer

If the timer is disabled, enable it:

    systemctl enable --now fstrim.timer

If the timer is already active and waiting for its next run, there is no need to enable it again.

The util-linux manual states that once-a-week trimming is sufficient for most desktop and server systems. Running TRIM too frequently or using continuous `discard` may be undesirable for some drives.

### 7.2. Manual execution

When needed, TRIM can be run manually:

    fstrim -av

The command processes mounted filesystems for which discard is available.

The byte count reported by `fstrim -v` represents the ranges passed down for discard, not a guaranteed amount of new data physically erased by the drive on each run. Repeated runs may report similar values.

Do not run TRIM repeatedly in an attempt to obtain a larger report.

### 7.3. LUKS, LVM, and RAID

If the NVMe device is used through LUKS, LVM, software RAID, or another intermediate storage layer, check discard propagation through the entire stack separately.

For encrypted devices, passing discard information may reveal to the lower storage layer which blocks are unused. Do not add `discard` to `/etc/crypttab` or change LVM or RAID settings without reviewing the relevant component documentation and the privacy consequences.

These settings are outside the baseline procedure.

## 8. Checking the I/O scheduler

Inspect the available and selected I/O schedulers for NVMe:

    for q in /sys/block/nvme*/queue/scheduler; do
        [ -r "$q" ] || continue
        printf '%s: ' "$q"
        cat "$q"
    done

The active scheduler is shown in square brackets. The available choices depend on the kernel configuration and device.

Do not force `deadline`, `none`, or another scheduler merely because it appears in older SSD instructions. A specific workload must be measured first. The baseline guide leaves the kernel's selection unchanged.

## 9. Checking SWAP and swappiness

Inspect active swap:

    swapon --show

Check the current parameter:

    sysctl vm.swappiness

Do not set a universal value of `0` or `1` solely to extend the life of an NVMe SSD. The `swappiness` parameter influences the balance between swap and reclaiming file-backed pages from memory; the optimal value depends on the workload.

For an ordinary system, keep the existing value unless measurements identify a specific memory or swapping problem.

## 10. Checking ext4 integrity

Do not run a forced ext4 check on a mounted root filesystem.

If there are signs of filesystem damage, perform the check from a maintenance environment, such as Debian installation media or a Live system, while the filesystem being checked is unmounted.

After identifying the correct ext4 partition, the check command is:

    e2fsck -f /dev/DEVICE

Replace `/dev/DEVICE` with the exact name of the target partition. Do not copy the example without checking the device and its mount point.

Do not run this procedure regularly as a way to "speed up" an SSD. Filesystem checks are for relevant signs of problems or a separate maintenance plan.

## 11. Final verification

Check the device type and mount points:

    lsblk -e7 -o NAME,MODEL,SIZE,TRAN,FSTYPE,MOUNTPOINTS

Inspect the root filesystem:

    findmnt -T / -o SOURCE,TARGET,FSTYPE,OPTIONS

Check discard parameters:

    lsblk -D

Inspect the TRIM timer:

    systemctl status fstrim.timer --no-pager

Check swap usage:

    swapon --show

If `nvme-cli` is installed, inspect the NVMe health log:

    nvme smart-log /dev/nvme0

The procedure is complete when:

- the system is Debian 13 Trixie;
- the root partition uses ext4;
- the drive is identified as NVMe;
- current mount options have been reviewed and no unjustified changes have been made;
- periodic TRIM is active when supported by the storage stack;
- the drive health report contains no unexplained critical warnings.

## 12. What this page does not do

This procedure:

- does not guarantee a specific increase in speed or drive lifetime;
- does not change disk partitioning or resize partitions;
- does not disable ext4 journaling or write-safety mechanisms;
- does not change the I/O scheduler or `vm.swappiness` without measurements;
- does not enable TRIM passthrough through LUKS, LVM, or RAID;
- does not update SSD firmware;
- does not configure ZRAM, tmpfs for `/tmp`, or move system directories into RAM;
- does not defragment ext4.

Such changes should be considered separately, taking into account the hardware configuration, workload, and documentation of the relevant projects.

## 13. Official sources

Technical information is checked against Debian 13 Trixie, util-linux, systemd, and Linux kernel documentation.

1. [Debian Wiki — SSDOptimization](https://wiki.debian.org/SSDOptimization/) — general SSD recommendations, partition alignment, mount options, and periodic TRIM. The page warns that some older recommendations are performed automatically today or need to be checked for the specific device.
2. [Debian Manpages — fstrim(8), Trixie](https://manpages.debian.org/trixie/util-linux/fstrim.8.en.html) — the purpose of TRIM, discard handling, and recommended frequency for most desktop and server systems.
3. [Debian Manpages — mount(8), Trixie](https://manpages.debian.org/trixie/mount/mount.8.en.html) — `relatime`, `noatime`, and filesystem remount options.
4. [Linux Kernel Documentation — ext4](https://docs.kernel.org/admin-guide/ext4.html) — ext4 mount options, journaling, commit interval, and write barriers.
5. [Debian Manpages — systemd-fstab-generator(8), Trixie](https://manpages.debian.org/trixie/systemd/systemd-fstab-generator.8.en.html) — translation of `/etc/fstab` into mount and swap units during boot and systemd configuration reload.
6. [Linux Kernel Documentation — Switching I/O Schedulers](https://docs.kernel.org/block/switching-sched.html) — available I/O schedulers and how to inspect or change the selected scheduler.
7. [Linux Kernel Documentation — Virtual Memory](https://docs.kernel.org/admin-guide/sysctl/vm.html) — the purpose of `vm.swappiness` and workload-dependent selection of its value.
8. [Debian Manpages — e2fsck(8), Trixie](https://manpages.debian.org/trixie/e2fsprogs/e2fsck.8.en.html) — checking and repairing ext2/ext3/ext4 filesystems.
9. [Debian Manpages — nvme-smart-log(1), Trixie](https://manpages.debian.org/trixie/nvme-cli/nvme-smart-log.1.en.html) — retrieving the NVMe health log.
10. [Debian Manpages — smartctl(8), Trixie](https://manpages.debian.org/trixie/smartmontools/smartctl.8.en.html) — retrieving SMART and other diagnostic information, including NVMe.
11. [Debian package — nvme-cli (Trixie)](https://packages.debian.org/trixie/nvme-cli) — NVMe utilities in the official Debian archive.
12. [Debian package — smartmontools (Trixie)](https://packages.debian.org/trixie/smartmontools) — drive diagnostic tools in the official Debian archive.

Debian, Linux, util-linux, systemd, and smartmontools are independent projects. This page is a Debian Personal Setup Guide document, not official documentation of the listed projects and not an endorsement by them.

## Applying changes and rebooting

A system reboot is not required for the normal workflow on this page. The `fstrim.timer` unit starts immediately when enabled with `systemctl enable --now`. Installed diagnostic utilities are also available as soon as package installation finishes.

When editing `/etc/fstab`, remember:

- `systemctl daemon-reload` makes systemd reload its configuration and reprocess mount and swap units;
- this command does not, by itself, remount filesystems that are already mounted;
- changed mount options take effect after a suitable remount of the affected filesystem or during the next boot.

Do not reboot automatically just because you ran `systemctl daemon-reload`. Choose a controlled remount or a planned reboot according to the filesystem's role and the risk to the current session. See [systemd-fstab-generator(8), Debian Trixie](https://manpages.debian.org/trixie/systemd/systemd-fstab-generator.8.en.html).

