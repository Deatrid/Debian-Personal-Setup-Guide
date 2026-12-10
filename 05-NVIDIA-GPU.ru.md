<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 05. Настройка графического стека дискретных NVIDIA GPU в Debian 13 (Trixie)

**Проект:** Debian Personal Setup Guide  
**Основная редакция:** русская  
**Английский перевод:** [05. NVIDIA discrete GPU graphics stack on Debian 13 (Trixie)](05-NVIDIA-GPU.en.md)  
**Целевая система:** Debian GNU/Linux 13 (Trixie), архитектура `amd64`, KDE Plasma  
**Текущая точечная редакция Debian Stable на дату проверки:** 13.8 (21 ноября 2026 года)  
**Дата проверки:** 2026-12-10  
**Лицензия:** GPL-3.0-only

> Эта страница описывает установку и обслуживание официального пакетного графического стека NVIDIA в Debian 13: пользовательские библиотеки NVIDIA, модуль ядра, сборку модуля через DKMS и `GSP` `firmware`. Для выборочного получения драйверных пакетов используется официальный `Trixie Backports`. Инструкция не использует установщик .run, сторонние репозитории или сторонние скрипты.

## 1. Назначение и границы применения

Задача — настроить дискретную видеокарту NVIDIA в Debian 13 Trixie, сохраняя Stable основой системы и используя пакеты Debian.

Рассматриваются:

- определение точной модели GPU по PCI ID;
- проверка модели в официальном перечне устройств для ветки драйвера NVIDIA, опубликованной в Debian;
- установка метапакета `nvidia-driver` и соответствующего модуля ядра;
- выбор между проприетарным модулем ядра и открытым вариантом NVIDIA Open Kernel Modules;
- установка и обновление `GSP` `firmware`;
- сборка и установка модуля ядра посредством DKMS;
- требования к заголовкам ядра и `Secure Boot`;
- проверка работы драйвера через `nvidia-smi`;
- выбор дискретной NVIDIA GPU в гибридных системах с помощью `PRIME Render Offload`;
- выборочное получение драйверных пакетов из `Trixie Backports`.

Инструкция рассчитана на Debian 13 `amd64`. Рассматриваемый пакетный набор Debian Trixie и `Trixie Backports` на дату проверки использует upstream-ветку драйвера **550.163.01**. Версия пакета Debian Stable — 550.163.01-2, версия из `Trixie Backports` — 550.163.01-4~bpo13+1. Это разные версии упаковки Debian одной upstream-ветки, а не разные поколения драйвера.

**Ограничение совместимости ядра на дату проверки.** Метапакет ядра Debian Stable Trixie указывает на Linux 6.12.121, тогда как метапакет Trixie Backports уже указывает на Linux 7.3.4. Страница пакета `nvidia-open-kernel-dkms` сообщает, что сборка проверялась до Linux 6.18. Журнал Debian для проприетарной ветки `nvidia-graphics-drivers 550.163.01-4` отдельно фиксирует исправление сборки для Linux 6.17, но не подтверждает работу с 7.3.4. Поэтому официальные сведения, проверенные для этой страницы, **не подтверждают совместимость драйвера 550.163.01 с ядром 7.3.4**. Не устанавливай эту связку по предположению. Для описанного здесь пакетного набора используй ядро Trixie Stable 6.12.x и заголовки именно этого ядра либо остановись до появления официального подтверждения совместимости. Симуляция `apt -s` не проверяет сборку DKMS: окончательная проверка — успешная сборка модуля для фактически загруженного ядра.

**До установки обязательно сопоставь точную модель видеокарты с официальным списком NVIDIA для версии 550.163.01.** Само наличие пакета `nvidia-driver` в архиве не гарантирует поддержку любой существующей или новой GPU. Если модель отсутствует в указанном списке, не устанавливай эту ветку по данной инструкции: сначала найди подтверждение поддержки в официальной документации NVIDIA и проверь наличие подходящей версии драйвера в официальных архивах Debian.

Все административные команды выполняются в Konsole из отдельной root-сессии, полученной через su -. Графические диагностические приложения и тесты PRIME запускаются после выхода из root-сессии, от обычного пользователя KDE.

Страница посвящена графическому стеку рабочего стола. Установка CUDA, cuDNN, NVIDIA Container Toolkit, OpenCL, профессионального вычислительного стека, разгон, изменение напряжения и прошивка VBIOS не рассматриваются. Для этих задач действуют отдельные требования и процедуры.

## 2. Из чего состоит графический стек NVIDIA

