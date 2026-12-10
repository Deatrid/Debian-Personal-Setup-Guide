<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# 08. Установка и выбор версий OpenJDK в Debian 13 (Trixie)

**Проект:** Debian Personal Setup Guide  
**Основная редакция:** русская  
**Английский перевод:** [08. Installing and selecting OpenJDK versions on Debian 13 (Trixie)](08-OPENJDK.en.md)  
**Целевая система:** Debian GNU/Linux 13 (Trixie), архитектура amd64, KDE Plasma  
**Текущая точечная редакция Debian Stable на дату проверки:** 13.8 (21 ноября 2026 года)  
**Дата проверки:** 2026-12-10  
**Лицензия:** GPL-3.0-only

> Эта страница описывает установку нескольких версий OpenJDK из официальных архивов Debian 13 Trixie и переключение между ними. В текущем Stable доступны OpenJDK 21 и OpenJDK 25; пакет `default-jdk` соответствует OpenJDK 21. Старые версии и сборки Debian Testing рассматриваются отдельно: подключать репозитории других выпусков к Trixie не требуется и не рекомендуется.

## 1. Назначение и границы применения

Задача — установить и обслуживать Java Development Kit (JDK) средствами Debian, сохраняя Debian 13 Trixie основой системы.

Инструкция охватывает:

- проверку доступных версий OpenJDK в настроенных источниках APT;
- установку стандартного OpenJDK 21;
- дополнительную установку OpenJDK 25 из официального архива безопасности Debian;
- одновременное наличие нескольких JDK;
- переключение среды выполнения Java и компилятора;
- проверку выбранной версии.

Все административные команды выполняются в Konsole из отдельной root-сессии, полученной через `su -`.

Страница предназначена для Debian 13 Trixie. Не подключай к Trixie архивы Bookworm, Bullseye, Forky, Sid или сторонние репозитории ради установки другой версии Java. Наличие одноимённого пакета в другом выпуске Debian не означает, что его зависимости совместимы с Trixie.

## 2. Доступные версии OpenJDK в Debian 13

На дату проверки каталог Debian Packages для Trixie содержит следующие полноценные пакеты JDK:

| Версия | Пакет Debian | Статус в Trixie |
|---|---|---|
| OpenJDK 8 | `openjdk-8-jdk` | Не опубликован в Trixie; доступен в Sid (Unstable) |
| OpenJDK 11 | `openjdk-11-jdk` | Не опубликован в Trixie; доступен в Bullseye и Sid |
| OpenJDK 17 | `openjdk-17-jdk` | Не опубликован в Trixie; доступен в Bookworm и Sid |
| OpenJDK 21 | `openjdk-21-jdk` | Доступен; стандартная версия JDK |
| OpenJDK 25 | `openjdk-25-jdk` | Доступен в официальном архиве безопасности |

Пакет `default-jdk` в Trixie зависит от `openjdk-21-jdk`. Следовательно, установка `default-jdk` выбирает стандартный для этого выпуска JDK 21, а не последнюю доступную основную версию OpenJDK.

OpenJDK 25 также входит в официальный каталог Trixie. Карточка пакета указывает источник `security`, поэтому для его установки достаточно правильно настроенных штатных источников Stable и Trixie Security. Добавлять Backports или Debian Testing ради OpenJDK 25 не нужно.

В других ветках и выпусках Debian доступны и дополнительные поколения: `openjdk-8-jdk`, `openjdk-11-jdk` и `openjdk-17-jdk` опубликованы в Sid (Unstable); OpenJDK 17 также есть в Bookworm, а OpenJDK 11 — в Bullseye. Эти сведения показывают наличие пакетов в экосистеме Debian, но не означают, что их можно безопасно установить в Trixie. Не добавляй Sid, Bookworm или Bullseye к источникам рабочей Stable-системы ради отдельного JDK: это может привести к обновлению библиотек и других зависимостей из другой ветки.

## 3. Предварительные условия и проверка системы

Перед продолжением должны быть выполнены условия:

- установлена Debian 13 Trixie;
- официальные источники APT настроены по первой странице руководства;
- источник `trixie-security` включён;
- APT не сообщает об ошибках обновления индексов;
- нет неизвестных правил APT Preferences, меняющих выбор версий.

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

Ожидаемое кодовое имя:

~~~text
trixie
~~~

Если используется другой выпуск Debian, не применяй команды установки из этой страницы без отдельной проверки.

Обнови индексы пакетов:

~~~bash
apt update
~~~

## 4. Проверка доступных пакетов

Покажи доступные в текущей конфигурации APT пакеты JDK OpenJDK:

