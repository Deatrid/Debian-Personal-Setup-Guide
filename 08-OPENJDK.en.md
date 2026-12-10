<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 08. Installing and selecting OpenJDK versions on Debian 13 (Trixie)

**Project:** Debian Personal Setup Guide  
**Primary edition:** Russian  
**Russian original:** [08. Установка и выбор версий OpenJDK в Debian 13 (Trixie)](08-OPENJDK.ru.md)  
**Target system:** Debian GNU/Linux 13 (Trixie), amd64 architecture, KDE Plasma  
**Current Debian Stable point release at the review date:** 13.8 (21 November 2026)  
**Review date:** 2026-12-10  
**License:** GPL-3.0-only

> This page describes installing multiple OpenJDK versions from the official Debian 13 Trixie archives and switching between them. OpenJDK 21 and OpenJDK 25 are currently available in Stable; the `default-jdk` package corresponds to OpenJDK 21. Older versions and Debian Testing builds are covered separately: there is no need, and no recommendation, to add other releases' repositories to Trixie.

## 1. Purpose and scope

The goal is to install and maintain the Java Development Kit (JDK) using Debian's own package-management tools while keeping Debian 13 Trixie as the system base.

This page covers:

- checking OpenJDK versions available from the configured APT sources;
- installing the standard OpenJDK 21;
- additionally installing OpenJDK 25 from Debian's official security archive;
- keeping more than one JDK installed at the same time;
- switching the Java runtime and compiler;
- verifying the selected version.

All administrative commands are run in Konsole from a separate root session obtained with `su -`.

These instructions target Debian 13 Trixie. Do not add Bookworm, Bullseye, Forky, Sid, or third-party repositories to Trixie to obtain another Java version. A package with the same name in another Debian release is not necessarily compatible with Trixie.

## 2. OpenJDK versions available in Debian 13

At the review date, the Debian Packages Java section for Trixie lists the following full JDK packages:

| Version | Debian package | Status in Trixie |
|---|---|---|
| OpenJDK 8 | `openjdk-8-jdk` | Not published in Trixie; available in Sid (Unstable) |
| OpenJDK 11 | `openjdk-11-jdk` | Not published in Trixie; available in Bullseye and Sid |
| OpenJDK 17 | `openjdk-17-jdk` | Not published in Trixie; available in Bookworm and Sid |
| OpenJDK 21 | `openjdk-21-jdk` | Available; the default JDK version |
| OpenJDK 25 | `openjdk-25-jdk` | Available in the official security archive |

In Trixie, the `default-jdk` package depends on `openjdk-21-jdk`. Therefore, installing `default-jdk` selects the release's standard JDK 21, not the newest available OpenJDK major version.

OpenJDK 25 is also listed in the official Trixie package catalogue. Its package page identifies the source as `security`, so correctly configured Stable and Trixie Security sources are sufficient. There is no need to add Backports or Debian Testing to install OpenJDK 25.

Other Debian branches and releases also provide additional generations: `openjdk-8-jdk`, `openjdk-11-jdk`, and `openjdk-17-jdk` are published in Sid (Unstable); OpenJDK 17 is also available in Bookworm, and OpenJDK 11 in Bullseye. This shows that these packages exist in the Debian ecosystem, but it does not mean they can be safely installed on Trixie. Do not add Sid, Bookworm, or Bullseye to a Stable workstation's APT sources for a single JDK: this can pull libraries and other dependencies from a different branch.

## 3. Prerequisites and system checks

Before proceeding, make sure that:

- Debian 13 Trixie is installed;
- the official APT sources have been configured using page 01 of this guide;
- the `trixie-security` source is enabled;
- APT can update its package indexes without errors;
- there are no unknown APT Preferences rules changing package selection.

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

The expected codename is:

~~~text
trixie
~~~

If the system uses another Debian release, do not apply the installation commands below without a separate review.

Refresh the package indexes:

~~~bash
apt update
~~~

## 4. Checking available packages

List OpenJDK JDK packages available through the currently configured APT sources:

~~~bash
apt-cache search --names-only '^openjdk-[0-9]+-jdk$'
~~~

Check candidates for the requested versions:

~~~bash
apt-cache policy \
    openjdk-8-jdk \
    openjdk-11-jdk \
    openjdk-17-jdk \
    openjdk-21-jdk \
    openjdk-25-jdk \
    default-jdk
