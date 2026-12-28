"""Paired duration sweep with the unchanged common-input C99 driver."""

import sys
import lzma
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_203 import transition
from p4_pool_612 import design
from time_space import verify, check, compile_test, STABLE_CODES, digest

SHA = "1cb079bd3db5ea8ff0bf0b720ed0fe25944881c237d995f5653ce8600f9e1ce1"
LIMIT = 520
FIELDS = {"take": 169, "energy": 22, "X5": 20, "X6": 24, "X7": 28, "X8": 32, "bit": 32}


def sources():
    jobs, _, links = design()
    raw = lzma.decompress(Path("docs/reports/data/p4_pool_612/runs.xz").read_bytes())
    check(digest(raw) == SHA, "pool archive")
    delays = {r["job"]: r["delay"] for r in links}
    starts = {}
    controls = {}
    pos = 0
    for (cut, s, e, v, initial), idx in jobs.items():
        begin = pos
        for _ in range(cut + 1, 1133):
            a, b = raw[pos : pos + 148], raw[pos + 180 : pos + 328]
            pos += 360
            if a == b:
                break
        if cut == 612 and (not v or (s == 613 and v == 255)):
            d = delays[idx]
            check(starts.setdefault(d, initial) == initial, "same start")
            controls[d, e - 612 if v else 0] = raw[begin:pos]
    check(pos == len(raw) and len(controls) == 18 and set(starts) == {1, 3}, "coverage")
    return starts, controls


def collect(root, starts):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    blocks = []
    for a, b in starts.values():

        def request(n):
            return f"612 613 {612 + n} 255 {a.hex()}{b.hex()}"

        def execute(durations):
            lines = twice(root, "p4_pool_612", [request(n) for n in durations])
            check(
                all(0 < len(x) <= LIMIT * 720 and len(x) % 720 == 0 for x in lines),
                "frames",
            )
            return [bytes.fromhex(x) for x in lines]

        full = execute([LIMIT])[0]
        size = len(full) // 360
        blocks.append(full)
        for start in range(0, size, 64):
            blocks.extend(execute(range(start, min(size, start + 64))))
    raw = b"".join(blocks)
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def analyze(root, out, starts, controls):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(digest(raw) == (root / "sha256.txt").read_text().strip(), "archive")
    pos = 0
    summary = []
    ticks = []
    for d, initial in starts.items():
        full = None
        for n in [LIMIT, *range(LIMIT)]:
            if full and n >= len(full) // 360:
                break
            prev = initial
            begin = pos
            events = {k: [] for k in FIELDS}
            reunion = None
            for i in range(1, LIMIT + 1):
                t = 612 + i
                a, b = raw[pos : pos + 180], raw[pos + 180 : pos + 360]
                pos += 360
                check(len(b) == 180 and a[144:148] == b[144:148], "rng")
                strength = 255 if i <= n else 0
                row = dict(delay=d, duration=n, tick=t, input=strength)
                for side, (pre, state) in enumerate(zip(prev, (a, b))):
                    check(state[153] == strength, "input")
                    for c in range(16):
                        item = transition(pre, state, c, 0)
                        if c == 5:
                            demand = (
                                min(12, 4 + pre[20] // 16, 255 - pre[22])
                                if pre[20]
                                else 0
                            )
                            for field, v in dict(
                                stock=pre[69],
                                demand=demand,
                                take=item["uptake"],
                                available=item["available"],
                                energy=state[22],
                                charge=state[21],
                                pool=state[69],
                                X5=state[20],
                                X6=state[24],
                                X7=state[28],
                                X8=state[32],
                            ).items():
                                row[field + str(side)] = v
                for field, j in FIELDS.items():
                    delta = (
                        int(b[j] >= 84) - int(a[j] >= 84)
                        if field == "bit"
                        else b[j] - a[j]
                    )
                    if delta:
                        if field == "take" and not events[field]:
                            check(
                                row["stock0"] < row["demand0"] == row["demand1"]
                                and row["stock0"] < row["stock1"],
                                "first shortage",
                            )
                        events[field].append((t, delta))
                ticks.append(row)
                prev = a, b
                if a[:148] == b[:148]:
                    reunion = t
                    break
            block = raw[begin:pos]
            if n == LIMIT:
                full = block
            else:
                check(block[: 360 * n] == full[: 360 * n], "prefix")
            if n <= 8:
                check(block == controls[d, n], "history")
            result = dict(delay=d, duration=n, end=612 + n, reunion=reunion)
            for k, ev in events.items():
                result[k + "_first"] = ev[0][0] if ev else None
                result[k + "_last"] = ev[-1][0] if ev else None
                result[k + "_count"] = len(ev)
                result[k + "_max"] = max((abs(x) for _, x in ev), default=0)
            summary.append(result)
    check(pos == len(raw), "length")
    save(out, "summary.csv", sorted(summary, key=lambda x: (x["delay"], x["duration"])))
    save(out, "ticks.csv", ticks)
    (out / "ticks.csv.xz").write_bytes(
        lzma.compress((out / "ticks.csv").read_bytes(), preset=2)
    )
    print(len(summary), "pairs", len(ticks) * 32, "cell steps")


if __name__ == "__main__":
    verify()
    starts, controls = sources()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, starts)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, starts, controls)
    verify()
