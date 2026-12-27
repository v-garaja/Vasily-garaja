"""Small independent example: choose visit counts and minutes on fixed routes."""
import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, fields
from pathlib import Path
import re


@dataclass(frozen=True)
class Stop:
    route: str
    site: str
    budget: int
    visits: int
    minutes: int
    min_visits: int
    max_visits: int
    min_minutes: int
    max_minutes: int
    step: int
    required: int
    locked: int

    def options(self):
        """A required stop must keep at least one visit. A lock fixes both values."""
        if self.locked:
            return [(self.visits, self.minutes)]
        return [(n, t)
                for n in range(max(self.min_visits, self.required), self.max_visits + 1)
                for t in (range(self.min_minutes, self.max_minutes + 1, self.step)
                          if n else [self.minutes])]

    def validate(self):
        if not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", x)
                   for x in (self.route, self.site)):
            raise ValueError("Invalid route or site ID")
        if not (self.required in (0, 1) and self.locked in (0, 1)
                and 0 <= self.min_visits <= self.visits <= self.max_visits <= 30
                and self.visits >= self.required
                and 1 <= self.min_minutes <= self.minutes <= self.max_minutes <= 480
                and self.step > 0 and (self.minutes - self.min_minutes) % self.step == 0
                and 0 < self.budget <= 10080):
            raise ValueError(f"Invalid visit plan or bounds for {self.site}")


def read_plan(path):
    names = [f.name for f in fields(Stop)]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != names:
            raise ValueError("Unexpected columns")
        for line, row in enumerate(reader, 2):
            if len(row) != len(names):
                raise ValueError(f"Invalid field count on line {line}")
            yield Stop(*row[:2], *map(int, row[2:]))


def choose(stops):
    """For each reachable time keep the fewest changed stops, then smallest churn."""
    budget = stops[0].budget
    states = {0: (0, 0, ())}
    original = [(s.visits, s.minutes) for s in stops]
    for s in stops:
        next_states = {}
        pairs = s.options()
        for used, (changes, churn, history) in states.items():
            for n, t in pairs:
                total = used + n * t
                if total > budget:
                    continue
                candidate = (changes + int((n, t) != (s.visits, s.minutes)),
                             churn + abs(n * t - s.visits * s.minutes), history + ((n, t),))
                if total not in next_states or candidate < next_states[total]:
                    next_states[total] = candidate
        states = next_states
        if not states:
            # Keep the original with an explicit warning. Never silently drop a stop.
            return original, "infeasible_keep_original"
    best = max(states)
    return states[best][2], "on_target" if best == budget else "below_target"


def plan(stops):
    routes, seen = defaultdict(list), set()
    for stop in stops:
        stop.validate()
        if stop.site in seen:
            raise ValueError("Duplicate site")
        seen.add(stop.site)
        group = routes[stop.route]
        if group and group[0].budget != stop.budget:
            raise ValueError("Conflicting route budgets")
        group.append(stop)
    if not routes:
        raise ValueError("Empty plan")
    output = []
    for route in sorted(routes):
        group = sorted(routes[route], key=lambda s: s.site)
        assignment, status = choose(group)
        before = sum(s.visits * s.minutes for s in group)
        after = sum(n * t for n, t in assignment)
        for s, (n, t) in zip(group, assignment):
            delta = n * t - s.visits * s.minutes
            output.append(dict(route=route, site=s.site, required=s.required, locked=s.locked,
                               visits_before=s.visits, visits_after=n, minutes_before=s.minutes,
                               minutes_after=t, delta_minutes=delta, route_before=before,
                               route_after=after, route_budget=s.budget, status=status))
    return output


def run(source, destination):
    if source.resolve() == destination.resolve() or (
            destination.exists() and source.samefile(destination)):
        raise ValueError("Output must be separate from input")
    rows = plan(read_plan(source))
    destination.parent.mkdir(exist_ok=True, parents=True)
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("sample/plan.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/plan.csv"))
    args = parser.parse_args()
    result = run(args.input, args.output)
    for r in {x["route"]: x for x in result}.values():
        print(f'{r["route"]}: {r["route_before"]} -> {r["route_after"]} min, '
              f'budget {r["route_budget"]} | {r["status"]}')
