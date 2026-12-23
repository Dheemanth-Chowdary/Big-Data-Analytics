"""MapReduce mapper. Word Count, but the "word" is a medicine (S) or a medicine pair (P) plus a reaction.

Input : report <tab> medicine|medicine <tab> reaction|reaction
Output: S|medicine|-|reaction <tab> 1   and   P|medicine A|medicine B|reaction <tab> 1
The special reaction *ALL* counts every report, which gives the totals for the rates.
"""
import io, itertools, sys

with open("ignored_reactions.txt", encoding="utf-8") as f:
    IGNORED = {line.strip() for line in f if line.strip()}

stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline="\n")
for line in stdin:
    fields = line.rstrip("\n").split("\t")
    if len(fields) != 3:
        continue
    medicines = sorted(set(filter(None, fields[1].split("|"))))
    reactions = [r for r in set(fields[2].split("|")) if r and r not in IGNORED]
    reactions.append("*ALL*")
    for r in reactions:
        for m in medicines:
            stdout.write(f"S|{m}|-|{r}\t1\n")
        for a, b in itertools.combinations(medicines, 2):
            stdout.write(f"P|{a}|{b}|{r}\t1\n")
stdout.flush()
