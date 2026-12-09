<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 05. Настройка и обновление графического стека AMD GPU в Debian 13 (Trixie)

**Проект:** Debian Personal Setup Guide  
**Основная редакция:** русская  
**Английский перевод:** [05. AMD GPU graphics stack on Debian 13 (Trixie)](05-KERNEL-MESA-BACKPORTS.en.md)  
**Целевая система:** Debian GNU/Linux 13 (Trixie), архитектура amd64, KDE Plasma  
**Текущая точечная редакция Debian Stable на дату проверки:** 13.8 (21 ноября 2026 года)  
**Дата проверки:** 2026-12-09  
**Лицензия:** GPL-3.0-only

> Эта страница описывает штатный графический стек AMD в Debian 13: драйвер ядра `amdgpu`, прошивки AMD, библиотеки Mesa, VA-API и Vulkan. Для выборочного получения более новых версий ядра, Mesa и AMD graphics firmware используется официальный Trixie Backports. Сторонние репозитории не требуются.

## 1. Назначение и границы применения

Задача — настроить и обслуживать графику AMD средствами Debian, сохраняя Debian 13 Trixie основой системы.

Рассматриваются следующие части графического стека:

- Linux kernel и встроенный драйвер ядра `amdgpu`;
- пакет `firmware-amd-graphics`;
- пользовательские графические компоненты Mesa;
- VA-API для аппаратного декодирования и других поддерживаемых операций обработки видео;
- Vulkan через драйверы Mesa, включая RADV;
- выборочное обновление этих компонентов через официальный Trixie Backports.

Инструкция рассчитана на Debian 13 amd64 и современные GPU AMD, которые поддерживаются драйвером ядра `amdgpu`. Документация Linux Kernel описывает поддержку семейств GCN, RDNA и CDNA. Для старых моделей AMD может использоваться другой драйвер, например `radeon`; поэтому фактический драйвер нужно проверить на конкретном оборудовании.

Все административные команды выполняются в Konsole из отдельной root-сессии, полученной через `su -`. Диагностические графические утилиты `vainfo` и `vulkaninfo` запускаются после выхода из root-сессии, от обычного пользователя KDE.

Страница не настраивает разгон, управление напряжением, прошивку VBIOS, ROCm и вычислительный стек. Она не устанавливает проприетарный пользовательский драйвер AMDGPU-PRO. Используются компоненты, поставляемые Debian и Mesa.

## 2. Из чего состоит графический стек AMD

| Уровень | Компонент Debian или проекта | Назначение |
|---|---|---|
| Драйвер ядра | `amdgpu` | Управляет поддерживаемой AMD GPU на уровне ядра Linux. Это модуль ядра, а не отдельный пользовательский пакет Mesa. |
| Ядро | `linux-image-amd64`, `linux-modules-amd64` | Метапакеты ядра и модулей для архитектуры amd64. |
| Прошивки | `firmware-amd-graphics` | Бинарные прошивки AMD/ATI graphics и NPU для устройств, поддерживаемых соответствующими драйверами. |
| Графические библиотеки | Mesa | Пользовательские реализации графических API и драйверов, используемые приложениями и графической средой. |
| VA-API | `mesa-va-drivers`, `mesa-libgallium` | Поддержка VA-API в соответствующих драйверах Mesa. Состав пакетов зависит от выпуска Mesa. |
| Vulkan | `mesa-vulkan-drivers` | Vulkan-драйверы проекта Mesa. Для поддерживаемых AMD GPU Mesa предоставляет драйвер RADV. |
| Диагностика VA-API | `vainfo` | Выводит информацию о доступном VA-API-драйвере и поддерживаемых профилях. |
| Диагностика Vulkan | `vulkan-tools` | Предоставляет утилиту `vulkaninfo` для просмотра доступной конфигурации Vulkan. |

Пакет `firmware-amd-graphics` собирается из исходного пакета `firmware-nonfree` и находится в компоненте `non-free-firmware`. Он содержит прошивки для AMD/ATI graphics и NPU, поддерживаемых драйверами `radeon`, `amdgpu`, `amdxdna` и `r128`. Это не пакет микрокода процессоров AMD и не универсальный пакет всех типов прошивок AMD.

