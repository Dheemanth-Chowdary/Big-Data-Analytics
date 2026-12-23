"""Read MapReduce output on stdin and print the count of each known interaction (0 if it never appears)."""
import sys

with open("/project/config/known_pairs.tsv", encoding="utf-8") as f:
    known = {tuple(line.rstrip("\n").split("\t")): 0 for line in f if line.strip()}
for line in sys.stdin.buffer:
    if line.startswith(b"P\t"):
        _, a, b, reaction, n = line.decode("utf-8", "replace").rstrip("\n").split("\t")
        if (a, b, reaction) in known:
            known[a, b, reaction] = int(n)
for key, n in known.items():
    print(*key, n, sep="\t")
