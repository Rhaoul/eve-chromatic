"""Pool disjoint calibration blocks before a single held-out evaluation."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from time_space import SIZE_CODES, check, compile_test, digest, stage, verify


def calibrate(root):
    blocks = [None] * 16
    with ProcessPoolExecutor(6) as pool:
        jobs = {pool.submit(stage, root, True, SIZE_CODES, i): i for i in range(16)}
        for job in as_completed(jobs):
            i = jobs[job]
            blocks[i] = job.result()
            check(blocks[i]["first"] == 745001 + i * 64, "block order")
            print("verified block", i, flush=True)
    (root / "blocks.json").write_text(json.dumps(blocks) + "\n")
    counts = {}
    tables = {}
    for k, code in enumerate(SIZE_CODES):
        n = 1 if k < 2 else (1, 4, 16)[(k - 2) // 2]
        col = k if k < 2 else 2 + k % 2
        rows = [
            [sum(block["counts"][col][i][y] for block in blocks[:n]) for y in (0, 1)]
            for i in range(512)
        ]
        bits = bytearray(64)
        for i, (neg, pos) in enumerate(rows):
            if pos and 4 * pos >= neg + pos:
                bits[i // 8] |= 1 << (i % 8)
        counts[code] = rows
        tables[code] = bits.hex()
    frozen = bytes.fromhex("".join(tables.values()))
    meta = dict(
        tables=tables,
        counts=counts,
        tables_sha256=digest(frozen),
        per_table_sha256={k: digest(bytes.fromhex(v)) for k, v in tables.items()},
        blocks_sha256=digest((root / "blocks.json").read_bytes()),
    )
    (root / "calibration.json").write_text(json.dumps(meta) + "\n")
    (root / "frozen.bin").write_bytes(frozen)
    print("frozen", digest(frozen), flush=True)


def compare_sizes(root, train, vectors, paired):
    """Track coverage changes separately from threshold crossings in known cells."""
    data = (root / "blocks.json").read_bytes()
    # Git may normalize the single terminal newline of this one-line JSON.
    payload = data.rstrip(b"\r\n")
    check(
        train["blocks_sha256"] in {digest(payload + eol) for eol in (b"\n", b"\r\n")},
        "blocks",
    )
    blocks = json.loads(data)
    check([b["first"] for b in blocks] == list(range(745001, 746025, 64)), "prefixes")
    with (root / "changes.csv").open("w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(
            "before after cell old_neg old_pos new_neg new_pos old_on new_on test_neg test_pos".split()
        )
        for prefix, col in (("TL", 2), ("H", 3)):
            totals = [[0, 0] for _ in range(512)]
            for block_no, block in enumerate(blocks, 1):
                for total, row in zip(totals, block["counts"][col]):
                    total[0] += row[0]
                    total[1] += row[1]
                if block_no in (1, 4, 16):
                    code = prefix + str(block_no * 64)
                    check(totals == train["counts"][code], "pooled counts")
                    for level in ("full", "table"):
                        check(
                            vectors[level, code] == vectors[level, prefix + "64"],
                            "index drift",
                        )
            for n, m in [(64, 256), (256, 1024), (64, 1024)]:
                before, after = prefix + str(n), prefix + str(m)
                diff = [0] * 4
                for i, (old, new) in enumerate(
                    zip(train["counts"][before], train["counts"][after])
                ):
                    a, b = [int(y > 0 and y * 3 >= x) for x, y in (old, new)]
                    neg, pos = vectors["table", before].get(i, (0, 0))[:2]
                    if sum(new) or neg + pos:
                        writer.writerow([before, after, i, *old, *new, a, b, neg, pos])
                    if a != b:
                        diff[a] += pos
                        diff[2 + a] += neg
                check(
                    diff == list(paired["all", after, before].values())[:4],
                    "paired transitions",
                )


if __name__ == "__main__":
    verify()
    root = Path(sys.argv[1])
    root.mkdir(parents=True)
    compile_test(root, SIZE_CODES)
    calibrate(root)
    stage(root, False, SIZE_CODES)