Пакеты Mesa относятся к компоненту `main`. Для стандартного графического окружения Debian значительная часть Mesa обычно устанавливается как зависимость рабочего стола. Не нужно устанавливать все пакеты Mesa вручную только ради обновления.

## 3. Предварительные условия и проверка системы

Перед продолжением должны быть выполнены условия:

- завершена настройка официальных источников APT по первой странице руководства;
- система использует Debian 13 с кодовым именем `trixie`;
- в основном архиве доступен компонент `main`;
- для AMD graphics firmware доступен компонент `non-free-firmware`;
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

Проверь, не подключён ли уже Trixie Backports:

~~~bash
grep -Rni "trixie-backports" /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null || true
~~~

Если запись уже существует, не создавай дубликат. Проверь URI, suite, компоненты и путь `Signed-By`. Далее используется официальный архив Debian с компонентами `main` и `non-free-firmware`.

## 4. Подключение официального Trixie Backports

Если Trixie Backports ещё не подключён, создай отдельный файл deb822:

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

- `main` — ядро Linux, Mesa и другие свободные пакеты Debian;
- `non-free-firmware` — пакет `firmware-amd-graphics`;
- `trixie-backports` — Backports именно для Debian 13 Trixie;
- `Signed-By` — ключевой файл архива Debian, поставляемый пакетом `debian-archive-keyring`.

Индексы исходных пакетов `deb-src` для обычной установки и обновления бинарных пакетов не требуются.

Обнови локальные индексы:

~~~bash
apt update
~~~

Если команда завершается с ошибкой, сначала исправь источник или проблему проверки подписи. Не отключай проверку подлинности архива.

## 5. Выборочное повышение приоритета APT

По умолчанию пакеты Trixie Backports не предназначены для автоматического массового обновления стабильной системы. В типовой конфигурации без заданного целевого выпуска пакеты Backports получают приоритет 100, тогда как обычные версии Debian — 500.

В этой инструкции приоритет повышается только для выбранных компонентов. Это позволяет использовать более новые версии ядра, Mesa и AMD graphics firmware, не назначая весь Backports целевым выпуском системы.

Создай отдельный файл APT Preferences:

~~~bash
cat > /etc/apt/preferences.d/99-trixie-backports-amd-gpu.pref <<'EOF'
Explanation: Prefer Trixie Backports for the selected AMD graphics stack components.
Package: src:linux-signed-amd64:any src:linux:any src:mesa:any firmware-amd-graphics
Pin: release n=trixie-backports
Pin-Priority: 990
EOF
~~~

Установи стандартные права:

~~~bash
chmod 644 /etc/apt/preferences.d/99-trixie-backports-amd-gpu.pref
~~~

Назначение правила:

| Элемент | Назначение |
|---|---|
| `src:linux-signed-amd64:any` | Бинарные пакеты из исходного пакета `linux-signed-amd64`, включая amd64-метапакеты и подписанные образы ядра. |
| `src:linux:any` | Бинарные пакеты из исходного пакета `linux`, включая версионные пакеты модулей и заголовков ядра. |
| `src:mesa:any` | Все бинарные пакеты, собранные из исходного пакета Mesa, включая установленные графические библиотеки и драйверы. |
| `firmware-amd-graphics` | Только бинарный пакет прошивок AMD/ATI graphics и NPU. |
| `Pin: release n=trixie-backports` | Ограничивает правило версиями из Trixie Backports. |
| `Pin-Priority: 990` | Делает подходящие версии Backports предпочтительными кандидатами без автоматического разрешения понижения версии. |

Оба правила для ядра необходимы: метапакеты и подписанные образы amd64 собираются из `linux-signed-amd64`, а версионные пакеты модулей и заголовков — из `linux`. Названия исходных пакетов и назначение бинарных пакетов можно проверить в карточках Debian Packages.

