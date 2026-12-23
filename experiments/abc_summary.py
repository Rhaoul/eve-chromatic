"""ABC grid analysis, from frozen observations only."""

import json
import lzma
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from crossed import archive, SHA
from abc_pack import SAMPLE, grid, first_seed
from time_space import check, digest, rules

from depth_summary import target, ALL

MODES = ("K7", "K9", "A", "B", "C", "A+", "B+", "union")


def read_block(root, i, meta):
    data = lzma.decompress((root / f"{i:02d}.bin.xz").read_bytes())
    check(
        meta["tables_sha256"] == SHA and meta["packed_sha256"] == digest(data), "digest"
    )
    offset = 0
    for n, case, d, length in grid(i, meta):
        stop = offset + 520
        end = stop + 32 * SAMPLE.size
        yield n, case, d, data[offset:stop], SAMPLE.iter_unpack(data[stop:end])
        offset = end
    check(offset == len(data), "sample count")


def positive_keys(args):
    keys = set()
    for _, _, _, frames, samples in read_block(*args):
        for i, (_, _, n, j, u, v) in enumerate(samples, 8):
            if target(n, j, u, v):
                keys.add(frames[i * 13 : i * 13 + 7])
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
        for s, (flags, choices, n, j, u, v) in enumerate(samples, 1):
            y = target(n, j, u, v)
            groups = [case + ("+" if y else "-")]
            if y and not choices:
                groups.extend(["miss", case + "_miss"])
            if case == "C14" and not y and choices == ALL:
                groups.append("C14_FP")
            totals.update(groups)
            i = (s + 7) * 13
            now = prefix[i : i + 7]
            space = (prefix[i + 7] + prefix[i + 8]) // 2
            prev = prefix[i - 13 : i - 6]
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
            # Every key refines K7. Negatives outside this set have no opposite.
            if now in keys:
                frames = [prefix[j : j + 13] for j in range(i, i - 105, -13)]
                a = b"".join(f[7:9] for f in frames)
                b = frames[0][9:11] + frames[1][9:11]
                c = frames[0][7:]
                views = (
                    now,
                    now + bytes([t, space]),
                    now + a,
                    now + b,
                    now + c,
                    b"".join(f[:9] for f in frames),
                    b"".join(f[:11] for f in frames[:2]),
                    now + a + b + c,
                )
                result.append((seed, case, d, s, y, groups, views))
    return totals, result


def summarize(rows, totals, out):
    metrics, detail, common = [], [], []
    ids = list(range(len(rows)))
    flags = [[0] * len(rows) for _ in range(2)]
    for k, mode in enumerate(MODES):
        buckets = defaultdict(lambda: [[], []])
        for i in ids:
            row = rows[i]
            buckets[row[-1][k]][row[4]].append(i)
        mixed = [(p, n) for n, p in buckets.values() if n and p]
        if k == 0:
            baseline = mixed
        counts = [Counter(), Counter()]
        for p, n in mixed:
            for a, b in ((p, n), (n, p)):
                seeds = Counter(rows[j][0] for j in b)
                for i in a:
                    for other, size in enumerate((len(b), len(b) - seeds[rows[i][0]])):
                        if size:
                            flags[other][i] |= 1 << k
                            counts[other]["pos" if rows[i][4] else "neg"] += 1
                            if rows[i][4]:
                                counts[other]["pairs"] += size
        # Independently enumerate opposite pairs in K7, checking membership and multiplicities.
        seen = [set(), set()]
        pairs = cross = 0
        for p, n in baseline:
            for i, j in product(p, n):
                if rows[i][-1][k] != rows[j][-1][k]:
                    continue
                pairs += 1
                seen[0].update((i, j))
                if rows[i][0] != rows[j][0]:
                    cross += 1
                    seen[1].update((i, j))
                if mode == "union":
                    common.append(
                        dict(
                            positive="/".join(map(str, rows[i][:4])),
                            negative="/".join(map(str, rows[j][:4])),
                        )
                    )
        for other, m in enumerate(counts):
            check(
                m["pairs"] == (cross if other else pairs)
                and seen[other] == {i for i in ids if flags[other][i] & (1 << k)},
                "pair enumeration",
            )
        metrics.append(
            dict(
                mode=mode,
                mixed=len(mixed),
                positive=counts[0]["pos"],
                negative=counts[0]["neg"],
                pairs=pairs,
                minority=sum(min(len(p), len(n)) for p, n in mixed),
                cross_positive=counts[1]["pos"],
                cross_negative=counts[1]["neg"],
                cross_pairs=cross,
            )
        )
    for other, masks in enumerate(flags):
        counts = defaultdict(Counter)
        for i, mask in enumerate(masks):
            for g in rows[i][5]:
                counts[g]["all_three"] += int(mask & 28 == 28)
                for k, mode in enumerate(MODES):
                    counts[g][mode] += (mask >> k) & 1
        for g in sorted(totals):
            detail.append(
                dict(
                    other_seed=other,
                    group=g,
                    total=totals[g],
                    **{m: counts[g][m] for m in (*MODES, "all_three")},
                )
            )
    save(out, "ambiguity.csv", metrics)
    save(out, "groups.csv", detail)
    with (out / "union.csv").open("w", newline="") as f:
        f.write("positive,negative\n")
        for r in common:
            f.write(f"{r['positive']},{r['negative']}\n")
    save(
        out,
        "conflicts.csv",
        [
            dict(
                seed=r[0],
                case=r[1],
                d=r[2],
                s=r[3],
                target=r[4],
                groups=" ".join(r[5]),
                mask=flags[0][i],
                cross=flags[1][i],
            )
            for i, r in enumerate(rows)
            if flags[0][i]
        ],
    )


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    metadata = json.loads((root / "parity.json").read_text())
    check(len(metadata) == 16, "lots")
    check(
        all(
            first_seed(i, m) == first_seed(1, metadata[0]) + 64 * (i - 1)
            for i, m in enumerate(metadata, 1)
        ),
        "mixed campaigns",
    )
    jobs = [(root, i, m) for i, m in enumerate(metadata, 1)]
    totals, rows = Counter(), []
    with ProcessPoolExecutor(5) as pool:
        keys = set().union(*pool.map(positive_keys, jobs))
        for counts, records in pool.map(observations, [(j, keys) for j in jobs]):
            totals.update(counts)
            rows.extend(records)
    check(
        sum(v for g, v in totals.items() if g.endswith(("+", "-"))) == 5242880, "grid"
    )
    check(
        sum(r[4] for r in rows) == sum(v for g, v in totals.items() if g.endswith("+")),
        "positives",
    )
    print(totals, flush=True)
    summarize(rows, totals, out)
