"""Download FAERS quarterly files from the FDA and unpack the tables we need."""
import os, re, shutil, sys, time, urllib.request, zipfile

DATA = "/project/data"
OUT = os.path.join(os.environ["WORK"], "faers")
URL = "https://fis.fda.gov/content/Exports/faers_ascii_{}.zip"
WANTED = {"DEMO": "demo", "DRUG": "drug", "REAC": "reac", "OUTC": "outc", "DELETE": "deleted"}


def good_zip(path):
    try:
        with zipfile.ZipFile(path) as z:
            return z.testzip() is None
    except (OSError, zipfile.BadZipFile):
        return False


def fetch(quarter):
    path = os.path.join(DATA, f"faers_ascii_{quarter}.zip")
    if good_zip(path):
        print(f"Already downloaded: {path}")
        return path
    for attempt in range(1, 6):
        try:
            print(f"Downloading {URL.format(quarter)} (attempt {attempt})")
            request = urllib.request.Request(URL.format(quarter), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=120) as r, open(path + ".part", "wb") as f:
                shutil.copyfileobj(r, f)
            if good_zip(path + ".part"):
                os.replace(path + ".part", path)
                return path
            print("The file is not a complete ZIP")
        except OSError as e:
            print("Download problem:", e)
        time.sleep(5 * attempt)
    sys.exit(f"Could not download {quarter}. Download it in a browser from "
             f"https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html "
             f"and save it as data/faers_ascii_{quarter}.zip")


def main():
    quarters = [q.lower() for q in sys.argv[1:]]
    if not quarters or any(not re.fullmatch(r"20\d\dq[1-4]", q) for q in quarters):
        sys.exit("Give quarters such as 2026q3")
    shutil.rmtree(OUT, ignore_errors=True)
    for folder in WANTED.values():
        os.makedirs(os.path.join(OUT, folder))
    for q in quarters:
        found = set()
        with zipfile.ZipFile(fetch(q)) as z:
            for name in z.namelist():
                base = os.path.basename(name).upper()
                for prefix, folder in WANTED.items():
                    if base.startswith(prefix) and base.endswith(".TXT"):
                        with z.open(name) as src, open(os.path.join(OUT, folder, f"{q}.txt"), "wb") as dst:
                            shutil.copyfileobj(src, dst)
                        found.add(prefix)
        missing = {"DEMO", "DRUG", "REAC", "OUTC"} - found
        if missing:
            sys.exit(f"{q}: missing tables {sorted(missing)}")
        print(f"{q}: unpacked {sorted(found)}")


main()
