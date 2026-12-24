"""Paired radius sweeps at the archived matched probe."""

import json
import lzma
import sys
from collections import Counter, defaultdict
from pathlib import Path
from cell_stability_summary import save
from distance import twice
from time_space import STABLE_CODES, check, compile_test, digest, verify

N = 362
WIDTH = 148 + 4 * N
DELAYS = range(1, 33)


def historical():
    path = Path("docs/reports/data/p4_matched_probe")
    raw = lzma.decompress((path / "runs.xz").read_bytes())
    meta = json.loads((path / "keys.json").read_text())
    check(digest(raw) == meta["sha256"], "history")
    pos = 0
    history = {}
    for n, d, _, t in meta["keys"]:
        end = pos + 262 + 8 * (448 - t)
        if n == 779041:
            check(t == 86 and d not in history, "cohort")
            history[d] = raw[pos + 262 : end]
        pos = end
    check(pos == len(raw) and sorted(history) == list(DELAYS), "layout")
    return history


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_neighbour_transfer", list(map(str, DELAYS)))
    check(all(len(x) == 72 * WIDTH for x in lines), "size")
    data = bytes.fromhex("".join(lines))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(data))
    (out / "sha256.txt").write_text(digest(data) + "\n")
    return out


def classify(a, receiver, donor):
    if a == receiver:
        return "common" if receiver == donor else "receiver"
    return "donor" if a == donor else "other"


def difference(o, i):
    return tuple(x - y for x, y in zip(o, i, strict=True))


def response(block, bit):
    a = block[148 : 148 + 2 * N : 2]
    b = block[148 + 2 * N :: 2]
    if bit:
        return tuple(int(y >= 84) - int(x >= 84) for x, y in zip(a, b, strict=True))
    return difference(b, a)


def audit(d, blocks, old):
    src = [b[:148] for b in blocks[:2]]
    check(src[0][32:36] == src[1][32:36] and src[0][72] == src[1][72], "centre")
    for idx, b in enumerate(blocks):
        pools = idx // 18
        r = idx // 2 % 9
        h = idx % 2
        expected = bytearray(src[h])
        for i in range(16):
            if 0 < abs(i - 8) <= r:
                expected[4 * i : 4 * i + 4] = src[1 - h][4 * i : 4 * i + 4]
                if pools:
                    expected[64 + i] = src[1 - h][64 + i]
        check(
            b[:148] == expected and b[149] == 64 and b[149 + 2 * N] == 128, "exchange"
        )
        if not r:
            check(
                b[148 : 148 + 2 * N : 2] == old[h::8]
                and b[149 : 148 + 2 * N : 2] == old[4 + h :: 8]
                and b[148 + 2 * N :: 2] == old[6 + h :: 8],
                "archived responses",
            )

    def different(start, width, count):
        return " ".join(
            str(i)
            for i in range(count)
            if src[0][start + i * width : start + (i + 1) * width]
            != src[1][start + i * width : start + (i + 1) * width]
        )

    return dict(
        delay=d,
        cells=different(0, 4, 16),
        pools=different(64, 1, 16),
        other_bytes=different(80, 1, 68),
    )


def analyze(root, out):
    old = historical()
    data = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(data) == (root / "sha256.txt").read_text().strip()
        and len(data) == 32 * 36 * WIDTH,
        "archive",
    )
    rows, positions, limits = [], [], []
    groups = defaultdict(Counter)
    for d in DELAYS:
        offset = (d - 1) * 36 * WIDTH
        blocks = [
            data[i : i + WIDTH] for i in range(offset, offset + 36 * WIDTH, WIDTH)
        ]
        positions.append(audit(d, blocks, old[d]))
        for metric in ("bit", "signal"):
            traces = [response(b, metric == "bit") for b in blocks]
            for horizon in (64, N):
                ref = [v[:horizon] for v in traces[:2]]
                contrast = difference(ref[1], ref[0])
                distinct = any(contrast)
                for policy, start in (("cells", 0), ("cells_pool", 18)):
                    hits = []
                    for r in range(9):
                        j = start + 2 * r
                        a, b = [v[:horizon] for v in traces[j : j + 2]]
                        io = classify(b, ref[1], ref[0])
                        oi = classify(a, ref[0], ref[1])
                        now = difference(b, a)
                        both = int(io == oi == "donor")
                        hits.append(both)
                        inverse = int(distinct and now == difference(ref[0], ref[1]))
                        rows.append(
                            dict(
                                delay=d,
                                metric=metric,
                                horizon=horizon,
                                policy=policy,
                                radius=r,
                                distinct=int(distinct),
                                I_to_O=io,
                                O_to_I=oi,
                                both=both,
                                inverse=inverse,
                                different_ticks=sum(bool(x) for x in now),
                                first=next(
                                    (i for i, x in enumerate(now, 1) if x), None
                                ),
                            )
                        )
                        g = groups[metric, horizon, policy, int(distinct), r]
                        g.update(["I_to_O_" + io, "O_to_I_" + oi])
                        g.update(
                            count=1, both=both, inverse=inverse, contrast=int(any(now))
                        )
                    limits.append(
                        dict(
                            delay=d,
                            metric=metric,
                            horizon=horizon,
                            policy=policy,
                            distinct=int(distinct),
                            first=next((i for i, v in enumerate(hits) if v), None),
                            stable=next((i for i in range(9) if all(hits[i:])), None),
                            losses=sum(x > y for x, y in zip(hits, hits[1:])),
                        )
                    )
    check(
        sum(
            r["distinct"]
            for r in limits
            if r["metric"] == "bit" and r["policy"] == "cells" and r["horizon"] == 64
        )
        == 20,
        "baseline",
    )
    fields = sorted({k for g in groups.values() for k in g})
    totals = [
        dict(
            metric=m,
            horizon=h,
            policy=p,
            distinct=v,
            radius=r,
            **{k: g[k] for k in fields},
        )
        for (m, h, p, v, r), g in sorted(groups.items())
    ]
    out.mkdir(parents=True, exist_ok=True)
    for name, table in (
        ("positions", positions),
        ("pairs", rows),
        ("radii", limits),
        ("summary", totals),
    ):
        save(out, name + ".csv", table)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
