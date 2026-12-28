"""Cross E4 and Q5 on J after 1146."""

import sys
import lzma
from pathlib import Path
from itertools import product
from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_j_161_162 import PAIR, SWEEP
from p4_j_e4_1491 import LEVELS
from p4_j_e4_1146 import CUT, SIZE
from p4_q34_grid import history
from p4_x4_1139 import WIDTH
from time_space import STABLE_CODES, check, compile_test, digest, verify

OLD = "9ea9a182921391beb364c75ed3cfa4331b40dcc76057d25765d0d1f6b8a3a12d"
GRID_SHA = "08637005b3ae44cdd071e9ef416c7e8d9b499dc09516f49beaad59814ac01cd3"
ENERGIES = range(171, 177)
CHARGES = (66, 67)
FIELDS = {"E4": 18, "Q5": 21}
AT = 1491 - 1147


def collect(root):
    raw = history("p4_j_e4_1491", SWEEP)
    old = history("p4_j_e4_1146", OLD)
    states = []
    for i, e in enumerate(PAIR):
        k = LEVELS.index(e) * WIDTH + CUT
        states.append(raw[k - 180 : k - 32])
        check(raw[k : k + SIZE] == old[i * SIZE : (i + 1) * SIZE], "intact")
    check(
        [tuple(s[j] for j in (16, 18, 20, 21, 68)) for s in states]
        == [(1, 171, 55, 66, 18), (3, 176, 56, 67, 14)],
        "cut",
    )
    grid = history("p4_j_176_grid", GRID_SHA)
    jobs = {}
    for e, q in product(ENERGIES, CHARGES):
        pre = bytearray(states[0])
        pre[18], pre[21] = e, q
        check(
            all(pre[j] == states[0][j] for j in range(148) if j not in (18, 21)),
            "fixed state",
        )
        jobs[e, q] = bytes(pre)
    check(len(set(jobs.values())) == 12, "grid")
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", ["0 0 " + s.hex() for s in jobs.values()])
    paths = {}
    for (key, pre), line in zip(jobs.items(), lines, strict=True):
        p = bytes.fromhex(line)[:SIZE]
        check(len(p) == SIZE, "width")
        for i in range(0, SIZE, 180):
            row = p[i : i + 180]
            check(row[144:148] == old[i + 144 : i + 148] and row[152] == 0, "rng/input")
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
        paths[key] = p
    check(
        paths[171, 66] == old[:SIZE]
        and paths[176, 66] == grid[:SIZE]
        and paths[176, 67] == grid[2 * SIZE : 3 * SIZE],
        "controls",
    )
    return jobs, paths, old[32:SIZE:180], old[SIZE + 32 : 2 * SIZE : 180]


def analyze(root, jobs, paths, a, b):
    check((a[AT], b[AT]) == (83, 84) and sum(x != y for x, y in zip(a, b)) == 30, "X8")
    check(
        [i for i, (x, y) in enumerate(zip(a, b)) if (x >= 84) != (y >= 84)] == [AT],
        "bit",
    )
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(paths.values())
    (out / "runs.xz").write_bytes(lzma.compress(raw))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    results = {}
    ticks = []
    for key, p in paths.items():
        s = p[32::180]
        r = dict(
            **{f: jobs[key][j] for f, j in FIELDS.items()},
            X8=s[AT],
            bit=int(s[AT] >= 84),
            exact84=int(s[AT] == 84),
            full=int(s == b),
        )
        events = {k: [] for k in ("match162", "match161", "third", "new", "other_bit")}
        for t, (x, y, z) in enumerate(zip(a, b, s, strict=True), 1147):
            if x != y:
                events[
                    "match162" if z == y else "match161" if z == x else "third"
                ].append(t)
            elif z != x:
                events["new"].append(t)
            if t != 1491 and (z >= 84) != (x >= 84):
                events["other_bit"].append(t)
            ticks.append(
                dict(
                    E4=key[0],
                    Q5=key[1],
                    tick=t,
                    X8=z,
                    bit=int(z >= 84),
                    ref161=x,
                    ref162=y,
                )
            )
        for name, dates in events.items():
            r[name] = len(dates)
            r[name + "_first"] = min(dates, default=None)
            r[name + "_last"] = max(dates, default=None)
        check((r["match162"] == 30 and not r["new"]) == bool(r["full"]), "exact")
        results[key] = r
    pairs = []
    for e, q in jobs:
        for lo in ((e - 1, q), (e, q - 1)):
            if lo not in jobs:
                continue
            left, right = paths[lo][32::180], paths[e, q][32::180]
            row = dict(E4_from=lo[0], Q5_from=lo[1], E4_to=e, Q5_to=q)
            for k in ("X8", "bit", "full"):
                row["delta_" + k] = results[e, q][k] - results[lo][k]
            for metric in ("X8", "bit"):
                dates = [
                    t
                    for t, (x, y) in enumerate(zip(left, right), 1147)
                    if (x != y if metric == "X8" else (x >= 84) != (y >= 84))
                ]
                row[metric + "_count"] = len(dates)
                row[metric + "_first"] = min(dates, default=None)
                row[metric + "_last"] = max(dates, default=None)
            pairs.append(row)
    check(len(pairs) == 16, "adjacent pairs")
    save(out, "pairs.csv", pairs)
    save(out, "summary.csv", list(results.values()))
    save(out, "ticks.csv", ticks)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, *collect(folder))
    verify()
