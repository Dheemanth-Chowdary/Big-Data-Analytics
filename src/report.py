"""Write the final tables, charts and summary into the outputs folder."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

WORK, OUT = os.environ["WORK"], "/project/outputs"
BLUE, GREEN, ORANGE, INK = "#0B66B5", "#4B9B2A", "#E2561D", "#24323F"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK,
                     "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})

m = {}
with open(f"{WORK}/metrics.txt") as f:
    for line in f:
        k, _, v = line.strip().partition("=")
        m[k] = v
num = lambda k: int(m[k])

cols = ["medicine_a", "medicine_b", "reaction", "pair_reaction_reports", "pair_reports",
        "rate_pair", "rate_a_alone", "rate_b_alone", "pair_score"]
s = pd.read_csv(f"{WORK}/scores.tsv", sep="\t", names=cols, na_values=["\\N"],
                keep_default_na=False, encoding="utf-8")
s = s.sort_values(["pair_score", "pair_reaction_reports"], ascending=False)
s.to_csv(f"{OUT}/pair_scores.csv", index=False)
s.dropna(subset=["pair_score"]).head(50).to_csv(f"{OUT}/top_50_pairs.csv", index=False)

# Known interactions. Pairs with too few reports are listed too, with their real count.
known = pd.read_csv(f"{WORK}/known_counts.tsv", sep="\t", names=["a", "b", "reaction", "n"])
rows = []
for k in known.itertuples():
    hit = s[(s.medicine_a == k.a) & (s.medicine_b == k.b) & (s.reaction == k.reaction)]
    if hit.empty:
        rows.append([k.a, k.b, k.reaction, k.n, "", "Too few reports to score"])
    else:
        h = hit.iloc[0]
        result = "Higher with the pair" if h.pair_score > 1 else "Not higher with the pair"
        rows.append([k.a, k.b, k.reaction, int(h.pair_reaction_reports), round(h.pair_score, 2), result])
checks = pd.DataFrame(rows, columns=["medicine_a", "medicine_b", "reaction", "reports", "pair_score", "result"])
checks.to_csv(f"{OUT}/known_pair_check.csv", index=False)


def bars(ax, labels, values, color, fmt):
    ax.barh(labels, values, color=color)
    ax.invert_yaxis()
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    for i, v in enumerate(values):
        ax.text(v, i, " " + fmt.format(v), va="center")
    ax.margins(x=0.15)


meds = pd.read_csv(f"{WORK}/medicine_master.tsv", sep="\t", names=["id", "name", "n"], keep_default_na=False)
top = meds.sort_values("n", ascending=False).head(12)
fig, ax = plt.subplots(figsize=(9, 5))
bars(ax, top.name.str.capitalize(), top.n, BLUE, "{:,.0f}")
ax.set_title("Most reported medicines (raw reports)", loc="left", weight="bold")
fig.tight_layout(); fig.savefig(f"{OUT}/chart_top_medicines.png", dpi=150)

steps = [("Reports loaded", "reports_before_cleaning"), ("Latest version only", "after_latest_version_only"),
         ("Deleted cases removed", "after_deleted_cases_removed"),
         ("With studied medicines", "reports_with_studied_medicines"),
         ("Very long reports removed", "after_long_reports_removed"), ("Clean reports", "clean_reports")]
fig, ax = plt.subplots(figsize=(9, 3.6))
bars(ax, [a for a, _ in steps], [num(b) for _, b in steps], GREEN, "{:,.0f}")
ax.set_title("Reports left after each cleaning step", loc="left", weight="bold")
fig.tight_layout(); fig.savefig(f"{OUT}/chart_cleaning.png", dpi=150)

ok = checks[checks.pair_score != ""]
if len(ok):
    fig, ax = plt.subplots(figsize=(9, 4))
    bars(ax, [f"{r.medicine_a} + {r.medicine_b}\n{r.reaction}".capitalize() for r in ok.itertuples()],
         ok.pair_score.astype(float), ORANGE, "{:.2f}")
    ax.axvline(1, color=INK, lw=1, ls="--")
    ax.set_title("Pair Score of known interactions (dashed line = 1, no difference)", loc="left", weight="bold")
    fig.tight_layout(); fig.savefig(f"{OUT}/chart_known_pairs.png", dpi=150)

before, latest = num("reports_before_cleaning"), num("after_latest_version_only")
long_ones = num("reports_with_studied_medicines") - num("after_long_reports_removed")
repeats = num("after_long_reports_removed") - num("clean_reports")


def table(df):
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    rows = ["| " + " | ".join(str(x) for x in r) + " |" for r in df.itertuples(index=False)]
    return head + "\n".join(rows)


show = ["medicine_a", "medicine_b", "reaction", "pair_reaction_reports", "pair_score"]
t10 = s.dropna(subset=["pair_score"]).head(10)[show].round(2)
modules = ("01_collect", "02_clean", "03_mapreduce", "04_pair_score", "05_publish")
times = ", ".join(m["seconds_" + x] + " s" for x in modules)
text = f"""# MediAlert results

Data: FDA adverse event reports, {m['quarters']}

| Measure | Result |
|---|---|
| Raw data in HDFS | {m['raw_hdfs_mb']} MB |
| Reports loaded (DEMO) | {before:,} |
| Medicine rows (DRUG) | {num('raw_drug_rows'):,} |
| Reaction rows (REAC) | {num('raw_reac_rows'):,} |
| Medicines studied | {m['medicines_studied']} |
| Old case versions removed | {before - latest:,} ({(before - latest) / before:.2%}) |
| Deleted cases removed | {latest - num('after_deleted_cases_removed'):,} |
| Reports with a studied medicine | {num('reports_with_studied_medicines'):,} |
| Very long reports removed | {long_ones:,} |
| Repeated reports removed | {repeats:,} ({repeats / num('after_long_reports_removed'):.2%}) |
| Clean reports used | {num('clean_reports'):,} |
| MapReduce output rows | {num('count_rows'):,} |
| Medicine pairs scored | {num('pairs_scored'):,} |
| Pair and reaction scores | {num('scored_rows'):,} |
| Scores above 1 | {int((s.pair_score > 1).sum()):,} |
| Scores above 2 | {int((s.pair_score > 2).sum()):,} |
| HBase lookup, median | {m['lookup_ms_median']} ms |
| HBase lookup, slowest | {m['lookup_ms_max']} ms |
| Module times 1 to 5 | {times} |
| Total time | {num('seconds_total') / 60:.1f} minutes |

Rules: a report may list at most {m['max_medicines']} studied medicines and {m['max_reactions']} reactions.
A score needs at least {m['min_reports']} reports of the reaction with the pair,
and at least {m['min_alone']} with one of the medicines alone.

## Known interactions

{table(checks)}

## Ten highest scores

{table(t10)}

A high score is a pattern to investigate. It does not prove that the medicines caused the reaction.
Often the illness explains it. For example, aspirin and clopidogrel are given together after a stent,
so stent problems are reported with that pair because of the heart disease being treated.
"""
with open(f"{OUT}/summary.md", "w", encoding="utf-8") as f:
    f.write(text)
print(text)
