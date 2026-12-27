# Retail operations · Сбор и проверка правок

[Run the synthetic example · Запустить демо](../demos/retail_operations/README.md)

## English

**Client-tested project.** A central team prepared visit plans in spreadsheets, distributed them and received corrected versions. My work covered splitting the plan, validating edits, consolidating responses and flagging exceptions. The workflow used Python, Excel, VBA and Google Apps Script. Files still needed to be collected, and some adjustments required a person.

**Independent example.** Three teams count fictional stock. The reconciliation accepts 96 of 120 lines and keeps the previous values for the other 24. A new code goes into an exception log. A zero is a valid count, while a blank means the count has yet to arrive.

## Русский

**Коммерческий проект протестирован заказчиком.** Координатор готовил адресные программы, раздавал файлы исполнителям и собирал правки. Я автоматизировал разделение таблиц, проверки и консолидацию на Python. Для работы в Excel и Google Таблицах использовал VBA и Google Apps Script. Сбор файлов и часть корректировок оставались за координатором.

**Независимый пример.** Три команды пересчитывают вымышленные товары. Из 120 позиций сверка принимает 96. Ещё по 24 она оставляет исходные значения и объясняет причину. Неизвестный код попадает в отдельный журнал. Ноль означает, что товара нет, а пустая ячейка означает, что ответ не получен.

*The figures refer only to synthetic stock counts. Числа относятся только к демонстрации инвентаризации.*
