# Проверки и замеры · Checks and benchmarks

Локальный прогон 27 декабря 2026 года на Windows, CPython 3.15.2. Все данные искусственные. Сценарий повторяет набор из 20 заранее заданных состояний. Доли не являются оценкой эффекта у заказчика.

**14 из 14 автоматических проверок пройдены.** Проверены пустой ответ и нулевой остаток, граница допуска, некорректные числа, конфликт, повтор ответа, устаревшая версия, чужая зона, неизвестный код, неверная структура, сохранность исходного файла и запрет перезаписи результатов. Два запуска на 120 позициях дали побайтово одинаковые CSV.

| Позиций / Items | Принято / Accepted | Без изменения по исключению / Held | Время / Seconds | Пик Python / Peak MiB |
| ---: | ---: | ---: | ---: | ---: |
| 1 000 | 800 | 200 | 0.4008 | 0.97 |
| 10 000 | 8 000 | 2 000 | 3.1243 | 5.63 |
| 100 000 | 80 000 | 20 000 | 40.7538 | — |

Время одного запуска включает генерацию реестра, разделение, имитацию возвратов, слияние и запись. Проверка каждой строки выполняется после остановки таймера. Память измерена отдельно через `tracemalloc`. Контрольные суммы реестров в запусках с замером памяти и без него совпали для 1 000 и 10 000 позиций. Пик выделений Python отличается от полной памяти процесса. Параллельная нагрузка машины влияет на длительность.

```bash
python -m unittest -v
python benchmark.py
python benchmark.py --memory 1000 10000
```

**English.** All 14 local tests passed on Windows with CPython 3.15.2. Two independent 120-item runs produced byte-identical CSV files. Each benchmark includes generation, form distribution, simulated returns, consolidation and writing. An independent check verifies every final quantity and item ID after timing. Python allocation peaks come from separate traced runs and exclude native allocations. Ledger digests matched across both modes at 1,000 and 10,000 items. Durations are single observations on a shared machine. These figures describe a synthetic scenario only.
