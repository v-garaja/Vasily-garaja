# Product matching with a review queue

## Which items are new?

[Observation history](examples/window_input.json) · [Review queue](examples/window_output.json) · [Python](review_window.py)

Run `python review_window.py --check`. Two of five active items are new, two have an earlier observation, and one needs review because February is missing. An empty month differs from a missing file. The code checks that the applied period matches the requested one, considers earlier observations and avoids declaring an item new when the archive starts too late. All examples are fictional.

## Matching products

[Русская версия](README.md) · [Decision sample](examples/decisions.json) · [Metrics](examples/metrics.json)

A supplier writes “B5 ember PAD VEXLUNE” for an item listed as “Vexlune pad ember B5”. The word order is easy to resolve. If two catalogue items have the same title, selecting the first result may distort the report. This example separates these situations and measures the workload left for a reviewer.

![Decisions on 10,000 synthetic rows](results.svg)

## How it works

1. The [generator](demo.py) builds a fictional stationery catalogue of 193 entries and a labelled stream. Cases include word reordering, typos, unknown formats and missing attributes.
2. The [matcher](matcher.py) uses NFKC normalization, case folding and sorted tokens with repetitions preserved. A unique canonical key links to one product.
3. For other rows, SQLite FTS5 retrieves up to 24 candidates by shared terms. Jaccard similarity over character trigrams ranks the best three. Product ID breaks ties.
4. The [review module](review.py) provides an integration point for an assistant. A local stub proposes a candidate. The reviewer can choose a different candidate or keep the row unresolved. A proposal alone makes no changes. The example runs offline.

## Run locally

Use Python 3.11+ with SQLite FTS5. No pip packages are needed.

```sh
python -m unittest -v
python demo.py --check
python demo.py
```

The commands run 21 tests including 10 period checks, check the reference snapshots and regenerate the four matching files under `examples`. These include a [catalogue](examples/catalogue.json), [22 sample rows](examples/sample.json), decisions and metrics. The full 10,000-row feed is streamed. To inspect a review, run this Python example.

```python
from contextlib import closing
from demo import reference
from matcher import Catalogue
from review import approve, suggest

with closing(Catalogue(reference())) as db:
    result = db.match("Penvilx pad moss A5")
    print(result.candidates)
    print(approve("R1", result, suggest(result, db), None))
```

## Results and limitations

All 11 original matching tests passed on Python 3.12.16 with SQLite 3.55.0. Python 3.15.2 produced the same metrics. Of 10,000 rows, 8,182 have a known match. All 4,522 automatic links were correct in this exercise. Another 5,478 rows went to review, including 1,818 with no matching catalogue item.

| Metric | Calculation | Value |
|---|---|---:|
| Automatic precision | 4,522 / 4,522 | 100% |
| Automatic recall | 4,522 / 8,182 | 55.27% |
| F1 | 2 × 4,522 / (4,522 + 8,182) | 71.19% |
| Top-3 hit rate, including automatic links | 7,957 / 8,182 | 97.25% |
| False links among all rows | 0 / 10,000 | 0% |

These scores depend on a fixed set of synthetic patterns. A supplier might reuse a unique-looking title for a different product. A separate negative test shows how that produces a false link. Word order can matter, and FTS may miss a product when every term is misspelled. Deployment requires independent labels and agreement on which attributes distinguish products. This exercise cannot measure model quality, reviewer performance or time savings.
