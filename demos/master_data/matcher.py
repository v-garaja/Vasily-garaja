"""Offline product resolution for a fictional stationery catalogue."""
from collections import Counter
from dataclasses import dataclass
import re
import sqlite3
import unicodedata


def tokens(value):
    clean = unicodedata.normalize("NFKC", value).casefold()
    return tuple(re.findall(r"[^\W_]+", clean))


def grams(value):
    padded = "  " + value + "  "
    return {padded[i:i + 3] for i in range(len(padded) - 2)}


def key(value):
    return " ".join(sorted(tokens(value)))


@dataclass(frozen=True)
class Decision:
    status: str
    linked: str | None
    candidates: tuple[str, ...]
    reason: str


class Catalogue:
    """FTS5 shortlists candidates. Only a unique canonical key can link."""
    def __init__(self, rows):
        entries = list(rows)
        ids = [r["sku"] for r in entries]
        if len(set(ids)) != len(ids) or any(not sku for sku in ids):
            raise ValueError("Duplicate or empty SKU")
        self.names = {r["sku"]: key(r["title"]) for r in entries}
        if not all(self.names.values()):
            raise ValueError("Empty reference name")
        self.index = sqlite3.connect(":memory:")
        self.index.execute("CREATE VIRTUAL TABLE items USING fts5(sku UNINDEXED, title)")
        self.index.executemany("INSERT INTO items VALUES (?, ?)", self.names.items())
        self.keys = Counter(self.names.values())
        self.lookup = {v: k for k, v in self.names.items()}
        self.shingles = {k: grams(v) for k, v in self.names.items()}

    def close(self):
        self.index.close()

    def match(self, title):
        canonical = key(title)
        if not canonical:
            return Decision("review", None, (), "blank")
        if self.keys[canonical] == 1:
            sku = self.lookup[canonical]
            return Decision("auto", sku, (sku,), "unique key")
        # No raw user-controlled FTS syntax. Terms contain letters or digits only.
        query = " OR ".join(f'"{t}"' for t in sorted(set(tokens(title)))[:16])
        rows = self.index.execute(
            "SELECT sku FROM items WHERE items MATCH ? ORDER BY rank, sku LIMIT 24",
            (query,),
        )
        query_grams = grams(canonical)

        def order(sku):
            ref = self.shingles[sku]
            return (-len(query_grams & ref) / len(query_grams | ref), sku)

        top = tuple(sorted((r[0] for r in rows), key=order)[:3])
        reason = "duplicate key" if self.keys[canonical] else "check attributes"
        return Decision("review", None, top, reason if top else "no candidate")


def evaluate(catalogue, cases):
    counts = Counter()
    for case in cases:
        result = catalogue.match(case["title"])
        gold = case["gold"]
        counts["rows"] += 1
        counts["known"] += int(bool(gold))
        counts["top3"] += int(bool(gold) and gold in result.candidates)
        if result.linked:
            counts["auto"] += 1
            counts["correct" if result.linked == gold else "wrong"] += 1
        else:
            counts["review"] += 1

    def div(x, y):
        return round(x / y, 6) if y else None

    n, known, auto = counts["rows"], counts["known"], counts["auto"]
    tp, fp = counts["correct"], counts["wrong"]
    return dict(rows=n, known=known, automatic=auto, correct=tp, wrong=fp,
                reviews=counts["review"], in_top3=counts["top3"],
                precision=div(tp, auto), recall=div(tp, known),
                f1=div(2 * tp, auto + known), top3=div(counts["top3"], known),
                review_share=div(n - auto, n), correct_share=div(tp, n),
                false_link_share=div(fp, n))
