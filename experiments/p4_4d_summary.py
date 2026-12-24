"""Audit first signals and score both frozen predictions on all charges."""

import json
import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from time_space import check, digest


def score(a, k, q):
    return dict(
        first_zero=next((i for i, v in enumerate(a) if not v), 256),
        inversions=sum(x < y for x, y in zip(a, a[1:])),
        constant=int(all(a) or not any(a)),
        fp=a[:k].count(False),
        fn=a[k:].count(True),
        below=int(a[k - 1]) if 1 <= k <= 256 else None,
        at=int(a[k]) if k < 256 else None,
        original=int(a[q]),
        original_error=int(a[q] != (q < k)),
    )


def analyze(root, out):
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    meta = json.loads((root / "parity.json").read_text())
    check(digest(raw) == meta["sha256"] and len(meta["tests"]) == 20, "archive")
    lines = iter(
        line.split(b",") for line in raw.splitlines() if not line.startswith(b"T,")
    )
    rows = []
    for n, d, b in product(range(777001, 777065), range(12, 21, 2), (3, 4)):
        tag, num, delay, base, prior, h = next(lines)
        check(tag == b"S" and (int(num), int(delay), int(base)) == (n, d, b), "plan")
        pre = bytes.fromhex(h.decode())
        check(len(pre) == 148, "state")
        x, q0, e, w = pre[:4]
        D = (pre[60] * w + pre[4] * (64 - w) + 64 * x) // 128
        k = 4 * D
        uptake = min(12, 4 + x // 16, pre[64], 255 - e) if x else 0
        av = max(0, e + uptake - 2)
        signals, survival = [], []
        deaths, takes = [], []
        revivals = late = 0
        for q in range(256):
            tag, *data = next(lines)
            i, u, y, take, death, rev, y512, e512 = map(int, data)
            check(tag == b"Q" and i == q and u == 0, "charge/input")
            drive = D - x // 4 + u - q // 4 + av // 8
            check(y == (min(255, 16 * av + 15, max(0, drive)) if av else 0), "signal")
            check(bool(y512 or e512) == (not death or bool(rev)), "endpoint")
            signals.append(bool(y))
            survival.append(not death)
            deaths.append(death)
            takes.append(take)
            revivals += bool(rev)
            late += bool(take and death > take)
        row = dict(
            seed=n,
            delay=d,
            base=b,
            prior=int(prior),
            x=x,
            q=q0,
            energy=e,
            available=av,
            D=D,
            k=k,
            domain=int(not x and 1 <= av <= 7 and not int(prior)),
            revivals=revivals,
            death_after_take=late,
            silent_survival=sum(v and not s for s, v in zip(signals, survival)),
            signal_death=sum(s and not v for s, v in zip(signals, survival)),
        )
        for name, a in [("signal", signals), ("survival", survival)]:
            row.update({name + "_" + key: v for key, v in score(a, k, q0).items()})
        for label, j in [("below", k - 1), ("at", k), ("original", q0)]:
            row[label + "_take"] = takes[j] if 0 <= j < 256 else None
            row[label + "_death"] = deaths[j] if 0 <= j < 256 else None
        rows.append(row)
    check(next(lines, None) is None, "trailing records")
    out.mkdir(parents=True, exist_ok=True)
    save(out, "states.csv", rows)
    keys = ("delay", "base", "D", "available")
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in keys), []).append(r)
    totals = []
    for key, group in sorted(groups.items()):
        record = dict(zip(keys, key), states=len(group))
        for label in ("signal", "survival"):
            record[label + "_exact"] = sum(
                not (r[label + "_fp"] or r[label + "_fn"]) for r in group
            )
            for suffix in ("fp", "fn", "constant", "inversions", "original_error"):
                field = label + "_" + suffix
                record[field] = sum(r[field] for r in group)
        totals.append(record)
    save(out, "groups.csv", totals)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
