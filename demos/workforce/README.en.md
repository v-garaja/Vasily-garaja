# Field team scheduling

## Visit counts and visit length on fixed routes

[Input](sample/plan.csv) · [Before and after](results/plan.csv) · [Python](visit_plan.py)

Run `python visit_plan.py`. Nine fictional sites have fixed routes, with separate visit count and duration limits. Dynamic programming maximises scheduled minutes up to each budget and favours fewer changes on ties. Three changes bring routes A, B and C to target. Route D needs at least 225 minutes with only 200 available. It keeps its original schedule for review. The small discrete example excludes travel and time windows. Its rules are independent of any client implementation.

## Alternative scenario · reassigning visits

[Русский](README.md) · [Input](sample/visits.csv) · [Assignments](results/assignments.csv) · [Route checks](results/routes.csv)

A field manager needs to balance a shift while keeping every store visit. The fictional schedule contains **20 visits across eight routes**. Each visit has a duration, a list of eligible routes and a lock flag. The target is 360 minutes per route, with a tolerance of 10%.

**Two moves bring six routes into range, up from two.** The plan still contains all 2,880 minutes of work. Two routes need a manager's review.

![Route workloads in minutes. The shaded band marks the target interval.](results/workload.svg)

## What changes

| Visit | Move | Minutes | Workload of the pair, before → after |
|---|---|---:|---|
| D03 | R1 → R2 | 120 | 480 and 240 → 360 and 360 |
| D13 | R5 → R6 | 90 | 450 and 270 → 360 and 360 |

R7 and R8 remain outside the band. Moving D18 would balance them, but the visit is locked. The manager can review the lock or retain both assignments.

## Run locally

Use Python 3.10 or later. All imports are from the standard library. Run these commands from the repository root.

```bash
python planner.py
python -m unittest -v
python benchmark.py --sizes 1000 10000 100000
```

The first command refreshes `results/`. For a separate scenario, run `python planner.py --target 390 --output scenario390`.

- `sample/visits.csv` holds a unique `visit` ID, the original route `owner`, a positive integer duration in `minutes`, a `locked` flag (0 or 1) and a pipe-separated list of `eligible` routes. Every eligible route must appear in the owner column. IDs start with an ASCII letter or digit and may also contain hyphens or underscores.
- `results/assignments.csv` records the original and final route for every visit. In `results/routes.csv`, the `review` flag marks out-of-band routes.
- [summary.json](results/summary.json) contains the key metrics. Open [workload.svg](results/workload.svg) in a browser to view the chart.

## Decision rule

```mermaid
flowchart LR
    A["Visits"] --> B["Validate IDs and eligibility"]
    B --> C["Sum minutes by route"]
    C --> D["Score allowed moves"]
    D --> E["Plan and summary"]
    D --> F["Review queue"]
```

The planner considers longer visits first and breaks ties by ID. Moving a visit of length m from a route with workload A to one with workload B reduces the sum of squared deviations from a common target by **2m(A − B − m)**. This gain must be positive. The receiving route must stay at or below 110% of target, and the number of routes in range cannot fall. Among eligible destinations, the planner favors the largest increase in routes in range, then the largest gain, then the lowest route ID.

This deterministic single-pass heuristic cannot guarantee a global optimum. It omits travel time, time windows, pairwise swaps and varying shift lengths. Input order does not affect the result. All data and outcomes are synthetic.

## Verification

**21 of 21 tests passed locally**. They cover time and visit conservation, permissions, locks, both inclusive boundaries, invalid input, order independence, tie-breaking and agreement with the committed output files. [Benchmark notes](BENCHMARK.md) cover up to 100,000 visits. The [GitHub Actions workflow](.github/workflows/test.yml) checks the tests and regenerated files on pushes and pull requests.
