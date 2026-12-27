# Synthetic workload benchmark · Нагрузочная проверка

Local run · Python 3.15.2, Windows 11 x64. One run per size with other processes active. Run `python benchmark.py` from the repository root.

| Visits / Визиты | Seconds / Секунды | Peak Python allocations / Пик аллокаций Python, MiB |
|---:|---:|---:|
| 1,000 | 0.313 | 0.71 |
| 10,000 | 3.248 | 6.66 |
| 100,000 | 44.126 | 65.63 |

The script creates independent copies of the 20-visit example with new zone prefixes. Timing covers synthetic expansion, validation, planning and in-memory records. Reading the sample and exporting files are excluded. The script checks total minutes and the final number of routes in range. Measurements include the overhead of `tracemalloc`. Its peak covers tracked Python allocations only. It is not a process memory measurement. These runs do not establish an SLA.

Каждая копия набора из 20 визитов образует отдельную зону. Замер включает генерацию, валидацию, расчёт и подготовку результата в памяти. Чтение образца и запись файлов исключены. Скрипт проверяет сохранение минут и итоговое число маршрутов в диапазоне. Измерение выполнено с накладными расходами `tracemalloc`, который учитывает только отслеживаемые аллокации Python. Измерения относятся к одному локальному прогону с параллельной нагрузкой.
