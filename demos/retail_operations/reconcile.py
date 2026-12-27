"""Independent, offline cycle-count reconciliation. All example records are fictional."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
import re
from tempfile import TemporaryDirectory

MASTER = ("item", "zone", "revision", "expected")
FORM = ("item", "revision", "counted")
LEDGER = MASTER + ("final", "delta", "state")
ISSUE = ("file", "row", "reason")
ZONES = ("Amber", "Birch", "Coral")
MAX_UNITS = 99999
TOLERANCE = 3


def read_table(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = csv.DictReader(stream, strict=True)
        if tuple(table.fieldnames or ()) != fields:
            raise ValueError(f"{path.name}: expected {fields}")
        for line, row in enumerate(table, 2):
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: invalid field count at record {line}")
            yield line, row


def write_table(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(fields)
        out.writerows(rows)


def quantity(text):
    if not re.fullmatch(r"[0-9]{1,5}", text):
        raise ValueError("invalid units")
    return int(text)


def load_master(path):
    base = {}
    for line, row in read_table(path, MASTER):
        key = row["item"]
        if not re.fullmatch(r"I[0-9]{6,9}", key) or key in base:
            raise ValueError(f"Bad or repeated item, record {line}")
        if row["zone"] not in ZONES or not re.fullmatch(r"R[0-9]{1,8}", row["revision"]):
            raise ValueError(f"Invalid zone or revision, record {line}")
        base[key] = (row["zone"], row["revision"], quantity(row["expected"]))
    if not base:
        raise ValueError("Empty master")
    return base


def split(master, dest):
    base = load_master(master)
    groups = defaultdict(list)
    for key, (zone, revision, _) in base.items():
        groups[zone].append((key, revision, ""))
    dest.mkdir(parents=True, exist_ok=False)
    for zone, records in groups.items():
        write_table(dest / f"{zone}.csv", FORM, records)


def reconcile(master, inbox, dest):
    """Keep one row per item. Any malformed known-item submission blocks that item."""
    base = load_master(master)
    proposals = defaultdict(set)
    blocked, issues = set(), []
    if not inbox.is_dir():
        raise ValueError("Missing inbox")
    for path in sorted(inbox.glob("*.csv")):
        if path.stem not in ZONES:
            raise ValueError("Unrecognised input file")
        for line, row in read_table(path, FORM):
            key = row["item"]
            if key not in base:
                issues.append((path.name, line, "unknown_item"))
                continue
            zone, revision, _ = base[key]
            if path.stem != zone:
                reason = "wrong_zone"
            elif row["revision"] != revision:
                reason = "stale"
            elif not row["counted"]:
                continue
            else:
                try:
                    proposals[key].add(quantity(row["counted"]))
                    continue
                except ValueError:
                    reason = "invalid_count"
            blocked.add(key)
            issues.append((path.name, line, reason))

    counts = Counter()

    def ledger():
        for key, (zone, revision, expected) in base.items():
            values = proposals.get(key, set())
            final = expected
            if key in blocked:
                state = "invalid"
            elif len(values) > 1:
                state = "conflict"
            elif not values:
                state = "pending"
            else:
                candidate = next(iter(values))
                if abs(candidate - expected) > TOLERANCE:
                    state = "review"
                else:
                    final, state = candidate, "accepted"
            counts[state] += 1
            yield key, zone, revision, expected, final, final - expected, state

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        raise FileExistsError(dest)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp)
        write_table(stage / "ledger.csv", LEDGER, ledger())
        write_table(stage / "issues.csv", ISSUE, issues)
        write_table(stage / "review.csv", ("item", "proposed_counts"),
                    ((k, " / ".join(map(str, sorted(v)))) for k, v in sorted(proposals.items())
                     if k in blocked or len(v) > 1 or abs(next(iter(v)) - base[k][2]) > TOLERANCE))
        stage.rename(dest)
    return dict(sorted(counts.items()))


def generate(folder, n=120):
    if not 1 <= n <= 1_000_000:
        raise ValueError("Use 1 to 1,000,000 items")
    folder.mkdir(parents=True, exist_ok=False)
    master = folder / "master.csv"
    write_table(master, MASTER,
                ((f"I{i:06d}", ZONES[i % 3], "R2", 20 + i % 30) for i in range(n)))
    split(master, folder / "forms")
    inbox = folder / "returns"
    inbox.mkdir()
    for path in sorted((folder / "forms").glob("*.csv")):
        def returns():
            for _, row in read_table(path, FORM):
                key = row["item"]
                i = int(key[1:])
                expected = 20 + i % 30
                case = i % 20
                if case == 0:
                    continue
                if case == 1:
                    yield key, "R1", expected
                elif case == 2:
                    yield key, "R2", expected + 10
                elif case == 3:
                    yield key, "R2", expected + 1
                    yield key, "R2", expected - 1
                else:
                    yield key, "R2", expected + i % 5 - 2
            if path.stem == ZONES[0]:
                yield "I999999999", "R2", 8
        write_table(inbox / path.name, FORM, returns())
    return reconcile(master, inbox, folder / "result")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    example = commands.add_parser("demo")
    example.add_argument("folder", type=Path)
    example.add_argument("--size", type=int, default=120)
    for action in ("split", "merge"):
        command = commands.add_parser(action)
        command.add_argument("master", type=Path)
        if action == "merge":
            command.add_argument("inbox", type=Path)
        command.add_argument("dest", type=Path)
    args = cli.parse_args()
    if args.action == "demo":
        print(generate(args.folder, args.size))
    elif args.action == "split":
        split(args.master, args.dest)
    else:
        print(reconcile(args.master, args.inbox, args.dest))