~~~bash
apt-cache search --names-only '^openjdk-[0-9]+-jdk$'
~~~

Проверь кандидатов для запрошенных версий:

~~~bash
apt-cache policy \
    openjdk-8-jdk \
    openjdk-11-jdk \
    openjdk-17-jdk \
    openjdk-21-jdk \
    openjdk-25-jdk \
    default-jdk
~~~

В выводе `apt-cache policy` смотри на строки:

- `Installed` — установленная версия, если пакет уже установлен;
- `Candidate` — версия, которую APT выберет при обычной установке;
- таблицу версий — доступные версии и источники, из которых они получены.

Если для пакета указано `Candidate: (none)`, текущие подключённые источники APT не предоставляют подходящую версию. Не пытайся устранить это подключением репозитория другого выпуска Debian.

Для просмотра зависимости стандартного метапакета:

~~~bash
apt-cache depends default-jdk
~~~

В Trixie среди зависимостей должен присутствовать `openjdk-21-jdk`.

## 5. Установка OpenJDK

### 5.1. Стандартный JDK Debian 13 — OpenJDK 21

Для установки стандартного метапакета:

~~~bash
apt install default-jdk
~~~

Либо установи версию явно:

~~~bash
apt install openjdk-21-jdk
~~~

Пакет JDK включает среду выполнения Java и компилятор `javac`. Отдельный пакет с суффиксом `-devel` не требуется: пакет `openjdk-21-jdk` уже включает компилятор `javac`.

### 5.2. Дополнительный OpenJDK 25

Установи JDK 25 из официального архива Debian:

~~~bash
apt install openjdk-25-jdk
~~~

Пакет доступен в Trixie через официальный архив безопасности. Не используй `java-latest-openjdk` или `java-25-openjdk-devel`: это не имена пакетов Debian.

### 5.3. Установка обеих версий одновременно

Для совместного использования OpenJDK 21 и 25:

~~~bash
apt install openjdk-21-jdk openjdk-25-jdk
~~~

Обе версии могут быть установлены одновременно. Установка дополнительного JDK не требует удаления уже установленной версии. Активную версию команд `java` и `javac` можно выбирать отдельно от факта наличия других JDK в системе.

### 5.4. Только среда выполнения

Если компиляция Java-программ не требуется, можно установить только JRE. Например:

~~~bash
apt install openjdk-25-jre
~~~

Для стандартной среды выполнения Debian предусмотрен метапакет:

~~~bash
apt install default-jre
~~~

## 6. Переключение между установленными JDK

### 6.1. Просмотр установленных Java-сред

Команда `update-java-alternatives` позволяет увидеть зарегистрированные установки JRE/JDK:

~~~bash
update-java-alternatives --list
~~~

Утилита относится к пакету `java-common`. Если команда отсутствует, установи пакет:

~~~bash
apt install java-common
~~~

В выводе `--list` найди имя нужной установки в первом столбце. Используй именно значение, полученное на своей системе: оно зависит от фактически установленных версий.

### 6.2. Переключение всей среды JDK

Для выбора нужного JDK:

~~~bash
update-java-alternatives --set NAME_FROM_FIRST_COLUMN
~~~

Перед выполнением замени `NAME_FROM_FIRST_COLUMN` точным именем из первого столбца вывода `update-java-alternatives --list`. Не вводи плейсхолдер буквально.

Эта команда переключает все зарегистрированные альтернативы выбранной среды Java, включая связанные инструменты JDK. Такой способ предпочтителен, когда требуется согласованно сменить среду выполнения и компилятор.

Для возврата к автоматическому выбору:

~~~bash
update-java-alternatives --auto
~~~

### 6.3. Переключение отдельных команд через update-alternatives

Debian также позволяет выбирать альтернативу отдельно для каждой команды:

~~~bash
update-alternatives --config java
~~~

Для компилятора:

~~~bash
update-alternatives --config javac
~~~

Выбери номер нужной установки из интерактивного списка. Эти команды управляют разными группами альтернатив: выбор `java` сам по себе не гарантирует, что `javac` будет переключён на соответствующий JDK. После ручного выбора проверь обе команды. Для согласованного переключения всего комплекта предпочитай `update-java-alternatives --set`.

## 7. Проверка выбранной версии

Проверь среду выполнения:

~~~bash
java -version
~~~

Проверь компилятор:

~~~bash
javac -version
~~~

При необходимости проверь, на какие реальные файлы указывают команды:

~~~bash
readlink -f "$(command -v java)"
readlink -f "$(command -v javac)"
~~~