| Уровень | Компонент Debian или проекта | Назначение |
|---|---|---|
| Метапакет драйвера | `nvidia-driver` | Устанавливает согласованный набор пользовательских библиотек и компонентов драйвера NVIDIA, а также один из допустимых вариантов модуля ядра. |
| Проприетарный модуль ядра | `nvidia-kernel-dkms` | Исходные файлы проприетарного модуля NVIDIA; DKMS собирает модуль для установленного ядра. |
| Открытый модуль ядра | `nvidia-open-kernel-dkms` | Альтернативный вариант открытых модулей ядра NVIDIA для поддерживаемых GPU архитектуры Turing и новее. |
| `GSP` `firmware` | `firmware-nvidia-gsp` | Прошивка GPU System Processor, используемая поддерживаемыми поколениями NVIDIA. |
| Заголовки ядра | `linux-headers-amd64` | Метапакет заголовков ядра `amd64`, необходимых DKMS для сборки внешних модулей. |
| Диагностика NVIDIA | `nvidia-smi` | Командная утилита NVIDIA System Management Interface для просмотра состояния GPU и драйвера. |
| Диагностика PCI | `pciutils` | Предоставляет `lspci` для идентификации GPU и привязанного к ней драйвера ядра. |
| Сборка модулей | `dkms` | Инфраструктура динамической сборки внешних модулей для установленных ядер. |
| Диагностика Vulkan | `vulkan-tools` | Предоставляет `vulkaninfo` и другие инструменты Vulkan. |

`nvidia-driver` — метапакет. В Debian он зависит от пользовательских библиотек и компонентов NVIDIA, а для модуля ядра допускает альтернативы `nvidia-kernel-dkms` или `nvidia-open-kernel-dkms`. Эти два варианта модуля взаимоисключающие: выбирается один, а не оба сразу.

Пакеты выполняют разные функции:

- `nvidia-kernel-dkms` содержит проприетарный вариант модуля ядра;
- `nvidia-open-kernel-dkms` собирает открытый вариант модуля ядра, но пользовательские компоненты драйвера NVIDIA остаются бинарными. Для ветки 550.163.01 NVIDIA отдельно отмечает beta-quality для использования открытых модулей на GeForce и Workstation GPU;
- `firmware-nvidia-gsp` предоставляет `firmware` для GPU System Processor;
- `linux-headers-amd64` обеспечивает заголовки для сборки DKMS;
- `nvidia-smi` предоставляет средство диагностики и управления состоянием GPU.

В Debian Stable пакет `nvidia-driver` находится в компоненте `non-free`. `nvidia-open-kernel-dkms` публикуется в `contrib`, а `firmware-nvidia-gsp` — в `non-free-firmware`. Поэтому для драйверной части NVIDIA одного компонента `main` недостаточно.

## 3. Предварительные условия и проверка системы

Страницы 03 (AMD GPU) и 04 (Intel Arc) — отдельные аппаратные инструкции, а не обязательные этапы настройки NVIDIA. Не переноси на NVIDIA-систему их драйверные команды и правила APT Preferences для графических стеков AMD или Intel. Общий источник Trixie Backports можно использовать, но выбор ядра должен оцениваться отдельно от выбора версии драйвера NVIDIA.

Перед продолжением должны быть выполнены условия:

- завершена настройка официальных источников APT по первой странице руководства;
- система использует Debian 13 с кодовым именем `trixie`;
- архитектура системы — `amd64`;
- в стабильных источниках доступны `main`, `contrib`, `non-free` и `non-free-firmware`;
- `apt update` завершается без ошибок;
- `Trixie Backports` подключён только один раз;
- в APT Preferences нет неизвестных или конфликтующих правил;
- точная модель GPU присутствует в официальном списке поддержки драйвера 550.163.01.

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

Установи `pciutils`, если пакет ещё не установлен:

~~~bash
apt install pciutils
~~~

Определи графические PCI-устройства и драйверы, привязанные к ним:

~~~bash
LC_ALL=C lspci -nnk | grep -A3 -E 'VGA compatible controller|3D controller|Display controller'
~~~

Отдельно выведи устройства NVIDIA:

~~~bash
LC_ALL=C lspci -nnk -d 10de:
~~~

Найди дискретную видеокарту NVIDIA. Строка в квадратных скобках содержит PCI ID производителя и устройства, например [10de:2684]. 10de — PCI ID NVIDIA; последние четыре шестнадцатеричных символа — ID конкретного устройства.

Сопоставь точную модель и ID с официальным перечнем:

[NVIDIA — Supported NVIDIA GPU Products, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/supportedchips.html)

В списке указаны поддерживаемые продукты и идентификаторы устройств. Учитывай примечания NVIDIA для мобильных и OEM-конфигураций: наличие похожего названия GPU в перечне не всегда гарантирует поддержку конкретного ноутбука или нестандартной платы.

**Не продолжай установку, если устройство не найдено в списке для 550.163.01 или если идентификатор вызывает сомнения.** Не переноси поддержку с одного семейства GPU на другое только по названию GeForce или RTX.

