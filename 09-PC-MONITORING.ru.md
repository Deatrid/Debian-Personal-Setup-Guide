<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 09. Мониторинг ресурсов ПК и игровой производительности в Debian 13 (Trixie)

**Проект:** Debian Personal Setup Guide  
**Основная редакция:** русская  
**Английский перевод:** [09. Monitoring PC resources and gaming performance on Debian 13 (Trixie)](09-PC-MONITORING.en.md)  
**Целевая система:** Debian GNU/Linux 13 (Trixie), amd64, KDE Plasma  
**Текущая точечная редакция Debian Stable на дату проверки:** 13.8 (21 ноября 2026 года)  
**Дата проверки:** 2026-12-10  
**Лицензия:** GPL-3.0-only

> Эта страница описывает установку утилит для получения сведений об аппаратном обеспечении, мониторинга ресурсов системы и отображения игровых показателей. Основные утилиты и MangoHud устанавливаются из официального архива Debian 13 Trixie. Для GOverlay описаны как пакет Debian, так и необязательная установка более свежего upstream-релиза. В качестве альтернативного графического редактора конфигурации MangoHud рассматривается MangoJuice из Flathub.

## 1. Назначение и границы применения

На странице рассматриваются следующие инструменты:

- **Fastfetch** — краткая сводка об операционной системе, оборудовании и программной среде.
- **CPUFetch** — сведения о центральном процессоре.
- **btop** — интерактивный монитор загрузки процессора, памяти, накопителей, сети и процессов.
- **MangoHud** — экранный оверлей для мониторинга производительности приложений Vulkan и OpenGL, в том числе игр.
- **GOverlay** — графический интерфейс настройки MangoHud и других игровых оверлеев.
- **MangoJuice** — альтернативный графический редактор настроек MangoHud, доступный через Flathub.

Fastfetch и CPUFetch выводят преимущественно справочную информацию о системе и процессоре. Для наблюдения за изменением нагрузки в реальном времени предназначен btop. MangoHud показывает выбранные показатели непосредственно поверх изображения игры.

Все команды управления пакетами APT в этой инструкции выполняются в Konsole из root-сессии, полученной через `su -`. Сами пользовательские утилиты и Steam запускаются от обычной учётной записи, не от root.

## 2. Предварительные условия

Перед выполнением процедуры:

- используй Debian GNU/Linux 13 Trixie с KDE Plasma;
- выполни первую страницу руководства — [настройку официальных источников APT](01-APT-SOURCES.ru.md);
- убедись, что APT получает индексы пакетов без ошибок;
- для установки MangoJuice или MangoHud в Flatpak заранее выполни [вторую страницу руководства — подключение Flatpak и Flathub](02-FLATPAK.ru.md).

Открой Konsole и получи root-сессию:

~~~bash
su -
~~~

Проверь выпуск Debian и архитектуру:

~~~bash
. /etc/os-release
printf 'Система: %s\nКодовое имя: %s\nАрхитектура: ' "$PRETTY_NAME" "$VERSION_CODENAME"
dpkg --print-architecture
~~~

Ожидаемое кодовое имя:

~~~text
trixie
~~~

Эта инструкция рассчитана на Debian 13 Trixie. Если используется другой выпуск, не применяй команды установки без отдельной проверки доступности пакетов.

## 3. Установка утилит из официального архива Debian

Обнови индексы пакетов:

~~~bash
apt update
~~~

Установи основные утилиты:

~~~bash
apt install fastfetch cpufetch btop mangohud goverlay
~~~

Назначение пакетов:

| Пакет | Назначение |
|---|---|
| `fastfetch` | Вывод краткой информации об операционной системе и оборудовании |
| `cpufetch` | Отображение сведений о центральном процессоре |
| `btop` | Мониторинг процессора, оперативной памяти, накопителей, сети и процессов |
| `mangohud` | Оверлей производительности для Vulkan и OpenGL |
| `goverlay` | Графическая настройка MangoHud, vkBasalt и ReplaySorcery с предварительным просмотром |

Все перечисленные пакеты доступны в официальном архиве Debian 13 Trixie. Пакет GOverlay также зависит от MangoHud, поэтому APT установит его как необходимую зависимость; MangoHud указан в команде явно, чтобы состав основного набора был понятен.

