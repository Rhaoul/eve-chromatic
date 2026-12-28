"""Replay 255 x 6/7 from tick 1138 and compare conditional effects."""

import lzma
import sys
from pathlib import Path
from itertools import product
from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_q34_grid import GRID, SPAN, history, states
from time_space import STABLE_CODES, check, compile_test, verify

SHA = "9364334c935288be272ebba97d1262871fae47d62c85740ebca1c4b0741a0bd8"
CUT = 6 * 180


def replay(root):
    raw = history("p4_q34_grid", SHA)
    paths = []
    jobs = []
    for n in (6, 7):
        start = 4 * GRID.index((255, n)) * SPAN
        group = []
        for i, pre in enumerate(states()):
            k = start + i * SPAN
            path = raw[k : k + SPAN]
            if n == 7:
                check(path[:CUT] == paths[0][i][:CUT], "prefix")
            for j in range(0, SPAN, 180):
                row = path[j : j + 180]
                check(
                    row[144:148] == raw[j + 144 : j + 148]
                    and row[152] == 255 * (j < 180 * n),
                    "rng/input",
                )
                for c in range(16):
                    transition(pre, row, c, 0)
                pre = row
            group.append(path)
            jobs.append(f"255 {n - 6} " + path[CUT - 180 : CUT - 32].hex())
        paths.append(group)
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", jobs)
    for line, path in zip(lines, paths[0] + paths[1], strict=True):
        check(bytes.fromhex(line)[: SPAN - CUT] == path[CUT:], "replay")
    return paths


def effects(a, h, j, b):
    return {"Q3": (a - h, j - b), "Q4": (a - j, h - b), "interaction": (a - h - j + b,)}


def pack(values):
    return "/".join(map(str, values))


def analyze(root, paths):
    ticks, summary = [], []
    for c, field in product(range(16), "XQE"):
        index = 4 * c + "XQE".index(field)
        meta = dict(cell=c, field=field)
        events = {name: [] for name in [*"AHJB", "switch"]}
        for name in ("Q3", "Q4", "interaction"):
            for kind in ("six", "seven", "change", "gain", "loss", "modified"):
                events[name + "_" + kind] = []
        for t in range(1138, 1645):
            pos = (t - 1133) * 180 + index
            v, w = [[p[pos] for p in group] for group in paths]
            a, b = effects(*v), effects(*w)
            switch = (
                any(a["Q4"]) and not any(a["Q3"]) and any(b["Q3"]) and not any(b["Q4"])
            )
            row = dict(**meta, tick=t, six=pack(v), seven=pack(w), switch=int(switch))
            for name in a:
                x, y = a[name], b[name]
                row[name + "_six"] = pack(x)
                row[name + "_seven"] = pack(y)
                if t == 1138:
                    continue
                if any(x):
                    events[name + "_six"].append(t)
                if any(y):
                    events[name + "_seven"].append(t)
                if x != y:
                    events[name + "_change"].append(t)
                    kind = (
                        "gain" if not any(x) else "loss" if not any(y) else "modified"
                    )
                    events[name + "_" + kind].append(t)
            ticks.append(row)
            if t == 1138:
                continue
            if switch:
                events["switch"].append(t)
            for label, x, y in zip("AHJB", v, w):
                if x != y:
                    events[label].append(t)
            if c == 8 and field == "X" and t == 1491:
                for values in (v, w):
                    print(values, [int(x >= 84) for x in values])
        for name, dates in events.items():
            summary.append(
                dict(
                    **meta,
                    event=name,
                    count=len(dates),
                    first=min(dates, default=None),
                    last=max(dates, default=None),
                )
            )
    out = root / "analysis"
    out.mkdir()
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)
    (out / "ticks.csv.xz").write_bytes(lzma.compress((out / "ticks.csv").read_bytes()))


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, replay(folder))
    verify()