Суффикс `:any` позволяет сопоставлять бинарные пакеты всех архитектур, в том числе 32-разрядные библиотеки Mesa на 64-разрядной системе.

Для прошивок намеренно указан только бинарный пакет `firmware-amd-graphics`. Не заменяй его на `src:firmware-nonfree:any`: такое правило повысило бы приоритет и для других прошивок, собранных из того же исходного пакета.

**Важное ограничение:** `src:mesa:any` затрагивает все установленные бинарные пакеты Mesa, а не только AMD-драйвер. Это относится и к системам, где Mesa используется несколькими графическими устройствами. Поэтому перед обновлением проверяй весь предлагаемый набор изменений.

Приоритеты могут отличаться от типовых, если в системе задан целевой выпуск APT или присутствуют другие правила Preferences. Окончательное решение APT проверяй через `apt-cache policy`.

## 6. Проверка кандидатов APT

Обнови индексы после создания правила:

~~~bash
apt update
~~~

Проверь доступные версии основных пакетов:

~~~bash
apt-cache policy \
    linux-image-amd64 \
    linux-modules-amd64 \
    linux-headers-amd64 \
    firmware-amd-graphics \
    mesa-va-drivers \
    mesa-libgallium \
    mesa-vulkan-drivers
~~~

Для выбранных пакетов версия из Trixie Backports должна иметь ожидаемый приоритет 990, если она присутствует в архиве и не переопределена более специфичным правилом. Проверь также строку `Candidate:`.

Если приоритеты или кандидаты отличаются от ожидаемых, не продолжай установку. Проверь:

~~~bash
cat /etc/apt/preferences.d/99-trixie-backports-amd-gpu.pref
apt-cache policy
~~~

Убедись, что в других файлах `/etc/apt/preferences` и `/etc/apt/preferences.d/` нет правил, изменяющих выбор версий.

## 7. Установка и обновление основных компонентов AMD

### 7.1. Ядро Linux

Проверь наличие метапакета:

~~~bash
dpkg-query -W linux-image-amd64
~~~

Если он отсутствует, установи:

~~~bash
apt install linux-image-amd64
~~~

Метапакет `linux-image-amd64` позволяет APT отслеживать последующие выпуски ядра для amd64. Он зависит от соответствующих пакетов образа и модулей. Не нужно вручную устанавливать отдельный версионный пакет ядра, если используется этот метапакет.

### 7.2. AMD graphics firmware

Проверь наличие пакета:

~~~bash
dpkg-query -W firmware-amd-graphics
~~~

Если пакет отсутствует, установи:

~~~bash
apt install firmware-amd-graphics
~~~

Пакет доступен в компоненте `non-free-firmware`. При действующем правиле Preferences APT должен предпочесть подходящую версию из Trixie Backports.

### 7.3. Заголовки ядра

Заголовки не обязательны для обычной работы встроенного драйвера `amdgpu`. Они могут потребоваться для сборки внешних модулей ядра, например при использовании DKMS.

Если такие модули нужны, установи метапакет:

~~~bash
apt install linux-headers-amd64
~~~

### 7.4. Mesa и Vulkan

В обычной установке KDE необходимые компоненты Mesa, как правило, уже установлены. Для проверки доступности пакетов используй:

~~~bash
apt-cache policy mesa-va-drivers mesa-libgallium mesa-vulkan-drivers
~~~

Если необходимые пакеты отсутствуют, установи драйверы из настроенного набора архивов:

~~~bash
apt install mesa-va-drivers mesa-vulkan-drivers
~~~

Для последующей диагностики Vulkan установи инструменты, пока root-сессия ещё открыта:

~~~bash
apt install vulkan-tools
~~~

Правило `src:mesa:any` распространяется на бинарные пакеты Mesa, поэтому APT может выбрать соответствующие версии из Trixie Backports.

Не устанавливай весь набор Mesa вручную и не фиксируй отдельные номера версий: состав бинарных пакетов меняется между обновлениями Mesa. Перед подтверждением установки прочитай полный список устанавливаемых, обновляемых и удаляемых пакетов.

