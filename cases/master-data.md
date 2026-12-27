# Product matching · Сопоставление товаров

[Run the synthetic example · Запустить демо](../demos/master_data/README.md)

## English

**Project under evaluation.** New products arrive with inconsistent descriptions. The workflow normalizes text, retrieves candidates, and uses model suggestions for classification and enrichment. Reviewers approve decisions before export. Production time savings have yet to be measured.

**Independent example.** A fictional stationery catalogue illustrates a conservative rule for assigning an ID. For ambiguous records, SQLite FTS5 retrieves candidates and character trigrams rank them. A local stub demonstrates the review step without sending data to an external model. Of 8,182 rows with a known match, 7,957 include the correct item among the top three. Of all 10,000 rows, 5,478 are set aside for review. Results depend on the generated error mix.

## Русский

**Проект в стадии оценки.** Новые товары приходят под разными названиями. Система нормализует текст, подбирает кандидатов и предлагает атрибуты с помощью языковой модели. Эксперт проверяет решения до экспорта. Экономия времени в эксплуатации пока не измерена.

**Независимый пример.** Для вымышленного справочника канцтоваров программа присваивает код при однозначном совпадении. Для спорных строк SQLite FTS5 находит кандидатов, а триграммы помогают их упорядочить. Вместо внешнего вызова используется локальная заглушка. Из 8 182 строк с известной парой правильный товар попал в первую тройку в 7 957 случаях. На проверку направлены 5 478 из всех 10 000 строк. Результат зависит от заданной смеси ошибок.

*Only synthetic data was used for these metrics. Все метрики рассчитаны на синтетике.*
