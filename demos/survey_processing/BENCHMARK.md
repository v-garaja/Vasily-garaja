# Survey benchmark · Замеры

Windows x64, CPython 3.15.2. Run `python benchmark.py` from this folder. One measured run per size with tracemalloc enabled. Synthetic generation, validation, calibration, reshaping and tabulation are included. File I/O is excluded. Peak Python allocations differ from total process memory.

| Respondents | Visitors | Iterations | Seconds | Python peak, MiB |
|---:|---:|---:|---:|---:|
| 1,000 | 686 | 10 | 0.484 | 0.94 |
| 10,000 | 6,900 | 10 | 8.919 | 9.42 |
| 100,000 | 69,554 | 11 | 55.859 | 95.04 |

Один запуск на объём. Измерены создание, проверка, взвешивание и табуляция в памяти с включённым tracemalloc. Нагрузка компьютера и сбор профиля влияют на время. Результат нельзя использовать как обещание скорости. Для миллиона строк стоит сначала перейти на потоковую запись длинной таблицы.
