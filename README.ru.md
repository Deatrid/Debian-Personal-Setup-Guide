<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Руководство по личной настройке Debian

Debian Personal Setup Guide — персональный проект по подготовке практического и проверяемого руководства по установке и настройке **Debian Stable с KDE Plasma**.

Русский язык является основным языком проекта. Английская редакция публикуется отдельно как перевод.

## О проекте

Цель проекта — собрать последовательное руководство, в котором действия, команды и настройки объясняются, проверяются и сопровождаются ссылками на источники. Материалы должны помогать понимать не только то, что следует выполнить, но и зачем это нужно, какие изменения вносит команда и как проверить результат.

## Цели и подход

- Давать инструкции по этапам, с понятными предварительными условиями и критериями успешного выполнения.
- Проверять команды, конфигурации и процедуры до публикации; отделять подтверждённые факты от предположений.
- По возможности отдавать предпочтение свободному программному обеспечению и пакетам Debian, явно обозначая необходимые закрытые компоненты.
- Указывать релевантные первоисточники, версии и ограничения, когда они влияют на результат.
- Поддерживать самостоятельные русскую и английскую редакции с одинаковым техническим содержанием.

## Текущий статус

Практическое руководство включает страницу 01 по настройке официальных источников APT, страницу 02 по подключению Flatpak и Flathub, страницу 03 по обслуживанию ext4 на NVMe SSD, страницу 04 по расширению мультимедийной поддержки Debian 13 (Trixie) и страницу 05 по настройке и обновлению графического стека AMD GPU: ядра Linux, Mesa, AMD graphics firmware, VA-API и Vulkan через Trixie Backports, а также страницу 06 по настройке графического стека дискретных Intel Arc GPU: драйверов ядра, Intel graphics firmware, Mesa, Vulkan и VA-API. Страница 07 посвящена графическому стеку дискретных NVIDIA GPU: пакетам nvidia-driver, DKMS-модулям, GSP firmware, Secure Boot и PRIME Render Offload. Страница 08 посвящена установке и выбору версий OpenJDK 21 и 25, проверке доступности старых версий и безопасному разделению Stable и Testing. Последующие этапы добавляются по мере исследования, практической проверки команд и сопоставления с первоисточниками.

## Практическое руководство

- [01. Настройка официальных источников APT в Debian 13 (Trixie)](01-APT-SOURCES.ru.md)
- [01. Configuring official APT sources in Debian 13 (Trixie) — English](01-APT-SOURCES.en.md)
- [02. Подключение Flatpak и Flathub в Debian 13 (Trixie)](02-FLATPAK.ru.md)
- [02. Setting up Flatpak and Flathub on Debian 13 (Trixie) — English](02-FLATPAK.en.md)
- [03. Оптимизация и обслуживание ext4 на NVMe SSD в Debian 13 (Trixie)](03-SSD-NVME-EXT4.ru.md)
- [03. Optimizing and maintaining ext4 on an NVMe SSD in Debian 13 (Trixie) — English](03-SSD-NVME-EXT4.en.md)
- [04. Расширение мультимедийной поддержки Debian 13 (Trixie)](04-MULTIMEDIA.ru.md)
- [04. Extending multimedia support in Debian 13 (Trixie) — English](04-MULTIMEDIA.en.md)
- [05. Настройка и обновление графического стека AMD GPU в Debian 13 (Trixie)](05-KERNEL-MESA-BACKPORTS.ru.md)
- [05. AMD GPU: configuring and updating the graphics stack on Debian 13 (Trixie) — English](05-KERNEL-MESA-BACKPORTS.en.md)


- [06. Настройка графического стека дискретных Intel Arc GPU в Debian 13 (Trixie)](06-INTEL-ARC-GPU.ru.md)
- [06. Intel Arc discrete GPU graphics stack on Debian 13 (Trixie) — English](06-INTEL-ARC-GPU.en.md)

- [07. Настройка графического стека дискретных NVIDIA GPU в Debian 13 (Trixie)](07-NVIDIA-GPU.ru.md)
- [07. NVIDIA discrete GPU graphics stack on Debian 13 (Trixie) — English](07-NVIDIA-GPU.en.md)
- [08. Установка и выбор версий OpenJDK в Debian 13 (Trixie)](08-OPENJDK.ru.md)
- [08. Installing and selecting OpenJDK versions on Debian 13 (Trixie) — English](08-OPENJDK.en.md)
- [09. Мониторинг ресурсов ПК и игровой производительности в Debian 13 (Trixie)](09-PC-MONITORING.ru.md)
- [09. Monitoring PC resources and gaming performance on Debian 13 (Trixie) — English](09-PC-MONITORING.en.md)

## Документы проекта



- [Основные принципы проекта](PROJECT_PRINCIPLES.ru.md)
- [Project Principles — English](PROJECT_PRINCIPLES.en.md)
- [Политика маркировки SPDX](SPDX_POLICY.ru.md)
- [SPDX Marking Policy — English](SPDX_POLICY.en.md)
- [Текст лицензии GNU GPL v3](LICENSE)
- [Модель доверия CI](CI_TRUST_MODEL.ru.md)
- [CI Trust Model — English](CI_TRUST_MODEL.en.md)

## Лицензия

Оригинальные материалы проекта распространяются на условиях **GNU GPL версии 3 без автоматического разрешения использовать более поздние версии** — SPDX: `GPL-3.0-only`. Полный текст находится в файле [LICENSE](LICENSE). Сторонние материалы, если они используются на законных основаниях, остаются под своими лицензиями и условиями правообладателей.

## Важное замечание

Debian и KDE являются самостоятельными проектами. Этот репозиторий не является официальной документацией Debian Project или KDE Project и не заявляет об их одобрении либо аффилированности.
