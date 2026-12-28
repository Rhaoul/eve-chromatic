"""Resume the two late transfers from their archived tick 770 states."""

import lzma
import sys
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_late_665 import label, SPAN, SHA
from p4_late_770 import design, DELAYS, SIZE
from p4_follow_601 import offsets
from time_space import verify, check, compile_test, STABLE_CODES, digest

SOURCE = "2cf01c76469b26a037cc565bcce9804819cd521669b90c440109e73395e4c950"
WIDTH = 362 * 180
ARMS = ("E5+Q5", "E5+Q6")


def prepare():
    jobs, _, _ = design()
    data = Path("docs/reports/data")
    raw = lzma.decompress((data / "p4_late_770/runs.xz").read_bytes())
    check(digest(raw) == SOURCE and len(raw) == SIZE * len(jobs), "history")
    old = {key: raw[i * SIZE : (i + 1) * SIZE] for i, key in enumerate(jobs)}
    original = lzma.decompress((data / "p4_x5_626/runs.xz").read_bytes())
    check(digest(original) == SHA, "controls")
    refs = {}
    for i, d in enumerate(DELAYS):
        for x in (69, 70):
            for h, j in enumerate((0, 3) if x == 69 else (1, 2)):
                end = (4 * i + j + 1) * SPAN
                refs[d, x, h] = original[end - WIDTH : end]
    return jobs, old, refs


def collect(root, jobs, old):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    # The driver runs 512 autonomous updates from each restored payload.
    initial = list(jobs.values()) + [v[-180:-32] for v in old.values()]
    lines = twice(root, "p4_follow_601", ["601 " + state.hex() for state in initial])
    check(all(len(x) == 512 * 360 for x in lines), "width")
    blocks = []
    for i, ref in enumerate(old.values()):
        tail = bytes.fromhex(lines[i + len(jobs)])[:WIDTH]
        check(bytes.fromhex(lines[i])[: SIZE + WIDTH] == ref + tail, "continuity")
        blocks.append(tail)
    raw = b"".join(blocks)
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def measure(a, b):
    ids = offsets(a, b)
    return dict(
        state=len(ids),
        ring=sum(i < 64 for i in ids),
        pools=sum(64 <= i < 80 for i in ids),
        rest=sum(i >= 80 for i in ids),
        P5=a[69] - b[69],
        **{f"X{i}": a[4 * i] - b[4 * i] for i in range(5, 9)},
        bit=int(a[32] >= 84) - int(b[32] >= 84),
    )


def analyze(root, out, old, refs):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == WIDTH * len(old),
        "archive",
    )
    runs = {}
    for idx, (key, ref) in enumerate(old.items()):
        d, x, h, arm = key
        block = raw[idx * WIDTH : (idx + 1) * WIDTH]
        control = refs[d, x, h]
        if arm == "control":
            check(block == control, "intact")
        prev = ref[-180:-32]
        runs[key] = [prev]
        for j in range(0, WIDTH, 180):
            row = block[j : j + 180]
            check(
                row[144:148] == control[j + 144 : j + 148] and row[153] == 0,
                "rng/input",
            )
            for c in range(16):
                transition(prev, row, c, 0)
            prev = row[:148]
            runs[key].append(prev)
    ticks, summary, donors = [], [], []
    for d, x, h in product(DELAYS, (69, 70), range(2)):
        key = dict(delay=d, initial=x, receiver="LH"[h])
        one, two = [runs[d, x, h, k] for k in ARMS]
        if x == 69:
            check(one == two == runs[d, x, h, "E5"], "inactive charges")
        rows = []
        for t, (a, b) in enumerate(zip(one, two), 770):
            fields = " ".join(label(i) for i in offsets(a, b))
            rows.append(dict(**key, tick=t, fields=fields, **measure(a, b)))
        ticks.extend(rows)
        for metric in measure(one[0], two[0]):
            values = [r[metric] for r in rows]
            dates = [i for i, v in enumerate(values[1:], 771) if v]
            starts = sum(not a and bool(b) for a, b in zip(values, values[1:]))
            if metric == "state":
                check(not starts, "reunion")
            summary.append(
                dict(
                    **key,
                    metric=metric,
                    at770=values[0],
                    count=len(dates),
                    first=dates[0] if dates else None,
                    last=dates[-1] if dates else None,
                    equal=next(
                        (i for i, v in enumerate(values[1:], 771) if not v), None
                    ),
                    starts=starts,
                    maximum=max(map(abs, values[1:])),
                    at1132=values[-1],
                )
            )
        donor = runs[d, x, 1 - h, "control"]
        for arm, states in zip(ARMS, (one, two)):
            diff = [measure(a, b) for a, b in zip(states[1:], donor[1:])]
            hits = [t for t, r in enumerate(diff, 771) if r["X8"]]
            donors.append(
                dict(
                    **key,
                    arm=arm,
                    X8_count=len(hits),
                    first=hits[0] if hits else None,
                    last=hits[-1] if hits else None,
                    maximum=max(abs(r["X8"]) for r in diff),
                    bit_count=sum(bool(r["bit"]) for r in diff),
                    reunion=next(
                        (i for i, r in enumerate(diff, 771) if not r["state"]), None
                    ),
                    final_bytes=diff[-1]["state"],
                )
            )
    for file, rows in [("ticks", ticks), ("summary", summary), ("donors", donors)]:
        save(out, file + ".csv", rows)


if __name__ == "__main__":
    verify()
    jobs, old, refs = prepare()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, jobs, old)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, old, refs)
    verify()
