"""Recount all natural references, energy minima and adjacent-cut tests."""

import json
import lzma
import sys
from itertools import product
from pathlib import Path
from collections import Counter
from cell_stability_summary import save
from p4_delay_slope import FIRST, check, digest


def analyze(root, out):
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    check(
        digest(raw) == json.loads((root / "parity.json").read_text())["sha256"],
        "archive",
    )
    lines = iter(line for line in raw.splitlines() if not line.startswith(b"T,"))
    refs, profiles, pairs = [], [], []
    for n, d in product(range(FIRST, FIRST + 64), range(1, 33)):
        tag, seed, delay, stop, h = next(lines).split(b",")
        check(tag == b"N" and int(seed) == n and int(delay) == d, "reference order")
        stop = int(stop)
        b = bytes.fromhex(h.decode())
        check(len(b) == 64, "window")
        previous = None
        count = intervals = 0
        for j in range(32):
            c = d + 1 + j
            if b[2 * j] or not b[2 * j + 1]:
                previous = None
                continue
            count += 1
            rows = []
            for e in range(1, 65):
                fields = next(lines).split(b",")
                check(
                    fields[0] == b"L"
                    and tuple(map(int, fields[1:5])) == (n, d, c, e)
                    and len(fields) == 15,
                    "grid",
                )
                rows.append(tuple(map(int, fields[5:])))
            f = rows[0][4]
            predicted = 2 * (f - c) + 1 if f else 0
            valid = 1 <= predicted <= 64
            live = [not row[2] for row in rows]
            m = next((k for k, v in enumerate(live, 1) if v), 0)
            profiles.append(
                dict(
                    seed=n,
                    delay=d,
                    cut=c,
                    F=f,
                    predicted=predicted,
                    minimum=m,
                    level_test=int(valid and m > 0),
                    level_failure=int(valid and m > 0 and predicted != m),
                    monotone=int(live == sorted(live)),
                    survivors=sum(live),
                    earlier=sum(0 < row[1] < f + 1 for row in rows) if f else 0,
                    transient=sum(bool(row[1] and row[2]) for row in rows),
                    revival=sum(bool(row[3]) for row in rows),
                    first_at_min=rows[m - 1][0] if m else 0,
                    take_at_min=rows[m - 1][1] if m else 0,
                )
            )
            if previous:
                intervals += 1
                last, old = previous
                dif = m - last if m and last else None
                aligned = sum(row[5] for row in old[2:])
                check(all(row[5] in (0, 1) for row in old[2:]), "alignment")
                for a, z in zip(old[2:], rows[:-2], strict=True):
                    if a[5]:
                        check(a[:4] == z[:4] and a[6:] == z[6:], "identical future")
                pairs.append(
                    dict(
                        seed=n,
                        delay=d,
                        cut=c - 1,
                        previous=last,
                        minimum=m,
                        step=dif,
                        censored=int(dif is None),
                        failure=int(dif is not None and dif != -2),
                        aligned=aligned,
                        comparisons=62,
                        date_diff=sum(a[2] != z[2] for a, z in zip(old[2:], rows[:-2])),
                        outcome_diff=sum(
                            bool(a[2]) != bool(z[2]) for a, z in zip(old[2:], rows[:-2])
                        ),
                    )
                )
            previous = m, rows
        refs.append(
            dict(
                seed=n,
                delay=d,
                death=stop,
                dead_by_r=int(0 < stop <= d + 1),
                cuts=count,
                intervals=intervals,
                no_cut=int(not count),
                no_pair=int(not intervals),
            )
        )
    check(next(lines, None) is None, "trailing records")
    summary = []
    for d in range(1, 33):
        a, b, c = (
            [r for r in data if r["delay"] == d] for data in (refs, profiles, pairs)
        )
        record = dict(delay=d, refs=len(a))
        for data, keys in (
            (a, "dead_by_r cuts intervals no_cut no_pair"),
            (b, "level_test level_failure survivors earlier transient revival"),
            (c, "censored failure aligned comparisons date_diff outcome_diff"),
        ):
            for k in keys.split():
                record[k] = sum(r[k] for r in data)
        record["nonmonotone"] = sum(not r["monotone"] for r in b)
        summary.append(record)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [
        ("references", refs),
        ("cuts", profiles),
        ("pairs", pairs),
        ("summary", summary),
    ]:
        save(out, name + ".csv", data)
    print(Counter(r["step"] for r in pairs))


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
