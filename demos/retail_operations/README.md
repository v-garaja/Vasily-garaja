# Инвентаризация по зонам · Retail cycle counts

[English](#english) · [Пример итогового реестра](example/result/ledger.csv) · [Проверки и замеры](RESULTS.md)

В магазине три команды пересчитывают товары. Руководителю нужно собрать ответы, не потерять позиции без ответа и понять, где нужен повторный пересчёт. Эта независимая демонстрация использует только вымышленные позиции и правила. Доступ к внешним системам не требуется.

![Результаты сверки 120 вымышленных позиций](outcomes.svg)

## Как устроена сверка

1. **Раздать задания.** Модуль `split` проверяет уникальность кодов и делит [реестр](example/master.csv) по зонам Amber, Birch и Coral. В [формах](example/forms/) нет ожидаемого остатка, чтобы он не влиял на пересчёт.
2. **Принять результаты.** Модуль `merge` читает [ответы](example/returns/) по имени зоны, проверяет код, версию и целое число от 0 до 99 999. Пустое поле означает отсутствие ответа. Ноль означает фактическое отсутствие товара.
3. **Сверить и передать исключения.** Одинаковые ответы учитываются один раз. Разные значения, устаревшие версии и отклонения более трёх единиц сохраняют исходный остаток. Граница в три единицы выбрана для демонстрации. Позиции с некорректным ответом блокируются даже при наличии второго корректного ответа.

Пример из набора — по позиции `I000003` ждали 23 единицы. В ответах есть 22 и 24. В итоговом реестре сохранено 23, а оба значения попали в [список проверки](example/result/review.csv). В [журнале ошибок](example/result/issues.csv) есть ещё один неизвестный код. Он не увеличил число позиций.

## Быстрый запуск

Достаточно Python 3.10 или новее. Используйте новое имя выходной папки при каждом запуске. Все команды выполняются из корня проекта.

```bash
python reconcile.py demo run
python -m unittest -v
python benchmark.py 1000 10000 100000
```

Первая команда генерирует 120 позиций, создаёт формы, имитирует ответы и записывает сверку в `run/result/`. Для повторной сверки на своих **тестовых** CSV можно выполнить шаги отдельно.

```bash
python reconcile.py split example/master.csv new_forms
python reconcile.py merge example/master.csv example/returns new_result
```

CSV используют запятую и UTF-8. Сохраните заголовки и порядок столбцов из примера. Ответы должны лежать непосредственно в одной папке с именами `Amber.csv`, `Birch.csv` и `Coral.csv`. Можно вернуть часть файлов. Код товара начинается с I, затем 6–9 цифр. Версия начинается с R, затем 1–8 цифр. Пустой реестр, повтор ключа в нём или неизвестная структура файла останавливают сборку.

**Ограничения.** Имя файла обозначает зону и не удостоверяет личность отправителя. Оператор отвечает за версии и права доступа. Стоимость товара, движения за период пересчёта и корректировки в учётной системе не моделируются. Данные и ответы обрабатываются в памяти. Результат пригоден для проверки процесса на примерах, любые реальные списания требуют отдельного согласования.

## English

Three teams count stock independently. A supervisor needs one row per item, a traceable decision for every exception and a list of items to recount. This offline example uses fictional data and illustrative rules.

- **Split.** Validate the unique item keys and distribute blind count forms by zone. The expected balance stays out of the forms.
- **Merge.** Validate zone, revision and integer count (0 to 99,999). A blank means pending. A zero is an observed count. Identical replies collapse to one. Any invalid submission for a known item blocks that item.
- **Review.** Keep the baseline on missing, stale or conflicting replies and on absolute differences exceeding three units. Consult [the ledger](example/result/ledger.csv), [the review list](example/result/review.csv) and [input issues](example/result/issues.csv). Item `I000003` has counts of 22 and 24, so the baseline of 23 remains in place. The unknown code in the issue log never enters the ledger.

Use Python 3.10+ and an unused output path. Run `python reconcile.py demo run` to reproduce the 120-item example, `python -m unittest -v` for tests and `python benchmark.py` for timing. No installations or network access required. The two commands above also run split and merge separately. Keep the sample column order and UTF-8 comma-separated format. One CSV per zone is supported at the top level of the returns directory. Missing files are allowed. The master requires item IDs of I plus 6–9 digits and revisions of R plus 1–8 digits.

**Limits.** Filenames do not authenticate submitters. Operators control revisions and permissions. This in-memory model omits stock movements, item values and posting adjustments to a live inventory system. The 80% acceptance rate is part of the synthetic scenario. It does not measure operational performance.