## 8. Проверка драйвера ядра AMD

Для просмотра PCI-устройств используется утилита `lspci` из пакета `pciutils`. Если она отсутствует, установи пакет:

~~~bash
apt install pciutils
~~~

Посмотри обнаруженные AMD PCI-устройства и используемый драйвер:

~~~bash
lspci -nnk -d 1002:
~~~

Для поддерживаемой GPU AMD ожидается строка:

~~~text
Kernel driver in use: amdgpu
~~~

Строка `Kernel modules: amdgpu` указывает на доступный модуль, но сама по себе не подтверждает, что он уже обслуживает устройство. Для этого важна именно строка `Kernel driver in use`.

Если драйвер не привязан к GPU или в выводе ядра есть ошибки загрузки прошивок, посмотри сообщения ядра:

~~~bash
dmesg | grep -iE 'amdgpu|firmware'
~~~

Не добавляй параметры ядра для принудительного переключения между `amdgpu` и `radeon` без подтверждения, что они необходимы конкретной модели GPU. Для старых поколений AMD выбор драйвера и параметры могут отличаться.

Проверь версию запущенного ядра:

~~~bash
uname -r
~~~

## 9. Расширенная поддержка VA-API

VA-API — интерфейс аппаратного ускорения обработки видео в Linux. Доступные операции и профили зависят от модели GPU, поколения аппаратного видеоблока, ядра, прошивок, версии Mesa и используемого приложения.

Для Mesa в Debian Trixie используется пакет:

~~~bash
apt install mesa-va-drivers
~~~

Для диагностики установи пакет с утилитой `vainfo`:

~~~bash
apt install vainfo
~~~

Названия важно не путать:

- `vainfo` — бинарный пакет Debian, устанавливающий команду `vainfo`;
- `libva-utils` — исходный пакет, из которого собирается `vainfo`.

### Особенность Trixie Backports

В обычном архиве Debian 13 пакет `mesa-va-drivers` содержит поддержку VA-API для соответствующих драйверов Gallium и зависит от `mesa-libgallium`.

В Trixie Backports пакет `mesa-va-drivers` является переходным: он обеспечивает переход старых установок на `mesa-libgallium`. В актуальной ветке Backports именно `mesa-libgallium` предоставляет общую инфраструктуру Mesa для драйверов. APT должен разрешить эту зависимость автоматически. Не пытайся вручную переносить имена пакетов из другого дистрибутива или устанавливать отдельные пакеты Mesa наугад.

После установки выйди из root-сессии:

~~~bash
exit
~~~

Затем, в обычной пользовательской сессии KDE, выполни:

~~~bash
vainfo
~~~

Утилита выводит обнаруженный VA-API-драйвер и поддерживаемые профили и точки входа. В выводе могут присутствовать профили декодирования и, если оборудование и драйвер это поддерживают, кодирования.

Успешный вывод `vainfo` подтверждает, что VA-API доступен через выбранный драйвер. Он сам по себе не гарантирует, что каждое приложение использует аппаратное ускорение или поддерживает все кодеки. Проверяй также настройки аппаратного ускорения в конкретном приложении.

## 10. Проверка Vulkan

Пакет `mesa-vulkan-drivers` устанавливает драйверы Vulkan Mesa, а пакет `vulkan-tools` предоставляет команду `vulkaninfo`. Оба пакета должны быть установлены в root-сессии на этапе 7.4, до выполнения команды `exit` в разделе VA-API.

Запусти `vulkaninfo` от обычного пользователя, не из root-сессии:

~~~bash
vulkaninfo --summary
~~~

RADV — пользовательский Vulkan-драйвер проекта Mesa для поддерживаемых GPU AMD архитектур GCN и RDNA. В списке устройств проверь, что отображается ожидаемая AMD GPU и доступный Vulkan-драйвер.

Наличие `vulkaninfo` и обнаружение устройства подтверждают работоспособность базовой конфигурации Vulkan, но не заменяют тестирование конкретной игры или приложения.

