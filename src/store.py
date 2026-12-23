"""Read results from HBase through its REST server."""
import base64, json, time, urllib.request

BASE = "http://127.0.0.1:8080"


def b64(text):
    return base64.b64encode(text.encode()).decode()


def plain(text):
    return base64.b64decode(text).decode()


def scan(table, prefix="", batch=5000):
    """Return {row key: {column: value}} for all rows whose key starts with the prefix."""
    limits = f' startRow="{b64(prefix)}" endRow="{b64(prefix + chr(127))}"' if prefix else ""
    body = f'<Scanner batch="{batch}"{limits}/>'.encode()
    request = urllib.request.Request(f"{BASE}/{table}/scanner", data=body, method="PUT",
                                     headers={"Content-Type": "text/xml"})
    with urllib.request.urlopen(request, timeout=30) as r:
        scanner = r.headers["Location"]
    rows = {}
    while True:
        request = urllib.request.Request(scanner, headers={"Accept": "application/json"})
        with urllib.request.urlopen(request, timeout=60) as r:
            if r.status == 204:  # no more data
                break
            # One batch can end in the middle of a row, so cells are collected by key.
            for row in json.load(r)["Row"]:
                cells = rows.setdefault(plain(row["key"]), {})
                for c in row["Cell"]:
                    cells[plain(c["column"]).split(":", 1)[1]] = plain(c["$"])
    urllib.request.urlopen(urllib.request.Request(scanner, method="DELETE"), timeout=30).close()
    return rows


def medicines():
    return sorted(row["generic_name"] for row in scan("medicine_master").values())


def lookup(one, two):
    """Return (A, B, rows, milliseconds) for a pair. The order of the medicines does not matter."""
    a, b = sorted([one, two])
    start = time.perf_counter()
    found = scan("pair_index", f"{a}|{b}|")
    ms = (time.perf_counter() - start) * 1000
    rows = [{"reaction": v["reaction"].capitalize(), "score": float(v["score"]) if v.get("score") else None,
             "reports": int(v["reports"]), "pair_reports": int(v["pair_reports"]),
             "rate_pair": float(v["rate_pair"]), "rate_a": float(v["rate_a"]), "rate_b": float(v["rate_b"])}
            for _, v in sorted(found.items())]
    return a, b, rows, ms
