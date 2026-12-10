<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 04. Настройка графического стека дискретных Intel Arc GPU в Debian 13 (Trixie)

**Проект:** Debian Personal Setup Guide  
**Основная редакция:** русская  
**Английский перевод:** [04. Intel Arc discrete GPU graphics stack on Debian 13 (Trixie)](04-INTEL-ARC-GPU.en.md)  
**Целевая система:** Debian GNU/Linux 13 (Trixie), архитектура amd64, KDE Plasma  
**Текущая точечная редакция Debian Stable на дату проверки:** 13.8 (21 ноября 2026 года)  
**Дата проверки:** 2026-12-10  
**Лицензия:** GPL-3.0-only

> Эта страница описывает настройку дискретных видеокарт Intel Arc средствами Debian: драйвер ядра `i915` или `xe`, прошивки Intel, Mesa, Vulkan и, при необходимости, VA-API. Для выборочного обновления ядра, Mesa и графических прошивок используется официальный Trixie Backports. Сторонние репозитории и установщики драйверов Intel не требуются.

## 1. Назначение и границы применения

Задача — настроить графический стек дискретной Intel Arc GPU в Debian 13 Trixie, сохраняя Stable основой системы.

Рассматриваются:

- определение модели GPU и соответствующего драйвера ядра;
- установка пакета `firmware-intel-graphics`;
- обновление ядра Linux и Mesa через официальный Trixie Backports;
- OpenGL и Vulkan через Mesa;
- аппаратное декодирование и кодирование видео через Intel Media Driver и VA-API;
- проверка работы GPU и выбор графического адаптера в системе с несколькими видеокартами;
- настройки UEFI, необходимые для оптимальной работы Intel Arc.

Основное внимание уделено дискретным Arc Alchemist (A-Series, DG2) и Battlemage (B-Series, BMG). Для Arc Pro и более новых поколений нельзя автоматически переносить выводы о поддержке с A770 или B580: сначала найди точный PCI ID устройства в таблицах Intel и проверь требуемую версию ядра. Таблицы Intel различают первоначальную поддержку и полную поддержку GPU; наличие ранней экспериментальной поддержки не означает, что драйвер включён по умолчанию или прошёл полную проверку.

Все административные команды выполняются в Konsole из отдельной root-сессии, полученной командой `su -`. Диагностические графические утилиты `vainfo` и `vulkaninfo` запускаются после выхода из root-сессии, от обычного пользователя KDE.

Эта страница посвящена графическому стеку рабочего стола и игр. Развёртывание Intel oneAPI, Level Zero, OpenCL, вычислительных библиотек и инструментов для разработки не рассматривается: это отдельный программный стек со своими требованиями и процедурами установки. Разгон, изменение напряжения и прошивка VBIOS также не рассматриваются.

## 2. Из чего состоит графический стек Intel Arc

| Уровень | Компонент Debian или проекта | Назначение |
|---|---|---|
| Драйвер ядра | `i915` или `xe` | Управляет GPU на уровне ядра Linux. Подходящий драйвер зависит от поколения и модели устройства. |
| Ядро и модули | `linux-image-amd64`, `linux-modules-amd64` | Метапакеты ядра и модулей для архитектуры amd64. Версия ядра особенно важна для новых поколений Arc. |
| Прошивки Intel | `firmware-intel-graphics` | Пакет бинарных прошивок Intel из компонента `non-free-firmware`. В содержимом Debian присутствуют, в частности, файлы прошивок для DG2 и Battlemage. |
| OpenGL / DRI | `libgl1-mesa-dri` | Пользовательские DRI-модули Mesa для аппаратного ускорения OpenGL. |
| Vulkan | `mesa-vulkan-drivers` | Vulkan-драйверы Mesa, включая драйвер Intel ANV для поддерживаемых GPU. |
| VA-API | `intel-media-va-driver` | Свободная сборка Intel Media Driver для аппаратного декодирования, кодирования и обработки видео. |
| Альтернативная сборка VA-API | `intel-media-va-driver-non-free` | Сборка Intel Media Driver с дополнительными закрытыми media-kernel binaries. Доступна в компоненте `non-free`; не является обязательной. |
| Диагностика PCI | `pciutils` | Предоставляет `lspci` для просмотра PCI ID устройства и привязанного драйвера. |
| Диагностика VA-API | `vainfo` | Показывает используемый VA-API-драйвер и доступные профили. |
| Диагностика Vulkan | `vulkan-tools` | Предоставляет `vulkaninfo` для просмотра доступных Vulkan-устройств и возможностей. |

