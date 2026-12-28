"""Reciprocal residual charge swaps on the frozen 160-stimulus grid."""

import lzma
import sys
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_cell4_1133 import GRID, SPAN, stats
from p4_q34_1491 import HISTORY, design
from time_space import STABLE_CODES, check, compile_test, digest, verify

PILOT = "040019ca0767876523e80effdb7f7a1d45bc01de2bbc45218c55af30b0a5bcbb"


def states():
    jobs = design()
    masks = ("none", "Q3", "Q4", "both")
    initial = [jobs[0, 0, m] for m in masks]
    check(
        [(x[13], x[17]) for x in initial] == [(26, 55), (24, 55), (26, 54), (24, 54)],
        "charges",
    )
    for i, pre in enumerate(initial):
        check(pre == jobs[0, 1, masks[3 - i]], "reverse")
    return initial


def history(name, sha):
    raw = lzma.decompress((Path("docs/reports/data") / name / "runs.xz").read_bytes())
    check(digest(raw) == sha, "archive")
    return raw


def acquire(root, initial):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    jobs = [f"{v} {n} {s.hex()}" for v, n in GRID for s in initial]
    lines = twice(root, "p4_cell4_1133", jobs)
    raw = b"".join(map(bytes.fromhex, lines))
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def compare(meta, values, n):
    r = dict(meta)
    for name, i, j in (
        ("original", 0, 3),
        ("fixed55", 0, 1),
        ("fixed54", 2, 3),
        ("fixed26", 0, 2),
        ("fixed24", 1, 3),
        ("hybrids", 1, 2),
    ):
        stats(r, name, [a - b for a, b in zip(values[i], values[j])], n)
    stats(r, "interaction", [a - b - c + d for a, b, c, d in zip(*values)], n)
    r["Q4_exact"] = int(not (r["fixed55_count"] or r["fixed54_count"]))
    r["Q3_exact"] = int(not (r["fixed26_count"] or r["fixed24_count"]))
    r["at1491"] = "/".join(str(s[1491 - 1133]) for s in values)
    return r


def analyze(src, out, initial):
    old = history("p4_cell4_1133", HISTORY)
    pilot = history("p4_q34_1491", PILOT)
    raw = lzma.decompress((src / "runs.xz").read_bytes())
    check(
        len(raw) == len(GRID) * 4 * SPAN
        and digest(raw) == (src / "sha256.txt").read_text().strip(),
        "runs",
    )
    rows = []
    for g, (v, n) in enumerate(GRID):
        start = g * 4 * SPAN
        paths = [raw[k : k + SPAN] for k in range(start, start + 4 * SPAN, SPAN)]
        check(paths[0] + paths[3] == old[2 * g * SPAN : 2 * (g + 1) * SPAN], "intact")
        if (v, n) in ((0, 0), (4, 1)):
            k = 8 * SPAN if v else 0
            check(b"".join(paths) == pilot[k : k + 4 * SPAN], "pilot")
        for i, path in enumerate(paths):
            k = (4 * (g + 16 - n) + i) * SPAN if n else i * SPAN
            check(path[: 180 * n] == raw[k : k + 180 * n], "prefix")
            pre = initial[i]
            for j in range(0, SPAN, 180):
                row = path[j : j + 180]
                check(
                    row[144:148] == old[j + 144 : j + 148]
                    and row[152] == (v if j < 180 * n else 0),
                    "rng/input",
                )
                for c in range(16):
                    transition(pre, row, c, 0)
                pre = row
        for metric, offset in (("X4", 16), ("X5", 20), ("X8", 32), ("bit", 32)):
            values = [p[offset::180] for p in paths]
            if metric == "bit":
                values = [bytes(x >= 84 for x in s) for s in values]
            rows.append(
                compare(dict(amplitude=v, duration=n, metric=metric), values, n)
            )
    out.mkdir(parents=True, exist_ok=True)
    save(out, "summary.csv", rows)
    for m in ("X4", "X5", "X8", "bit"):
        group = [r for r in rows if r["metric"] == m and r["amplitude"]]
        print(
            m,
            "original, Q4 failures, Q3 failures, interactions",
            sum(bool(r["original_count"]) for r in group),
            sum(1 - r["Q4_exact"] for r in group),
            sum(1 - r["Q3_exact"] for r in group),
            sum(bool(r["interaction_count"]) for r in group),
        )


if __name__ == "__main__":
    verify()
    initial = states()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = acquire(root, initial)
    else:
        out = Path(sys.argv[2])
    analyze(root, out, initial)
    verify()
