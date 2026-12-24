"""Evaluate reception landmarks without counting previous events as forecasts."""

import json
import lzma
import sys
from collections import Counter
from pathlib import Path
from p4_quiet4_score import MODELS, fit, groups, load, save

OLD = Path("docs/reports/data/p4_quiet4/train/tables.json")
GROUPS = ("before", "at", "early", "resumed", "silent", "signal")
COHORTS = {"R": GROUPS[4:], "S": GROUPS[3:], "allS": GROUPS[2:]}


def cases(root, first):
    rows = load(root, first)
    lines = lzma.decompress((root / "scan.txt.xz").read_bytes()).splitlines()
    for row, line in zip(
        rows, (item for item in lines if item.startswith(b"L,")), strict=True
    ):
        r = row["delay"] + 1
        t, death, resume = row["t"], row["death"], row["resume"]
        b = bytes.fromhex(line.split(b",")[4].decode())
        x, q, e = b[5 * r : 5 * r + 3]
        already = int(0 < resume <= r)
        if death and death <= r:
            group = "before" if death < r else "at"
        elif not t or t > r:
            group = "early"
        elif already:
            group = "resumed"
        else:
            group = "signal" if x else "silent"
        row.pop("state")
        row.update(
            r=r,
            group=group,
            already=already,
            X=x,
            oldEQ=row["EQ"],
            E=e,
            Q=q,
            EQ=f"{e}-{q}",
        )
    return rows


def report(rows, tables, out):
    old = json.loads(OLD.read_text())
    scores = []
    ambiguity = []
    for name, allowed in COHORTS.items():
        target = name[-1]
        sub = [r for r in rows if r["group"] in allowed]
        bins = groups(sub, "EQ", target)
        mixed = [v for v in bins.values() if v[0] and v[1]]
        ambiguity.append(
            dict(
                cohort=name,
                keys=len(bins),
                mixed=len(mixed),
                observations=sum(sum(v.values()) for v in mixed),
                floor=sum(min(v.values()) for v in mixed),
            )
        )
        for model in (*MODELS, *(["oldEQ"] if name != "allS" else [])):
            table = old[target + "EQ"] if model == "oldEQ" else tables[name][model]
            trained = all(sum(v[i] for v in table.values()) for i in (0, 1))
            for split in ["total", *allowed] if model == "EQ" else ["total"]:
                sample = [r for r in sub if split == "total" or r["group"] == split]
                c = Counter()
                unknown = Counter()
                for r in sample:
                    key = str(r[model])
                    if key not in table:
                        unknown[key] += 1
                    pred = table.get(key, [0, 0, 0])[2]
                    c[r[target], pred] += 1
                    r[name + "_" + model] = pred
                tp, fn, tn, fp = c[1, 1], c[1, 0], c[0, 0], c[0, 1]
                p, n = tp + fn, tn + fp
                scores.append(
                    dict(
                        cohort=name,
                        model=model,
                        split=split,
                        tp=tp,
                        fp=fp,
                        tn=tn,
                        fn=fn,
                        new_keys=len(unknown),
                        unseen=sum(unknown.values()),
                        both_train=int(trained),
                        num=tp * n + tn * p,
                        den=2 * p * n,
                    )
                )
    save(out / "scores.csv", scores)
    save(out / "conflicts.csv", ambiguity)
    for r in rows:
        for name in COHORTS:
            for model in MODELS:
                r.setdefault(name + "_" + model, None)
            if name != "allS":
                r.setdefault(name + "_oldEQ", None)


def main(root, out, frozen=None):
    rows = cases(root, 774001 if frozen else 773001)
    out.mkdir(parents=True, exist_ok=True)
    stats = []
    for group in GROUPS:
        sub = [r for r in rows if r["group"] == group]
        stats.append(
            dict(
                group=group,
                count=len(sub),
                already=sum(r["already"] for r in sub),
                future=sum(r["resume"] > r["r"] for r in sub),
                transient=sum(bool(r["resume"] and r["death"]) for r in sub),
                survive=sum(r["S"] for r in sub),
            )
        )
    save(out / "groups.csv", stats)
    if frozen:
        report(rows, json.loads(frozen.read_text()), out)
    else:
        tables = {}
        for name, allowed in COHORTS.items():
            fitted = fit([r for r in rows if r["group"] in allowed])
            tables[name] = {m: fitted[name[-1] + m] for m in MODELS}
        (out / "tables.json").write_text(
            json.dumps(tables, indent=2, sort_keys=True) + "\n"
        )
    save(out / "cases.csv", rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