## 11. Управление AMD GPU с помощью CoreCtrl

CoreCtrl — графическая программа для управления аппаратными параметрами компьютера и создания профилей приложений. В Debian 13 Trixie пакет `corectrl` доступен непосредственно из официального стабильного архива Debian; сторонние репозитории и Trixie Backports для его установки не требуются.

### 11.1. Установка из Debian Stable

Открой Konsole и получи root-сессию:

~~~bash
su -
~~~

Обнови индексы и установи пакет:

~~~bash
apt update
apt install corectrl
~~~

Перед подтверждением проверь предлагаемые зависимости и изменения. Проверить доступную версию можно командой:

~~~bash
apt-cache policy corectrl
~~~

### 11.2. Разрешение запуска привилегированного помощника CoreCtrl

CoreCtrl использует вспомогательный процесс с правами root. По умолчанию polkit может запросить пароль пользователя при запуске помощника. Проект CoreCtrl документирует возможность создать правило polkit, разрешающее запуск помощника активному локальному пользователю из указанной группы.

Чтобы не выдавать это разрешение всем администраторам системы, создай отдельную системную группу `corectrl` и добавь в неё только нужную учётную запись.

В root-сессии укажи имя обычного пользователя, под которым запускается KDE (замени значение примера на своё):

~~~bash
addgroup --system corectrl
adduser ИМЯ_ПОЛЬЗОВАТЕЛЯ corectrl
~~~

Создай правило polkit:

~~~bash
cat > /etc/polkit-1/rules.d/90-corectrl.rules <<'EOF'
polkit.addRule(function(action, subject) {
    if ((action.id == "org.corectrl.helper.init" ||
         action.id == "org.corectrl.helperkiller.init") &&
        subject.local == true &&
        subject.active == true &&
        subject.isInGroup("corectrl")) {
        return polkit.Result.YES;
    }
});
EOF
~~~

Установи права файла:

~~~bash
chmod 644 /etc/polkit-1/rules.d/90-corectrl.rules
~~~

Выйди из root-сессии:

~~~bash
exit
~~~

Полностью заверши пользовательский сеанс KDE и войди снова, чтобы новая дополнительная группа появилась в группах текущей сессии. Проверить членство можно командой:

~~~bash
id
~~~

В выводе должна присутствовать группа `corectrl`.

**Замечание по безопасности:** это правило даёт участникам группы разрешение запускать привилегированный помощник CoreCtrl без повторного ввода пароля при выполнении указанных условий. Не добавляй в группу посторонние учётные записи. Если такое постоянное разрешение не требуется, не создавай правило: используй штатный запрос polkit.

### 11.3. Дополнительные возможности AMDGPU через ppfeaturemask

Этот параметр не требуется для установки или обычной работы CoreCtrl. Согласно документации ядра, `amdgpu.ppfeaturemask` переопределяет маску доступных функций управления питанием GPU; значение по умолчанию использует текущий набор стабильных функций.

В документации CoreCtrl описан параметр `amdgpu.ppfeaturemask=0xffffffff` для доступа к дополнительным настройкам AMD GPU. Это расширяет маску, а не является универсальной рекомендацией для любого GPU. Применяй его только если конкретные элементы управления CoreCtrl недоступны, ты понимаешь последствия изменения и готов проверить стабильность системы. Не включай параметр автоматически в базовую установку.

Ниже приведён способ для системы, использующей GRUB 2, с применением штатных средств Debian.

В root-сессии открой конфигурацию GRUB:

~~~bash
editor /etc/default/grub
~~~

Найди строку `GRUB_CMDLINE_LINUX_DEFAULT` и добавь параметр внутрь существующих кавычек, не удаляя остальные параметры. Например:

~~~bash
GRUB_CMDLINE_LINUX_DEFAULT="quiet amdgpu.ppfeaturemask=0xffffffff"
~~~

Не создавай вторую строку `GRUB_CMDLINE_LINUX_DEFAULT`, если она уже существует.

