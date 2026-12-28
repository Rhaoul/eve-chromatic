"""Sweep only E4 at the archived J cut after 1139."""

import lzma
import sys
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_j_xqe_1139 import AT, MASKS
from p4_q34_1139 import SHA
from p4_q34_grid import GRID, SPAN, history
from p4_x4_1139 import CUT, WIDTH, LABELS
from time_space import STABLE_CODES, check, compile_test, digest, verify

CROSS = "8a81c31665c990883a2a9da1d2458b0bf4dd8cf03f871cc959a51004f34fe90a"
LEVELS = range(160, 171)


def collect(root):
    grid = history("p4_q34_grid", SHA)
    old = history("p4_j_xqe_1139", CROSS)
    start = (4 * GRID.index((255, 7)) + LABELS.index("J")) * SPAN
    src = grid[start + CUT - 180 : start + CUT - 32]
    check(src[16:19] == bytes([255, 215, 160]), "cut")
    jobs = {e: src[:18] + bytes([e]) + src[19:] for e in LEVELS}
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", ["0 0 " + s.hex() for s in jobs.values()])
    paths = {}
    for e, line in zip(LEVELS, lines, strict=True):
        pre = jobs[e]
        check(
            [i for i in range(148) if pre[i] != src[i]] == ([] if e == 160 else [18]),
            "E4 only",
        )
        path = bytes.fromhex(line)[:WIDTH]
        check(len(path) == WIDTH, "width")
        if e in (160, 170):
            k = (len(MASKS) + MASKS.index("" if e == 160 else "E")) * WIDTH
            check(
                path == old[k : k + WIDTH]
                and path[AT * 180 + 32] == (83 if e == 160 else 84),
                "endpoint",
            )
        for j in range(0, WIDTH, 180):
            row = path[j : j + 180]
            check(
                row[144:148] == grid[start + CUT + j + 144 : start + CUT + j + 148]
                and row[152] == 0,
                "rng/input",
            )
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
        paths[e] = path
    return paths


def analyze(root, paths):
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(paths.values())
    (out / "runs.xz").write_bytes(lzma.compress(raw))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    signals = {e: p[32::180] for e, p in paths.items()}
    bits = {e: bytes(x >= 84 for x in s) for e, s in signals.items()}
    summary, ticks, edges = [], [], []
    for e in LEVELS:
        change = bits[e][AT] - bits[e - 1][AT] if e > 160 else None
        if change:
            edges.append((e - 1, e, change))
        record = dict(E4=e, X8=signals[e][AT], bit=bits[e][AT], change=change)
        for label, series in (("X8", signals), ("bit", bits)):
            record[label + "_group"] = next(k for k in LEVELS if series[k] == series[e])
            for name, k in (("vs160", 160), ("vs170", 170), ("previous", e - 1)):
                prefix = label + "_" + name
                dates = [
                    t
                    for t, (a, b) in enumerate(zip(series[e], series.get(k, ())), 1140)
                    if a != b
                ]
                record[prefix + "_count"] = len(dates) if k in series else None
                record[prefix + "_first"] = min(dates, default=None)
                record[prefix + "_last"] = max(dates, default=None)
        summary.append(record)
        for j, x in enumerate(signals[e]):
            ticks.append(dict(E4=e, tick=1140 + j, X8=x, bit=bits[e][j]))
    print(
        "edges", edges, "single rising boundary", len(edges) == 1 and edges[0][2] == 1
    )
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, collect(folder))
    verify()