Проверь используемое ядро:

~~~bash
uname -r
~~~

Если ядро ранее обновлялось через `Trixie Backports`, сначала убедись, что система действительно загружена с установленной версии ядра. Для сборки модуля DKMS потребуются заголовки именно для используемого ядра.

## 4. Подключение компонентов официальных архивов Debian

### 4.1. Проверка стабильных источников APT

Пакет `nvidia-driver` размещён в `non-free`, открытый модуль — в `contrib`, а `GSP` `firmware` — в `non-free-firmware`.

Проверь активные источники:

~~~bash
grep -RniE '^(Components:|deb[[:space:]])' /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

Для основного стабильного архива Trixie должны быть доступны все четыре компонента:

~~~text
main contrib non-free non-free-firmware
~~~

Если какого-либо компонента нет, вернись к первой странице руководства и исправь официальный источник Trixie. Не создавай дополнительные дублирующие записи.

### 4.2. Расширение уже подключённого `Trixie Backports`

На предыдущих страницах Backports мог быть подключён с компонентами `main` и `non-free-firmware`. Для NVIDIA дополнительно требуются `contrib` и `non-free`.

Проверь запись:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

Если используется созданный ранее файл `/etc/apt/sources.list.d/debian-backports.sources`, открой его:

~~~bash
nano /etc/apt/sources.list.d/debian-backports.sources
~~~

В существующей записи Components: укажи:

~~~text
Components: main contrib non-free non-free-firmware
~~~

Сохрани остальные поля источника: Types, URIs, Suites, Enabled и Signed-By. Не создавай второй источник `Trixie Backports`, если подходящая запись уже существует.

Если Backports ещё не подключён, создай файл:

~~~bash
cat > /etc/apt/sources.list.d/debian-backports.sources <<'EOF'
Types: deb
URIs: https://deb.debian.org/debian
Suites: trixie-backports
Components: main contrib non-free non-free-firmware
Enabled: yes
Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp
EOF
~~~

Установи стандартные права чтения:

~~~bash
chmod 644 /etc/apt/sources.list.d/debian-backports.sources
~~~

Обнови индексы APT:

~~~bash
apt update
~~~

Если появились ошибки проверки подписи, не отключай проверку подлинности архива и не используй trusted=yes. Сначала исправь источник или пакет debian-archive-keyring.

## 5. Выборочное повышение приоритета NVIDIA-пакетов из Backports

Стандартная политика APT не предназначена для массового автоматического обновления всей системы из Backports. В этой инструкции повышается приоритет только драйверного набора NVIDIA.

Создай отдельное правило:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-nvidia-gpu.pref <<'EOF'
Explanation: Prefer Trixie Backports for the NVIDIA graphics driver and its open kernel module.
Package: src:nvidia-graphics-drivers:any nvidia-open-kernel-dkms
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Установи стандартные права:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-nvidia-gpu.pref
~~~

Назначение правила:

| Элемент | Назначение |
|---|---|
| src:nvidia-graphics-drivers:any | Выбирает бинарные пакеты, собранные из исходного пакета nvidia-graphics-drivers, включая `nvidia-driver`, `nvidia-kernel-dkms` и `firmware-nvidia-gsp`. |
| `nvidia-open-kernel-dkms` | Отдельно выбирает открытый DKMS-модуль, который поставляется из собственного исходного пакета. |
| Pin: release n=`trixie-backports` | Ограничивает правило версиями именно из `Trixie Backports`. |
| Pin-Priority: 990 | Делает подходящие версии Backports предпочтительными кандидатами, не разрешая автоматическое понижение установленной версии. |

Суффикс :any позволяет правилу сопоставлять бинарные пакеты всех архитектур. Это важно для набора, в котором могут присутствовать библиотеки разных архитектур.

Правило намеренно не использует Package: * и не назначает весь `Trixie Backports` целевым выпуском системы. Не расширяй правило на все пакеты `non-free`, `contrib` или на весь исходный пакет, не относящийся к NVIDIA.

Если ранее создавались отдельные правила APT для ядра и его заголовков, сохраняй их отдельно от правил для пакетов NVIDIA. Не удаляй их ради установки NVIDIA: DKMS должен собирать модуль для ядра, с которым работает система.

## 6. Проверка кандидатов APT

Обнови индексы после создания правила:

~~~bash
apt update
~~~

Проверь версии и кандидатов:

~~~bash
apt-cache policy \
    nvidia-driver \
    nvidia-kernel-dkms \
    nvidia-open-kernel-dkms \
    firmware-nvidia-gsp \
    nvidia-smi \
    linux-image-amd64 \
    linux-headers-amd64
~~~

На дату проверки официальные страницы пакетов показывают следующие версии драйвера:

