<!--
SPDX-FileCopyrightText: 2026 Deatrid
SPDX-License-Identifier: GPL-3.0-only
-->

# Индекс архивов

Эта независимая ветка предназначена только для хранения неизменяемых архивных снимков проекта и минимальных средств контроля их целостности.

## Правила

- Ветка `archives` имеет отдельную историю и не объединяется в `main`.
- Рабочая разработка и актуальная документация ведутся в `main`; экспериментальные и промежуточные ветви сохраняются здесь только как отдельные снимки.
- Каждый снимок создаётся из точного Git-коммита исходной ветви. Для сохранения объекта коммита создаётся отдельная техническая ссылка `archive-sources/*`; CI сверяет её целевой commit с `Source-Commit` в манифесте. Сами ссылки не являются рабочими ветвями.
- Имена снимков содержат дату и короткое имя исходной ветви, чтобы несколько снимков, созданных в один день, не пересекались.
- Снимки хранятся в отдельных каталогах внутри `snapshots/`.
- Каждый снимок содержит ровно три файла: `source.tar.xz`, `MANIFEST.txt` и `SHA256SUMS`.
- Архив содержит все Git-отслеживаемые файлы исходного коммита без дополнительного корневого каталога.
- Манифест содержит имя снимка, репозиторий, исходную ветвь, закреплённую ссылку, полный SHA коммита, дату создания UTC, имя архива и количество файлов.
- `SHA256SUMS` содержит единственную запись SHA-256 для `source.tar.xz`.
- Перед публикацией автоматически проверяются контрольная сумма, безопасные пути, полный перечень файлов, содержимое и режимы файлов архива, а также поток TAR/XZ без распаковки на диск.
- Каталоги опубликованных снимков защищены append-only-проверкой: обычный PR не может заменить или удалить уже опубликованный снимок. Исправления оформляются новым снимком.
- Для технических ссылок `refs/heads/archive-sources/*` действует отдельный активный repository ruleset `Protect archive source pins`. Его целевая область — Branch, а шаблон в поле Target branches / Include pattern — `archive-sources/*` (без префикса `refs/heads/`; это шаблон имени ветви). Правила: **Restrict updates**, **Restrict deletions** и **Block force pushes** (non-fast-forward). Список bypass actors пуст.
- Создание новых уникальных ссылок `archive-sources/*` должно оставаться разрешённым: не включай правило **Restrict creations**. После создания ссылка становится неизменяемой; для исправления создавай новую ссылку с новым именем.
- Защита ссылок обеспечивается активным GitHub ruleset; CI независимо проверяет соответствие каждой закреплённой ссылки значению `Source-Commit` в манифесте. Эти механизмы дополняют друг друга: ruleset ограничивает изменения refs, а CI проверяет согласованность опубликованных снимков.
- GitHub Actions проверяет неизменность снимков, комплектность новых снимков и лицензионные метаданные архивной ветки.
- Для Pull Request используется стандартный `pull_request` с разрешением `contents: read`, без секретов и с отключённым сохранением credentials.
- Изменения `.github/workflows/**`, `scripts/**` и `tests/**` требуют отдельной ручной проверки сопровождающим.

## Именование

Для одного снимка используется имя `snapshot-YYYY-MM-DD`; когда в один день создаются несколько снимков, к имени добавляется slug ветви: `snapshot-YYYY-MM-DD-<branch-slug>`. Дата каталога должна совпадать с датой `Created-UTC` в манифесте. Для официальных выпусков сохраняется формат `vMAJOR.MINOR.PATCH`.

## Опубликованные снимки

Первый снимок основной ветви от 7 декабря сохранён без изменений:

- Каталог: [`snapshots/snapshot-2026-12-07/`](snapshots/snapshot-2026-12-07/)
- `Source-Ref`: `refs/heads/main`
- `Source-Commit`: `c144b701d1aa0fbb463fbdf15d63733b25355e58`
- `Created-UTC`: `2026-12-07T13:17:03Z`
- `File-Count`: `18`
- SHA-256: `1ab0622fca218a9d450491ab426dd8bf9ad4e3f21eff43c75357ffc652418cf7`

Новые снимки от 10 декабря:

| Каталог | Исходная ветвь | Source-Commit | File-Count | SHA-256 |
|---|---|---|---:|
| [`snapshot-2026-12-10-main/`](snapshots/snapshot-2026-12-10-main/) | `main` | `7154bca32ec3cd657b54dda841f1102be6a1070e` | 40 | `8e97888f67b2cfba4dd39dd11db4876cdde164c62fcabc4a76a9765402d5f0a3` |
| [`snapshot-2026-12-10-docs-first-guide-page-apt-sources/`](snapshots/snapshot-2026-12-10-docs-first-guide-page-apt-sources/) | `docs/first-guide-page-apt-sources` | `4fc09f89ba971029e05f6acea3129272a28f1a5d` | 36 | `a61eaa9d702eebe9c59deb487576dbd1d19983be91fd39b44914a5b95f8e273f` |
| [`snapshot-2026-12-10-experiment-moonwell-practices-2026-12-10/`](snapshots/snapshot-2026-12-10-experiment-moonwell-practices-2026-12-10/) | `experiment/moonwell-practices-2026-12-10` | `9a241d0a742e5c1652307527d2fd4fd92d180448` | 40 | `84d7b2e36231a1b0f75c7a63463e779ea0cb743640ec6a024510bfa49d6de289` |
| [`snapshot-2026-12-10-review-guide-pages-01-09-2026-12-10/`](snapshots/snapshot-2026-12-10-review-guide-pages-01-09-2026-12-10/) | `review/guide-pages-01-09-2026-12-10` | `f4eb9d11a6be9ca24d22c8b1eb4ff16153cf71d1` | 36 | `2f29b2cf68e94a97a58b1553d95e1a3e7ec6c2efb87b869d3137e9d72195120e` |
| [`snapshot-2026-12-10-review-guide-publication-2026-12-10/`](snapshots/snapshot-2026-12-10-review-guide-publication-2026-12-10/) | `review/guide-publication-2026-12-10` | `71d7524aef604b69d88b64294e5152c5a6d71c70` | 40 | `c524c2b4d138be684c72462c4da96ccae734557a184204b5d32243e1709df882` |
| [`snapshot-2026-12-10-main-after-archive-infrastructure/`](snapshots/snapshot-2026-12-10-main-after-archive-infrastructure/) | `main` | `b8502ab27249e2bbfbee760d776c36e7b21471a8` | 42 | `1f9f9524ed30e119abc035b41a8f7a21d682419c69eceddd6226d6b3b230d4b6` |
| [`snapshot-2026-12-10-automation-archive-artifact-staging/`](snapshots/snapshot-2026-12-10-automation-archive-artifact-staging/) | `automation/archive-artifact-staging` | `871e796d4082bbcebfa71a7e7f6a3204eae64e8c` | 41 | `e1f8f1cbad824439e3395aceb7fd917beba33489ed413c26218ddf8e98b8bab7` |
| [`snapshot-2026-12-10-automation-archive-integrity-default-branch/`](snapshots/snapshot-2026-12-10-automation-archive-integrity-default-branch/) | `automation/archive-integrity-default-branch` | `34fd261a95d3be408cab160e2b233ff1122dae16` | 42 | `749b201912ce6b3adfe4d038eb331e9ca7fa3adc39facc9bc6f6a2d407b6b083` |
| [`snapshot-2026-12-10-automation-fix-stale-archive-artifact-import/`](snapshots/snapshot-2026-12-10-automation-fix-stale-archive-artifact-import/) | `automation/fix-stale-archive-artifact-import` | `470585077b86301ddcad8348de390e815f097347` | 42 | `eb9ecf52b23792a4886e43c5616ed0e6d8fe2cf1db9cbf45e84418d42855293e` |
| [`snapshot-2026-12-10-automation-fix-archive-pin-remote-ref/`](snapshots/snapshot-2026-12-10-automation-fix-archive-pin-remote-ref/) | `automation/fix-archive-pin-remote-ref` | `bed959cd80f7558f470231aaa06f8ca28db96245` | 42 | `33a041e017577ca3bf934b29c30ad2a2f77ccfae9e445ce804020b1bff713e0b` |
| [`snapshot-2026-12-10-automation-expand-archive-import-allowlist/`](snapshots/snapshot-2026-12-10-automation-expand-archive-import-allowlist/) | `automation/expand-archive-import-allowlist` | `d51db8e1cc39349d82f69ba90dc7f220bd3d62a2` | 42 | `6b0e70116095feb622dcda5c222e4d7eb88e491b5b031f0797edb26a2f609476` |
| [`snapshot-2026-12-10-main-after-allowlist/`](snapshots/snapshot-2026-12-10-main-after-allowlist/) | `main` | `c9e56d74cb29b61ca6521daef12d1bb806b71879` | 42 | `fafc014813958513c767ed444c4d0c49d87c1df3a3e655b5c0ccbd456b28a84c` |
| [`snapshot-2026-12-10-main-after-provenance/`](snapshots/snapshot-2026-12-10-main-after-provenance/) | `main` | `ba896372bd2355638367b48907a3512b474b14f0` | 46 | `eadd0ee53bf25aa5b1961909d660af2dbffa6c1fe479eae96ad1677de9a5cf89` |

