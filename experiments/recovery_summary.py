"""Generate per-position counts and paired window descriptions after parity."""

import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from recovery import groups, digest, check

root = Path(sys.argv[1])
raw = gzip.decompress((root / "runs.csv.gz").read_bytes())
meta = json.loads((root / "parity.json").read_text())
check(digest(raw) == meta["csv_sha256"], "csv")
pairs = groups(raw)
print(len(meta["tests"]), sum(t["ticks"] for t in meta["tests"]))
counts = Counter()
positions = {}
nms = "saved harmed both_alive both_dead postponed silent low low_saved high high_failed uptake_after_silence delayed_activity".split()
with (root / "windows.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        "seed h dose reference_death first last width blocks lead saved harmed".split()
    )
    for (s, h, b), table in pairs.items():
        ref = table[0]["death"]
        saved, harmed = [], []
        for d, r in table.items():
            dead = r["death"]
            counts["others"] += bool(r["others"])
            counts["probe_disagreement"] += (r["probe"] > r["control"]) == bool(dead)
            counts["active64_not_full_alive"] += not dead and r["active64"] < 64
            if not d:
                counts["dead_controls"] += bool(dead)
                continue
            c = positions.setdefault((h, b, d), Counter())
            silent = not r["x"]
            low = silent and r["e"] <= 2
            high = silent and not low
            if ref and not dead:
                saved.append(d)
            if not ref and dead:
                harmed.append(d)
            result = (
                ("both_dead" if dead else "saved")
                if ref
                else ("harmed" if dead else "both_alive")
            )
            c[result] += 1
            c["postponed"] += bool(ref and dead > ref)
            c["silent"] += silent
            c["low"] += low
            c["low_saved"] += low and not dead
            c["high"] += high
            c["high_failed"] += high and bool(dead)
            c["uptake_after_silence"] += silent and bool(r["uptake"])
            c["delayed_activity"] += not dead and r["active64"] < 64
            if low:
                counts["low_with_signal"] += bool(r["response"] or r["uptake"])
            if high:
                counts["high_with_signal"] += bool(r["response"])
                counts["high_with_uptake"] += bool(r["uptake"])
                counts["high_with_uptake_dead"] += bool(r["uptake"] and dead)
            if result == "saved":
                counts["saved_while_silent"] += silent
                counts["saved_with_uptake"] += bool(r["uptake"])
        blocks = sum(d - 1 not in saved for d in saved)
        writer.writerow(
            [
                s,
                h,
                b,
                ref,
                min(saved, default=""),
                max(saved, default=""),
                len(saved),
                blocks,
                ref - max(saved) if saved else "",
                " ".join(map(str, saved)),
                " ".join(map(str, harmed)),
            ]
        )
with (root / "map.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["h", "dose", "delay", *nms])
    for key, c in positions.items():
        check(sum(c[k] for k in nms[:4]) == 64, "outcomes")
        writer.writerow([*key, *[c[n] for n in nms]])
        counts.update(c)
print(counts)
with (root / "windows.csv").open() as file:
    windows = list(csv.DictReader(file))
for h, b in dict.fromkeys((h, b) for h, b, d in positions):
    subset = [r for r in windows if r["h"] == h and int(r["dose"]) == b]

    def span(k):
        vals = [int(r[k]) for r in subset if r[k] != ""]
        return (min(vals), median(vals), max(vals)) if vals else "-"

    print(
        h,
        b,
        "first,last,width,lead",
        *[span(k) for k in ("first", "last", "width", "lead")],
        "blocks",
        dict(Counter(r["blocks"] for r in subset)),
    )
    for k in ("saved", "harmed"):
        print(
            k,
            " ".join(
                f"{d}:{positions[h, b, d][k]}"
                for d in range(1, 33)
                if positions[h, b, d][k]
            ),
        )