**Примечание о команде `cat`:** не используй `cat >> /etc/default/grub` для добавления этого параметра. Такая команда допишет новую строку в конец файла и может создать повторное определение переменной. Команда `cat > /etc/default/grub` полностью перезапишет файл, поэтому её нельзя применять с одним лишь фрагментом выше: остальные настройки GRUB будут потеряны. `cat /etc/default/grub` можно использовать для просмотра содержимого.

Если нужно изменить существующую стандартную однострочную запись без интерактивного редактора, можно использовать `sed`. Сначала сделай резервную копию, затем выполни в root-сессии:

~~~bash
cp -a /etc/default/grub /etc/default/grub.bak

sed -i '/^GRUB_CMDLINE_LINUX_DEFAULT="/{
    /amdgpu\.ppfeaturemask=/! s/"$/ amdgpu.ppfeaturemask=0xffffffff"/
}' /etc/default/grub
~~~

Проверь изменённую строку:

~~~bash
grep -n '^GRUB_CMDLINE_LINUX_DEFAULT=' /etc/default/grub
~~~

Этот вариант рассчитан на стандартную однострочную запись с двойными кавычками. Если строка имеет другой формат, отредактируй файл вручную, сохранив все существующие параметры. Не запускай команду повторно до проверки результата.

Сохрани файл и пересоздай конфигурацию GRUB штатной для Debian командой:

~~~bash
update-grub
~~~

Перезагрузи систему:

~~~bash
reboot
~~~

После входа в KDE проверь, что параметр передан ядру:

~~~bash
grep -o 'amdgpu.ppfeaturemask=[^ ]*' /proc/cmdline
~~~

Ожидаемый фрагмент вывода:

~~~text
amdgpu.ppfeaturemask=0xffffffff
~~~

Если строка не появилась, не пытайся добавлять параметр повторно в несколько мест: проверь, что система действительно загружается через GRUB, что изменена активная строка в `/etc/default/grub` и что `update-grub` завершился без ошибок.

Для отмены настройки удали только `amdgpu.ppfeaturemask=0xffffffff` из `GRUB_CMDLINE_LINUX_DEFAULT`, снова выполни `update-grub` и перезагрузи компьютер.

### 11.4. Автозапуск CoreCtrl в KDE Plasma

Автозапуск пользовательских приложений в KDE Plasma использует каталог XDG Autostart. Для текущего пользователя файл размещается в `~/.config/autostart/`. Создавать его нужно от обычного пользователя KDE, не из root-сессии.

Выйди из root-сессии, если она ещё открыта, и выполни в обычной Konsole:

~~~bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/org.corectrl.CoreCtrl.desktop <<'EOF'
[Desktop Entry]
Name=CoreCtrl
Exec=corectrl --minimize-systray
TryExec=corectrl
Icon=corectrl
Terminal=false
Type=Application
StartupNotify=true
EOF
~~~

Параметр `--minimize-systray` запускает CoreCtrl свёрнутым в системный лоток, если он доступен, либо свёрнутым в панель задач. Для обычного запуска с открытым окном замени строку `Exec` на:

~~~ini
Exec=corectrl
~~~

Файл `.desktop` в каталоге автозапуска не нужно делать исполняемым с помощью `chmod +x`: это запись запуска приложения, обрабатываемая средой рабочего стола. Параметр `X-GNOME-Autostart-enabled` не нужен для стандартного XDG Autostart и здесь не используется.

При следующем входе в KDE Plasma CoreCtrl должен запускаться автоматически. Если приложение уже было добавлено через «Параметры системы → Автозапуск», проверь, чтобы не осталось второй записи, запускающей CoreCtrl повторно.

## 12. Обычное обновление системы

Команды установки и обновления пакетов требуют root-прав. Поскольку диагностические команды VA-API и Vulkan в предыдущих разделах выполнялись от обычного пользователя, открой Konsole и снова получи root-сессию:

~~~bash
su -
~~~

После настройки источника Backports и APT Preferences обновляй индексы и выполняй штатное обновление:

~~~bash
apt update
apt upgrade
~~~

