# Survey processing · Обработка опросов

[Run the synthetic example · Запустить демо](../demos/survey_processing/README.md)

## English

**Professional experience.** In IBM SPSS Statistics I restructure questionnaires with VARSTOCASES, implement routing and subgroup bases, calibrate weights by iterative proportional fitting, and prepare statistical tables and significance checks. Multiple-choice percentages require a clear respondent base.

**Independent example.** In a fictional sample of 1,200 people, 816 visited a store. Only those visitors answered the question about discovery channels. The share mentioning search changes from 63.24% to 51.99% after calibration. Each visitor appears once in the denominator even if they chose several channels. A Python example reproduces the calculation and a separate SPSS syntax file illustrates reshaping.

## Русский

**Профессиональный опыт.** В IBM SPSS Statistics я перевожу анкеты из широкого формата в длинный через VARSTOCASES, задаю фильтры подвыборок, калибрую веса под заданные распределения, готовлю таблицы и проверяю значимость различий.

**Независимый пример.** Из 1 200 вымышленных респондентов магазин посетили 816. Только им задали вопрос об источниках информации. После калибровки доля упомянувших поиск изменилась с 63,24% до 51,99%. В знаменателе каждый посетитель учитывается один раз, даже если выбрал несколько вариантов. Расчёт воспроизводится в Python, к нему приложен отдельный пример преобразования массива в SPSS.

*This example does not report a real survey. Результаты вымышлены и служат для проверки метода.*
