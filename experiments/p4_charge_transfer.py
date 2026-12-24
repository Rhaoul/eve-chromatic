"""Paired second-rank charge substitutions in the frozen 779041 probe."""

import lzma
import sys
from collections import Counter, defaultdict
from pathlib import Path
from cell_stability_summary import save
from distance import twice
from p4_neighbour_transfer import WIDTH, N, DELAYS, response, classify
from time_space import STABLE_CODES, check, compile_test, digest, verify

SOURCE = "b8307596b5e1eaaff5dd87ea1341187895d87945f5aa2d5b1cff5b6ead67c8c5"
ARMS = ("R0", "R1", "Q6", "Q10", "Q6+10", "R2")


def history():
    data = lzma.decompress(
        Path("docs/reports/data/p4_neighbour_transfer/runs.xz").read_bytes()
    )
    check(digest(data) == SOURCE and len(data) == 32 * 36 * WIDTH, "source")
    return [data[i : i + 6 * WIDTH] for i in range(0, len(data), 36 * WIDTH)]


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    jobs = [
        f"{d} {old[:148].hex()} {old[WIDTH : WIDTH + 148].hex()}"
        for d, old in zip(DELAYS, history(), strict=True)
    ]
    lines = twice(root, "p4_charge_transfer", jobs)
    check(all(len(x) == 24 * WIDTH for x in lines), "size")
    data = bytes.fromhex("".join(lines))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(data))
    (out / "sha256.txt").write_text(digest(data) + "\n")
    return out


def audit(blocks, old):
    check(b"".join(blocks[:4] + blocks[-2:]) == old, "three historical controls")
    for h in range(2):
        for j, cells in enumerate(((6,), (10,), (6, 10)), 2):
            expected = bytearray(blocks[2 + h][:148])
            for i in cells:
                expected[4 * i + 1] = blocks[1 - h][4 * i + 1]
            b = blocks[2 * j + h]
            check(
                b[:148] == expected and b[149] == 64 and b[149 + 2 * N] == 128,
                "charge only",
            )
            if expected == blocks[10 + h][:148]:
                check(b == blocks[10 + h], "identical initial states")
    return sum(a != b for a, b in zip(blocks[8][:148], blocks[10][:148]))


def analyze(root, out):
    data = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(data) == (root / "sha256.txt").read_text().strip()
        and len(data) == 32 * 12 * WIDTH,
        "archive",
    )
    rows = []
    totals = defaultdict(Counter)
    for d, old in zip(DELAYS, history(), strict=True):
        pos = (d - 1) * 12 * WIDTH
        blocks = [data[i : i + WIDTH] for i in range(pos, pos + 12 * WIDTH, WIDTH)]
        remaining = audit(blocks, old)
        for metric in ("bit", "signal"):
            traces = [response(b, metric == "bit") for b in blocks]
            for horizon in (64, N):
                pairs = [
                    tuple(x[:horizon] for x in traces[j : j + 2])
                    for j in range(0, 12, 2)
                ]
                ref, r1, q6, q10, both, r2 = pairs
                distinct = int(ref[0] != ref[1])
                for arm, pair in zip(ARMS, pairs, strict=True):
                    oi = classify(pair[0], ref[0], ref[1])
                    io = classify(pair[1], ref[1], ref[0])
                    first = next(
                        (
                            k + 1
                            for k in range(horizon)
                            if any(pair[h][k] != r2[h][k] for h in range(2))
                        ),
                        None,
                    )
                    row = dict(
                        delay=d,
                        metric=metric,
                        horizon=horizon,
                        distinct=distinct,
                        arm=arm,
                        joint_remaining_bytes=remaining,
                        same_sides=int(q6 == q10),
                        joint_only=int(both == r2 and q6 != r2 and q10 != r2),
                        I_to_O=io,
                        O_to_I=oi,
                        reciprocal=int(io == oi == "donor"),
                        contrast=int(pair[0] != pair[1]),
                        matches_R1=int(pair == r1),
                        matches_R2=int(pair == r2),
                        R2_I_to_O=int(pair[1] == r2[1]),
                        R2_O_to_I=int(pair[0] == r2[0]),
                        first_R2_difference=first,
                    )
                    rows.append(row)
                    g = totals[metric, horizon, distinct, arm]
                    g.update(["I_to_O_" + io, "O_to_I_" + oi])
                    g.update(
                        count=1,
                        reciprocal=row["reciprocal"],
                        contrast=row["contrast"],
                        matches_R1=row["matches_R1"],
                        matches_R2=row["matches_R2"],
                        R2_I_to_O=row["R2_I_to_O"],
                        R2_O_to_I=row["R2_O_to_I"],
                    )

    check(
        sum(
            r["distinct"]
            for r in rows
            if r["metric"] == "bit" and r["horizon"] == 64 and r["arm"] == "R0"
        )
        == 20,
        "baseline",
    )
    fields = sorted({k for g in totals.values() for k in g})
    summary = [
        dict(metric=m, horizon=h, distinct=v, arm=a, **{k: g[k] for k in fields})
        for (m, h, v, a), g in totals.items()
    ]
    out.mkdir(parents=True, exist_ok=True)
    save(out, "pairs.csv", rows)
    save(out, "summary.csv", summary)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
