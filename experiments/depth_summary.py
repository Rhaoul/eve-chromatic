"""Descriptive depth analysis, from frozen observations only."""

import json
import lzma
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cell_stability_summary import save
from crossed import archive, SHA
from depth_pack import SAMPLE, grid
from time_space import check, digest, rules

HORIZONS = (0, 1, 2, 4, 8, 16, 32)
ALL = (1 << 32) - 1
MODES = ("K7", "K7_other", "K9", "K9_other")


def target(n, j, u, v):
    return int(bool(n) != bool(j) and bool(n) != bool(u) and bool(j) != bool(v))


def read_block(root, i, meta):
    data = lzma.decompress((root / f"{i:02d}.bin.xz").read_bytes())
    check(
        meta["tables_sha256"] == SHA and meta["packed_sha256"] == digest(data), "digest"
    )
    offset = 0
    for n, case, d, length in grid(i):
        stop = offset + 7 * length
        end = stop + 32 * SAMPLE.size
        yield n, case, d, data[offset:stop], SAMPLE.iter_unpack(data[stop:end])
        offset = end
    check(offset == len(data), "sample count")


def positive_keys(args):
    keys = set()
    for _, _, _, _, samples in read_block(*args):
        for now, _, _, _, n, j, u, v in samples:
            if target(n, j, u, v):
                keys.add(now)
    return keys