Каждый новый манифест указывает на закрепляющую ссылку в `refs/heads/archive-sources/*`; она должна разрешаться ровно в указанный `Source-Commit`. Исходные ветви перечислены отдельно для сохранения происхождения снимка. Ветки `archive-sources/*` — технические указатели, а не рабочие ветви; CI проверяет соответствие каждого указателя коммиту из манифеста. Пока указанный ruleset не активирован, защита самих refs остаётся незавершённой. SHA-256 в таблице — контрольная сумма `source.tar.xz`; она должна совпадать с единственной записью в `SHA256SUMS` соответствующего каталога. Каждый `source.tar.xz` создаётся напрямую из Git-дерева указанного `Source-Commit` командой `git archive`; локальные и неотслеживаемые файлы в снимок не попадают.

## Формат манифеста

`MANIFEST.txt` использует по одной записи `Ключ: значение` в строке:

- `Snapshot`
- `Source-Repository`
- `Source-Ref` — `refs/heads/main`, `refs/heads/archive-sources/<name>` или полный `refs/tags/<name>`
- `Source-Commit` — полный 40-символьный SHA коммита
- `Created-UTC` — дата и время ISO 8601 в UTC
- `Archive` — `source.tar.xz`
- `File-Count` — количество Git-файлов исходного коммита
- `Source-Branch` — исходная рабочая ветвь; поле добавлено для новых снимков

Пример:

```text
Snapshot: snapshot-YYYY-MM-DD-experiment-name
Source-Repository: Deatrid/Debian-Personal-Setup-Guide
Source-Ref: refs/heads/archive-sources/experiment-name-YYYY-MM-DD
Source-Commit: <полный 40-символьный SHA коммита>
Created-UTC: YYYY-MM-DDTHH:MM:SSZ
Archive: source.tar.xz
File-Count: <количество Git-файлов>
Source-Branch: experiment/name
```

## Структура снимка

```text
snapshots/
├── snapshot-YYYY-MM-DD-main/
│   ├── source.tar.xz
│   ├── MANIFEST.txt
│   └── SHA256SUMS
└── snapshot-YYYY-MM-DD-experiment-name/
    ├── source.tar.xz
    ├── MANIFEST.txt
    └── SHA256SUMS
```

## Лицензирование и резервирование

Полный текст GNU GPL v3 находится в корне этой ветки в файле `LICENSE`, чтобы архивная ветка оставалась самодостаточной при отдельном клонировании. Оригинальные материалы проекта распространяются по GPL-3.0-only; содержимое снимков сохраняет собственные сведения об авторстве и лицензировании.

Эта ветка хранит версии внутри того же GitHub-репозитория и сама по себе не является независимой резервной копией репозитория или учётной записи. Для защиты от потери репозитория следует дополнительно хранить периодические резервные копии вне GitHub.

## Текущее состояние

Ветка `archives` содержит один исторический снимок от 7 декабря и тринадцать отдельных снимков состояний ветвей от 10 декабря: пять состояний руководства и семь состояний архивной инфраструктуры и автоматизации, включая состояние `main`, зафиксированное в ходе аудита. Проверки append-only, комплектности снимков, соответствия содержимого исходному Git-дереву и лицензионных метаданных выполняются через GitHub Actions.

Бинарные файлы новых снимков создаются из манифестов и переносятся в ветку PR отдельным ограниченным workflow. Основной workflow проверки архива остаётся read-only; этап переноса не записывает данные напрямую в защищённую ветку `archives` и не выполняет код из артефакта. Определение read-only workflow также зарегистрировано в `main`, поскольку GitHub требует его наличия в ветке по умолчанию для события `workflow_run`; сами скрипты, тесты и снимки остаются только в `archives`.
