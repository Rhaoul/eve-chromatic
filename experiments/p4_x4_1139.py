"""Exchange only cell 4 signal after tick 1139, using archived duration controls."""

import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_q34_1139 import SHA, effects, pack
from p4_q34_grid import GRID, SPAN, history
from time_space import STABLE_CODES, check, compile_test, digest, verify

CUT = 7 * 180
WIDTH = SPAN - CUT
LABELS = "AHJB"


def collect(root):
    raw = history("p4_q34_grid", SHA)
    base = {}
    for n, i in product((6, 7), range(4)):
        start = (4 * GRID.index((255, n)) + i) * SPAN
        base[n, i] = raw[start : start + SPAN]
    jobs = {}
    for swap, n, i in product((False, True), (6, 7), range(4)):
        src = base[n, i][CUT - 180 : CUT - 32]
        donor = base[13 - n, i][CUT - 180 : CUT - 32]
        check(src[16] == (85 if n == 6 else 255), "source X4")
        pre = bytearray(src)
        if swap:
            pre[16] = donor[16]
        check(
            [j for j in range(148) if pre[j] != src[j]] == ([16] if swap else []),
            "swap",
        )
        jobs[swap, n, i] = bytes(pre)
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", ["0 0 " + s.hex() for s in jobs.values()])
    paths = {}
    for key, line in zip(jobs, lines, strict=True):
        swap, n, i = key
        pre = jobs[key]
        path = bytes.fromhex(line)[:WIDTH]
        check(len(path) == WIDTH and (swap or path == base[n, i][CUT:]), "control")
        for j in range(0, WIDTH, 180):
            row = path[j : j + 180]
            check(
                row[144:148] == raw[CUT + j + 144 : CUT + j + 148] and row[152] == 0,
                "rng/input",
            )
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
        paths[key] = path
    return paths


def match(x, d, r):
    if x == d:
        return "common" if d == r else "donor"
    return "receiver" if x == r else "other"


def series(path, field):
    if field == "bit":
        return bytes(x >= 84 for x in path[32::180])
    return path[4 * int(field[1:]) + "XQE".index(field[0]) :: 180]


def analyze(root, paths):
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(paths.values())
    (out / "runs.xz").write_bytes(lzma.compress(raw))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    checkpoints, summary = [], []
    fields = [f"{f}{c}" for c in (3, 4, 5) for f in "XQE"] + ["X8", "bit"]
    for field, n in product(fields, (6, 7)):
        t = 1491 if field in ("X8", "bit") else 1140
        meta = dict(field=field, tick=t, receiver=n, donor=13 - n)
        groups = [(True, n), (False, 13 - n), (False, n)]
        x, d, r = [
            [series(paths[s, k, i], field)[t - 1140] for i in range(4)]
            for s, k in groups
        ]
        row = dict(
            **meta,
            observed=pack(x),
            target=pack(d),
            baseline=pack(r),
            level=match(x, d, r),
            by_state=pack(match(*v) for v in zip(x, d, r)),
        )
        for key in ("Q3", "Q4", "interaction"):
            observed, target, baseline = [effects(*v)[key] for v in (x, d, r)]
            row[key] = pack(observed)
            row[key + "_match"] = match(observed, target, baseline)
        checkpoints.append(row)
        print(
            field,
            n,
            pack(x),
            pack(d),
            pack(r),
            row["level"],
            row["Q3_match"],
            row["Q4_match"],
        )
        if t == 1491:
            for i, label in enumerate(LABELS):
                values, donor, receiver = [
                    series(paths[s, k, i], field) for s, k in groups
                ]
                result = dict(field=field, receiver=n, state=label)
                for name, ref in (("donor", donor), ("self", receiver)):
                    dates = [
                        j for j, (a, b) in enumerate(zip(values, ref), 1140) if a != b
                    ]
                    result[name + "_count"] = len(dates)
                    result[name + "_first"] = min(dates, default=None)
                    result[name + "_last"] = max(dates, default=None)
                summary.append(result)
    save(out, "checkpoints.csv", checkpoints)
    save(out, "summary.csv", summary)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, collect(folder))
    verify()
