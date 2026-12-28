"""Locate the first non-imposed difference between J at E4=161 and 162."""

import sys
from pathlib import Path
from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_j_e4_1491 import LEVELS
from p4_q34_1139 import SHA
from p4_q34_grid import GRID, SPAN, history
from p4_x4_1139 import CUT, WIDTH, LABELS
from time_space import STABLE_CODES, check, compile_test, verify

SWEEP = "1ec0ebd42e08acd209a0b903c6a147af3002a7f826b2671e7f2aeff1002dfdfc"
PAIR = (161, 162)


def replay(root):
    grid = history("p4_q34_grid", SHA)
    old = history("p4_j_e4_1491", SWEEP)
    k = (4 * GRID.index((255, 7)) + LABELS.index("J")) * SPAN + CUT
    src = grid[k - 180 : k - 32]
    check(src[16:19] == bytes([255, 215, 160]), "cut")
    pre = [src[:18] + bytes([e]) + src[19:] for e in PAIR]
    check([i for i in range(148) if pre[0][i] != pre[1][i]] == [18], "pair")
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", ["0 0 " + s.hex() for s in pre])
    paths = [bytes.fromhex(line)[:WIDTH] for line in lines]
    for e, path in zip(PAIR, paths, strict=True):
        j = LEVELS.index(e) * WIDTH
        check(len(path) == WIDTH and path == old[j : j + WIDTH], "sweep")
        for i in range(0, WIDTH, 180):
            check(
                path[i + 144 : i + 148] == grid[k + i + 144 : k + i + 148]
                and path[i + 152] == 0,
                "rng/input",
            )
    return pre, paths


def join(indices):
    return "/".join(map(str, indices))


def analyze(root, pre, paths):
    ticks, local = [], []
    groups = {
        field: {c: 4 * c + i for c in range(16) if field != "E_other" or c != 4}
        for i, field in enumerate(("X", "Q", "E_other", "W"))
    }
    for name, start in (("pool", 64), ("input", 148), ("uptake", 164)):
        groups[name] = {i: start + i for i in range(16)}
    groups["state_except_E4"] = {i: i for i in range(148) if i != 18}
    events = {name: [] for name in (*groups, "E4_gap_changed", "X8", "bit")}
    for j in range(0, WIDTH, 180):
        t = 1140 + j // 180
        rows = [path[j : j + 180] for path in paths]
        a, b = rows
        info = dict(
            tick=t,
            E4_161=a[18],
            E4_162=b[18],
            gap=b[18] - a[18],
            X8_161=a[32],
            X8_162=b[32],
            bit_161=int(a[32] >= 84),
            bit_162=int(b[32] >= 84),
        )
        for name, indices in groups.items():
            diff = join(c for c, i in indices.items() if a[i] != b[i])
            info[name] = diff
            if diff:
                events[name].append((t, diff))
        if info["gap"] != 1:
            events["E4_gap_changed"].append((t, "4"))
        for name in ("X8", "bit"):
            if info[name + "_161"] != info[name + "_162"]:
                events[name].append((t, "8"))
        ticks.append(info)
        for e, p, r in zip(PAIR, pre, rows, strict=True):
            for c in range(16):
                d = transition(p, r, c, 0)
                if c == 4 or a[4 * c : 4 * c + 4] != b[4 * c : 4 * c + 4]:
                    x, q, en, w = p[4 * c : 4 * c + 4]
                    local.append(
                        dict(
                            tick=t,
                            cell=c,
                            initial=e,
                            x=x,
                            q=q,
                            e=en,
                            w=w,
                            reserve=p[64 + c],
                            x_div4=x // 4,
                            q_div4=q // 4,
                            avail_div8=d["available"] // 8,
                            signal_div8=d["signal"] // 8,
                            **d,
                        )
                    )
        pre = rows
    summary = [
        dict(
            event=name,
            count=len(dates),
            first=dates[0][0] if dates else None,
            first_indices=dates[0][1] if dates else None,
            last=dates[-1][0] if dates else None,
        )
        for name, dates in events.items()
    ]
    out = root / "analysis"
    out.mkdir()
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)
    save(out, "local.csv", local)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, *replay(folder))
    verify()
