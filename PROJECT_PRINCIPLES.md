<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Основные принципы проекта / Project Principles

**Проект / Project:** Debian Personal Setup Guide  
**Владелец репозитория / Repository owner:** [@Deatrid](https://github.com/Deatrid)  
**Основная локализация / Primary language:** Русский / Russian  
**Лицензия оригинальных материалов проекта / License of original project materials:** GNU GPL v3 only (GPL-3.0-only)  
**Статус / Status:** Основополагающий документ / Foundational document  
**Версия / Version:** 1.0  
**Дата / Date:** 2026-12-07

> Русская редакция является основной. Английская редакция должна передавать тот же смысл и сохранять техническую и юридическую точность.  
> The Russian edition is authoritative. The English edition must preserve the same meaning and remain technically and legally accurate.

---

# Русская редакция

## Назначение

Этот документ закрепляет пять обязательных принципов Debian Personal Setup Guide. Все инструкции, сценарии, конфигурации, примеры и другие материалы проекта должны разрабатываться и публиковаться с их соблюдением.

## 1. Чистая комната (Clean Room)

Проект использует принцип Clean Room как метод самостоятельной разработки и документирования.

- Оригинальные материалы создаются самостоятельно на основе исследований, технических требований, наблюдений и практических проверок.
- Запрещается копировать, переносить или адаптировать чужой исходный код, закрытые реализации и охраняемые материалы без законного основания и необходимых разрешений.
- Разрешается изучать официальную документацию, лицензии, общедоступные технические сведения и поведение программ. Полученные факты следует излагать собственными словами, указывать источники и отделять подтверждённые сведения от предположений.
- Команды, конфигурации и процедуры необходимо проверять независимо. Наличие команды в стороннем руководстве само по себе не является подтверждением её корректности или безопасности.
- Сторонние тексты, изображения, схемы, файлы и фрагменты кода допускаются только после проверки прав на использование, условий лицензии и требований к атрибуции.
- Для существенных технических решений следует сохранять ссылки на источники и результаты проверок.

Термин Clean Room в этом проекте описывает метод работы. Он сам по себе не является юридической сертификацией и не гарантирует соблюдение прав третьих лиц.

## 2. Разумный приоритет свободного программного обеспечения

Проект отдаёт предпочтение свободному программному обеспечению, но не вводит искусственных ограничений, мешающих работе оборудования или необходимым функциям системы.

- По умолчанию предпочтение отдаётся свободному программному обеспечению с открытым исходным кодом, открытым стандартам и пакетам Debian.
- Проприетарные драйверы, микрокод, прошивки и другие закрытые компоненты допустимы, когда они действительно необходимы для работы устройства, совместимости, безопасности или требуемой функциональности.
- Каждый закрытый компонент должен быть явно обозначен. По возможности указываются назначение, производитель или источник, пакет и версия, способ получения, а также применимые лицензия или условия использования.
- Закрытые бинарные файлы и прошивки не включаются в репозиторий и не распространяются проектом без необходимых прав и разрешений.
- Лицензия проекта не заменяет и не изменяет лицензии стороннего программного обеспечения, прошивок, драйверов, товарных знаков и иных компонентов.

Цель — сделать систему настолько свободной, насколько это практически разумно, честно указывая на неизбежные аппаратные и лицензионные ограничения.

## 3. Русская и английская локализации

Проект ведётся на русском и английском языках.

- Русский язык — основная локализация и исходная редакция материалов.
- Английская локализация должна быть полной, точной и актуальной, а не сокращённым пересказом русской версии.
- Команды, пути, имена пакетов, параметры, версии, предупреждения и технические условия должны совпадать по смыслу в обеих локализациях.
- Изменения технического содержания необходимо отражать в обеих локализациях в рамках одного изменения проекта, предпочтительно в одном pull request.
- Раздел не считается полностью опубликованным, если одна из локализаций отсутствует, устарела или содержит непроверенные расхождения.
- Временное отсутствие перевода должно быть явно обозначено. Неполную локализацию нельзя представлять как актуальную.

## 4. Авторство, правообладание и атрибуция

Для материалов проекта необходимо ясно указывать авторство, правообладателя и лицензию.

- Владелец репозитория и сопровождающий проекта: **@Deatrid**.
- Оригинальные материалы маркируются сведениями об авторских правах и идентификатором SPDX, если формат файла это поддерживает.
- Для файлов с поддержкой комментариев используется подходящая формату маркировка, например:

  SPDX-FileCopyrightText: 2026 Deatrid  
  SPDX-License-Identifier: GPL-3.0-only

- Если формат не поддерживает комментарии, сведения об авторстве и лицензии указываются в сопроводительных метаданных или реестре лицензирования.
- Сторонние материалы не объявляются собственностью владельца репозитория. Для них сохраняются сведения об авторе, источнике, лицензии и обязательные уведомления.
- Авторские права на вклад стороннего участника не переходят к владельцу репозитория автоматически. Условия принятия вкладов должны обеспечивать проекту право распространять и изменять их на условиях выбранной лицензии. Передача исключительных прав требует отдельного явного соглашения.
- Названия, логотипы и материалы Debian, Linux, KDE, производителей оборудования и других организаций остаются собственностью соответствующих правообладателей.

История Git, уведомления об авторских правах, лицензии и атрибуция должны позволять установить происхождение материалов и историю их изменений.

## 5. Лицензия проекта — GNU GPL версии 3

Оригинальные материалы, права на распространение которых принадлежат их авторам и которые включаются в проект на этих условиях, публикуются по лицензии **GNU General Public License версии 3**.

- Идентификатор SPDX: **GPL-3.0-only**.
- Выбор GPL-3.0-only означает именно третью версию лицензии, без автоматического разрешения использовать более поздние версии.
- Лицензия применяется к оригинальным текстам, инструкциям, сценариям, конфигурационным примерам и другим охраняемым авторским правом материалам проекта, если для конкретного материала явно не указано иное.
- В корне репозитория должен находиться полный неизменённый текст GNU GPL v3 в файле LICENSE.
- Каждый оригинальный файл должен содержать подходящую маркировку авторства и SPDX-лицензии либо иметь однозначную запись в реестре лицензирования.
- Сторонние материалы можно включать только после проверки совместимости их лицензий и выполнения всех условий правообладателей.
- GPLv3 не передаёт проекту права на чужой код, драйверы, прошивки, документацию и другие материалы и не меняет их исходные лицензии.

Лицензия проекта применяется только к материалам, которые соответствующие авторы или правообладатели вправе распространять на этих условиях. Она не может автоматически перелицензировать пакеты Debian, проприетарные компоненты производителей или стороннюю документацию.

---

# English edition

## Purpose

This document establishes the five binding principles of Debian Personal Setup Guide. All instructions, scripts, configurations, examples, and other project materials must be developed and published in accordance with them.

## 1. Clean-room principle

The project applies the Clean Room principle as a method of independent development and documentation.

- Original materials are created independently, based on research, technical requirements, observations, and practical verification.
- Copying, importing, or adapting another party's source code, closed implementations, or protected materials is prohibited unless there is a lawful basis and the required permissions.
- Consulting official documentation, licenses, public technical information, and observable software behaviour is permitted. Findings must be expressed independently, sources must be identified, and verified facts must be distinguished from assumptions.
- Commands, configurations, and procedures must be independently verified. The presence of a command in a third-party guide does not by itself establish that it is correct or safe.
- Third-party text, images, diagrams, files, and code excerpts may be included only after checking usage rights, license terms, and attribution requirements.
- Sources and verification results should be recorded for significant technical decisions.

In this project, the term Clean Room describes a working method. It is not, by itself, a legal certification and does not guarantee that third-party rights have been respected.

## 2. A pragmatic preference for free and open-source software

The project prefers free and open-source software but does not impose artificial restrictions that prevent hardware from working or remove functionality the user needs.

- By default, preference is given to free and open-source software, open standards, and Debian packages.
- Proprietary drivers, microcode, firmware, and other closed components are acceptable when genuinely required for device operation, compatibility, security, or required functionality.
- Each closed component must be clearly identified. Where possible, the guide should state its purpose, manufacturer or source, package and version, acquisition method, and applicable license or terms of use.
- Closed binaries and firmware must not be added to the repository or redistributed by the project without the necessary rights and permissions.
- The project license does not replace or modify the licenses of third-party software, firmware, drivers, trademarks, or other components.

The goal is to make the system as free as reasonably practical while being honest about unavoidable hardware and licensing constraints.

## 3. Russian and English localizations

The project is maintained in Russian and English.

- Russian is the primary language and the source edition of project materials.
- The English localization must be complete, accurate, and up to date; it must not be a shortened summary of the Russian edition.
- Commands, paths, package names, options, versions, warnings, and technical requirements must have the same meaning in both localizations.
- Changes to technical content must be reflected in both localizations as part of the same project change, preferably in the same pull request.
- A section is not considered fully published if either localization is missing, outdated, or contains unverified discrepancies.
- Any temporary translation gap must be clearly disclosed. An incomplete localization must not be presented as current documentation.

## 4. Authorship, copyright ownership, and attribution

Project materials must clearly identify authorship, the relevant copyright holder, and the applicable license.

- Repository owner and project maintainer: **@Deatrid**.
- Original materials must carry copyright information and an SPDX identifier where the file format supports it.
- Files that support comments should use a format-appropriate notice, for example:

  SPDX-FileCopyrightText: 2026 Deatrid  
  SPDX-License-Identifier: GPL-3.0-only

- If a file format does not support comments, authorship and license information must be recorded in accompanying metadata or a licensing register.
- Third-party materials must not be represented as the property of the repository owner. Their author, source, license, and required notices must be preserved.
- Copyright in a third-party contributor's work does not automatically transfer to the repository owner. Contribution terms must ensure that the project has the rights needed to distribute and modify contributions under the chosen license. Assignment of exclusive rights requires a separate explicit agreement.
- Names, logos, and materials belonging to Debian, Linux, KDE, hardware manufacturers, and other organizations remain the property of their respective rights holders.

Git history, copyright notices, licenses, and attribution must make it possible to identify the origin of materials and the history of their changes.

## 5. Project license — GNU General Public License version 3

Original materials whose authors or copyright holders have the right to distribute them under these terms and which are included in the project on that basis are published under the **GNU General Public License version 3**.

- SPDX identifier: **GPL-3.0-only**.
- GPL-3.0-only means version 3 specifically; it does not automatically permit use under later versions.
- The license applies to original texts, instructions, scripts, configuration examples, and other copyrightable project materials unless a specific material is expressly identified otherwise.
- The repository root must contain the complete, unmodified text of GNU GPL v3 in a file named LICENSE.
- Every original file must carry an authorship and SPDX license notice appropriate to its format or have an unambiguous entry in the licensing register.
- Third-party materials may be included only after checking license compatibility and complying with all rights-holder requirements.
- GPLv3 does not transfer ownership of third-party code, drivers, firmware, documentation, or other materials to the project, and it does not change their original licenses.

The project license applies only to materials that the relevant authors or copyright holders are entitled to distribute under these terms. It cannot automatically relicense Debian packages, proprietary vendor components, or third-party documentation.
