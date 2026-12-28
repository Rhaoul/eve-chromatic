"""Cross cell 4 signal, charge and energy after 1139 in configuration J."""

import lzma
import sys
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_q34_1139 import SHA
from p4_q34_grid import GRID, SPAN, history
from p4_x4_1139 import CUT, WIDTH, LABELS
from time_space import STABLE_CODES, check, compile_test, digest, verify

OLD = "f4a6b85f009ec8e7c008b7b1ef904ea34f1883ea46ddbb9d33d47d741f97fda1"
MASKS = ("", "X", "Q", "E", "XQ", "XE", "QE", "XQE")
AT = 1491 - 1140


def collect(root):
    raw = history("p4_q34_grid", SHA)
    old = history("p4_x4_1139", OLD)
    base = {}
    i = LABELS.index("J")
    for n in (6, 7):
        start = (4 * GRID.index((255, n)) + i) * SPAN
        base[n] = raw[start : start + SPAN]
    jobs = {}
    for n, mask in product((6, 7), MASKS):
        src = base[n][CUT - 180 : CUT - 32]
        donor = base[13 - n][CUT - 180 : CUT - 32]
        pre = bytearray(src)
        positions = [16 + "XQE".index(k) for k in mask]
        for j in positions:
            pre[j] = donor[j]
        check([j for j in range(148) if pre[j] != src[j]] == positions, "swap")
        jobs[n, mask] = bytes(pre)
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", ["0 0 " + s.hex() for s in jobs.values()])
    paths, unique = {}, {}
    for key, line in zip(jobs, lines, strict=True):
        n, mask = key
        pre = jobs[key]
        path = bytes.fromhex(line)[:WIDTH]
        check(len(path) == WIDTH and unique.setdefault(pre, path) == path, "repeat")
        if not mask:
            check(path == base[n][CUT:], "grid")
        if mask in ("", "X"):
            k = (8 * int(mask == "X") + 4 * (n - 6) + i) * WIDTH
            check(path == old[k : k + WIDTH], "previous experiment")
            check(path[180 * AT + 32] == (84 if mask else 83), "reference")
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
    print(len(unique), "unique states")
    return jobs, paths


def analyze(root, jobs, paths):
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(paths.values())
    (out / "runs.xz").write_bytes(lzma.compress(raw))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    summary, ticks = [], []
    for key, path in paths.items():
        n, mask = key
        pre = jobs[key]
        meta = dict(receiver=n, swap=mask or "none")
        x = path[32::180]
        result = dict(
            **meta,
            X4=pre[16],
            Q4=pre[17],
            E4=pre[18],
            donor_state=int(pre == jobs[13 - n, ""]),
            X8=x[AT],
            bit=int(x[AT] >= 84),
        )
        for t, val in enumerate(x, 1140):
            ticks.append(dict(**meta, tick=t, X8=val, bit=int(val >= 84)))
        for m in (6, 7):
            ref = paths[m, ""][32::180]
            for field in ("X8", "bit"):
                a, b = (
                    (x, ref)
                    if field == "X8"
                    else (bytes(v >= 84 for v in s) for s in (x, ref))
                )
                dates = [t for t, (u, v) in enumerate(zip(a, b), 1140) if u != v]
                name = f"{field}_vs{m}"
                result[name + "_count"] = len(dates)
                result[name + "_first"] = min(dates, default=None)
                result[name + "_last"] = max(dates, default=None)
        summary.append(result)
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)
    for receivers in ((6,), (7,), (6, 7)):
        hits = [
            m
            for m in ("XQ", "XE", "XQE")
            if all(paths[n, m][180 * AT + 32] < 84 for n in receivers)
        ]
        print(
            receivers,
            "minimal complements",
            [m[1:] for m in hits if not any(set(h) < set(m) for h in hits)],
        )


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, *collect(folder))
    verify()
