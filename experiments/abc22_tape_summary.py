"""Descriptive comparisons, preserving pair multiplicity and distinct observations."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

from abc22_tape import archived, cohort
from cell_stability_summary import save
from time_space import check


def diffuse(r, source):
    return (
        r["w"] * r[source + "l"] + (64 - r["w"]) * r[source + "r"] + 64 * r["x"]
    ) // 128


def change(left, right):
    return ("none", "left", "right", "both")[bool(left) + 2 * bool(right)]


def counts(values):
    c = Counter(values)
    return {k: c[k] for k in ("none", "left", "right", "both")}


def main(root, out):
    pairs, labels = cohort()
    rows = {}
    with (root / "donors.csv").open() as f:
        for line in csv.DictReader(f):
            addr = line.pop("trial")
            k = bytes.fromhex(line.pop("key"))
            r = {name: int(v) for name, v in line.items()}
            check(addr not in rows and labels[addr] == r["target"], "trial")
            check(
                [r[a] for a in ("x", "w", "nl", "nr")] == [k[i] for i in (0, 4, 5, 6)],
                "signal",
            )
            r.update(
                dl=r["tl"] - r["nl"],
                dr=r["tr"] - r["nr"],
                fn=diffuse(r, "n"),
                ft=diffuse(r, "t"),
            )
            r.update(df=r["ft"] - r["fn"], changed=change(r["dl"], r["dr"]))
            rows[addr] = dict(trial=addr, key=k.hex(), **r)
    check(rows.keys() == labels.keys(), "coverage")
    for addr, n, d, k, times, _ in archived(labels):
        r = rows[addr]
        check(k.hex() == r["key"] and tuple(r[a] for a in "NJUV") == times, "archive")
    detail = []
    for i, (p, q) in enumerate(pairs, 1):
        a, b = rows[p], rows[q]
        check(a["key"] == b["key"] and a["fn"] == b["fn"], "intact")
        left, right = a["tl"] - b["tl"], a["tr"] - b["tr"]
        check(
            (left, right) == (a["dl"] - b["dl"], a["dr"] - b["dr"]),
            "signed differences",
        )
        detail.append(
            dict(
                pair=i,
                positive=p,
                negative=q,
                left=left,
                right=right,
                side=change(left, right),
                diffusion=a["ft"] - b["ft"],
            )
        )
    result = {}
    for y, name in enumerate(("negative", "positive")):
        subset = [r for r in rows.values() if r["target"] == y]
        result[name] = dict(
            total=len(subset),
            changes=counts(r["changed"] for r in subset),
            diffusion_changes=sum(r["df"] != 0 for r in subset),
            unresolved=len({r[name] for r in detail if r["side"] == "none"}),
            unresolved_diffusion=len({r[name] for r in detail if not r["diffusion"]}),
        )
    result["pairs"] = dict(
        total=len(detail),
        changes=counts(r["side"] for r in detail),
        diffusion_positive_higher=sum(r["diffusion"] > 0 for r in detail),
        diffusion_negative_higher=sum(r["diffusion"] < 0 for r in detail),
        diffusion_equal=sum(not r["diffusion"] for r in detail),
    )
    out.mkdir(exist_ok=True, parents=True)
    save(out, "pairs.csv", detail)
    save(out, "changes.csv", list(rows.values()))
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
