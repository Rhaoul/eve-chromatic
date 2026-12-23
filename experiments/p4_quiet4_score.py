"""Fit integer voting tables or apply them without refitting."""

import csv
import json
import lzma
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time_space import check, digest

MODELS = ("constant", "E", "Q", "EQ")


def save(path, rows):
    with path.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load(root, first):
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    check(
        digest(raw) == json.loads((root / "parity.json").read_text())["sha256"],
        "archive",
    )
    grid = product(range(first, first + 128), range(1, 33))
    rows = []
    for line in raw.splitlines():
        if line.startswith(b"T,"):
            continue
        tag, n, d, death, h, t, state = line.split(b",")
        n, d, death, t = map(int, (n, d, death, t))
        b = bytes.fromhex(h.decode())
        check(tag == b"L" and next(grid) == (n, d) and len(b) == 2563, "layout")
        x, q, e, r, u = [b[j::5] for j in range(5)]
        check(
            t == ((x[:-1].find(bytes(4)) + 4) if bytes(4) in x[:-1] else 0),
            "first silence",
        )
        check(
            death == next((i for i in range(1, 513) if not x[i] and not e[i]), 0),
            "death",
        )
        for a, c, p, v in zip(x[:-1], e[:-1], r, u, strict=True):
            check(v == (min(12, 4 + a // 16, p, 255 - c) if a else 0), "uptake")
        if t:
            payload = bytes.fromhex(state.decode())
            check(len(payload) == 148 and payload[:3] == b[5 * t : 5 * t + 3], "state")
        status = "missing" if not t else "dead" if death and death <= t else "valid"
        resume = next((i + 1 for i in range(t, 512) if u[i]), 0) if t else 0
        rows.append(
            dict(
                seed=n,
                delay=d,
                t=t,
                status=status,
                E=e[t],
                Q=q[t],
                EQ=f"{e[t]}-{q[t]}",
                constant="all",
                received=int(d + 1 <= t),
                state=state.decode(),
                resume=resume,
                death=death,
                R=int(bool(resume)),
                S=int(not death),
            )
        )
    check(next(grid, None) is None, "coverage")
    return rows


def groups(rows, key, target):
    bins = defaultdict(Counter)
    for row in rows:
        bins[str(row[key])][row[target]] += 1
    return bins


def fit(rows):
    tables = {}
    for target in ("R", "S"):
        p = sum(row[target] for row in rows)
        n = len(rows) - p
        for model in MODELS:
            tables[target + model] = {
                k: [v[0], v[1], int(v[1] * n > v[0] * p)]
                for k, v in groups(rows, model, target).items()
            }
    return tables


def score(rows, tables, out):
    summary = []
    conflicts = []
    for target in ("R", "S"):
        for model in MODELS:
            table = tables[target + model]
            for row in rows:
                row[target + model] = table.get(str(row[model]), [0, 0, 0])[2]
            for split in ["all", "received", "pending"] if model == "EQ" else ["all"]:
                sub = [
                    r
                    for r in rows
                    if split == "all" or r["received"] == (split == "received")
                ]
                c = Counter((r[target], r[target + model]) for r in sub)
                tp, fn, tn, fp = c[1, 1], c[1, 0], c[0, 0], c[0, 1]
                p, n = tp + fn, tn + fp
                unseen = [r for r in sub if str(r[model]) not in table]
                summary.append(
                    dict(
                        target=target,
                        model=model,
                        split=split,
                        tp=tp,
                        fn=fn,
                        tn=tn,
                        fp=fp,
                        new_keys=len({r[model] for r in unseen}),
                        unseen=len(unseen),
                        numerator=tp * n + tn * p,
                        denominator=2 * n * p,
                    )
                )
        for key in ("EQ", "state"):
            bins = groups(rows, key, target)
            mixed = [v for v in bins.values() if v[0] and v[1]]
            conflicts.append(
                dict(
                    target=target,
                    key=key,
                    distinct=len(bins),
                    mixed=len(mixed),
                    observations=sum(sum(v.values()) for v in mixed),
                    floor=sum(min(v.values()) for v in mixed),
                )
            )
    save(out / "scores.csv", summary)
    save(out / "conflicts.csv", conflicts)


def main(root, out, frozen=None):
    out.mkdir(parents=True, exist_ok=True)
    rows = load(root, 772001 if frozen else 771001)
    valid = [r for r in rows if r["status"] == "valid"]
    print(Counter(r["status"] for r in rows), Counter((r["R"], r["S"]) for r in valid))
    if frozen:
        tables = json.loads(frozen.read_text())
        score(valid, tables, out)
        for r in rows:
            for k in tables:
                r.setdefault(k, None)
    else:
        (out / "tables.json").write_text(
            json.dumps(fit(valid), indent=2, sort_keys=True) + "\n"
        )
    save(out / "cases.csv", rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
