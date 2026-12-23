"""Reconstruct local activation and all survival intervals on the fixed grid."""

import json
import lzma
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from cell_stability_summary import save
from p4_grid_summary import local
from p4_mobile import TICKS, grid
from time_space import check, digest


@lru_cache(maxsize=16384)
def signals(state, stim):
    return bytes(local(state, v, v, stim)[0][0] for v in range(256))


def intervals(alive):
    starts = [v for v in range(256) if alive[v] and (not v or not alive[v - 1])]
    ends = [v for v in range(256) if alive[v] and (v == 255 or not alive[v + 1])]
    return list(zip(starts, ends, strict=True))


def read(root):
    meta = json.loads((root / "parity.json").read_text())
    check(len(meta["hashes"]) == 8 and len(meta["tests"]) == 32, "coverage")
    for lot, sha in enumerate(meta["hashes"]):
        raw = lzma.decompress((root / f"{lot + 1:02d}.txt.xz").read_bytes())
        check(digest(raw) == sha, "archive")
        for (n, d, t), line in zip(grid(lot), raw.splitlines(), strict=True):
            sn, sd, st, N, pre, data = line.split()
            check(
                (n, d, t) == (int(sn), int(sd), int(st)) and len(data) == 1280, "order"
            )
            D = int(N)
            frame = bytes.fromhex(pre.decode())
            x, q, e, w, pool = state = (*frame[:4], frame[64])
            stim = 128 * int(t == d + 1)
            phase = "censored" if not D else "prior" if D < t else "risk"
            check((phase == "prior") == (x == e == 0), "prior")
            if t == TICKS.start:
                natural = D
            check(natural == D, "reference")
            sig = signals(state, stim)
            check(
                sig == bytes(int(data[i : i + 2], 16) for i in range(0, 1280, 5)),
                "local signal",
            )
            dates = [int(data[i : i + 3], 16) for i in range(2, 1280, 5)]
            check(
                all(
                    v == D if phase == "prior" else v == 0 or t <= v <= 512
                    for v in dates
                ),
                "horizon",
            )
            alive = [not date for date in dates]
            spans = intervals(alive)
            A = next((v for v, y in enumerate(sig) if y), None)
            if phase == "risk":
                check(x == 0, "observed pre-extinction regime")
                predicted = (
                    max(0, 2 * (q // 4 + 1 - (e - 2) // 8 - stim)) if e > 2 else None
                )
                check(A == predicted, "activation formula")
            R = spans[0][0] if spans else None
            mismatch = sum(bool(y) and not ok for y, ok in zip(sig, alive))
            silent = sum(not y and ok for y, ok in zip(sig, alive))
            yield dict(
                seed=n,
                lot=lot + 1,
                d=d,
                t=t,
                D=D,
                phase=phase,
                delta=D - t if D else None,
                post=int(t > d + 1),
                x=x,
                q=q,
                e=e,
                w=w,
                pool=pool,
                input=stim,
                A=A,
                R=R,
                spans=" ".join(f"{a}-{b}" for a, b in spans),
                reversal=int(any(b < 255 for _, b in spans)),
                survive=sum(alive),
                transient=mismatch,
                silent=silent,
                date49=dates[49],
                date50=dates[50],
                date53=dates[53],
                date54=dates[54],
            )


def metrics(rows):
    rs = [r["R"] for r in rows if r["R"] is not None]
    return dict(
        total=len(rows),
        seeds=len({r["seed"] for r in rows}),
        no_R=len(rows) - len(rs),
        R_min=min(rs, default=None),
        R_max=max(rs, default=None),
        no_A=sum(r["A"] is None for r in rows),
        same_finite=sum(r["A"] is not None and r["A"] == r["R"] for r in rows),
        different=sum(r["A"] != r["R"] for r in rows),
        reversal=sum(r["reversal"] for r in rows),
        transient_rows=sum(bool(r["transient"]) for r in rows),
        silent_rows=sum(bool(r["silent"]) for r in rows),
        transient_arms=sum(r["transient"] for r in rows),
        silent_arms=sum(r["silent"] for r in rows),
        deaths=sum(256 - r["survive"] for r in rows),
    )


def moves(rows):
    for a, b in zip(rows, rows[1:]):
        if b["t"] == TICKS.start or b["phase"] != "risk":
            continue
        check(a["phase"] == "risk" and a["D"] == b["D"], "sequence")
        restricted = all(
            not r["x"] and not r["input"] and r["q"] >= 8 and 3 <= r["e"] <= 9
            for r in (a, b)
        )

        def shift(k):
            if a[k] is None:
                return "none" if b[k] is None else "gain"
            if b[k] is None:
                return "loss"
            return str(b[k] - a[k])

        yield dict(
            seed=a["seed"],
            d=a["d"],
            t=a["t"],
            delta=a["delta"],
            restricted=int(restricted),
            A0=a["A"],
            A1=b["A"],
            R0=a["R"],
            R1=b["R"],
            shift_A=shift("A"),
            shift_R=shift("R"),
        )


def main(root, out):
    rows = list(read(root))
    risk = [r for r in rows if r["phase"] == "risk"]
    out.mkdir(exist_ok=True, parents=True)
    save(out, "trials.csv", rows)
    summary = []
    for phase in ("risk", "post", "prior", "censored"):
        group = (
            [r for r in risk if r["post"]]
            if phase == "post"
            else [r for r in rows if r["phase"] == phase]
        )
        summary.append(dict(group=phase, **metrics(group)))
    save(out, "summary.csv", summary)
    for name, fields in (
        ("ticks", ("t",)),
        ("remaining", ("delta",)),
        ("charge", ("q",)),
        ("energy", ("e",)),
        ("states", ("delta", "q", "e", "x", "input", "post")),
    ):
        groups = defaultdict(list)
        for r in risk:
            groups[tuple(r[f] for f in fields)].append(r)
        save(
            out,
            name + ".csv",
            [
                dict(**dict(zip(fields, k)), **metrics(groups[k]))
                for k in sorted(groups)
            ],
        )
    changes = list(moves(rows))
    save(out, "moves.csv", changes)
    counts = Counter((r["restricted"], r["shift_A"], r["shift_R"]) for r in changes)
    save(
        out,
        "shifts.csv",
        [
            dict(restricted=k[0], shift_A=k[1], shift_R=k[2], count=v)
            for k, v in sorted(counts.items())
        ],
    )
    contrasts = []
    for t, v in ((22, 53), (23, 49)):
        for phase in ("all", "risk", "prior", "censored"):
            group = [r for r in rows if r["t"] == t and phase in ("all", r["phase"])]
            c = Counter((bool(r[f"date{v}"]), bool(r[f"date{v + 1}"])) for r in group)
            contrasts.append(
                dict(
                    t=t,
                    low=v,
                    group=phase,
                    total=len(group),
                    prevented=c[True, False],
                    induced=c[False, True],
                    both_live=c[False, False],
                    both_dead=c[True, True],
                )
            )
    save(out, "contrasts.csv", contrasts)
    print(summary[0])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