### 3.1. Дополнительные сведения для NVIDIA

Согласно карточке пакета Debian, для получения данных о видеокартах NVIDIA в MangoHud требуется библиотека `libxnvctrl0`.

Если используется дискретная или интегрированная видеокарта NVIDIA, установи её отдельно:

~~~bash
apt install libxnvctrl0
~~~

Для видеокарт AMD и Intel этот дополнительный пакет не требуется.

## 4. Мониторинг в терминале

После установки выйди из root-сессии:

~~~bash
exit
~~~

Запускай перечисленные ниже утилиты из Konsole от обычного пользователя.

### 4.1. Fastfetch

Выводит краткую системную сводку:

~~~bash
fastfetch
~~~

### 4.2. CPUFetch

Показывает сведения о центральном процессоре:

~~~bash
cpufetch
~~~

### 4.3. btop

Запускает интерактивный монитор ресурсов:

~~~bash
btop
~~~

В btop можно наблюдать за загрузкой процессора, использованием оперативной памяти и накопителей, сетевой активностью и списком процессов. Для выхода из программы нажми `q`.

## 5. MangoHud: игровой оверлей Vulkan и OpenGL

MangoHud — настраиваемый экранный оверлей для приложений Vulkan и OpenGL. Он может отображать частоту кадров (FPS), время кадра (frametime), загрузку CPU и GPU, температуры и другие доступные показатели.

Набор доступных датчиков и показателей зависит от оборудования, драйвера и поддержки конкретного параметра.

### 5.1. Запуск игры через Steam

Для обычной установки Steam, не являющейся Flatpak-приложением:

1. Открой библиотеку Steam.
2. Выбери игру и открой её «Свойства».
3. В разделе «Общие» найди поле «Параметры запуска».
4. Добавь следующую строку:

~~~text
mangohud %command%
~~~

Steam будет запускать игру с MangoHud. Чтобы отключить оверлей для конкретной игры, удали эту строку из её параметров запуска.

### 5.2. Запуск других приложений

Для приложения Vulkan или OpenGL MangoHud можно вызвать через командную строку:

~~~bash
mangohud /путь/к/приложению
~~~

Вместо примера укажи реальную команду запуска приложения. Вариант с префиксом `mangohud` документирован upstream-проектом MangoHud для Vulkan и OpenGL.

## 6. GOverlay: графическая настройка игровых оверлеев

GOverlay предоставляет графический интерфейс для настройки Vulkan/OpenGL-оверлеев и предварительного просмотра их внешнего вида. В версии пакета Debian 13 поддерживаются:

- MangoHud;
- vkBasalt;
- ReplaySorcery.

GOverlay уже установлен командой из раздела 3. Запусти его через меню приложений KDE Plasma.

В GOverlay можно настраивать параметры MangoHud без ручного редактирования конфигурационного файла. Для самого отображения показателей по-прежнему используется MangoHud.

### 6.1. Установка актуальной версии от разработчика

Версия GOverlay в официальном архиве Debian 13 Trixie — **1.0-1**. Если нужна более новая версия, разработчик публикует собственные пакеты **.deb** для Debian/Ubuntu, а также AppImage на официальной странице Releases.

На дату проверки последняя стабильная upstream-версия — **GOverlay 2.0** (выпуск от 24 ноября 2026 года). Для целевой архитектуры amd64 опубликован пакет **goverlay-2.0-x86_64.deb**.

Это отдельный пакет от разработчика, а не пакет, собранный и сопровождаемый Debian. Он заменит установленную версию GOverlay с тем же именем пакета. Дополнительный APT-репозиторий при этом не подключается.

Проверь архитектуру:

~~~bash
dpkg --print-architecture
~~~

Для приведённого ниже файла ожидается:

~~~text
amd64
~~~

Открой root-сессию:

~~~bash
su -
~~~

Обнови индексы и установи средство загрузки:

~~~bash
apt update
apt install curl ca-certificates
~~~

Перейди в домашний каталог root и скачай официальный .deb из раздела Releases проекта:

~~~bash
cd /root
curl --fail --location --proto '=https' --tlsv1.2 \
    --output goverlay-2.0-x86_64.deb \
    https://github.com/benjamimgois/goverlay/releases/download/2.0/goverlay-2.0-x86_64.deb