| Архив | Версия Debian |
|---|---|
| Debian 13 Stable | 550.163.01-2 |
| Debian 13 `Trixie Backports` | 550.163.01-4~bpo13+1 |

Это справочная фиксация на дату проверки, а не версия, которую нужно вписывать вручную в команду установки. Перед установкой ориентируйся на локальный вывод `apt-cache policy`.

Для пакетов из NVIDIA-набора проверь:

- версию, установленную в данный момент;
- версии, опубликованные в Stable и Backports;
- приоритет каждого источника;
- выбранную APT версию Candidate;
- соответствие версий драйвера, DKMS-модуля и `GSP` `firmware`.

Если Backports не является кандидатом с ожидаемым приоритетом, не продолжай установку. Проверь правило:

~~~bash
cat /etc/apt/preferences.d/99-trixie-backports-nvidia-gpu.pref
apt-cache policy
~~~

Убедись, что в других файлах /etc/apt/preferences и /etc/apt/preferences.d/ нет правил, переопределяющих выбор версий.

## 7. Заголовки ядра и подготовка DKMS

Модули NVIDIA устанавливаются как внешние модули ядра. Пакет DKMS собирает их для установленной версии Linux и может повторять сборку при установке новых заголовков ядра.

Сначала проверь фактически загруженное ядро и кандидаты метапакетов:

~~~bash
uname -r
apt-cache policy linux-image-amd64 linux-headers-amd64
~~~

Не устанавливай `linux-headers-amd64` автоматически только потому, что метапакет отсутствует: при приоритете Trixie Backports он может выбрать заголовки Linux 7.3.4, не соответствующие текущему ядру Stable 6.12.x.

Проверь заголовки именно для работающего ядра:

~~~bash
dpkg-query -W "linux-headers-$(uname -r)"
apt-cache policy "linux-headers-$(uname -r)"
~~~

Если заголовки отсутствуют, сначала убедись, что APT предлагает заголовки с той же версией ABI и из подходящего архива. Затем проверь план установки точного пакета:

~~~bash
apt -s install "linux-headers-$(uname -r)"
~~~

Только после проверки симуляции установи соответствующий пакет заголовков. Не подменяй отсутствующие заголовки текущего ядра заголовками другой версии.

Проверь DKMS:

~~~bash
dkms status
~~~

Пустой вывод может означать, что внешние DKMS-модули ещё не установлены. После установки драйвера здесь должна появиться запись для NVIDIA и фактического ядра.

Заголовки ядра не требуются для самого графического API, но необходимы для сборки внешнего модуля NVIDIA. Если ты обновляешь ядро через `Trixie Backports`, сохраняй согласованность версий ядра, его заголовков и модуля NVIDIA.

Если в APT Preferences остались правила `src:linux:any` из AMD- или Intel Arc-страницы, проверь, не выбирают ли они Linux 7.3.4 из Backports. Эти правила создавались для конкретных графических стеков и не должны автоматически переноситься в NVIDIA-конфигурацию. При Candidate ядра 7.3.4 не продолжай установку драйвера 550.163.01, пока совместимость не подтверждена официально.

## 8. Выбор и установка модуля ядра NVIDIA

### 8.1. Проприетарный модуль — стандартный вариант

Проприетарный модуль NVIDIA поддерживает перечисленные NVIDIA поколения Maxwell, Pascal, Volta, Turing и более новые GPU, если конкретное устройство включено в перечень поддержки выбранной версии драйвера.

Проверь план установки:

~~~bash
apt -s install nvidia-driver nvidia-smi
~~~

Внимательно изучи предлагаемые действия:

- устанавливаемые и обновляемые пакеты;
- версию `nvidia-driver`;
- выбор `nvidia-kernel-dkms`;
- установку `firmware-nvidia-gsp`;
- возможное удаление или замену пакетов.

Если план соответствует ожидаемому, выполни:

~~~bash
apt install nvidia-driver nvidia-smi
~~~

`nvidia-driver` подтягивает согласованные пользовательские библиотеки и компоненты драйвера. Пакет `firmware-nvidia-gsp` устанавливается как часть требуемой цепочки зависимостей драйвера, если он необходим соответствующей версии пакета.

### 8.2. Открытый модуль ядра NVIDIA — альтернативный вариант

