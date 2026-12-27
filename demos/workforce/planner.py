"""Balance indivisible store visits across approved routes. Standard library only."""
import argparse
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import re


@dataclass(frozen=True)
class Visit:
    visit: str
    owner: str
    minutes: int
    locked: bool
    eligible: tuple[str, ...]


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["visit", "owner", "minutes", "locked", "eligible"]:
            raise ValueError("Expected visit,owner,minutes,locked,eligible")
        for line, row in enumerate(reader, 2):
            if None in row or None in row.values() or row["locked"] not in ("0", "1"):
                raise ValueError(f"Bad row or lock on line {line}")
            yield Visit(row["visit"], row["owner"], int(row["minutes"]),
                        row["locked"] == "1", tuple(row["eligible"].split("|")))


def within(minutes, target):
    return 9 * target <= minutes * 10 <= 11 * target


def plan(visits, target=360):
    """Return one deterministic pass. Each visit can be reassigned at most once."""
    if type(target) is not int or target <= 0:
        raise ValueError("Target must be a positive integer in minutes")
    visits = list(visits)
    if not visits:
        raise ValueError("Empty visit list")
    totals = {v.owner: 0 for v in visits}
    seen = set()
    for v in visits:
        ids = (v.visit, v.owner, *v.eligible)
        if (v.visit in seen or any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", x) for x in ids)
                or type(v.minutes) is not int or v.minutes <= 0 or type(v.locked) is not bool
                or v.owner not in v.eligible or any(key not in totals for key in v.eligible)):
            raise ValueError(f"Invalid visit, duplicate ID or unknown route: {v.visit!r}")
        seen.add(v.visit)
        totals[v.owner] += v.minutes
    before = totals.copy()
    moves = {}
    for v in sorted(visits, key=lambda x: (-x.minutes, x.visit)):
        a = v.owner
        if v.locked or totals[a] <= target:
            continue
        options = []
        for b in sorted(set(v.eligible) - {a}):
            if totals[b] >= target or (totals[b] + v.minutes) * 10 > target * 11:
                continue
            gain = 2 * v.minutes * (totals[a] - totals[b] - v.minutes)
            # Never trade two acceptable routes for fewer acceptable routes.
            count_gain = (int(within(totals[a] - v.minutes, target))
                          + int(within(totals[b] + v.minutes, target))
                          - int(within(totals[a], target)) - int(within(totals[b], target)))
            if gain > 0 and count_gain >= 0:
                options.append((-count_gain, -gain, b))
        if options:
            dest = min(options)[2]
            totals[a] -= v.minutes
            totals[dest] += v.minutes
            moves[v.visit] = dest
    routes = [{"route": r, "before": before[r], "after": totals[r],
               "review": not within(totals[r], target)} for r in sorted(totals)]
    rows = [{"visit": v.visit, "from_route": v.owner, "to_route": moves.get(v.visit, v.owner),
             "minutes": v.minutes, "locked": int(v.locked)}
            for v in sorted(visits, key=lambda x: x.visit)]
    return {"target": target, "total_minutes": sum(totals.values()), "moves": len(moves),
            "within_before": sum(within(n, target) for n in before.values()),
            "within_after": sum(within(n, target) for n in totals.values()),
            "routes": routes, "assignments": rows}


def figure(report):
    """An accessible, standalone utilization chart with unrounded labels."""
    routes, target = report["routes"], report["target"]
    maximum = max([target * 1.15] + [max(x["before"], x["after"]) for x in routes])
    scale = 492 / maximum
    height = 172 + 54 * len(routes)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" role="img" aria-labelledby="heading desc">',
             '<title id="heading">Route workloads in minutes</title>',
             f'<desc id="desc">Inside the target band: {report["within_before"]} before and {report["within_after"]} after out of {len(routes)}. Synthetic example.</desc>',
             f'<rect width="760" height="{height}" rx="16" fill="#102a3b"/>',
             '<g font-family="Arial, Helvetica, sans-serif" fill="#f3f8fc">',
             '<text x="28" y="40" font-weight="bold" font-size="24">Workload by route · minutes</text>',
             '<text x="28" y="71" font-size="15" fill="#bdccf0">Before</text>',
             '<text x="99" y="71" font-size="15" fill="#62e5bf">After</text>',
             f'<text x="188" y="71" font-size="15">Shaded band · {target} min ±10%</text>',
             f'<rect x="{98+.9*target*scale:.1f}" y="90" width="{.2*target*scale:.1f}" height="{54*len(routes)}" fill="#315266"/>']
    for i, row in enumerate(routes):
        y = 100 + 54*i
        color = "#ffca76" if row["review"] else "#f3f8fc"
        parts.append(f'<text x="26" y="{y+22}" fill="{color}" font-size="16">{row["route"]}</text>')
        for k, hue, offset in [("before", "#acbde4", 0), ("after", "#62e5bf", 18)]:
            width = row[k] * scale
            parts.extend([f'<rect x="98" y="{y+offset}" width="{width:.1f}" height="12" rx="3" fill="{hue}"/>',
                          f'<text x="{106+width:.1f}" y="{y+offset+11}" font-size="13">{row[k]}</text>'])
        if row["review"]:
            parts.append(f'<text x="656" y="{y+22}" font-size="14" fill="#ffca76">Review</text>')
    parts.append(f'<text x="28" y="{height-35}" font-size="15">Synthetic schedule · {len(report["assignments"])} visits · {report["moves"]} moves · {report["total_minutes"]} min preserved</text></g></svg>')
    return "\n".join(parts) + "\n"


def export(report, folder):
    folder.mkdir(exist_ok=True, parents=True)
    for section in ["assignments", "routes"]:
        with (folder / f"{section}.csv").open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=report[section][0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(report[section])
    summary = {k:v for k,v in report.items() if not isinstance(v, list)}
    (folder / "summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8", newline="\n")
    (folder / "workload.svg").write_text(figure(report), encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("sample/visits.csv"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--target", type=int, default=360)
    opts = parser.parse_args()
    if any(opts.input.resolve() == (opts.output / name).resolve() for name in
           ("assignments.csv", "routes.csv", "summary.json", "workload.svg")):
        parser.error("Choose an output folder separate from the input file")
    print(export(plan(load(opts.input), opts.target), opts.output))
