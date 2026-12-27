"""Classify first observations in a confirmed month window. Offline fixture."""
import argparse
import json
from pathlib import Path
import re

EXAMPLES = Path(__file__).resolve().parent / "examples"


def month(label):
    """Ordinal month. Require canonical Gregorian YYYY-MM."""
    if not isinstance(label, str) or not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", label):
        raise ValueError("Expected YYYY-MM")
    year, number = map(int, label.split("-"))
    if year == 0:
        raise ValueError("Year must be positive")
    return year * 12 + number - 1


def classify(data):
    requested = data.get("requested")
    if not isinstance(requested, list) or len(requested) != 2:
        raise ValueError("Specify a start and end month")
    if data.get("applied") != requested:
        raise ValueError("Confirm the selected interval before processing")
    start, end = map(month, requested)
    origin = month(data["archive_start"])
    complete = data["starts_at_launch"]
    if not isinstance(complete, bool) or not origin <= start <= end:
        raise ValueError("Check archive coverage and interval order")

    observed, active, covered = {}, set(), set()
    for label, batch in data["months"].items():
        period = month(label)
        if period < origin or not isinstance(batch, list):
            raise ValueError("Invalid archive entry")
        if period > end:
            continue
        covered.add(period)
        for sku in batch:
            if not isinstance(sku, str) or not sku or sku != sku.strip():
                raise ValueError("Invalid SKU identifier")
            observed[sku] = min(label, observed.get(sku, label))
            if period >= start:
                active.add(sku)

    # A recorded empty month proves coverage. An absent key does not.
    gaps = [p for p in range(origin, end + 1) if p not in covered]
    output = {
        "window": list(requested),
        "starts_at_launch": complete,
        "missing_months": [f"{p // 12:04d}-{p % 12 + 1:02d}" for p in gaps],
        "active_skus": len(active),
        "new": [], "historical": [], "uncertain": [],
    }
    for sku in sorted(active):
        first = month(observed[sku])
        if first < start:
            group = "historical"
        elif not complete or (gaps and gaps[0] < first):
            group = "uncertain"
        else:
            group = "new"
        output[group].append({"sku": sku, "first_observed": observed[sku]})
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Compare against the saved output")
    args = cli.parse_args()
    source = json.loads((EXAMPLES / "window_input.json").read_text(encoding="utf-8"))
    report = classify(source)
    if args.check:
        expected = json.loads((EXAMPLES / "window_output.json").read_text(encoding="utf-8"))
        if report != expected:
            raise SystemExit("Window snapshot differs")
    print(json.dumps(report, indent=2))
