"""Cross four fields on J at E4=176 after 1146."""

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
FIELDS = {"X4": 16, "X5": 20, "Q5": 21, "R4": 68}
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
    jobs = {}
    for flags in product((0, 1), repeat=4):
        pre = bytearray(states[0])
        pre[18] = 176
        key = frozenset(f for f, b in zip(FIELDS, flags) if b)
        for f in key:
            pre[FIELDS[f]] = states[1][FIELDS[f]]
        check(
            {i for i in range(148) if pre[i] != states[0][i]}
            == {18} | {FIELDS[f] for f in key},
            "fields",
        )
        jobs[key] = bytes(pre)
    check(
        len(set(jobs.values())) == 16 and jobs[frozenset(FIELDS)] == states[1], "grid"
    )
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
        paths[frozenset()] == old[2 * SIZE : 3 * SIZE]
        and paths[frozenset(FIELDS)] == old[SIZE : 2 * SIZE],
        "controls",
    )
    return jobs, paths, old[32:SIZE:180], old[SIZE + 32 : 2 * SIZE : 180]


def label(key):
    return "+".join(f for f in FIELDS if f in key) or "none"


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
            fields=label(key),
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
                    fields=label(key),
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
    for test in ("bit", "exact84", "full"):
        hits = [k for k in results if results[k][test]]
        for k, r in results.items():
            r[test + "_minimal"] = int(k in hits and not any(h < k for h in hits))
            r[test + "_lost_by"] = " ".join(
                label(j) for j in results if k in hits and k < j and j not in hits
            )
        print(
            test,
            len(hits),
            "minimal",
            [label(k) for k in hits if results[k][test + "_minimal"]],
            "common",
            label(frozenset.intersection(*hits)),
        )
    save(out, "summary.csv", list(results.values()))
    save(out, "ticks.csv", ticks)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, *collect(folder))
    verify()
