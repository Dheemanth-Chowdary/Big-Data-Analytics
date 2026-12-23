"""MapReduce reducer. Adds the counts of each key. Also works as the combiner."""
import io, sys

COMBINE = len(sys.argv) > 1 and sys.argv[1] == "combine"
stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline="\n")


def emit(key, total):
    if key is not None:
        shown = key if COMBINE else key.replace("|", "\t")
        stdout.write(f"{shown}\t{total}\n")


current, total = None, 0
for line in stdin:
    key, _, value = line.rstrip("\n").rpartition("\t")
    if key != current:
        emit(current, total)
        current, total = key, 0
    total += int(value)
emit(current, total)
stdout.flush()
