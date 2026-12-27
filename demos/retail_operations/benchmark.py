"""Time the entire synthetic pipeline and independently check the final ledger."""
import argparse
import hashlib
from pathlib import Path
import platform
from tempfile import TemporaryDirectory
import time
import tracemalloc

from reconcile import generate, read_table, LEDGER


def run(n, profile=False):
    with TemporaryDirectory() as tmp:
        work = Path(tmp) / "batch"
        if profile:
            tracemalloc.start()
        start = time.perf_counter()
        states = generate(work, n)
        seconds = time.perf_counter() - start
        peak = None
        if profile:
            peak = tracemalloc.get_traced_memory()[1] / 2**20
            tracemalloc.stop()
        result = work / "result" / "ledger.csv"
        total = 0
        for line, row in read_table(result, LEDGER):
            i = line - 2
            assert row["item"] == f"I{i:06d}"
            assert int(row["final"]) == 20 + i % 30 + (i % 5 - 2 if i % 20 >= 4 else 0)
            total += 1
        assert total == n == sum(states.values())
        with result.open("rb") as stream:
            digest = hashlib.sha256()
            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)
        return {"items": n, "seconds": round(seconds, 4), "peak_python_mib": round(peak, 2) if profile else None,
                "states": states, "ledger_sha256": digest.hexdigest()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--memory", action="store_true", help="Trace Python allocations, increasing elapsed time")
    cli.add_argument("sizes", nargs="*", type=int, default=[1000, 10000, 100000])
    opts = cli.parse_args()
    print(platform.system(), platform.python_version())
    for size in opts.sizes:
        print(run(size, opts.memory))