Пакет `firmware-intel-graphics` находится в компоненте `non-free-firmware`. В его опубликованном содержимом Debian есть файлы для графики DG2, например `i915/dg2_...`, и Battlemage, например `i915/bmg_dmc.bin` и `xe/bmg_...`. Не путай этот пакет с микрокодом процессора Intel: здесь речь идёт о прошивках графических устройств. Документация Mesa для Intel Vulkan-драйвера ANV отдельно отмечает необходимость GuC firmware для 3D-стека начиная с Intel 12-го поколения (Alder Lake-P) и Arc Alchemist. Используй прошивки из пакета Debian; при проблемах проверь сообщения ядра о загрузке GuC.

Mesa и Intel Media Driver выполняют разные задачи. Mesa предоставляет графические библиотеки и Vulkan, а Intel Media Driver — отдельный VA-API backend. Установка `mesa-vulkan-drivers` сама по себе не устанавливает Intel Media Driver и не заменяет пакет `intel-media-va-driver`.

## 3. Предварительные условия и проверка системы

Перед продолжением должны быть выполнены условия:

- завершена настройка официальных источников APT по первой странице руководства;
- система использует Debian 13 с кодовым именем `trixie`;
- архитектура системы — `amd64`;
- в официальных источниках доступны компоненты `main` и `non-free-firmware`;
- `apt update` завершается без ошибок;
- в APT Preferences нет неизвестных или конфликтующих правил.

Открой Konsole и получи root-сессию:

~~~bash
su -
~~~

Проверь выпуск и архитектуру:

~~~bash
. /etc/os-release
printf 'Система: %s\nКодовое имя: %s\nАрхитектура: ' "$PRETTY_NAME" "$VERSION_CODENAME"
dpkg --print-architecture
~~~

Ожидаемые значения:

~~~text
Кодовое имя: trixie
Архитектура: amd64
~~~

Если установлена другая версия Debian или архитектура, не применяй приведённые ниже правила APT без адаптации.

Установи диагностическую утилиту PCI, если её ещё нет:

~~~bash
apt install pciutils
~~~

Определи графические PCI-устройства и привязанные к ним драйверы:

~~~bash
LC_ALL=C lspci -nnk | grep -A3 -E 'VGA compatible controller|3D controller|Display controller'
~~~

В выводе найди дискретную Intel Arc. Строка в квадратных скобках содержит PCI ID, например `[8086:56a0]`. В таблицах Intel обычно используется последние четыре шестнадцатеричных символа ID устройства — в этом примере `56a0`.

Затем проверь фактически привязанный драйвер:

~~~bash
lspci -nnk -d 8086:
~~~

Значение имеют строки:

- `Kernel driver in use:` — драйвер, который в данный момент обслуживает устройство;
- `Kernel modules:` — модули, которые могут поддерживать устройство, но само наличие этой строки не подтверждает, что модуль уже привязан.

