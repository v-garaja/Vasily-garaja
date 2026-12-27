"""Generate and validate a reproducible supplier-feed exercise."""
import argparse
from contextlib import closing
from itertools import product, islice
import json
from pathlib import Path
from matcher import Catalogue, evaluate

ROOT = Path(__file__).resolve().parent
BRANDS = ("Vexlune", "Orrivio", "Mistruni", "Penvilo")
TYPES = ("pad", "folder", "journal", "divider")
COLOURS = ("ember", "moss", "plum", "aqua")
SIZES = ("A4", "A5", "B5")


def reference():
    for i, words in enumerate(product(BRANDS, TYPES, COLOURS, SIZES)):
        yield {"sku": f"P{i:04}", "title": " ".join(words)}
    yield {"sku": "P9000", "title": "Vexlune pad ember A4"}


def feed(n):
    base = list(reference())[:-1]
    for j in range(n):
        row = base[(j * 37 + 5) % len(base)]
        brand, kind, colour, size = row["title"].split()
        title = row["title"]
        gold = row["sku"]
        mode = j % 11
        if mode in (2, 3):
            title = f"{size} / {brand.upper()} {kind}  {colour}"
        elif mode == 4:
            title = f"{brand[:-1]}x {kind} {colour} {size}"
        elif mode == 5:
            title = f"{brand} {kind} {size}"
        elif mode == 6:
            title = f"{brand} {kind} {colour} A8"
            gold = None
        elif mode == 7:
            title = "Otheritem"
            gold = None
        elif mode == 8:
            title = f"{brand} {kind} {colour} {size} pack"
        elif mode == 9:
            title = "Vexlune pad ember A4"
            gold = "P9000"
        yield {"id": f"R{j:06}", "title": title, "gold": gold}


def build():
    refs = list(reference())
    sample = list(islice(feed(22), 22))
    with closing(Catalogue(refs)) as db:
        decisions = [{"id": r["id"], **vars(db.match(r["title"]))} for r in sample]
        metrics = evaluate(db, feed(10000))
    return {"catalogue": refs, "sample": sample, "decisions": decisions, "metrics": metrics}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, result in build().items():
        path = ROOT / "examples" / (name + ".json")
        payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        if args.check:
            if path.read_text(encoding="utf-8") != payload:
                raise SystemExit(f"Snapshot differs: {name}")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(payload, encoding="utf-8")
    print(json.dumps(result, indent=2))
