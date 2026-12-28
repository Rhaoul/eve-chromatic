"""Cross the two residual charges with the archived one-tick probe."""

import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_cell4_1133 import GRID, SPAN, sources
from time_space import STABLE_CODES, check, compile_test, digest, verify

HISTORY = "d09edafd251fec3cc575ba3a1f9bb0e658b9d5e90b738dc073675acce6d20db9"
MASKS = {"none": (), "Q3": (13,), "Q4": (17,), "both": (13, 17)}


def design():
    pair = sources()
    jobs = {}
    for pulse, side, mask in product((0, 4), (0, 1), MASKS):
        pre = bytearray(pair[side])
        for pos in MASKS[mask]:
            pre[pos] = pair[1 - side][pos]
        check(
            tuple(i for i in range(148) if pre[i] != pair[side][i]) == MASKS[mask],
            "swap",
        )
        jobs[pulse, side, mask] = bytes(pre)
    return jobs


def main(root):
    verify()
    jobs = design()
    old = lzma.decompress(Path("docs/reports/data/p4_cell4_1133/runs.xz").read_bytes())
    check(digest(old) == HISTORY, "history")
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    inputs = [f"{v} {int(bool(v))} {s.hex()}" for (v, _, _), s in jobs.items()]
    lines = twice(root, "p4_cell4_1133", inputs)
    paths = dict(zip(jobs, map(bytes.fromhex, lines), strict=True))
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(paths.values())
    (out / "runs.xz").write_bytes(lzma.compress(raw))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    unique, summary, ticks = {}, [], []
    for key, path in paths.items():
        v, side, mask = key
        pre = jobs[key]
        q3, q4 = pre[13], pre[17]
        check(
            len(path) == SPAN and unique.setdefault((v, q3, q4), path) == path,
            "duplicate",
        )
        if mask == "none":
            i = 2 * GRID.index((v, int(bool(v)))) + side
            check(path == old[i * SPAN : (i + 1) * SPAN], "control")
        meta = dict(pulse=v, receiver="AB"[side], swap=mask, Q3=q3, Q4=q4)
        for j in range(0, SPAN, 180):
            row = path[j : j + 180]
            check(
                row[144:148] == old[j + 144 : j + 148]
                and row[152] == (v if not j else 0),
                "rng/input",
            )
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
            ticks.append(
                dict(
                    **meta,
                    tick=1133 + j // 180,
                    X4=row[16],
                    X5=row[20],
                    X8=row[32],
                    bit=int(row[32] >= 84),
                )
            )
        values = path[32::180]
        x = values[1491 - 1133]
        result = dict(**meta, X8_1491=x, bit=int(x >= 84))
        for name, ref in (("donor", 1 - side), ("self", side)):
            baseline = paths[v, ref, "none"][32::180]
            diff = [t for t, (a, b) in enumerate(zip(values, baseline), 1133) if a != b]
            result[name + "_count"] = len(diff)
            result[name + "_first"] = min(diff, default=None)
            result[name + "_last"] = max(diff, default=None)
            result[name + "_late"] = sum(t >= 1478 for t in diff)
        summary.append(result)
    check(len(unique) == 8, "grid")
    for v in (0, 4):
        x = [
            unique[v, q, r][(1491 - 1133) * 180 + 32]
            for q, r in product((26, 24), (55, 54))
        ]
        print(v, x, "interaction", x[0] - x[1] - x[2] + x[3])
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)
    verify()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