Сопоставь PCI ID с официальной таблицей [Intel Supported Hardware](https://dgpu-docs.intel.com/overview/hardware-table.html) и соответствующей таблицей драйвера [i915 KMD](https://dgpu-docs.intel.com/overview/supported-hardware/i915-driver-gpus.html) или [Xe KMD](https://dgpu-docs.intel.com/legacy/supported-hardware/xe-driver-gpus.html).

Для распространённых дискретных моделей:

| Семейство GPU | Примеры | Драйвер ядра, указанный в таблицах Intel |
|---|---|---|
| Arc A-Series / Alchemist (DG2) | A770, A750, A580, A380, A310 | `i915` |
| Arc B-Series / Battlemage (BMG) | B580, B570 | `xe` |

Эта таблица не заменяет проверку PCI ID. В линейках Arc Pro и в более новых поколениях могут встречаться другие комбинации архитектуры, драйвера и минимальной версии ядра. Кроме того, в документации Intel есть отдельные колонки с версиями Ubuntu: их нельзя трактовать как прямую таблицу совместимости Debian. Для Debian ориентируйся на PCI ID, версию ядра Linux и фактическую работу драйвера в установленной системе.

**Не добавляй принудительно `i915` или `xe` и не используй параметры `force_probe` по универсальному рецепту.** Intel указывает, что на стадии первоначальной поддержки отдельные устройства могут требовать `force_probe=PCI_ID`, но такая поддержка может оставаться экспериментальной. Применяй подобный параметр только тогда, когда таблица Intel прямо указывает его необходимость для точной модели и используемой версии ядра.

Проверь версию запущенного ядра:

~~~bash
uname -r
~~~

Если модель Arc требует ядро новее установленного в Trixie Stable, используй официальный Backports, описанный далее. Не пытайся компенсировать слишком старое ядро установкой случайных модулей из стороннего репозитория.

## 4. Проверка настроек UEFI и Resizable BAR

Для дискретных Intel Arc корректная настройка системной прошивки важна не меньше, чем установка пакетов. Intel указывает Resizable BAR (Re-Size BAR) как условие оптимальной производительности Arc A-Series и B-Series. Для Arc A-Series Intel отдельно уточняет: карта может работать и без Resizable BAR, но производительность не будет оптимальной.

Проверь руководство производителя материнской платы и прошивку UEFI. Для поддерживаемой конфигурации Intel рекомендует:

- включить режим загрузки UEFI;
- отключить CSM / Legacy Boot;
- включить `Above 4G Decoding`;
- включить `Re-Size BAR Support` (иногда называется Resizable BAR, Smart Access Memory или другим названием производителя);
- использовать актуальную прошивку материнской платы с поддержкой Re-Size BAR.

Это настройки BIOS/UEFI, а не параметры APT или отдельный пакет Debian. Не меняй режим загрузки вслепую: если Debian установлен в Legacy/MBR-режиме, переключение в UEFI без подготовки загрузчика может сделать систему незагружаемой.

## 5. Подключение официального Trixie Backports

Если Trixie Backports уже подключён ранее, повторно добавлять источник не нужно. Сначала проверь существующие записи:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

Если запись уже существует, проверь URI, suite, компоненты и путь `Signed-By`. Далее не создавай дубликат.

Если Backports ещё не подключён, создай отдельный deb822-файл:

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

Установи стандартные права чтения:

~~~bash
chmod 644 /etc/apt/sources.list.d/debian-backports.sources
~~~

Здесь используются:

- `main` — ядро Linux, Mesa, Intel Media Driver и другие свободные пакеты Debian;
- `non-free-firmware` — пакет `firmware-intel-graphics`;
- `trixie-backports` — Backports именно для Debian 13 Trixie;
- `Signed-By` — ключевой файл архива Debian, поставляемый пакетом `debian-archive-keyring`.

Для обычной установки и обновления бинарных пакетов индексы исходных пакетов `deb-src` не требуются.

Обнови локальные индексы:

~~~bash
apt update
~~~

Если команда завершается с ошибкой, сначала исправь источник или проблему проверки подписи. Не отключай проверку подлинности архива.

## 6. Выборочное повышение приоритета APT

По умолчанию пакеты Trixie Backports не предназначены для автоматического массового обновления стабильной системы. В типовой конфигурации без заданного целевого выпуска версии Backports имеют приоритет 100, а версии обычного архива Debian — 500.

Правила повышают приоритет для бинарных пакетов, собранных из исходных пакетов `linux-signed-amd64`, `linux` и `mesa`, а также для конкретного бинарного пакета прошивок Intel. Весь архив Backports целевым выпуском системы не назначается. Все три правила `src:` (`src:linux-signed-amd64:any`, `src:linux:any` и `src:mesa:any`) используют сопоставление по исходному пакету: каждое охватывает все бинарные пакеты, собранные из соответствующего исходника, а не только перечисленные ниже метапакеты и графические драйверы.

Создай отдельный файл APT Preferences:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-intel-arc-gpu.pref <<'EOF'
Explanation: Prefer Trixie Backports for the Intel Arc kernel, Mesa graphics stack, and Intel graphics firmware.
Package: src:linux-signed-amd64:any src:linux:any src:mesa:any firmware-intel-graphics
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Установи стандартные права:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-intel-arc-gpu.pref
~~~

Назначение правила:

| Элемент | Назначение |
|---|---|
| `src:linux-signed-amd64:any` | Бинарные пакеты из исходного пакета `linux-signed-amd64`, включая amd64-метапакеты ядра. |
| `src:linux:any` | Все бинарные пакеты из исходного пакета `linux`, включая версионные образы, модули и заголовки ядра, а также другие бинарные результаты сборки этого исходного пакета. |
| `src:mesa:any` | Все бинарные пакеты из исходного пакета Mesa, включая DRI-, OpenGL-, Vulkan- и другие компоненты Mesa. |
| `firmware-intel-graphics` | Только конкретный бинарный пакет графических прошивок Intel. |
| `Pin: release n=trixie-backports` | Ограничивает правило версиями из Trixie Backports. |
| `Pin-Priority: 990` | Делает подходящие версии Backports предпочтительными кандидатами без автоматического разрешения понижения версии. |

Для ядра указаны два исходных пакета: метапакет `linux-image-amd64` собирается из `linux-signed-amd64`, а версионные пакеты модулей и заголовков — из `linux`. Суффикс `:any` позволяет сопоставлять бинарные пакеты разных архитектур, если они собраны из указанного исходного пакета.

Для прошивок намеренно указан бинарный пакет `firmware-intel-graphics`, а не весь исходный пакет `firmware-nonfree`. Последний включает и другие прошивки, не относящиеся к Intel Arc.

**Важное ограничение:** все три source-пакетных селектора имеют более широкую область, чем отдельные бинарные имена. `src:linux-signed-amd64:any`, `src:linux:any` и `src:mesa:any` затрагивают все бинарные пакеты, собранные из соответствующих исходников, включая вспомогательные пакеты, если они установлены. Это не означает обновление всего Backports, но может затронуть компоненты за пределами непосредственно работающего графического драйвера. Перед обновлением проверяй полный набор предлагаемых APT изменений и кандидаты APT для установленных пакетов.

Пакет `intel-media-va-driver` здесь намеренно не включён в правило: он устанавливается отдельно для VA-API, а наличие его версии в Backports нужно проверять по фактическому выводу APT. Не повышай приоритет для всех пакетов из `intel-media-driver` или `firmware-nonfree` без проверки того, какие именно бинарные пакеты будут затронуты.

Приоритеты могут отличаться, если в системе задан целевой выпуск APT или присутствуют другие правила Preferences. Окончательное решение APT проверяй командой `apt-cache policy`.

## 7. Проверка кандидатов APT

Обнови индексы после создания правила:

~~~bash
apt update
~~~

Проверь доступные версии основных компонентов:

~~~bash
apt-cache policy \
    linux-image-amd64 \
    linux-modules-amd64 \
    linux-headers-amd64 \
    firmware-intel-graphics \
    libgl1-mesa-dri \
    mesa-vulkan-drivers \
    intel-media-va-driver \
    intel-media-va-driver-non-free
~~~

Для ядра, Mesa и `firmware-intel-graphics` версия из Trixie Backports должна иметь ожидаемый приоритет 990, если она опубликована в архиве и не переопределена более специфичным правилом. Проверь также строку `Candidate:`.

В выводе APT проверь:

- какая версия установлена;
- какие версии доступны из Stable и Backports;
- какой приоритет назначен каждому источнику;
- какую версию APT выбрал как `Candidate`.

Если приоритеты или кандидаты отличаются от ожидаемых, не продолжай установку. Проверь содержимое правила и общую политику:

~~~bash
cat /etc/apt/preferences.d/99-trixie-backports-intel-arc-gpu.pref
apt-cache policy
~~~

Убедись, что в других файлах `/etc/apt/preferences` и `/etc/apt/preferences.d/` нет правил, изменяющих выбор версий.

## 8. Установка и обновление основных компонентов Intel Arc

Перед установкой проверь предлагаемый план:

~~~bash
apt -s install \
    linux-image-amd64 \
    linux-modules-amd64 \
    firmware-intel-graphics \
    libgl1-mesa-dri \
    mesa-vulkan-drivers \
    vulkan-tools \
    pciutils
~~~

Симуляция не устанавливает пакеты. Прочитай список устанавливаемых, обновляемых, заменяемых и удаляемых компонентов. Если план корректен, выполни установку:

~~~bash
apt install \
    linux-image-amd64 \
    linux-modules-amd64 \
    firmware-intel-graphics \
    libgl1-mesa-dri \
    mesa-vulkan-drivers \
    vulkan-tools \
    pciutils
~~~

Назначение основных пакетов:

- `linux-image-amd64` — метапакет, который позволяет APT отслеживать последующие выпуски ядра amd64;
- `linux-modules-amd64` — метапакет модулей ядра amd64; в Backports он связан с соответствующим выпуском ядра;
- `firmware-intel-graphics` — бинарные графические прошивки Intel;
- `libgl1-mesa-dri` — модули Mesa для ускоренной графики;
- `mesa-vulkan-drivers` — Vulkan-драйверы Mesa;
- `vulkan-tools` — инструменты диагностики Vulkan;
- `pciutils` — команда `lspci`.

В стандартной установке KDE часть Mesa уже присутствует как зависимость графического окружения. Не нужно устанавливать все пакеты Mesa вручную только ради обновления: APT должен разрешить зависимости выбранных метапакетов и графических компонентов. Перед подтверждением установки всегда изучай полный план изменений.

### 8.1. Заголовки ядра

Заголовки ядра не требуются для обычной работы встроенных в ядро драйверов `i915` и `xe`. Они могут понадобиться для сборки внешних модулей, например при использовании DKMS.

Если такие модули действительно используются, установи метапакет:

~~~bash
apt install linux-headers-amd64
~~~

Не устанавливай заголовки только ради Mesa или штатного драйвера Intel Arc.

## 9. Проверка драйвера ядра и загрузки прошивок

После установки обновлённого ядра и прошивок перезагрузи компьютер:

~~~bash
reboot
~~~

После загрузки Debian открой Konsole и получи root-сессию:

~~~bash
su -
~~~

Проверь версию запущенного ядра:

~~~bash
uname -r
~~~

Повтори проверку устройств Intel:

~~~bash
LC_ALL=C lspci -nnk -d 8086:
~~~

Для дискретной Arc GPU должна быть строка `Kernel driver in use:` с драйвером, соответствующим устройству в таблице Intel. Для Alchemist это обычно `i915`, для Battlemage — `xe`. Если ожидаемый драйвер не привязан, не переходи к настройке VA-API и Vulkan: сначала выясни причину.

Посмотри сообщения текущей загрузки, связанные с графикой и прошивками:

~~~bash
journalctl -b -k | grep -iE 'i915|xe|firmware|drm'
~~~

Ищи ошибки загрузки firmware, ошибки инициализации GPU и сообщения о сбоях драйвера. Само наличие строк с названием модуля не гарантирует успешную инициализацию; оценивай сообщения целиком и сопоставляй их с точной моделью устройства.

Посмотри доступные DRM-устройства:

~~~bash
ls -l /dev/dri/
ls -l /dev/dri/by-path/
~~~

Устройство `renderD*` используется пользовательскими приложениями для рендеринга и аппаратного ускорения. В системе с несколькими GPU проверь, какой PCI-адрес соответствует конкретному render node: символические ссылки в `/dev/dri/by-path/` помогают сопоставить устройство с PCI-адресом.

Если драйвер не работает:

1. повторно проверь точный PCI ID и требуемую версию ядра в таблице Intel;
2. проверь, установлен ли `firmware-intel-graphics` и доступна ли версия прошивки для этого GPU;
3. проверь журнал текущей загрузки;
4. проверь, не блокируют ли устройство параметры загрузки ядра или конфигурация модулей.

Не копируй отдельные firmware-файлы вручную в системные каталоги и не скачивай их из случайных репозиториев. Не добавляй одновременно несколько конфликтующих параметров ядра для `i915` и `xe`.

## 10. Расширенная поддержка VA-API

VA-API — интерфейс аппаратного ускорения обработки видео в Linux. Intel Media Driver предоставляет пользовательский драйвер для аппаратного декодирования, кодирования и обработки видео. Доступные профили и операции зависят от конкретного GPU, поколения медиаблока, прошивок, ядра, версии Media Driver и используемого приложения.

Для Debian 13 Trixie доступен пакет:

~~~bash
apt-cache policy intel-media-va-driver
~~~

Установи свободную сборку Intel Media Driver и диагностическую программу:

~~~bash
apt install intel-media-va-driver vainfo
~~~

Пакет Debian `intel-media-va-driver` относится к Free Kernel Build Intel Media Driver. В официальной документации upstream для версии `intel-media-25.2.3` в таблице поддерживаемых платформ перечислены Alchemist (DG2) и Battlemage (BMG). Debian Trixie поставляет пакет версии `25.2.3+dfsg1-1`. При этом наличие поддержки поколения не означает, что все кодеки и режимы доступны на каждой модели GPU: проверяй фактический вывод `vainfo`.

Выйди из root-сессии:

~~~bash
exit
~~~

В обычной пользовательской сессии KDE проверь VA-API:

~~~bash
vainfo
~~~

Если требуется явно выбрать драйвер Intel Media Driver, можно выполнить разовую проверку:

~~~bash
LIBVA_DRIVER_NAME=iHD vainfo
~~~

Не добавляй `LIBVA_DRIVER_NAME=iHD` в глобальные переменные окружения без необходимости: это принудительно выбирает Intel Media Driver и может быть нежелательно для приложений, которым требуется другой VA-API-драйвер.

При нескольких GPU убедись, что проверяешь нужное устройство. Простой запуск `vainfo` может выбрать render node по умолчанию; для диагностики конкретной карты используй соответствующий ей узел `/dev/dri/renderD*`, сверив PCI-адрес с `/dev/dri/by-path/` и параметрами установленной версии `vainfo`.

### 10.1. Необязательная сборка Intel Media Driver с закрытыми media kernels

Upstream Intel различает две сборки Media Driver:

- **Free Kernel Build** — открытые media kernels; в Debian поставляется пакетом `intel-media-va-driver` из компонента `main`;
- **Full Feature Build** — включает дополнительные закрытые бинарные media kernels; в Debian поставляется пакетом `intel-media-va-driver-non-free` из компонента `non-free`.

Full Feature Build не требуется для обычной работы графического стека, Mesa, OpenGL или Vulkan. Это отдельный вариант VA-API-драйвера. Перед его использованием изучи лицензионные условия закрытых компонентов и проверь, какие именно функции нужны твоему GPU и приложениям.

Обычная конфигурация источников этой страницы не включает компонент `non-free`. Если ты осознанно выбираешь Full Feature Build, добавь `non-free` в поле `Components` действующих источников Debian Trixie Stable, сохранив уже имеющиеся `main` и `non-free-firmware`. Затем обнови индексы и проверь пакет:

~~~bash
apt update
apt-cache policy intel-media-va-driver-non-free
~~~

Только после проверки доступной версии и понимания лицензионных условий установи его:

~~~bash
apt install intel-media-va-driver-non-free
~~~

Не устанавливай одновременно обе сборки Media Driver без понимания того, как они заменяют друг друга. Выбери один вариант и после установки повторно проверь фактические профили командой `vainfo`.

## 11. Проверка Vulkan и выбор GPU

Пакет `mesa-vulkan-drivers` предоставляет Vulkan-драйверы Mesa, а `vulkan-tools` — утилиту `vulkaninfo`. Запускай её от обычного пользователя KDE, не из root-сессии.

~~~bash
vulkaninfo --summary
~~~

В списке устройств найди Intel Arc и проверь, что доступно ожидаемое Vulkan-устройство. Наличие устройства в `vulkaninfo` подтверждает обнаружение базовой конфигурации Vulkan, но не заменяет тестирование конкретной игры или программы.

### 11.1. Системы с несколькими графическими адаптерами

Если в системе есть Intel iGPU и дискретная Arc GPU, обе могут быть доступны одновременно. Наличие двух GPU не объединяет их вычислительную мощность: приложение обычно использует выбранный графический адаптер, если оно отдельно не реализует работу с несколькими GPU.

Если монитор подключён к Arc и она является GPU по умолчанию, отдельный выбор адаптера для обычных приложений чаще всего не требуется.

Mesa предоставляет переменную окружения `DRI_PRIME` для выбора GPU, отличного от используемого по умолчанию. Пример запуска приложения на первом обнаруженном неосновном GPU:

~~~bash
DRI_PRIME=1 имя-программы
~~~

Значение `1` означает первый GPU, отличный от GPU по умолчанию. Оно не гарантирует, что это именно дискретная Arc, если в системе присутствует несколько адаптеров.

Более точный способ — указать PCI-адрес нужного устройства в формате Mesa. Получи адрес из вывода `lspci`, затем подставь его вместо примера:

~~~bash
DRI_PRIME=pci-0000_03_00_0 имя-программы
~~~

В этом примере `0000:03:00.0` — только условный адрес. Не копируй его без проверки своей системы.

Для Vulkan можно изменить порядок перечисления физических устройств или ограничить приложение выбранным устройством:

~~~bash
env DRI_PRIME='1!' vulkaninfo --summary
~~~

Здесь `1` — пример индекса неосновного GPU, а `!` просит Mesa показывать Vulkan-приложению только выбранное устройство. При наличии нескольких GPU сначала проверь, что индекс соответствует именно Arc.

`DRI_PRIME` относится к Mesa OpenGL и Vulkan. Эта переменная не гарантирует выбор того же адаптера для VA-API: видеоприложение может использовать отдельный render node или собственные настройки ускорения.

## 12. Обычное обновление системы

Команды установки и обновления пакетов требуют root-прав. Открой Konsole и получи root-сессию:

~~~bash
su -
~~~

После настройки источника Backports и APT Preferences обновляй индексы и устанавливай доступные обновления:

~~~bash
apt update
apt upgrade
~~~

При выбранной политике APT более новые версии установленных пакетов ядра, Mesa и `firmware-intel-graphics` могут обновляться из Trixie Backports без указания `-t trixie-backports` в каждой команде.

Если некоторые пакеты остаются без обновления, сначала выясни причину и выполни только симуляцию полного обновления:

~~~bash
apt -s full-upgrade
~~~

Проверь каждое предполагаемое удаление, замену пакета и изменение зависимостей. Если план понятен и приемлем, полное обновление можно выполнить отдельно:

~~~bash
apt full-upgrade
~~~

Команда `full-upgrade` может удалять установленные пакеты, поэтому не используй её без просмотра предлагаемого плана.

После обновления ядра перезагрузи систему, чтобы запустить новую версию ядра. После обновления Mesa перезапусти графические приложения или пользовательскую сессию KDE, чтобы они загрузили обновлённые библиотеки.

## 13. Ограничения и критерии завершения

Учитывай следующие ограничения:

- Trixie Backports не проходит такой же объём тестирования, как стабильный архив Debian; сопровождение Backports ведётся на условиях best effort.
- Поддержка Intel Arc определяется точной моделью, PCI ID, поколением GPU, драйвером ядра и версией ядра. Само название Arc не гарантирует одинаковые требования для всех поколений.
- В таблицах Intel различаются первоначальная и полная поддержка. Не считай экспериментальную поддержку эквивалентом полностью включённой и проверенной поддержки.
- `firmware-intel-graphics`, драйвер ядра `i915` или `xe`, Mesa и Intel Media Driver — связанные, но самостоятельные части графического стека.
- Правило `src:mesa:any` повышает приоритет для всех бинарных пакетов Mesa, а не только Intel-компонентов.
- Наличие прошивки или VA-API-драйвера не гарантирует поддержку любого кодека, профиля или режима на конкретной модели GPU.
- Наличие Vulkan-инструмента и обнаружение устройства не заменяют проверку приложений и игр.
- Resizable BAR относится к настройкам платформы UEFI и оптимальной производительности; его нельзя включить установкой пакета Debian.
- Отключение Backports в источниках не возвращает автоматически установленные версии пакетов к версиям основного архива Trixie.
- Не добавляй глобальное правило `Package: *` для Backports и не назначай Trixie Backports целевым выпуском всей системы ради обновления GPU.
- Не используй сторонние драйверные репозитории, универсальные скрипты установки и случайные сборки firmware вместо пакетов Debian.

Настройка считается выполненной, когда:

- подтверждены Debian 13 Trixie и архитектура amd64;
- установленная Intel Arc определена по PCI ID;
- проверены поддерживаемый драйвер ядра и требуемая для GPU версия Linux;
- официальные источники APT включают `main` и `non-free-firmware`;
- Trixie Backports подключён без дублирующих записей;
- правило Preferences ограничено ядром, Mesa и конкретным бинарным пакетом `firmware-intel-graphics`;
- `apt-cache policy` показывает ожидаемые кандидаты и приоритеты;
- `firmware-intel-graphics` установлен;
- `lspci -nnk` показывает ожидаемый привязанный драйвер `i915` или `xe`;
- журнал текущей загрузки не содержит неустранённых ошибок инициализации GPU или загрузки необходимой прошивки;
- `vulkaninfo --summary` обнаруживает ожидаемое Vulkan-устройство;
- `vainfo` показывает доступный Intel VA-API-драйвер и фактические профили, если аппаратное ускорение видео требуется;
- после обновления и перезагрузки система загружается с ожидаемым ядром.

## 14. Официальные источники

На дату проверки актуальный стабильный выпуск Debian — Debian 13 Trixie, точечная редакция 13.8 от 21 ноября 2026 года.

### Debian и APT

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — сведения о текущем выпуске и поддерживаемых архитектурах.
2. [Updated Debian 13: 13.8 released](https://www.debian.org/News/2026/20261121.en.html) — официальное объявление Debian Project о выпуске Debian 13.8.
3. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — назначение Backports, политика приоритетов и ограничения.
4. [APT preferences(5), Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — приоритеты APT, сопоставление бинарных пакетов по исходному пакету через `src:` и суффикс `:any`.
5. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — формат deb822 и поля источников APT.
6. [APT(8), Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — поведение команд `apt upgrade` и `apt full-upgrade`.

### Поддержка Intel Arc и драйверы ядра

7. [Intel Xe GPU Software — Supported Hardware](https://dgpu-docs.intel.com/overview/hardware-table.html) — поиск точной модели GPU по PCI ID, архитектуре, драйверу и версии ядра.
8. [Intel — i915 KMD Driver GPUs](https://dgpu-docs.intel.com/overview/supported-hardware/i915-driver-gpus.html) — список GPU, поддерживаемых драйвером ядра `i915`, и сведения о первоначальной и полной поддержке.
9. [Intel — Xe KMD Driver GPUs](https://dgpu-docs.intel.com/legacy/supported-hardware/xe-driver-gpus.html) — список GPU, поддерживаемых драйвером ядра `xe`, и требования к версиям ядра.
10. [Linux Kernel Documentation — Intel i915](https://docs.kernel.org/gpu/i915.html) — документация драйвера ядра Intel i915.
11. [Linux Kernel Documentation — Intel Xe](https://docs.kernel.org/gpu/xe/) — документация драйвера ядра Intel Xe.

### Прошивки и графические библиотеки Debian

12. [Debian Packages — firmware-intel-graphics, Trixie](https://packages.debian.org/trixie/firmware-intel-graphics) — пакет Intel graphics firmware и компонент архива.
13. [Debian Packages — firmware-intel-graphics, Trixie Backports](https://packages.debian.org/trixie-backports/firmware-intel-graphics) — пакет прошивок Intel в Backports.
14. [Debian AppStream — firmware-intel-graphics](https://appstream.debian.org/trixie/non-free-firmware/metainfo/firmware-intel-graphics.html) — метаданные и список аппаратных идентификаторов и firmware-файлов пакета, включая DG2 и Battlemage.
15. [Debian Packages — libgl1-mesa-dri, Trixie](https://packages.debian.org/trixie/libgl1-mesa-dri) — DRI-модули Mesa для ускоренной графики.
16. [Debian Packages — libgl1-mesa-dri, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/libgl1-mesa-dri) — версия Mesa DRI в Backports.
17. [Debian Packages — mesa-vulkan-drivers, Trixie](https://packages.debian.org/trixie/mesa-vulkan-drivers) — Vulkan-драйверы Mesa в Stable.
18. [Debian Packages — mesa-vulkan-drivers, Trixie Backports](https://packages.debian.org/trixie-backports/mesa-vulkan-drivers) — Vulkan-драйверы Mesa в Backports.

### VA-API и диагностика

19. [Debian Packages — intel-media-va-driver, Trixie](https://packages.debian.org/trixie/intel-media-va-driver) — свободный Intel VA-API-драйвер из компонента `main`.
20. [Intel Media Driver — README, release intel-media-25.2.3](https://github.com/intel/media-driver/blob/intel-media-25.2.3/README.md) — поддерживаемые платформы, включая DG2/Alchemist и BMG/Battlemage, и различия Free Kernel Build / Full Feature Build.
21. [Debian Packages — intel-media-va-driver-non-free, Trixie](https://packages.debian.org/trixie/intel-media-va-driver-non-free) — альтернативная Full Feature Build в компоненте `non-free`.
22. [Debian Packages — vainfo, Trixie](https://packages.debian.org/trixie/vainfo) — диагностическая утилита VA-API.
23. [Debian Packages — vulkan-tools, Trixie](https://packages.debian.org/trixie/vulkan-tools) — инструменты Vulkan, включая `vulkaninfo`.
24. [Debian Packages — pciutils, Trixie](https://packages.debian.org/trixie/pciutils) — пакет с утилитой `lspci`.
25. [Mesa Documentation — ANV](https://docs.mesa3d.org/drivers/anv.html) — документация Vulkan-драйвера Mesa для Intel и требования к GuC firmware для указанных поколений.

### Настройки UEFI и Resizable BAR

26. [Intel — Arc A-Series Desktop Quick Start Guide](https://www.intel.com/content/www/us/en/support/articles/000091128/graphics/intel-arc-dedicated-graphics-family.html) — конфигурация платформы, UEFI, Above 4G Decoding и Re-Size BAR для A-Series.
27. [Intel — Arc B-Series Desktop Quick Start Guide](https://www.intel.com/content/www/us/en/support/articles/000091128/graphics/intel-arc-discrete-graphics-family.html) — требования к платформе B-Series, включая включённый Re-Size BAR.
28. [Intel — Do You Need a Resizable BAR to Use Intel Arc A-Series Graphics?](https://www.intel.com/content/www/us/en/support/articles/000092416/graphics.html) — пояснение о работе A-Series без Resizable BAR и влиянии на оптимальную производительность.

### Пакеты ядра в Backports

29. [Debian Packages — linux-image-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64) — метапакет ядра Linux для amd64.
30. [Debian Packages — linux-modules-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-modules-amd64) — метапакет модулей ядра для amd64.

---

Эта страница описывает штатный графический стек Intel Arc средствами Debian. Отдельные вычислительные API, оптимизация конкретных игр, профили энергопотребления и тонкая настройка приложений рассматриваются за пределами этого этапа руководства.

## Применение изменений и перезагрузка

В этой процедуре перезагрузка после установки ядра и графических прошивок уже включена в раздел 9. Выполни её один раз после завершения установки пакетов, затем проверь активное ядро и привязку драйвера. Дополнительная перезагрузка после проверок VA-API и Vulkan не нужна, если ты не устанавливал новые системные компоненты, для применения которых требуется повторная загрузка.

Если в разделе 4 ты изменил настройки UEFI, например включил Above 4G Decoding или Re-Size BAR, сохрани настройки и перезапусти компьютер, чтобы прошивка материнской платы применила их. Это отдельное действие на уровне UEFI; перезагрузка из раздела 9 нужна для активации установленного ядра и обновлённых графических прошивок.

Если обновлялись только пользовательские библиотеки Mesa без изменения ядра и прошивок, полная перезагрузка обычно не требуется: перезапусти приложения, использующие графический стек.

