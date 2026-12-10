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

Практическое руководство включает страницы 01–09 для Debian 13 Trixie: настройку официальных источников APT, обслуживание ext4 на NVMe SSD, настройку графического стека AMD, дискретных Intel Arc и NVIDIA, расширение мультимедийной поддержки, подключение Flatpak и Flathub, установку и выбор версий OpenJDK, а также мониторинг ресурсов ПК и игровой производительности с помощью Fastfetch, CPUFetch, btop и MangoHud. Последующие этапы добавляются по мере исследования, практической проверки команд и сопоставления с первоисточниками.

## Практическое руководство

- [01. Настройка официальных источников APT в Debian 13 (Trixie)](01-APT-SOURCES.ru.md)
- [01. Configuring official APT sources in Debian 13 (Trixie) — English](01-APT-SOURCES.en.md)
- [02. Оптимизация и обслуживание ext4 на NVMe SSD в Debian 13 (Trixie)](02-SSD-NVME-EXT4.ru.md)
- [02. Optimizing and maintaining ext4 on an NVMe SSD in Debian 13 (Trixie) — English](02-SSD-NVME-EXT4.en.md)
- [03. Настройка и обновление графического стека AMD GPU в Debian 13 (Trixie)](03-AMD-GPU-KERNEL-MESA-BACKPORTS.ru.md)
- [03. AMD GPU: configuring and updating the graphics stack on Debian 13 (Trixie) — English](03-AMD-GPU-KERNEL-MESA-BACKPORTS.en.md)
- [04. Настройка графического стека дискретных Intel Arc GPU в Debian 13 (Trixie)](04-INTEL-ARC-GPU.ru.md)
- [04. Intel Arc discrete GPU graphics stack on Debian 13 (Trixie) — English](04-INTEL-ARC-GPU.en.md)
- [05. Настройка графического стека дискретных NVIDIA GPU в Debian 13 (Trixie)](05-NVIDIA-GPU.ru.md)
- [05. NVIDIA discrete GPU graphics stack on Debian 13 (Trixie) — English](05-NVIDIA-GPU.en.md)
- [06. Расширение мультимедийной поддержки Debian 13 (Trixie)](06-MULTIMEDIA.ru.md)
- [06. Extending multimedia support in Debian 13 (Trixie) — English](06-MULTIMEDIA.en.md)
- [07. Подключение Flatpak и Flathub в Debian 13 (Trixie)](07-FLATPAK.ru.md)
- [07. Setting up Flatpak and Flathub on Debian 13 (Trixie) — English](07-FLATPAK.en.md)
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
- [Контроль качества руководства](QUALITY_ASSURANCE.ru.md)
- [Guide Quality Assurance — English](QUALITY_ASSURANCE.en.md)
- [CI Trust Model — English](CI_TRUST_MODEL.en.md)

## Лицензия

Оригинальные материалы проекта распространяются на условиях **GNU GPL версии 3 без автоматического разрешения использовать более поздние версии** — SPDX: `GPL-3.0-only`. Полный текст находится в файле [LICENSE](LICENSE). Сторонние материалы, если они используются на законных основаниях, остаются под своими лицензиями и условиями правообладателей.

## Важное замечание

Debian и KDE являются самостоятельными проектами. Этот репозиторий не является официальной документацией Debian Project или KDE Project и не заявляет об их одобрении либо аффилированности.