При выбранной политике APT более новые версии установленных пакетов ядра, Mesa и AMD graphics firmware могут обновляться из Trixie Backports без указания `-t trixie-backports` в каждой команде.

`apt upgrade` не удаляет установленные пакеты. Если некоторые пакеты остаются без обновления, сначала выясни причину и выполни только симуляцию полного обновления:

~~~bash
apt -s full-upgrade
~~~

Проверь каждое предполагаемое удаление, замену пакета и изменение зависимостей. Если план понятен и приемлем, полное обновление можно выполнить отдельно:

~~~bash
apt full-upgrade
~~~

`full-upgrade` может удалять установленные пакеты, поэтому не используй его без просмотра предлагаемого плана.

После обновления ядра перезагрузи систему, чтобы запустить новую версию ядра. После обновления Mesa перезапусти графические приложения или пользовательскую графическую сессию, чтобы они загрузили обновлённые библиотеки.

## 13. Ограничения и критерии завершения

Учитывай следующие ограничения:

- Backports не проходит такой же объём тестирования, как стабильный архив Debian; совместная установка всех пакетов Backports не тестируется, сопровождение ведётся на условиях best effort.
- Правило `src:mesa:any` повышает приоритет для всех бинарных пакетов Mesa, а не только AMD-специфичных компонентов.
- `firmware-amd-graphics`, драйвер ядра `amdgpu` и библиотеки Mesa — связанные, но самостоятельные части графического стека.
- Наличие пакета прошивок не гарантирует поддержку любой модели GPU или любой функции аппаратного блока.
- VA-API-профили и Vulkan-возможности зависят от оборудования и версии программного стека.
- Отключение Backports в источниках не возвращает автоматически установленные версии пакетов к версиям основного архива Trixie.
- Не добавляй глобальное правило `Package: *` для Backports и не назначай Trixie Backports целевым выпуском всей системы ради обновления GPU.

Настройка считается выполненной, когда:

- подтверждены Debian 13 Trixie и архитектура amd64;
- официальные источники APT включают `main` и `non-free-firmware`;
- Trixie Backports подключён без дублирующих записей;
- правило Preferences ограничено ядром, Mesa и конкретным бинарным пакетом AMD firmware;
- `apt-cache policy` показывает ожидаемые кандидаты и приоритеты;
- пакет `firmware-amd-graphics` установлен, если он требуется для GPU;
- `lspci -nnk` показывает ожидаемый драйвер ядра для поддерживаемой GPU AMD;
- `vainfo` обнаруживает VA-API-драйвер и показывает поддерживаемые профили, если аппаратное ускорение доступно для данной модели;
- `vulkaninfo --summary` обнаруживает ожидаемое Vulkan-устройство, если Vulkan используется;
- после обновления и перезагрузки система загружается с ожидаемым ядром.

## 14. Официальные источники

На дату проверки актуальный стабильный выпуск Debian — Debian 13 Trixie, точечная редакция 13.8. Точечные обновления не меняют кодовое имя выпуска и применяются через актуальные официальные зеркала Debian.

