# Retail Workforce Optimization / Оптимизация загрузки персонала

## English

**Challenge:** Balance visit workloads across existing retail routes while respecting store priorities, visit requirements and operational constraints.

**Solution:** Python-based rule-driven heuristic adjusts visit frequency and duration, calculates capacity utilization and exports detailed Excel reports. This is workload balancing, not geographic routing or a guaranteed global optimum.

**Evidence:** A saved regular-scenario calculation covered 204 routes. Routes within the 95–105% target utilization band increased from 25 to 117 (12.3% to 57.4%); underloaded routes decreased from 175 to 83; overloaded routes remained at four. These are saved calculation results, not independently replicated benchmarks or measured business outcomes.

**Stack:** Python, pandas, NumPy, openpyxl, Excel.

## Русский

**Задача:** балансировка загрузки мерчендайзеров в рамках существующих маршрутов с учётом частоты и продолжительности визитов, коммерческих приоритетов и ограничений.

**Решение:** эвристический алгоритм на Python с настраиваемыми правилами и формированием Excel-отчётов. Не является географической маршрутизацией или доказанным глобальным оптимумом.

**Результат сохранённого расчёта:** 204 маршрута; количество маршрутов в целевом диапазоне 95–105% увеличилось с 25 до 117, недозагруженных сократилось со 175 до 83, перегруженных осталось четыре. Доля маршрутов в норме выросла с 12,3% до 57,4%.

Решение протестировано заказчиком. Независимый повторный запуск и фактический замер экономии рабочего времени пока не проведены.

**Стек:** Python, pandas, NumPy, openpyxl, Excel.

No client data or source code is included. / Клиентские данные и исходный код не публикуются.
