"""Check that every score reached HBase, and measure how long a lookup takes."""
import os, statistics
import store

work = os.environ["WORK"]
pairs, expected = set(), 0
with open(f"{work}/scores.tsv", encoding="utf-8") as f:
    for line in f:
        a, b = line.split("\t")[:2]
        pairs.add((a, b))
        expected += 1
actual = len(store.scan("pair_index"))
print(f"HBase check: Hive rows={expected}, HBase rows={actual}")
assert actual == expected, "Row counts differ"
sample = sorted(pairs)[:: max(1, len(pairs) // 100)][:100]
times = []
for a, b in sample:
    *_, rows, ms = store.lookup(b, a)
    assert rows, f"No rows for {a} + {b}"
    times.append(ms)
with open(f"{work}/metrics.txt", "a") as f:
    f.write(f"hbase_rows={actual}\npairs_scored={len(pairs)}\n")
    f.write(f"lookup_ms_median={statistics.median(times):.1f}\nlookup_ms_max={max(times):.1f}\n")
print(f"{len(times)} lookups: median {statistics.median(times):.1f} ms, slowest {max(times):.1f} ms")
