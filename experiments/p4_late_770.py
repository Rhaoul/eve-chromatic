"""Compare energy plus either charge at the 34 late X8 differences."""

import lzma
import sys
from pathlib import Path
from collections import Counter
from itertools import product

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_follow_601 import offsets
from p4_late_665 import prepare, WIDTH, SHA, DELAYS, SPAN
from time_space import verify, check, compile_test, STABLE_CODES, digest

SOURCE = "225701125e68811e93bafbb2f18b69b82d769155806fb91cb33649a429796a7e"
ARMS = {"control": set(), "E5": {22}, "E5+Q5": {22, 21}, "E5+Q6": {22, 25}}
SIZE = 105 * 180


def design():
    old, _, variable, _ = prepare()
    data = Path("docs/reports/data")
    raw = lzma.decompress((data / "p4_late_665/runs.xz").read_bytes())
    original = lzma.decompress((data / "p4_x5_626/runs.xz").read_bytes())
    check(
        digest(raw) == SOURCE
        and len(raw) == WIDTH * len(old)
        and digest(original) == SHA,
        "archives",
    )
    index = {k: i for i, k in enumerate(old)}
    jobs, refs, prefix = {}, {}, {}
    for i, d in enumerate(DELAYS):
        for x in (69, 70):
            for h, j in enumerate((0, 3) if x == 69 else (1, 2)):
                start = (4 * i + j) * SPAN + (666 - 627) * 180
                refs[d, x, h] = original[start : start + SIZE]
                a = original[start - 180 : start - 32]
                b = old[d, x, frozenset(), 1 - h]
                for arm, fields in ARMS.items():
                    key = d, x, h, arm
                    k = d, x, variable[d, x] & fields, h
                    check(
                        old[k]
                        == bytes(b[p] if p in fields else v for p, v in enumerate(a)),
                        "swap",
                    )
                    jobs[key] = old[k]
                    pos = index[k] * WIDTH
                    prefix[key] = raw[pos : pos + WIDTH]
    return jobs, refs, prefix


def collect(root, jobs):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    # 601 requests 512 autonomous updates from the restored state. Keep 105.
    lines = twice(
        root, "p4_follow_601", ["601 " + state.hex() for state in jobs.values()]
    )
    check(all(len(x) == 512 * 360 for x in lines), "width")
    raw = b"".join(bytes.fromhex(x)[:SIZE] for x in lines)
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def stats(label, values):
    diff = [(i, x) for i, x in enumerate(values, 666) if x]
    return {
        label + "_count": len(diff),
        label + "_first": diff[0][0] if diff else None,
        label + "_last": diff[-1][0] if diff else None,
        label + "_max": max((abs(x) for _, x in diff), default=0),
    }


def analyze(root, out, jobs, refs, prefix):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == SIZE * len(jobs),
        "runs",
    )
    runs = {key: raw[i * SIZE : (i + 1) * SIZE] for i, key in enumerate(jobs)}
    for key, pre in jobs.items():
        d, x, h, arm = key
        block = runs[key]
        ref = refs[d, x, h]
        check(block[:WIDTH] == prefix[key], "through 709")
        if arm == "control":
            check(block == ref, "historical control")
        for j in range(0, SIZE, 180):
            row = block[j : j + 180]
            check(row[144:148] == ref[j + 144 : j + 148] and row[153] == 0, "rng/input")
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
    details, summary, paired, comparisons = [], [], [], []
    for d, x in product(DELAYS, (69, 70)):
        dates = [
            i
            for i in range(0, SIZE, 180)
            if refs[d, x, 0][i + 32] != refs[d, x, 1][i + 32]
        ]
        check(
            len(dates) == 34 and dates[0] == 43 * 180 and dates[-1] == 104 * 180,
            "dates",
        )
        for arm in list(ARMS)[1:]:
            meta = dict(delay=d, initial=x, arm=arm)
            hits = []
            for h in range(2):
                key = d, x, h, arm
                path = runs[key]
                own, donor = refs[d, x, h], refs[d, x, 1 - h]
                count = Counter()
                ticks = set()
                for j in range(0, SIZE, 180):
                    t = 666 + j // 180
                    a, b, v = own[j + 32], donor[j + 32], path[j + 32]
                    if a != b:
                        label = "donor" if v == b else "receiver" if v == a else "third"
                        if v == b:
                            ticks.add(t)
                    else:
                        label = "common" if v == a else "early" if t < 709 else "new"
                    count[label] += 1
                    details.append(
                        dict(
                            **meta,
                            receiver="LH"[h],
                            tick=t,
                            own=a,
                            source=b,
                            X8=v,
                            match=label,
                            donor_bytes=len(
                                offsets(path[j : j + 148], donor[j : j + 148])
                            ),
                        )
                    )
                hits.append(ticks)
                summary.append(
                    dict(
                        **meta,
                        receiver="LH"[h],
                        **{
                            k + "_ticks": count[k]
                            for k in (
                                "donor",
                                "receiver",
                                "third",
                                "common",
                                "early",
                                "new",
                            )
                        },
                        **stats(
                            "miss",
                            [a - b for a, b in zip(path[32::180], donor[32::180])],
                        ),
                        bit_misses=sum(
                            (a >= 84) != (b >= 84)
                            for a, b in zip(path[32::180], donor[32::180])
                        ),
                        initial_bytes=len(
                            offsets(jobs[key], jobs[d, x, 1 - h, "control"])
                        ),
                        end_bytes=len(offsets(path[-180:], donor[-180:])),
                    )
                )
            lset, hset = hits
            paired.append(
                dict(
                    **meta,
                    both=len(lset & hset),
                    only_to_L=len(lset - hset),
                    only_to_H=len(hset - lset),
                    neither=34 - len(lset | hset),
                    dates=" ".join(map(str, sorted(lset & hset))),
                )
            )
        for h in range(2):
            u, v = [(d, x, h, k) for k in ("E5+Q5", "E5+Q6")]
            a, b = runs[u], runs[v]
            comparisons.append(
                dict(
                    delay=d,
                    initial=x,
                    receiver="LH"[h],
                    **stats("X8", [p - q for p, q in zip(a[32::180], b[32::180])]),
                    **stats(
                        "state",
                        [
                            len(offsets(a[j : j + 148], b[j : j + 148]))
                            for j in range(0, SIZE, 180)
                        ],
                    ),
                    initial_bytes=len(offsets(jobs[u], jobs[v])),
                    end_bytes=len(offsets(a[-180:], b[-180:])),
                )
            )
    for file, rows in [
        ("ticks", details),
        ("summary", summary),
        ("paired", paired),
        ("comparison", comparisons),
    ]:
        save(out, file + ".csv", rows)


if __name__ == "__main__":
    verify()
    jobs, refs, prefix = design()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, refs, prefix)
    verify()
