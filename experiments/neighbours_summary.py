"""Report paired changes independently for each history and dose."""

import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

from neighbours import CASES, blocks, check, digest

root = Path(sys.argv[1])
raw = gzip.decompress((root / "runs.csv.gz").read_bytes())
meta = json.loads((root / "parity.json").read_text())
check(digest(raw) == meta["csv_sha256"], "csv")
print(len(meta["tests"]), sum(t["ticks"] for t in meta["tests"]))
rows = {}
arms = "NJGDKZT"
for row in csv.DictReader(raw.decode().splitlines()):
    key = (int(row["seed"]), row["h"], int(row["dose"]), row["arm"], int(row["d"]))
    check(key not in rows, "duplicate")
    r = {k: int(v) for k, v in row.items() if k not in ("h", "arm")}
    check(r["weighted"] == r["w"] * r["left"] + (64 - r["w"]) * r["right"], "input")
    check(r["e16"] == r["e"] + r["uptake16"] - r["cost16"] - r["basal16"], "energy")
    rows[key] = r
check(len(rows) == 64 * 5 * 7 * 32, "grid")


def window(table):
    return {d for d, r in table.items() if r["ref"] and not r["death"]}


def shape(w):
    return "ECF"[min(2, blocks(w))]


def text(w):
    return " ".join(map(str, sorted(w)))


matrix = [i + j for i in "ECF" for j in "ECF"]
fields = (
    matrix
    + " shared gain loss holes_filled holes_total FC_preserved FC_trimmed ref_alive ref_changed ref_mixed saved harmed both_alive both_dead width_FC_N width_FC_arm".split()
)
with (
    (root / "summary.csv").open("w", newline="") as out,
    (root / "windows.csv").open("w", newline="") as windows,
):
    totals = csv.writer(out, lineterminator="\n")
    totals.writerow(["case", "arm", *fields])
    details = csv.writer(windows, lineterminator="\n")
    details.writerow(
        "case seed arm transition blocks width positions gained lost holes_filled ref_alive".split()
    )
    for h, b in CASES:
        case = h + str(b)
        for arm in arms:
            c = Counter()
            for s in range(733001, 733065):
                ref = {d: rows[s, h, b, "N", d] for d in range(1, 33)}
                table = {d: rows[s, h, b, arm, d] for d in ref}
                a, w = window(ref), window(table)
                change = shape(a) + shape(w)
                c[change] += 1
                holes = set(range(min(a), max(a) + 1)) - a if a else set()
                if a and w:
                    c["shared"] += 1
                    c["gain"] += len(w - a)
                    c["loss"] += len(a - w)
                    c["holes_filled"] += len(holes & w)
                    c["holes_total"] += len(holes)
                if change == "FC":
                    c["FC_trimmed" if a - w else "FC_preserved"] += 1
                    c["width_FC_N"] += len(a)
                    c["width_FC_arm"] += len(w)
                alive = {d for d, r in table.items() if not r["ref"]}
                c["ref_alive"] += len(alive)
                c["ref_mixed"] += 0 < len(alive) < 32
                for d, r in table.items():
                    c["ref_changed"] += bool(r["ref"]) != bool(ref[d]["ref"])
                    outcome = (
                        ("both_dead" if r["death"] else "saved")
                        if r["ref"]
                        else ("harmed" if r["death"] else "both_alive")
                    )
                    c[outcome] += 1
                details.writerow(
                    [
                        case,
                        s,
                        arm,
                        change,
                        blocks(w),
                        len(w),
                        text(w),
                        text(w - a),
                        text(a - w),
                        text(holes & w),
                        text(alive),
                    ]
                )
            check(sum(c[k] for k in matrix) == 64, "pairs")
            totals.writerow([case, arm, *[c[k] for k in fields]])
            print(
                case,
                arm,
                " ".join(k + str(c[k]) for k in matrix if c[k]),
                "saved",
                c["saved"],
                "ref_alive",
                c["ref_alive"],
                "FC_preserved",
                c["FC_preserved"],
            )