**Блокирующее ограничение для текущих пакетов Debian (проверено 10 декабря 2026 года).** Не устанавливай приведённый ниже вариант с текущими кандидатами Trixie Stable или Trixie Backports. Пакеты `nvidia-open-kernel-dkms` версий `550.163.01-2` (Stable) и `550.163.01-4~bpo13+1` (Backports) входят в затронутые версии Debian bug [#1143204](https://bugs.debian.org/cgi-bin/bugreport.cgi?bug=1143204): DKMS-сборка завершается ошибкой на ядре `6.12.100+deb13-amd64` из-за изменения API `pci_resize_resource`. Ошибка может оставить обновляемые пакеты ядра в состоянии unconfigured и завершить обновление APT/DPKG с ошибкой.

Исправление опубликовано в исходном пакете `nvidia-open-gpu-kernel-modules` версии `550.163.01-4.1` (Debian Unstable), однако на дату проверки страницы Trixie Stable и Trixie Backports всё ещё показывают затронутые версии. Поэтому **пропусти установку `nvidia-open-kernel-dkms`**, пока `apt-cache policy nvidia-open-kernel-dkms` не покажет исправленную версию из подходящего для твоей системы архива. Не подключай Unstable только ради этого исправления. Это ограничение относится именно к открытому DKMS-модулю; оно не является доказательством того, что проприетарный `nvidia-kernel-dkms` затронут тем же дефектом.

NVIDIA публикует открытый вариант модулей ядра для GPU архитектуры **Turing и новее**. Он не предназначен для Maxwell, Pascal и Volta.

Важно различать две части драйвера:

- открытый исходный код относится к модулю ядра;
- пользовательские библиотеки и остальные компоненты драйвера остаются бинарными и в Debian поставляются пакетами NVIDIA.

Поэтому `nvidia-open-kernel-dkms` не является полностью свободной заменой всего набора `nvidia-driver`.

Если точная модель GPU поддерживается открытым вариантом и ты осознанно выбираешь его, проверь альтернативный план:

~~~bash
apt -s install nvidia-driver nvidia-open-kernel-dkms nvidia-smi
~~~

Убедись, что APT выбирает `nvidia-open-kernel-dkms` как вариант модуля и не пытается одновременно установить взаимоисключающий `nvidia-kernel-dkms`.

Если симуляция показывает корректный набор зависимостей, выполни:

~~~bash
apt install nvidia-driver nvidia-open-kernel-dkms nvidia-smi
~~~

Не устанавливай `nvidia-kernel-dkms` вручную вместе с `nvidia-open-kernel-dkms`. Выбирается только один вариант.

### 8.3. После установки

Проверь статус DKMS:

~~~bash
dkms status
~~~

В выводе должна присутствовать запись для NVIDIA и ядра, для которого был собран модуль. Если сборка завершилась ошибкой, не переходи к настройке рабочего стола: сначала проверь соответствие заголовков, версию ядра и журнал сборки DKMS.

Если `Secure Boot` выключен, после успешной сборки модуля перезагрузи компьютер, чтобы система загрузилась с модулем NVIDIA:

~~~bash
reboot
~~~

Если `Secure Boot` включён, не перезагружайся на этом этапе. Сначала перейди к разделу 9: если требуется импорт MOK, перезагрузка понадобится после команды `mokutil --import` и одновременно позволит загрузить модуль NVIDIA. Если новый импорт не требуется, выполни одну перезагрузку после завершения раздела 9.

## 9. `Secure Boot` и подпись DKMS-модуля

На системах с включённым UEFI `Secure Boot` внешний модуль ядра должен иметь доверенную подпись. Модули, поставляемые непосредственно пакетами ядра Debian, подписываются отдельно; модуль NVIDIA, собираемый DKMS на локальной системе, требует корректной подписи и доверенного ключа.

Если `mokutil` ещё не установлен, установи его из официального архива Debian:

~~~bash
apt install mokutil
~~~

Проверь состояние `Secure Boot`:

~~~bash
mokutil --sb-state
~~~

Если `Secure Boot` выключен, дополнительная регистрация `MOK` для загрузки модуля не требуется.

Если `Secure Boot` включён, DKMS в Debian предусматривает механизм Machine Owner Key (`MOK`). Ключи могут быть созданы автоматически при первой сборке DKMS-модуля. Для диагностики проверь каталог:

~~~bash
ls -l /var/lib/dkms/mok.*
~~~

Если публичный сертификат `/var/lib/dkms/mok.pub` существует, сначала проверь, зарегистрирован ли он:

~~~bash
mokutil --test-key /var/lib/dkms/mok.pub
~~~

Команда проверяет наличие ключа в списке зарегистрированных MOK. Если ключ уже зарегистрирован, повторный импорт не нужен: заверши этот раздел и выполни одну перезагрузку перед проверкой драйвера в разделе 10. Если ключ ещё не зарегистрирован, запроси его импорт:

~~~bash
mokutil --import /var/lib/dkms/mok.pub
~~~

Описание параметров приведено в [mokutil(1), Debian Trixie](https://manpages.debian.org/trixie/mokutil/mokutil.1.en.html).

Задай одноразовый пароль для процедуры регистрации и перезагрузи компьютер. На экране EFI `MOK` Manager выбери процедуру регистрации ключа (Enroll `MOK`), подтверди импорт и введи пароль, который был задан при запуске `mokutil`.

После загрузки проверь зарегистрированные ключи:

~~~bash
mokutil --list-enrolled
~~~

Дополнительно проверь подпись модуля:

~~~bash
modinfo -F signer nvidia
~~~

Если ключ не создан, не импортируется или модуль не загружается, остановись и изучи документацию Debian DKMS и `Secure Boot`. Не отключай `Secure Boot` как универсальное решение проблемы и не обходи проверку подписи модулей.

## 10. Проверка установленного драйвера

После перезагрузки открой Konsole обычным пользователем KDE. Графические и пользовательские диагностические команды не нужно запускать из root-сессии.

Проверь версию ядра:

~~~bash
uname -r
~~~

Проверь привязанный к NVIDIA GPU драйвер:

~~~bash
LC_ALL=C lspci -nnk -d 10de:
~~~

Для устройства, обслуживаемого драйвером NVIDIA, ожидается строка:

~~~text
Kernel driver in use: nvidia
~~~

Проверь работу драйвера NVIDIA:

~~~bash
nvidia-smi
~~~

Команда должна обнаружить видеокарту и вывести сведения о версии драйвера и состоянии GPU.

Дополнительно проверь версию модуля:

~~~bash
modinfo -F version nvidia
~~~

Для проверки состояния DKMS и журнала текущей загрузки вернись в root-сессию:

~~~bash
su -
dkms status
journalctl -k -b | grep -Ei 'nvidia|NVRM|nouveau|firmware|dkms'
exit
~~~

Если `nvidia-smi` сообщает, что не может связаться с драйвером, проверь:

- наличие и статус модуля NVIDIA в `dkms` status;
- соответствие заголовков текущему ядру;
- сообщения текущей загрузки в `journalctl` -k -b;
- состояние `Secure Boot` и регистрацию `MOK`;
- поддержку точной модели установленной версией драйвера.

Не удаляй системные пакеты и не добавляй случайные параметры ядра только потому, что одна диагностическая команда завершилась ошибкой.

## 11. Гибридная графика: встроенный GPU вместе с дискретной NVIDIA

Если в системе одновременно работают встроенная графика Intel или AMD и дискретная NVIDIA, можно оставить один адаптер основным для рабочего стола, а NVIDIA использовать для выбранных приложений.

NVIDIA документирует этот механизм как `PRIME Render Offload`. В такой конфигурации графическое приложение запускается с необходимыми переменными окружения.

### 11.1. Vulkan и EGL

Для Vulkan- и EGL-приложений достаточно указать:

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 имя-приложения
~~~

Для проверки с vkcube (пакет `vulkan-tools`):

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 vkcube
~~~

### 11.2. OpenGL через GLX

Для GLX-приложений добавь переменную выбора GLX-поставщика NVIDIA:

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia glxinfo -B
~~~

Утилита glxinfo входит в пакет `mesa-utils`. Если она нужна для проверки, установи пакет из официального архива Debian:

~~~bash
su -
apt install mesa-utils
exit
~~~

### 11.3. Выбор NVIDIA для перечисления Vulkan-устройств

Если Vulkan-приложение должно предпочесть только NVIDIA GPU, NVIDIA документирует дополнительную переменную:

~~~bash
__NV_PRIME_RENDER_OFFLOAD=1 __VK_LAYER_NV_optimus=NVIDIA_only имя-vulkan-приложения
~~~

Эти переменные следует задавать для конкретного приложения, которое нужно запустить на NVIDIA. Не добавляй их глобально в /etc/environment и не принуждай все приложения использовать дискретную видеокарту без необходимости.

На системе с одной дискретной NVIDIA GPU, подключённой как основной адаптер, `PRIME Render Offload` может не требоваться.

## 12. Обычное обновление системы

После установки драйвера выполняй обычное обновление индексов и пакетов:

~~~bash
su -
apt update
apt upgrade
~~~

Перед подтверждением изучи предлагаемые обновления. Если обновляется ядро или драйвер NVIDIA, проверь, что соответствующие заголовки и DKMS-модуль также будут установлены или пересобраны.

При необходимости полного обновления сначала смоделируй операцию:

~~~bash
apt -s full-upgrade
~~~

Команда full-upgrade может удалять установленные пакеты, поэтому не используй её без просмотра плана изменений. Если план корректен, выполни:

~~~bash
apt full-upgrade
~~~

Проверь состояние DKMS после обновления:

~~~bash
dkms status
~~~

После установки нового ядра перезагрузи компьютер, чтобы запустить именно это ядро и модуль NVIDIA, собранный для него.

Не отключай `Trixie Backports` после установки пакетов в ожидании автоматического возврата к версиям Stable: удаление источника не выполняет downgrade установленных пакетов.

## 13. Ограничения и критерии завершения

Учитывай следующие ограничения:

- Debian Stable и `Trixie Backports` могут содержать разные Debian-версии одного upstream-драйвера; фактического кандидата всегда проверяй через `apt-cache policy`.
- На дату проверки официальный `nvidia-driver` для Trixie и `Trixie Backports` основан на upstream-ветке 550.163.01. Поддержку GPU нужно сверять с официальным списком NVIDIA именно для этой версии.
- Поддержка новой видеокарты не следует автоматически из поддержки предыдущего поколения или похожего названия модели.
- Проприетарный и открытый варианты модуля ядра взаимоисключающие. Не устанавливай оба пакета DKMS одновременно.
- Открытый модуль NVIDIA предназначен для Turing и новее, но текущие версии `nvidia-open-kernel-dkms` в Trixie Stable/Backports затронуты Debian bug #1143204 на ядре 6.12.100+deb13; см. блокирующее предупреждение в разделе 8.2. Исправленная версия 550.163.01-4.1 опубликована для Unstable и должна появиться в подходящем архиве до использования этого варианта.
- Сборка DKMS зависит от соответствующих заголовков ядра. После перехода на другое ядро модуль должен быть собран для него.
- При включённом `Secure Boot` модуль DKMS должен иметь подпись, которой доверяет прошивка. Не отключай `Secure Boot` только ради обхода ошибки.
- `GSP` `firmware` — самостоятельный пакет прошивок; он не является микрокодом центрального процессора.
- `nvidia-smi` проверяет доступность пользовательского интерфейса управления NVIDIA и обнаружение GPU, но не заменяет практическую проверку KDE, игр и графических приложений.
- В гибридной конфигурации `PRIME Render Offload` задаётся для конкретного приложения. Не следует принудительно запускать все приложения на дискретной GPU.
- NVIDIA VDPAU и VA-API — разные интерфейсы аппаратного видео. Пакетный стек NVIDIA здесь включает `nvidia-vdpau-driver`; инструкции по VA-API для AMD и Intel нельзя автоматически переносить на NVIDIA.
- Не используй установщик NVIDIA .run поверх пакетов Debian и не смешивай пакетный драйвер с установкой из стороннего репозитория.
- Не добавляй глобальное правило Package: * для `Trixie Backports` и не назначай Backports целевым выпуском всей системы ради драйвера GPU.

Настройка считается выполненной, когда:

- подтверждены Debian 13 Trixie и архитектура `amd64`;
- точная NVIDIA GPU определена по PCI ID и найдена в официальном списке поддержки соответствующей версии драйвера;
- стабильные источники содержат `main`, `contrib`, `non-free` и `non-free-firmware`;
- `Trixie Backports` подключён без дублирующих записей, с необходимыми компонентами;
- правило APT Preferences ограничено пакетами NVIDIA;
- `apt-cache policy` показывает ожидаемые версии и кандидаты;
- установлен `nvidia-driver` и ровно один вариант DKMS-модуля;
- установлены подходящие заголовки для используемого ядра;
- `dkms` status показывает успешную сборку модуля NVIDIA для используемого ядра;
- при включённом `Secure Boot` подпись модуля доверенная и ключ `MOK` зарегистрирован;
- `lspci` -nnk показывает Kernel driver in use: nvidia;
- `nvidia-smi` обнаруживает ожидаемую модель GPU;
- после обновления и перезагрузки система загружается с ожидаемым ядром и работоспособным драйвером.

## 14. Официальные источники

На дату проверки актуальный стабильный выпуск Debian — Debian 13 Trixie, точечная редакция 13.8 от 21 ноября 2026 года.

### Debian, APT и Backports

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — официальная информация о выпуске Debian 13.
2. [Updated Debian 13: 13.8 released](https://www.debian.org/News/2026/20261121.en.html) — объявление Debian Project о выпуске Debian 13.8.
3. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — назначение Backports, приоритеты и порядок использования.
4. [APT preferences(5), Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — приоритеты APT, сопоставление бинарных пакетов по исходному пакету через src: и суффикс :any.
5. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — конфигурация источников APT и формат deb822.
6. [APT(8), Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — команды обновления и управления пакетами.

### Пакеты NVIDIA в Debian

7. [Debian Packages — nvidia-driver, Trixie Stable](https://packages.debian.org/trixie/amd64/nvidia-driver) — метапакет драйвера NVIDIA в стабильном архиве и его зависимости.
8. [Debian Packages — nvidia-driver, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-driver) — версия метапакета и согласованные зависимости в Backports.
9. [Debian Packages — nvidia-kernel-dkms, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-kernel-dkms) — проприетарный DKMS-модуль NVIDIA.
10. [Debian Packages — nvidia-open-kernel-dkms, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-open-kernel-dkms) — открытый DKMS-модуль ядра NVIDIA, требования к заголовкам и поддерживаемые поколения.
11. [Debian Packages — firmware-nvidia-gsp, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/firmware-nvidia-gsp) — пакет прошивки GPU System Processor.
12. [Debian Packages — nvidia-smi, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-smi) — командная утилита NVIDIA System Management Interface.
13. [Debian Packages — linux-headers-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-headers-amd64) — метапакет заголовков ядра для amd64; на дату проверки зависит от заголовков Linux 7.3.4.
14. [Debian Packages — linux-image-amd64, Trixie Stable](https://packages.debian.org/trixie/amd64/linux-image-amd64) — версия стабильного метапакета ядра и Linux 6.12.x.
15. [Debian Packages — linux-image-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64) — версия backports-метапакета и Linux 7.3.4.
16. [Debian Changelog — nvidia-graphics-drivers 550.163.01-4~bpo13+1](https://metadata.ftp-master.debian.org/changelogs/non-free/n/nvidia-graphics-drivers/nvidia-graphics-drivers_550.163.01-4~bpo13%2B1_changelog) — записи о патче совместимости для сборки модуля с Linux 6.17.
17. [Debian Packages — nvidia-open-kernel-dkms, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/nvidia-open-kernel-dkms) — описание пакета, включая указанную проверенную верхнюю версию ядра Linux 6.18.
18. [Debian Packages — pciutils, Trixie](https://packages.debian.org/trixie/amd64/pciutils) — пакет с утилитой lspci.
19. [Debian Packages — dkms, Trixie](https://packages.debian.org/trixie/dkms) — инфраструктура динамической сборки модулей ядра.
20. [Debian Manpages — dkms(8), Trixie](https://manpages.debian.org/trixie/dkms/dkms.8.en.html) — команды dkms status, dkms autoinstall и работа с MOK.

### Официальная документация NVIDIA

21. [NVIDIA — Supported NVIDIA GPU Products, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/supportedchips.html) — перечень поддерживаемых моделей и PCI ID для проверенной ветки драйвера.
22. [NVIDIA — Open Linux Kernel Modules, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/kernel_open.html) — различия между проприетарными и открытыми модулями, ограничения и поддержка поколений GPU.
23. [NVIDIA — PRIME Render Offload, driver 550.163.01](https://download.nvidia.com/XFree86/Linux-x86_64/550.163.01/README/primerenderoffload.html) — официальные переменные окружения для запуска OpenGL, Vulkan и EGL-приложений на дискретной NVIDIA GPU.

### DKMS и `Secure Boot` в Debian

24. [Debian Administrator’s Handbook — Compiling a Kernel: DKMS and Secure Boot](https://www.debian.org/doc/manuals/debian-handbook/sect.kernel-compilation.en.html) — принципы сборки внешних модулей, подписи и регистрации MOK.
25. [Debian Wiki — SecureBoot](https://wiki.debian.org/SecureBoot) — использование Secure Boot, MOK и подписи DKMS-модулей в Debian.
26. [Debian Packages — mokutil, Trixie](https://packages.debian.org/trixie/mokutil) — утилита управления ключами Machine Owner Key.
27. [Debian Bug #1143204 — nvidia-open-kernel-dkms fails with Linux 6.12.100](https://bugs.debian.org/cgi-bin/bugreport.cgi?bug=1143204) — затронутые версии Stable/Backports и исправление 550.163.01-4.1.

---

Debian, NVIDIA и Linux Kernel являются самостоятельными проектами. Эта страница — материал Debian Personal Setup Guide; она не является официальной документацией Debian Project или NVIDIA и не заявляет об их одобрении либо аффилированности.

## Применение изменений и перезагрузка

Не выполняй две перезагрузки подряд без необходимости:

- Если `Secure Boot` выключен, достаточно перезагрузки, предусмотренной в разделе 8.3, после успешной сборки модуля DKMS.
- Если `Secure Boot` включён и ключ ещё не зарегистрирован (проверь это командой `mokutil --test-key` в разделе 9), пропусти перезагрузку в разделе 8.3, выполни `mokutil --import` и перезагрузи компьютер один раз. Подтверди регистрацию ключа в EFI MOK Manager. Эта же перезагрузка позволяет загрузить установленный модуль NVIDIA.
- Если ключ MOK уже зарегистрирован и новый импорт не требуется, после завершения проверок раздела 9 всё равно выполни одну перезагрузку перед проверкой драйвера в разделе 10.

При последующих обновлениях нового ядра или модуля NVIDIA перезагружай систему после успешной сборки соответствующего модуля DKMS, чтобы загрузить его для активного ядра. Регистрация MOK и загрузка подписанного модуля описаны в [Debian Wiki — SecureBoot](https://wiki.debian.org/SecureBoot).

