# Product matching · Сопоставление товаров

[Run the synthetic example · Запустить демо](../demos/master_data/README.md)

## English

**Recurring product review.** Each month, the team needs to identify new items, match inconsistent descriptions and review uncertain recommendations. I built a desktop workflow that checks the selected date range, ranks similar products and uses a language model to suggest attributes. Reviewers can approve individual or grouped decisions and export the result.

**Try the date filter.** [Monthly observations](../demos/master_data/examples/window_input.json) → [review queue](../demos/master_data/examples/window_output.json). Five products appear in the selected months. Two are new, two were seen before and one needs review because a month is missing.

**Independent example.** A fictional stationery catalogue illustrates a conservative rule for assigning an ID. For ambiguous records, SQLite FTS5 retrieves candidates and character trigrams rank them. A local stub demonstrates the review step without sending data to an external model. Of 8,182 rows with a known match, 7,957 include the correct item among the top three. Of all 10,000 rows, 5,478 are set aside for review. Results depend on the generated error mix.

## Русский

**Ежемесячное обновление справочника.** Для анализа продаж нужно определить новые позиции и связать разные названия одного товара. Я разработал настольный инструмент с выбором периода и проверкой применённого фильтра. Он подбирает похожие позиции и использует языковую модель для классификации и заполнения атрибутов. Эксперт может утвердить решения по одному или группой и выгрузить результат.

**Как проверить отбор.** Сравните [наблюдения по месяцам](../demos/master_data/examples/window_input.json) с [очередью проверки](../demos/master_data/examples/window_output.json). Из пяти товаров два появились впервые, два встречались ранее, а для одного не хватает истории. Пропущенный месяц мешает уверенно назвать его новым.

**Независимый пример.** Для вымышленного справочника канцтоваров программа присваивает код при однозначном совпадении. Для спорных строк SQLite FTS5 находит кандидатов, а триграммы помогают их упорядочить. Вместо внешнего вызова используется локальная заглушка. Из 8 182 строк с известной парой правильный товар попал в первую тройку в 7 957 случаях. На проверку направлены 5 478 из всех 10 000 строк. Результат зависит от заданной смеси ошибок.

*Only synthetic data was used for these metrics. Все метрики рассчитаны на синтетике.*