~~~

Перед установкой проверь SHA-256 файла. Контрольная сумма ниже соответствует именно официальному файлу goverlay-2.0-x86_64.deb в GitHub Release 2.0:

~~~bash
sha256sum --check <<'EOF'
ffa59049496d143721ffbcf871725f5fe347f1e8c5af64a8c1df95ea8689c928  goverlay-2.0-x86_64.deb
EOF
~~~

Продолжай только при результате:

~~~text
goverlay-2.0-x86_64.deb: OK
~~~

Установи локальный пакет через APT:

~~~bash
apt install ./goverlay-2.0-x86_64.deb
~~~

APT обработает зависимости пакета с использованием настроенных источников Debian. В upstream-пакете указаны зависимости libqt6pas6, libc6 и libx11-6; libqt6pas6 доступен в Trixie из официального архива Debian.

Проверь установленную версию:

~~~bash
dpkg-query -W goverlay
~~~

Для этой сборки ожидается версия:

~~~text
goverlay    2.0
~~~

После проверки выйди из root-сессии:

~~~bash
exit
~~~

Запускай GOverlay из меню KDE Plasma от обычного пользователя.

**Обслуживание upstream-пакета:** этот .deb не добавляет репозиторий обновлений разработчика. Новые выпуски GOverlay не будут автоматически поступать через apt upgrade из Debian Stable. Для обновления повтори процедуру с новым файлом из [официального раздела Releases](https://github.com/benjamimgois/goverlay/releases/latest) и проверь опубликованную для него контрольную сумму. Не используй старую SHA-256 для другого выпуска или другого файла.

Если нужна сборка именно из Debian, оставь пакет goverlay из Trixie. Если нужна более свежая upstream-версия с интеграцией в систему, используй официальный .deb по этой процедуре. Не устанавливай одновременно несколько вариантов GOverlay (APT, upstream .deb и Flatpak), чтобы не путать разные копии приложения и их настройки.

### 6.2. Nightly-сборка: самая свежая разработческая версия

Помимо стабильных выпусков разработчик публикует отдельную предварительную сборку **GOverlay Nightly**. Она может содержать изменения, ещё не вошедшие в стабильный выпуск, поэтому возможны ошибки и регрессии. Для обычной рабочей системы предпочтительнее стабильный релиз из подраздела 6.1.

На дату проверки актуальная Nightly-сборка опубликована 9 декабря 2026 года. Для Debian amd64 в ней доступен файл **goverlay_3ad29ab53_amd64.deb**.

Если требуется проверить именно эту предварительную сборку, открой root-сессию:

~~~bash
su -
~~~

Убедись, что curl установлен, затем скачай текущий файл Nightly:

~~~bash
apt update
apt install curl ca-certificates
cd /root
curl --fail --location --proto '=https' --tlsv1.2 \
    --output goverlay_3ad29ab53_amd64.deb \
    https://github.com/benjamimgois/goverlay/releases/download/nightly/goverlay_3ad29ab53_amd64.deb
~~~

Проверь контрольную сумму именно этой сборки:

~~~bash
sha256sum --check <<'EOF'
fc4f048f154bb4eb9c852216e6e2d33cc03472c7ef1bfe41e1ba5fe92696494b  goverlay_3ad29ab53_amd64.deb
EOF
~~~

Продолжай только при результате:

~~~text
goverlay_3ad29ab53_amd64.deb: OK
~~~

Установи пакет:

~~~bash
apt install ./goverlay_3ad29ab53_amd64.deb
dpkg-query -W goverlay
~~~

После проверки выйди из root-сессии:

~~~bash
exit
~~~

Запускай приложение от обычного пользователя.

**Важно:** Nightly — предварительная, изменяемая сборка, а не стабильный выпуск. Имя файла и SHA-256 меняются по мере публикации новых сборок. Для следующего обновления открой [официальную страницу GOverlay Nightly](https://github.com/benjamimgois/goverlay/releases/tag/nightly), выбери актуальный .deb для amd64 и сверь опубликованную для него SHA-256. Не используй старую контрольную сумму для нового файла. Не применяй Nightly только ради номера версии на основной рабочей системе, если важнее предсказуемость и стабильность.


## 7. MangoJuice — альтернативный графический редактор MangoHud

MangoJuice — отдельное приложение для редактирования настроек MangoHud. Его upstream-проект прямо позиционирует программу как альтернативу GOverlay для настройки MangoHud.

В отличие от GOverlay, MangoJuice не является заменой самого MangoHud: оверлей должен быть установлен отдельно. В этой инструкции MangoHud уже установлен из APT.

MangoJuice распространяется через Flathub, а не как пакет Debian Trixie. Если Flathub уже подключён системно по второй странице руководства, открой root-сессию:

~~~bash
su -
~~~

Установи приложение в системную область Flatpak:

~~~bash
flatpak install --system flathub io.github.radiolamp.mangojuice
~~~

После установки выйди из root-сессии:

~~~bash
exit
~~~

Запускай MangoJuice через меню приложений KDE Plasma от обычного пользователя.

**Выбирай один из графических редакторов по предпочтениям.** GOverlay доступен непосредственно из официального архива Debian; MangoJuice устанавливается отдельно через Flathub. Установка обоих редакторов одновременно не обязательна.

## 8. Если Steam установлен как Flatpak

Описанный в разделе 5 параметр запуска рассчитан на обычную установку Steam. Для Flatpak-версии Steam MangoHud должен быть доступен внутри среды Flatpak.

Убедись, что Flathub подключён по второй странице руководства. Затем открой root-сессию:

~~~bash
su -
~~~

Установи слой MangoHud для Vulkan-приложений Flatpak:

~~~bash
flatpak install --system flathub org.freedesktop.Platform.VulkanLayer.MangoHud
~~~

Выйди из root-сессии:

~~~bash
exit
~~~

Выполни от обычного пользователя команду, указанную в официальной инструкции MangoHud для включения оверлея во всех играх Flatpak Steam:

~~~bash
flatpak override --user --env=MANGOHUD=1 com.valvesoftware.Steam
~~~

Эта настройка задаёт переменную окружения для Flatpak Steam и запускаемых им процессов. В документации MangoHud вариант с `MANGOHUD=1` обозначен как способ включения слоя Vulkan; не следует считать его универсальным способом включения OpenGL-оверлея во всех Flatpak-приложениях.

## 9. Поддержка 32-битных приложений на amd64

В некоторых случаях MangoHud требуется и для 32-битных приложений. Upstream-документация MangoHud отдельно указывает пакет `mangohud:i386` для Debian.

Сначала проверь, подключена ли дополнительная архитектура i386:

~~~bash
dpkg --print-foreign-architectures
~~~

Если в списке уже есть `i386`, повторно добавлять архитектуру не требуется. Если её нет, открой root-сессию:

~~~bash
su -
~~~

Добавь архитектуру и обнови индексы:

~~~bash
dpkg --add-architecture i386
apt update
~~~

Установи 32-битный пакет MangoHud:

~~~bash
apt install mangohud:i386
~~~

После завершения выйди из root-сессии:

~~~bash
exit
~~~

Не добавляй i386 без необходимости: этот шаг нужен только при наличии приложений, которым действительно требуется 32-битная версия библиотеки MangoHud. Debian 13 поддерживает i386 на amd64 как дополнительную архитектуру для запуска 32-битного программного обеспечения.

## 10. Проверка результата

Можно проверить, какие версии пакетов установлены и из каких источников APT предлагает их получать:

~~~bash
apt-cache policy fastfetch cpufetch btop mangohud goverlay
~~~

Проверь доступность основных команд:

~~~bash
command -v fastfetch cpufetch btop mangohud goverlay
~~~

После этого запусти Fastfetch, CPUFetch и btop, а для проверки MangoHud используй игру или приложение с поддержкой Vulkan/OpenGL.

Отсутствие отдельного показателя в оверлее не обязательно означает ошибку установки: доступность температур, частот, энергопотребления и других сенсоров зависит от конкретной модели оборудования, драйвера и реализации поддержки в MangoHud.

## 11. Критерии завершения

Настройка считается завершённой, если:

- Fastfetch, CPUFetch, btop и MangoHud установлены из официального архива Debian Trixie;
- GOverlay установлен либо из архива Debian, либо из официального upstream-релиза после проверки SHA-256;
- Fastfetch и CPUFetch выводят сведения о системе и процессоре;
- btop запускается и отображает системную нагрузку;
- MangoHud запускается с выбранной игрой или приложением;
- параметры MangoHud можно менять через GOverlay либо, при необходимости, MangoJuice;
- для Flatpak Steam установлен соответствующий Vulkan Layer и применена пользовательская настройка;
- 32-битный пакет устанавливается только при реальной необходимости.

Эта процедура не добавляет сторонние APT-репозитории, не устанавливает драйверы GPU и не меняет конфигурацию ядра или графического стека. Настройка драйверов AMD, Intel Arc и NVIDIA рассматривается на отдельных страницах руководства.

## 12. Официальная документация и источники

### Debian 13 Trixie

1. [Debian 13 Trixie — Release Information](https://www.debian.org/releases/trixie/) — сведения о выпуске и текущей точечной редакции Debian Stable.
2. [Debian Packages — fastfetch](https://packages.debian.org/trixie/fastfetch) — наличие и описание пакета Fastfetch.
3. [Debian Packages — cpufetch](https://packages.debian.org/trixie/cpufetch) — наличие и описание пакета CPUFetch.
4. [Debian Packages — btop](https://packages.debian.org/trixie/btop) — описание возможностей системного монитора btop.
5. [Debian Packages — mangohud](https://packages.debian.org/trixie/mangohud) — описание MangoHud и примечание о библиотеке `libxnvctrl0` для NVIDIA.
6. [Debian Packages — goverlay](https://packages.debian.org/trixie/goverlay) — описание поддерживаемых GOverlay оверлеев и зависимостей.
7. [Debian Packages — libxnvctrl0](https://packages.debian.org/trixie/libxnvctrl0) — библиотека NV-CONTROL для NVIDIA.
8. [Debian Wiki — Multiarch HOWTO](https://wiki.debian.org/Multiarch/HOWTO) — дополнительная архитектура i386 в amd64-системе.

### Upstream-проекты и Flatpak

9. [MangoHud — официальный репозиторий и README](https://github.com/flightlessmango/MangoHud) — установка в Debian, запуск Vulkan/OpenGL-приложений, параметр запуска Steam, Flatpak Vulkan Layer и поддержка i386.
10. [GOverlay — официальный репозиторий](https://github.com/benjamimgois/goverlay) — назначение и возможности графического конфигуратора.
11. [MangoJuice — официальный репозиторий](https://github.com/radiolamp/mangojuice) — назначение приложения и его позиционирование как альтернативы GOverlay.
12. [MangoJuice — Flathub](https://flathub.org/en/apps/io.github.radiolamp.mangojuice) — карточка приложения и его Flatpak ID.
13. [Flatpak Command Reference](https://docs.flatpak.org/en/latest/flatpak-command-reference.html) — параметры системной установки `--system` и пользовательского переопределения `--user`.
14. [GOverlay — официальный выпуск 2.0](https://github.com/benjamimgois/goverlay/releases/tag/2.0) — upstream-релиз от 24 ноября 2026 года и опубликованные сборки для amd64 и aarch64.
15. [GitHub API — метаданные последнего выпуска GOverlay](https://api.github.com/repos/benjamimgois/goverlay/releases/latest) — сведения о последней версии, имена файлов и SHA-256 опубликованных ресурсов.
16. [GOverlay — Debian package control](https://github.com/benjamimgois/goverlay/blob/3ad29ab53e98b083d9c4935cf82a78536c372919/packaging/deb/control) — зависимости официального upstream-пакета .deb.
17. [Debian Packages — libqt6pas6 in Trixie](https://packages.debian.org/trixie/libqt6pas6) — доступность зависимости libqt6pas6 в официальном архиве Debian.
18. [APT manual page for Debian Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — справочник интерфейса управления пакетами APT.
19. [GOverlay — официальный Nightly-релиз](https://github.com/benjamimgois/goverlay/releases/tag/nightly) — предварительные сборки и их контрольные суммы.

Debian, KDE Plasma, Flatpak, Flathub, MangoHud, GOverlay и MangoJuice являются самостоятельными проектами. Эта страница — материал Debian Personal Setup Guide, а не официальная документация этих проектов и не заявление об их одобрении.