def observations(args):
    job, keys = args
    frozen = archive()
    masks = [0] * 1024
    for k in range(32):
        for i in range(512):
            if frozen[64 * k + i // 8] & (1 << (i % 8)):
                masks[512 * (k % 2) + i] |= 1 << k
    result = []
    totals = Counter()
    for seed, case, d, prefix, samples in read_block(*job):
        past = bytearray(prefix)
        for s, (now, space, flags, choices, n, j, u, v) in enumerate(samples, 1):
            y = target(n, j, u, v)
            totals["positive" if y else "negative"] += 1
            prev = past[-7:]
            check(rules(list(now + prev), 0) & 79 == flags, "control")
            w, g, h = prev[4:]
            t = (w * g + (64 - w) * h) // 64
            w, g, h = now[4:]
            m = ((w * g + (64 - w) * h) // 128 - now[1] // 4) % 8
            base = 32 * m + (0 if flags & 1 else 256)
            expected = 0
            if flags & 8:
                expected = (
                    masks[base + t % 32]
                    | masks[512 + base + t % 16 + 16 * (space // 4 % 2)]
                )
            check(choices == expected, "32 frozen choices")
            tag = ""
            if case == "C14" and not y and choices == ALL:
                tag = "C14_FP"
            if case == "S16" and y and choices == 0:
                tag = "S16_miss"
            if tag:
                totals[tag] += 1
            if now in keys or tag:
                result.append(
                    (now + bytes([t, space]), y, seed, case, d, s, tag, bytes(past))
                )
            past.extend(now)
    return totals, result


def depth(a, b):
    # Histories end at L1. A negative result encodes censoring after |k| ticks.
    limit = min(len(a), len(b)) // 7
    for k in range(1, min(4, limit) + 1):
        if a[-7 * k :] != b[-7 * k :]:
            return k
    if a[-7 * limit :] == b[-7 * limit :]:
        return -limit
    lo, hi = 4, limit
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if a[-7 * mid :] == b[-7 * mid :]:
            lo = mid
        else:
            hi = mid
    return hi


def rank(hist, num, den):
    total = sum(n for k, n in hist.items() if k > 0)
    cumulative = 0
    for k, n in sorted(hist.items()):
        if k > 0:
            cumulative += n
            if cumulative * den >= total * num:
                return k
    return ""


def compare(groups, totals, root):
    hist = {m: Counter() for m in MODES}
    obs = defaultdict(Counter)
    examples = {}
    detail = []
    for pos, neg in groups.values():
        if not pos or not neg:
            continue
        sizes = (len(pos), len(neg))
        # One maximum per observation and comparison. None means censored.
        maxima = [[[0] * n for n in sizes] for _ in MODES]
        for i, a in enumerate(pos):
            for j, b in enumerate(neg):
                k = depth(a[-1], b[-1])
                for mode in range(4 if a[0] == b[0] else 2):
                    if mode % 2 and a[2] == b[2]:
                        continue
                    key = MODES[mode]
                    hist[key][k] += 1
                    if (key, k) not in examples:
                        examples[key, k] = dict(
                            mode=key,
                            lag=abs(k),
                            censored=int(k < 0),
                            pos=" ".join(map(str, a[2:6])),
                            neg=" ".join(map(str, b[2:6])),
                            state_pos=a[0].hex(),
                            state_neg=b[0].hex(),
                        )
                    for arr, idx in zip(maxima[mode], (i, j)):
                        if k < 0:
                            arr[idx] = None
                        elif arr[idx] is not None and arr[idx] < k:
                            arr[idx] = k
        for sign, records in enumerate((pos, neg)):
            for idx, r in enumerate(records):
                row = dict(
                    seed=r[2],
                    case=r[3],
                    d=r[4],
                    s=r[5],
                    label=r[1],
                    tag=r[6],
                    state=r[0].hex(),
                )
                for m, name in enumerate(MODES):
                    val = maxima[m][sign][idx]
                    row[name] = "censored" if val is None else val
                    if val != 0:
                        obs[name, ("positive", "negative")[sign]][row[name]] += 1
                        if r[6]:
                            obs[name, r[6]][row[name]] += 1
                detail.append(row)
    save(root, "conflicts.csv", detail)
    save(root, "examples.csv", list(examples.values()))
    save(
        root,
        "pairs.csv",
        [
            dict(mode=m, lag=abs(k), censored=int(k < 0), pairs=n)
            for m in MODES
            for k, n in sorted(hist[m].items())
        ],
    )
    summaries = []
    horizons = []
    distributions = []
    for m in MODES:
        counts = hist[m]
        summaries.append(
            dict(
                mode=m,
                pairs=sum(counts.values()),
                censored=sum(n for k, n in counts.items() if k < 0),
                median=rank(counts, 1, 2),
                p90=rank(counts, 9, 10),
                maximum=max((k for k in counts if k > 0), default=""),
            )
        )
        for h in HORIZONS:
            resolved = sum(n for k, n in counts.items() if 0 < k <= h)
            unknown = sum(n for k, n in counts.items() if k < 0 and -k < h)
            horizons.append(
                dict(
                    mode=m,
                    horizon=h,
                    resolved=resolved,
                    equal=sum(counts.values()) - resolved - unknown,
                    unknown=unknown,
                )
            )
        for tag in ("positive", "negative", "C14_FP", "S16_miss"):
            c = obs[m, tag]
            c[0] = totals[tag] - sum(c.values())
            check(c[0] >= 0, "denominator")
            for k, n in c.items():
                distributions.append(
                    dict(mode=m, group=tag, total=totals[tag], depth=k, count=n)
                )
    save(root, "summary.csv", summaries)
    save(root, "horizons.csv", horizons)
    save(root, "observations.csv", distributions)


def main(root):
    meta = json.loads((root / "parity.json").read_text())
    check(len(meta) == 16, "lots")
    jobs = [(root, i, m) for i, m in enumerate(meta, 1)]
    groups = defaultdict(lambda: ([], []))
    totals = Counter()
    with ProcessPoolExecutor(6) as pool:
        keys = set().union(*pool.map(positive_keys, jobs))
        for counts, rows in pool.map(observations, [(job, keys) for job in jobs]):
            totals.update(counts)
            for r in rows:
                groups[r[0][:7]][1 - r[1]].append(r)
    check(totals["positive"] + totals["negative"] == 5242880, "coverage")
    print(totals, flush=True)
    compare(groups, totals, root)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