~~~

In the `apt-cache policy` output, check:

- `Installed` — the installed version, if the package is already installed;
- `Candidate` — the version APT would select for a normal installation;
- the version table — available versions and the archives from which they were obtained.

If a package shows `Candidate: (none)`, the currently configured APT sources do not provide a suitable version. Do not try to solve this by adding another Debian release's repository.

To inspect the standard metapackage dependency:

~~~bash
apt-cache depends default-jdk
~~~

In Trixie, `openjdk-21-jdk` should appear among its dependencies.

## 5. Installing OpenJDK

### 5.1. Debian 13 standard JDK — OpenJDK 21

To install the standard metapackage:

~~~bash
apt install default-jdk
~~~

Alternatively, install the version explicitly:

~~~bash
apt install openjdk-21-jdk
~~~

The JDK package includes the Java runtime and the `javac` compiler. A separate package with a `-devel` suffix is not required: `openjdk-21-jdk` already includes the `javac` compiler.

### 5.2. Additional OpenJDK 25

Install JDK 25 from the official Debian archive:

~~~bash
apt install openjdk-25-jdk
~~~

The package is available in Trixie through the official security archive. Do not use `java-latest-openjdk` or `java-25-openjdk-devel`: these are not Debian package names.

### 5.3. Installing both versions at the same time

To use OpenJDK 21 and 25 side by side:

~~~bash
apt install openjdk-21-jdk openjdk-25-jdk
~~~

Both versions can be installed simultaneously. Installing an additional JDK does not require removing the existing one. The active `java` and `javac` commands can be selected independently of the other JDK installations present on the system.

### 5.4. Runtime only

If Java compilation is not required, install only a JRE. For example:

~~~bash
apt install openjdk-25-jre
~~~

Debian also provides a metapackage for its standard runtime:

~~~bash
apt install default-jre
~~~

## 6. Switching between installed JDKs

### 6.1. Listing installed Java environments

The `update-java-alternatives` command lists registered JRE/JDK installations:

~~~bash
update-java-alternatives --list
~~~

The utility is provided by the `java-common` package. If the command is missing, install that package:

~~~bash
apt install java-common
~~~

In the output, find the name of the required installation in the first column. Use the exact value shown on your system; it depends on the versions actually installed.

### 6.2. Switching the complete JDK environment

To select a JDK:

~~~bash
update-java-alternatives --set NAME_FROM_FIRST_COLUMN
~~~

Before running the command, replace `NAME_FROM_FIRST_COLUMN` with the exact name in the first column of `update-java-alternatives --list`. Do not enter the placeholder literally.

This command switches all registered alternatives belonging to the selected Java installation, including the associated JDK tools. It is the preferred method when the runtime and compiler must be switched together.

To return to automatic selection:

~~~bash
update-java-alternatives --auto
~~~

### 6.3. Switching individual commands with update-alternatives

Debian also allows each command to be selected separately:

~~~bash
update-alternatives --config java
~~~

For the compiler:

~~~bash
update-alternatives --config javac
~~~

Select the required installation number from the interactive list. These commands manage separate alternative groups: selecting `java` does not by itself guarantee that `javac` will switch to the matching JDK. Verify both commands after making a manual selection. To switch the complete environment consistently, prefer `update-java-alternatives --set`.

## 7. Verifying the selected version

Check the runtime:

~~~bash
java -version
~~~

Check the compiler:

~~~bash
javac -version
~~~

If necessary, check which real files the commands resolve to:

~~~bash
readlink -f "$(command -v java)"
readlink -f "$(command -v javac)"
~~~

The `java` and `javac` versions should correspond to the selected JDK installation. If either command is missing, check that the JDK package—not only a JRE—has been installed.

## 8. OpenJDK 8, 11, and 17: Trixie limitations

Debian 13 Trixie does not publish the `openjdk-8-jdk`, `openjdk-11-jdk`, or `openjdk-17-jdk` packages. Debian does publish these JDKs in Sid (Unstable), while OpenJDK 17 and 11 are also available in the older Bookworm and Bullseye releases respectively.

Do not add Bookworm or Bullseye to Trixie's APT sources for these packages. Mixing releases can cause APT to select incompatible libraries and update other system components. `apt -t bookworm install ...`, or a similar command, does not turn a package from an earlier release into one built for Trixie.

