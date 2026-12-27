"""Reproducible, synthetic survey calibration. Run with Python 3.10+."""
import csv
import json
from pathlib import Path
from math import isclose, isfinite
from random import Random

ROOT = Path(__file__).resolve().parent
TARGETS = {"age": {"18-34": .45, "35+": .55}, "area": {"A": .60, "B": .40}}
OPTIONS = ("search", "store", "friend")


def generate(n=1200):
    """Fictional panel. Routing is by visit, not by whether an option was ticked."""
    rng = Random(727)
    for i in range(n):
        young = rng.random() < .68
        a = rng.random() < (.75 if young else .38)
        eligible = rng.random() < (.80 if a else .52)
        row = dict(id=f"R{i+1:06}", age="18-34" if young else "35+",
                   area="A" if a else "B", visited=str(int(eligible)))
        for key, rate in zip(OPTIONS, (.79 if young else .33, .24 if young else .61, .30)):
            row[key] = str(int(rng.random() < rate)) if eligible else ""
        yield row


def validate(rows):
    if not rows:
        raise ValueError("Empty sample")
    seen = set()
    for r in rows:
        if not r["id"].strip() or r["id"] in seen:
            raise ValueError("Missing or repeated ID")
        seen.add(r["id"])
        if r["visited"] not in ("0", "1"):
            raise ValueError("Invalid routing flag")
        allowed = ("0", "1") if r["visited"] == "1" else ("",)
        if any(r[k] not in allowed for k in OPTIONS):
            raise ValueError("Response contradicts routing")


def rake(rows, targets=TARGETS, tol=1e-10, limit=200):
    n = len(rows)
    if not n or not targets:
        raise ValueError("Missing rows or targets")
    groups = []
    for field, margins in targets.items():
        if not isclose(sum(margins.values()), 1, abs_tol=1e-12, rel_tol=0):
            raise ValueError("Margins must sum to 1")
        if {r[field] for r in rows} != set(margins):
            raise ValueError("Unsupported or missing category")
        for value, share in margins.items():
            if not isfinite(share) or share <= 0:
                raise ValueError("Invalid target")
            groups.append(([i for i, r in enumerate(rows) if r[field] == value], n * share))
    weights = [1.] * n
    for step in range(1, limit + 1):
        for ids, total in groups:
            multiplier = total / sum(weights[i] for i in ids)
            for i in ids:
                weights[i] *= multiplier
        gap = max(abs(sum(weights[i] for i in ids) - total) / n for ids, total in groups)
        if gap <= tol and all(isfinite(w) and w > 0 for w in weights):
            return weights, step, gap
    raise ValueError("Calibration did not converge")


def tabulate(rows):
    validate(rows)
    weights, steps, gap = rake(rows)
    base = [(r, w) for r, w in zip(rows, weights) if r["visited"] == "1"]
    denom = sum(w for _, w in base)
    if not base:
        raise ValueError("No respondents eligible")
    long = [dict(id=r["id"], channel=k, selected=int(r[k]), weight=round(w, 10))
            for r, w in base for k in OPTIONS]
    result = []
    for key in OPTIONS:
        selected = [w for r, w in base if r[key] == "1"]
        result.append(dict(channel=key, base_n=len(base), selected_n=len(selected),
                           raw_pct=round(100*len(selected)/len(base), 2),
                           weighted_pct=round(100*sum(selected)/denom, 2)))
    info = dict(n=len(rows), eligible=len(base), long_rows=len(long), iterations=steps,
                max_margin_gap=round(gap, 12), weight_sum=round(sum(weights), 6),
                kish_n_eff_full=round(sum(weights)**2 / sum(w*w for w in weights), 2))
    return result, long, info


def save(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def chart(result):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="320" viewBox="0 0 760 320">',
           '<title>Channel mentions among visitors, percent. Synthetic.</title>',
           '<rect width="760" height="320" fill="#f3f6f7"/>',
           '<g font-family="Arial,sans-serif" fill="#122d42" font-size="16">',
           '<text x="24" y="34" font-size="21">How visitors found us · synthetic multiple choice</text>',
           '<text x="24" y="65" fill="#456386">Raw %</text><text x="114" y="65" fill="#007267">Weighted %</text>']
    for i, r in enumerate(result):
        y = 93 + 74*i
        svg.append(f'<text x="24" y="{y+22}">{r["channel"].title()}</text>')
        for j, (field, color) in enumerate([("raw_pct", "#456386"), ("weighted_pct", "#007267")]):
            v, top = r[field], y + j*23
            svg.append(f'<rect x="135" y="{top}" width="{5*v:.2f}" height="17" rx="3" fill="{color}"/>')
            svg.append(f'<text x="{145+5*v:.2f}" y="{top+14}">{v:.2f}%</text>')
    return "\n".join(svg+['</g></svg>'])+"\n"


def main():
    demo = ROOT / "data" / "sample.csv"
    demo.parent.mkdir(exist_ok=True)
    if not demo.exists():
        save(demo, list(generate()))
    with demo.open(encoding="utf-8", newline="") as f:
        result, long, info = tabulate(list(csv.DictReader(f)))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    save(out / "channels.csv", result)
    save(out / "long.csv", long)
    (out / "quality.json").write_text(json.dumps(info, indent=2)+"\n", encoding="utf-8", newline="\n")
    (out / "channels.svg").write_text(chart(result), encoding="utf-8", newline="\n")
    print(info, result)


if __name__ == "__main__":
    main()