Версии `java` и `javac` должны соответствовать выбранной установке JDK. Если одна из команд отсутствует, проверь, установлен ли именно пакет JDK, а не только JRE.

## 8. OpenJDK 8, 11 и 17: ограничения Trixie

В Debian 13 Trixie официальные пакеты `openjdk-8-jdk`, `openjdk-11-jdk` и `openjdk-17-jdk` не опубликованы. В то же время Debian публикует эти JDK в Sid (Unstable), а OpenJDK 17 и 11 также присутствуют в более ранних выпусках Bookworm и Bullseye соответственно.

Не добавляй Bookworm или Bullseye в APT-источники Trixie ради этих пакетов. Смешивание выпусков может привести к выбору несовместимых библиотек и обновлению других системных компонентов. `apt -t bookworm install ...` или аналогичная команда не превращает пакет предыдущего выпуска в пакет, собранный для Trixie.

Если старый JDK нужен для проверки совместимости программ, используй отдельную тестовую среду с соответствующим выпуском Debian. OpenJDK 8 можно найти в Sid (Unstable), но Sid является разрабатываемой веткой, а не источником выборочных пакетов для Trixie Stable. Для проверки совместимости старых приложений используй отдельную виртуальную машину с подходящим выпуском Debian или отдельную тестовую установку Sid. Не подключай Sid к рабочей системе Trixie.

## 9. Debian Testing и тестовые сборки OpenJDK

Debian Testing — это отдельная разрабатываемая ветка следующего выпуска Debian, а не дополнительный репозиторий с одной тестовой версией Java для Stable.

На дату проверки текущая Testing-ветка называется Forky. Для архитектуры amd64 официальная карточка `openjdk-25-jdk` показывает версию `25.0.5+8-1`. Это пакет из Testing, отличный от обновлённой версии OpenJDK 25 в Trixie Stable Security. В Testing могут одновременно встречаться сборки для других архитектур с отличающимися версиями; ориентируйся на архитектуру своей системы.

Не добавляй `testing` или `forky` к источникам установленной Trixie только ради проверки JDK. Если требуется тестировать пакет из Testing, делай это в отдельной виртуальной машине или другой изолированной установке Debian Testing. Не используй Testing как источник для обычной установки на рабочую Stable-систему.

## 10. Обычное обновление OpenJDK

Обновления установленных JDK поступают через обычный механизм обновления пакетов Debian. Для проверки и установки доступных обновлений:

~~~bash
apt update
apt upgrade
~~~

Периодически проверяй кандидатов:

~~~bash
apt-cache policy openjdk-21-jdk openjdk-25-jdk
~~~

Не фиксируй номера пакетов Debian в командах установки: используй имена пакетов, а выбранную версию проверяй через `apt-cache policy`.

## 11. Ограничения и критерии завершения

Настройка считается завершённой, если:

- APT видит пакеты JDK, опубликованные для Trixie;
- нужные JDK установлены из официальных источников Debian;
- при наличии нескольких JDK можно определить текущую активную установку;
- `java -version` показывает ожидаемую версию среды выполнения;
- `javac -version` показывает компилятор выбранного JDK;
- источники APT не смешивают Trixie с Bookworm, Bullseye, Forky или Sid.

Эта страница не подключает сторонние репозитории, не использует сторонние установщики JDK и не предлагает смешивать Debian Stable с Testing ради одной версии Java.

## 12. Официальные источники

### Пакеты OpenJDK в Debian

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

### Средства управления Java и APT

- [Debian Manpages — update-java-alternatives(8), Trixie](https://manpages.debian.org/trixie/java-common/update-java-alternatives.8.en.html)
- [Debian Manpages — update-alternatives(1), Trixie](https://manpages.debian.org/trixie/dpkg/update-alternatives.1.en.html)
- [Debian Manpages — apt-cache(8), Trixie](https://manpages.debian.org/trixie/apt/apt-cache.8.en.html)
- [Debian Wiki — Java](https://wiki.debian.org/Java)
- [Debian Wiki — Debian Testing](https://wiki.debian.org/DebianTesting)

## Применение изменений и перезагрузка

Перезагрузка Debian не требуется ни после установки OpenJDK, ни после переключения версии через `update-java-alternatives` или `update-alternatives`. Новые процессы будут запускаться с выбранной средой Java.

Уже работающие приложения и процессы JVM продолжают использовать ту виртуальную машину, с которой были запущены. Чтобы они использовали обновлённую или выбранную версию Java, корректно закрой и запусти их заново. Перезапускать всю систему или открывать новую сессию KDE только ради этого не нужно.

