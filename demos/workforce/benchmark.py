"""Repeat the fictional schedule in independent territories, measure planning only."""
import argparse
from pathlib import Path
import time
import tracemalloc
from planner import Visit, load, plan


def expand(example, rows):
    for block in range(rows//len(example)):
        tag = f"Z{block}_"
        for v in example:
            yield Visit(tag+v.visit, tag+v.owner, v.minutes, v.locked,
                        tuple(tag+k for k in v.eligible))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[1000,10000,100000])
    opts = parser.parse_args()
    base = list(load(Path(__file__).parent/"sample"/"visits.csv"))
    for n in opts.sizes:
        if n < len(base) or n % len(base):
            parser.error("Use positive multiples of 20")
        tracemalloc.start()
        start = time.perf_counter()
        report = plan(expand(base,n))
        elapsed = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        assert report["total_minutes"] == 2880*(n//20)
        assert report["within_after"] == 6*(n//20)
        print(f"{n} visits | {elapsed:.3f} s | {peak/(1024**2):.2f} MiB Python peak", flush=True)
        del report
