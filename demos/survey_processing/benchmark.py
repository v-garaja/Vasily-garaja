"""Reproducible timing of a complete in-memory survey table, without file I/O."""
import json
from time import perf_counter
from tracemalloc import start, stop, get_traced_memory
from survey import generate, tabulate

for n in [1000, 10000, 100000]:
    start()
    t = perf_counter()
    summary, long, info = tabulate(list(generate(n)))
    elapsed = perf_counter()-t
    peak = get_traced_memory()[1]
    stop()
    assert info["long_rows"] == 3*info["eligible"]
    assert abs(info["weight_sum"]-n) < .001
    print(json.dumps({"n":n,"seconds": round(elapsed,3),"peak_mib":round(peak/2**20,2),
                      "eligible":info["eligible"],"iterations":info["iterations"]}))
    del long
