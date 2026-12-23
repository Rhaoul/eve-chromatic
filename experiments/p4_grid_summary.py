"""Recalculate the two local transitions and retain every outcome, including prior deaths."""

import json
import lzma
import sys
from collections import Counter, defaultdict
from pathlib import Path

from cell_stability_summary import save
from p4_grid import FIRST, grid
from time_space import check, digest

CATEGORIES = ("prior", "both_dead", "both_live", "prevented", "induced")
ARMS = ("N", "v53", "v54")


def local(state, left, right, stimulus):
    x, q, e, w, pool = state
    uptake = min(12, 4 + x // 16, 255 - e, pool) if x else 0
    available = max(0, e + uptake - 2)
    diffuse = (w * left + (64 - w) * right + 64 * x) // 128
    drive = diffuse - x // 4 + stimulus - q // 4 + available // 8
    signal = min(255, available * 16 + 15, max(0, drive)) if available else 0
    energy = available - signal // 16
    charge = max(0, min(255, q - 8 + signal // 8))
    # Only symmetric signals are imposed at 22, so the weight for 23 stays fixed.
    return (signal, charge, energy, w, min(64, pool - uptake + 6)), uptake


def decode(raw):
    for (n, d), line in zip(grid(), raw.splitlines(), strict=True):
        sn, sd, death, hexstate, *values = line.split()
        pre = bytes.fromhex(hexstate.decode())
        check(
            (int(sn), int(sd)) == (n, d) and len(pre) == 148 and len(values) == 22,
            "layout",
        )
        N = int(death)
        state = (*pre[:4], pre[64])
        x, q, e, w, pool = state
        stim = 128 * int(d == 21)
        profile = int(
            x == 0 and 105 <= q <= 107 and (e, w, pool, stim) == (4, 32, 64, 0)
        )
        check((0 < N < 22) == (x == e == 0), "prior")
        if d == 22:
            late = pre
        if d >= 22:
            check(late == pre, "late states")
        r = dict(
            seed=n,
            lot=1 + (n - FIRST) // 64,
            d=d,
            x=x,
            q=q,
            e=e,
            w=w,
            pool=pool,
            input22=stim,
            profile=profile,
            N=N,
        )
        for i, v in enumerate((53, 54)):
            end, left, right, x22, e22, a22, x23, e23, a23, x512, e512 = map(
                int, values[11 * i : 11 * i + 11]
            )
            s, u = local(state, v, v, stim)
            z, b = local(s, left, right, 128 * int(d == 22))
            check(
                (s[0], s[2], u, z[0], z[2], b) == (x22, e22, a22, x23, e23, a23),
                "local replay",
            )
            check(bool(end) == (x512 == e512 == 0) and 0 <= end <= 512, "endpoint")
            check(
                (0 < end <= 22) == (x22 == e22 == 0)
                and (0 < end <= 23) == (x23 == e23 == 0),
                "early outcomes",
            )
            if 0 < N < 22:
                check(end == N, "preserve prior date")
            r[f"v{v}"] = end
            for field, value in zip(
                ("x22", "e22", "uptake22", "x23", "e23", "uptake23", "x512", "e512"),
                (x22, e22, a22, x23, e23, a23, x512, e512),
            ):
                r[f"{field}_{v}"] = value
        a, b = r["v53"], r["v54"]
        r["contrast"] = (
            "prior"
            if 0 < N < 22
            else ("both_live", "induced", "prevented", "both_dead")[
                2 * bool(a) + bool(b)
            ]
        )
        r["step01"] = int(r["x22_53"] == 0 and r["x22_54"] == 1)
        yield r


def aggregate(rows):
    counts = Counter(r["contrast"] for r in rows)
    return dict(
        total=len(rows),
        seeds=len({r["seed"] for r in rows}),
        seeds_prevented=len({r["seed"] for r in rows if r["contrast"] == "prevented"}),
        **{c: counts[c] for c in CATEGORIES},
        step01=sum(r["step01"] for r in rows),
        **{a + "_dead": sum(bool(r[a]) for r in rows) for a in ARMS},
        **{
            a + "_rescued_vs_N": sum(bool(r["N"]) and not r[a] for r in rows)
            for a in ARMS[1:]
        },
        **{
            a + "_lost_vs_N": sum(not r["N"] and bool(r[a]) for r in rows)
            for a in ARMS[1:]
        },
    )


def main(root, out):
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.txt.xz").read_bytes())
    check(digest(raw) == meta["native_sha256"], "digest")
    rows = list(decode(raw))
    out.mkdir(exist_ok=True, parents=True)
    save(out, "trials.csv", rows)
    summary = []
    for group, select in [
        ("all", lambda r: True),
        ("d01_21", lambda r: r["d"] <= 21),
        ("d22_32", lambda r: r["d"] >= 22),
        ("profile", lambda r: r["profile"]),
        ("outside", lambda r: not r["profile"]),
        ("step01", lambda r: r["step01"]),
        ("other_step", lambda r: not r["step01"]),
        ("N_live", lambda r: not r["N"]),
        ("N_dead", lambda r: r["N"]),
    ]:
        summary.append(dict(group=group, **aggregate([r for r in rows if select(r)])))
    save(out, "summary.csv", summary)
    for name, fields in [
        ("delays", ("d",)),
        ("lots", ("lot",)),
        ("states", ("x", "q", "e", "w", "pool", "input22")),
    ]:
        by = defaultdict(list)
        for r in rows:
            by[tuple(r[f] for f in fields)].append(r)
        save(
            out,
            name + ".csv",
            [dict(**dict(zip(fields, k)), **aggregate(by[k])) for k in sorted(by)],
        )
    outcomes = Counter(tuple(r[a] for a in ARMS) for r in rows)
    save(
        out,
        "times.csv",
        [dict(zip(ARMS, k), count=outcomes[k]) for k in sorted(outcomes)],
    )
    print(summary[0])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