OpenJDK 8 can be found in Sid (Unstable), but Sid is a development branch, not a source for selectively installing individual packages on Trixie Stable. For older-application compatibility tests, use a separate virtual machine with a suitable Debian release or an isolated Sid test installation. Do not add Sid to a Trixie workstation.

## 9. Debian Testing and test OpenJDK builds

Debian Testing is a separate development branch for the next Debian release, not an additional repository containing one test Java version for Stable.

At the review date, the current Testing branch is called Forky. For the amd64 architecture, the official `openjdk-25-jdk` package page shows version `25.0.5+8-1`. This is a Testing package, distinct from the updated OpenJDK 25 version in Trixie Stable Security. Testing may contain builds for other architectures with different versions; check the entry for your system architecture.

Do not add `testing` or `forky` to the APT sources of an installed Trixie system just to test a JDK. When a package from Testing needs to be evaluated, do so in a separate virtual machine or another isolated Debian Testing installation. Do not use Testing as a source for normal installations on a Stable workstation.

## 10. Routine OpenJDK updates

Updates for installed JDKs are delivered through Debian's normal package-update mechanism. To check for and install available updates:

~~~bash
apt update
apt upgrade
~~~

Periodically check package candidates:

~~~bash
apt-cache policy openjdk-21-jdk openjdk-25-jdk
~~~

Do not hard-code Debian package version numbers in installation commands. Use package names and check the selected version with `apt-cache policy`.

## 11. Limitations and completion criteria

The setup is complete when:

- APT can see the JDK packages published for Trixie;
- the required JDKs are installed from official Debian sources;
- when multiple JDKs are installed, the active installation can be identified;
- `java -version` reports the expected runtime version;
- `javac -version` reports the compiler belonging to the selected JDK;
- APT sources do not mix Trixie with Bookworm, Bullseye, Forky, or Sid.

This page does not add third-party repositories, use third-party JDK installers, or recommend mixing Debian Stable with Testing to obtain one Java version.

## 12. Official sources

### OpenJDK packages in Debian

- [Debian Packages — Java packages in Trixie](https://packages.debian.org/trixie/java/)
- [Debian Packages — openjdk-21-jdk in Trixie](https://packages.debian.org/trixie/openjdk-21-jdk)
- [Debian Packages — openjdk-25-jdk in Trixie](https://packages.debian.org/trixie/openjdk-25-jdk)
- [Debian Packages — default-jdk in Trixie](https://packages.debian.org/trixie/default-jdk)
- [Debian Packages — openjdk-8-jdk in Sid (Unstable)](https://packages.debian.org/sid/amd64/openjdk-8-jdk)
- [Debian Packages — openjdk-11-jdk in Sid (Unstable)](https://packages.debian.org/sid/amd64/openjdk-11-jdk)
- [Debian Packages — openjdk-17-jdk in Sid (Unstable)](https://packages.debian.org/sid/amd64/openjdk-17-jdk)
- [Debian Packages — openjdk-17-jdk in Bookworm](https://packages.debian.org/bookworm/openjdk-17-jdk)
- [Debian Packages — openjdk-11-jdk in Bullseye](https://packages.debian.org/bullseye/openjdk-11-jdk)
- [Debian Packages — openjdk-25-jdk in Testing (Forky, amd64)](https://packages.debian.org/forky/amd64/openjdk-25-jdk)

### Java and APT management tools

- [Debian Manpages — update-java-alternatives(8), Trixie](https://manpages.debian.org/trixie/java-common/update-java-alternatives.8.en.html)
- [Debian Manpages — update-alternatives(1), Trixie](https://manpages.debian.org/trixie/dpkg/update-alternatives.1.en.html)
- [Debian Manpages — apt-cache(8), Trixie](https://manpages.debian.org/trixie/apt/apt-cache.8.en.html)
- [Debian Wiki — Java](https://wiki.debian.org/Java)
- [Debian Wiki — Debian Testing](https://wiki.debian.org/DebianTesting)

## Applying changes and rebooting

A Debian system reboot is not required after installing OpenJDK or switching versions with `update-java-alternatives` or `update-alternatives`. Newly started processes use the selected Java environment.

Applications and JVM processes that are already running continue using the virtual machine with which they were started. To make them use an updated or newly selected Java version, close and relaunch those applications or processes cleanly. There is no need to reboot the system or start a new KDE session for this.

