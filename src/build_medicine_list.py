"""Build two lists from the DRUG table: the most reported medicines, and the raw names that map to them.

FAERS gives a typed name (DRUGNAME) and an active ingredient (PROD_AI). We use the
ingredient to map brand names, such as COUMADIN, to one generic name, such as WARFARIN.
"""
import collections, csv, glob, os

WORK = os.environ["WORK"]
TOP_N = 100
SALTS = {"SODIUM", "POTASSIUM", "CALCIUM", "MAGNESIUM", "HYDROCHLORIDE", "HYDROBROMIDE", "MALEATE",
         "MESYLATE", "BESYLATE", "TARTRATE", "BITARTRATE", "SULFATE", "PHOSPHATE", "ACETATE", "CITRATE",
         "FUMARATE", "SUCCINATE", "OXALATE", "DIHYDRATE", "MONOHYDRATE", "TRIHYDRATE", "ANHYDROUS",
         "HEMIHYDRATE", "DISODIUM", "MONOSODIUM", "CHLORIDE", "TOSYLATE", "BISULFATE"}
MINERALS = {"SODIUM", "POTASSIUM", "CALCIUM", "MAGNESIUM", "FERROUS", "FERRIC", "ZINC", "LITHIUM",
            "ALUMINUM", "AMMONIUM", "BARIUM", "COPPER", "MANGANESE"}
TOO_VAGUE = {"UNSPECIFIED INGREDIENT", "HERBALS", "VITAMINS", "COSMETICS", "DEVICE", "MINERALS",
             "DIETARY SUPPLEMENT", "PLACEBO", "INVESTIGATIONAL PRODUCT"}


def generic(ingredient):
    parts = set()
    for part in ingredient.upper().split("\\"):
        words = part.replace("|", " ").split()
        while len(words) > 1 and words[-1] in SALTS and words[-2] not in MINERALS:
            words.pop()
        if words:
            parts.add(" ".join(words))
    return " / ".join(sorted(parts))


def clean(raw):
    return raw.strip().upper()


names = collections.defaultdict(collections.Counter)
reports = collections.defaultdict(set)
for path in sorted(glob.glob(f"{WORK}/faers/drug/*.txt")):
    with open(path, encoding="utf-8", errors="replace") as f:
        header = f.readline().rstrip("\r\n").lower().split("$")
        i_id, i_name, i_ai = (header.index(c) for c in ("primaryid", "drugname", "prod_ai"))
        for line in f:
            row = line.rstrip("\r\n").split("$")
            if len(row) <= i_ai or not row[i_ai].strip():
                continue
            g = generic(row[i_ai])
            if g and g not in TOO_VAGUE:
                names[clean(row[i_name])][g] += 1
                reports[g].add(row[i_id])

with open("/project/config/known_pairs.tsv", encoding="utf-8") as f:
    must_have = {m for line in f if line.strip() for m in line.rstrip("\n").split("\t")[:2]}
ranked = sorted(reports, key=lambda g: (-len(reports[g]), g))
chosen = ranked[:TOP_N] + [g for g in ranked[TOP_N:] if g in must_have]
chosen_set = set(chosen)

with open(f"{WORK}/medicine_master.tsv", "w", encoding="utf-8", newline="") as f:
    for i, g in enumerate(chosen, 1):
        f.write(f"{i}\t{g}\t{len(reports[g])}\n")
count = 0
with open(f"{WORK}/medicine_names.tsv", "w", encoding="utf-8", newline="") as f:
    for raw in sorted(names):
        g = names[raw].most_common(1)[0][0]
        if g in chosen_set and "\t" not in raw and 0 < len(raw) <= 600:
            count += 1
            f.write(f"{count}\t{raw}\t{g}\n")
print(f"Medicines chosen: {len(chosen)}. Raw names mapped to them: {count}")
