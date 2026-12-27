# Retail operations · Сбор и проверка правок

[Run the synthetic example · Запустить демо](../demos/retail_operations/README.md)

## English

**Client-tested project.** A central team prepared visit plans in spreadsheets, distributed them and received corrected versions. My work covered splitting the plan, validating edits, consolidating responses and flagging exceptions. The workflow used Python, Excel, VBA and Google Apps Script. Files still needed to be collected, and some adjustments required a person.

**Visit plans.** Compare the [source](../demos/retail_operations/visits/plan.csv), [team replies](../demos/retail_operations/visits/replies/) and [final plan](../demos/retail_operations/visits/output/result/plan.csv). Of ten fictional sites, three change dates. A conflicting pair of requests is retained for review. A [Google Sheets function](../demos/retail_operations/visit_review.gs) previews individual edits before consolidation.

**Additional inventory example.** Three teams count fictional stock. The reconciliation accepts 96 of 120 lines and keeps the previous values for the other 24. A new code goes into an exception log. A zero is a valid count, while a blank means the count has yet to arrive.

## Русский

**Коммерческий проект протестирован заказчиком.** Координатор готовил адресные программы, раздавал файлы исполнителям и собирал правки. Я автоматизировал разделение таблиц, проверки и консолидацию на Python. Для работы в Excel и Google Таблицах использовал VBA и Google Apps Script. Сбор файлов и часть корректировок оставались за координатором.

**Адресная программа.** Сравните [исходный план](../demos/retail_operations/visits/plan.csv), [ответы двух команд](../demos/retail_operations/visits/replies/) и [результат](../demos/retail_operations/visits/output/result/plan.csv). В плане сохранились все десять вымышленных точек. У трёх изменилась дата. По точке P002 пришли разные даты, обе попали в журнал разногласий. [Функция Google Sheets](../demos/retail_operations/visit_review.gs) помогает заранее выявить ошибки отдельных строк.

**Дополнительный пример инвентаризации.** Три команды пересчитывают вымышленные товары. Из 120 позиций сверка принимает 96. Ещё по 24 она оставляет исходные значения и объясняет причину. Неизвестный код попадает в отдельный журнал. Ноль означает, что товара нет, а пустая ячейка означает, что ответ не получен.

*All sample counts are synthetic. Числа относятся только к учебным примерам.*