1. [Debian Wiki — GraphicsCard](https://wiki.debian.org/GraphicsCard) — обзор графических драйверов AMD в Debian: Mesa, драйвер ядра и пакет прошивок.
2. [Linux Kernel Documentation — drm/amdgpu](https://docs.kernel.org/gpu/amdgpu/index.html) — официальная документация драйвера ядра AMDGPU и поддерживаемых архитектур GPU.
3. [Debian Packages — firmware-amd-graphics, Trixie](https://packages.debian.org/trixie/firmware-amd-graphics) — назначение пакета, его исходный пакет и компонент архива.
4. [Debian Packages — firmware-amd-graphics, Trixie Backports](https://packages.debian.org/trixie-backports/firmware-amd-graphics) — версия пакета прошивок в Backports.
5. [Debian Packages — linux-image-amd64, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/linux-image-amd64), [linux-modules-amd64](https://packages.debian.org/trixie-backports/amd64/linux-modules-amd64), [linux-headers-amd64](https://packages.debian.org/trixie-backports/amd64/linux-headers-amd64) — назначение метапакетов ядра и их исходный пакет.
6. [Debian Packages — mesa-va-drivers, Trixie](https://packages.debian.org/trixie/amd64/mesa-va-drivers) — VA-API-поддержка Mesa в стабильном архиве.
7. [Debian Packages — mesa-va-drivers, Trixie Backports](https://packages.debian.org/trixie-backports/mesa-va-drivers) и [mesa-libgallium, Trixie Backports](https://packages.debian.org/trixie-backports/amd64/mesa-libgallium) — переход пакета VA-API на общую инфраструктуру Mesa.
8. [Debian Wiki — HardwareVideoAcceleration](https://wiki.debian.org/HardwareVideoAcceleration) — сведения о VA-API и аппаратном ускорении видео в Debian.
9. [Debian Packages — vainfo](https://packages.debian.org/trixie/vainfo) — назначение диагностической программы `vainfo`.
10. [Debian Packages — mesa-vulkan-drivers](https://packages.debian.org/trixie/mesa-vulkan-drivers) — пакет Vulkan-драйверов Mesa.
11. [Mesa Documentation — RADV](https://docs.mesa3d.org/drivers/radv.html) — пользовательский Vulkan-драйвер Mesa для GPU AMD GCN/RDNA.
12. [Debian Packages — vulkan-tools](https://packages.debian.org/trixie/vulkan-tools) — пакет с утилитой `vulkaninfo`.
13. [Debian Backports — Instructions](https://backports.debian.org/Instructions/) — назначение Backports, стандартные приоритеты, порядок установки и ограничения.
14. [APT preferences(5), Trixie](https://manpages.debian.org/trixie/apt/apt_preferences.5.en.html) — приоритеты APT, сопоставление бинарных пакетов по исходному пакету через `src:` и суффикс `:any`.
15. [APT sources.list(5), Trixie](https://manpages.debian.org/trixie/apt/sources.list.5.en.html) — формат deb822 и поля источников APT.
16. [APT(8), Trixie](https://manpages.debian.org/trixie/apt/apt.8.en.html) — поведение команд `apt upgrade` и `apt full-upgrade`.
17. [Debian Releases](https://www.debian.org/releases/) — подтверждение, что Debian 13 Trixie является текущим стабильным выпуском.
18. [Updated Debian 13: 13.8 released](https://www.debian.org/News/2026/20261121) — объявление Debian Project о выпуске точечного обновления Debian 13.8 от 21 ноября 2026 года.

19. [Debian Packages — corectrl, Trixie Stable](https://packages.debian.org/trixie/amd64/corectrl) — наличие CoreCtrl в официальном стабильном архиве Debian и зависимости пакета.
20. [CoreCtrl — Setup](https://gitlab.com/corectrl/corectrl/-/wikis/Setup) — upstream-инструкция по polkit helper и параметру `amdgpu.ppfeaturemask`.
21. [Linux Kernel Documentation — AMDGPU Module Parameters](https://docs.kernel.org/gpu/amdgpu/module-parameters.html) — назначение параметра `ppfeaturemask` и значение по умолчанию.
22. [update-grub(8), Debian Trixie](https://manpages.debian.org/trixie/grub2-common/update-grub.8.en.html) — назначение Debian-команды `update-grub`.
23. [XDG Autostart Specification](https://specifications.freedesktop.org/autostart/latest/) — каталог пользовательского автозапуска и обработка файлов `.desktop`.
24. [Desktop Entry Specification](https://specifications.freedesktop.org/desktop-entry/latest/) — формат файла записи рабочего стола и ключи запуска приложения.

Версии пакетов в Debian и Backports меняются. Перед установкой ориентируйся на локальный вывод `apt-cache policy` после успешного `apt update`, а не на номера версий из примеров или сторонних инструкций.

---

Debian, Linux Kernel и Mesa — самостоятельные проекты. Эта страница является материалом Debian Personal Setup Guide и не является официальной документацией или заявлением об одобрении со стороны этих проектов.
