"""Offline visit-list exercise. The sites, teams and dates are fictional."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import re
from tempfile import TemporaryDirectory

MASTER = ("site", "team", "version", "planned")
SHEET = ("site", "version", "planned", "requested")
LEDGER = MASTER + ("final", "status")
TEAMS = ("Blue", "Gold")


def read(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = csv.DictReader(stream, strict=True)
        if tuple(table.fieldnames or ()) != columns:
            raise ValueError(f"{path.name}: unexpected header")
        for number, row in enumerate(table, 2):
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: invalid field count at record {number}")
            yield number, row


def write(path, columns, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(columns)
        out.writerows(rows)


def valid_day(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def load_master(path):
    plan = {}
    for number, row in read(path, MASTER):
        key = row["site"]
        if (not re.fullmatch(r"P[0-9]{3,8}", key) or key in plan
                or row["team"] not in TEAMS or not re.fullmatch(r"V[1-9][0-9]*", row["version"])
                or not valid_day(row["planned"])):
            raise ValueError(f"Bad or repeated master record {number}")
        plan[key] = row
    if not plan:
        raise ValueError("Empty visit list")
    return plan


def distribute(master, folder):
    """Produce blank forms. Never edit the original plan."""
    plan = load_master(master)
    folder.mkdir(parents=True, exist_ok=False)
    for team in TEAMS:
        selected = ((key, row["version"], row["planned"], "")
                    for key, row in plan.items() if row["team"] == team)
        write(folder / f"{team}.csv", SHEET, selected)


def merge(master, replies, folder):
    """Only an unambiguous change to the current version can alter a date."""
    plan = load_master(master)
    if not replies.is_dir():
        raise ValueError("Missing replies directory")
    votes, flags, issues = defaultdict(set), defaultdict(set), []
    for path in sorted(replies.glob("*.csv")):
        if path.stem not in TEAMS:
            raise ValueError("Only Blue.csv and Gold.csv are supported")
        for number, row in read(path, SHEET):
            key = row["site"]
            base = plan.get(key)
            if base is None:
                issue = "unknown_site"
            elif path.stem != base["team"]:
                issue = "wrong_team"
            elif row["version"] != base["version"]:
                issue = "stale"
            elif row["planned"] != base["planned"]:
                issue = "altered_plan"
            elif not row["requested"]:
                continue
            elif not valid_day(row["requested"]):
                issue = "invalid_date"
            else:
                votes[key].add(row["requested"])
                continue
            if base is not None:
                flags[key].add(issue)
            # Do not echo untrusted input into spreadsheet-readable output.
            issues.append((path.name, number, key if base is not None else "", issue))

    ledger, conflicts, totals = [], [], Counter()
    for key, row in plan.items():
        final = row["planned"]
        values = votes[key]
        if flags[key]:
            status = "blocked"
        elif len(values) > 1:
            status = "conflict"
        elif not values:
            status = "pending"
        else:
            final = next(iter(values))
            status = "unchanged" if final == row["planned"] else "changed"
        if len(values) > 1:
            conflicts.extend((key, value) for value in sorted(values))
        totals[status] += 1
        ledger.append((*row.values(), final, status))

    if folder.exists():
        raise FileExistsError(folder)
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder.parent) as temp:
        staging = Path(temp)
        write(staging / "plan.csv", LEDGER, ledger)
        write(staging / "issues.csv", ("file", "record", "site", "reason"), issues)
        write(staging / "conflicts.csv", ("site", "requested"), conflicts)
        staging.rename(folder)
    return dict(sorted(totals.items()))


def demo(folder):
    samples = Path(__file__).resolve().with_name("visits")
    master = samples / "plan.csv"
    folder.mkdir(parents=True, exist_ok=False)
    distribute(master, folder / "forms")
    return merge(master, samples / "replies", folder / "result")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest="action", required=True)
    cmds.add_parser("demo").add_argument("out", type=Path)
    for operation in ("split", "merge"):
        sub = cmds.add_parser(operation)
        sub.add_argument("master", type=Path)
        if operation == "merge":
            sub.add_argument("replies", type=Path)
        sub.add_argument("out", type=Path)
    args = cli.parse_args()
    if args.action == "demo":
        print(demo(args.out))
    elif args.action == "split":
        distribute(args.master, args.out)
    else:
        print(merge(args.master, args.replies, args.out))
