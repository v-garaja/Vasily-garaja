# Retail workforce planning · Загрузка выездных команд

[Run the synthetic example · Запустить демо](../demos/workforce/README.md)

[English](#english) · [Русский](#русский)

## English

**Client-tested project.** A field manager needed to see which existing routes had spare time and which could not accommodate the planned visits. I translated operational requirements into checks, used a Python heuristic to propose adjustments to visit frequency and duration, and prepared Excel reports for review. Geographic routing and proof of global optimality were outside the scope.

**Fixed routes.** [Nine synthetic sites](../demos/workforce/sample/plan.csv) → [changes by site](../demos/workforce/results/plan.csv). The example adjusts frequency and visit duration without moving a site. Three routes hit their time budgets. The fourth needs at least 225 minutes against 200 available, so the original plan is retained and flagged for review.

**Separate assignment example.** The fictional team has eight routes. The example uses a different decision rule, moving two eligible visits between routes. Six routes now meet the target, up from two. Total work stays at 2,880 minutes. Two exceptions remain visible because a visit is locked. The manager can see exactly which assignments changed.

## Русский

**Коммерческий проект протестирован заказчиком.** Руководителю нужно было увидеть, где на действующих маршрутах есть свободное время и где план визитов превышает доступную нагрузку. Я формализовал ограничения и подготовил эвристический расчёт частоты и длительности визитов на Python с выгрузкой в Excel. Географию маршрутов алгоритм не строит. Глобальный оптимум не доказан.

**Визиты на фиксированных маршрутах.** В [плане из девяти вымышленных точек](../demos/workforce/sample/plan.csv) можно менять частоту и длительность визитов. В [выгрузке](../demos/workforce/results/plan.csv) видно, как три маршрута вышли на план. Четвёртому нужно минимум 225 минут при лимите 200. Расчёт сохранил исходный график и выделил исключение для руководителя.

**Дополнительный пример с переносами.** В вымышленном плане можно переносить отдельные визиты между маршрутами. После двух переносов в целевом диапазоне оказались шесть маршрутов из восьми, до этого их было два. Объём работы сохранился на уровне 2 880 минут. Два отклонения остались на проверку руководителю из-за закреплённого визита.

*All figures describe a synthetic example. Все цифры относятся к синтетическому примеру.*
