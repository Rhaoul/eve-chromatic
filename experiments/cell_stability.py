"""Calibrate sixteen disjoint pairs, then run all frozen tables on one test lot."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time_space import STABLE_CODES, check, compile_test, digest, stage, verify


def freeze(blocks):
    check(
        len(blocks) == 64
        and all(b["first"] == 748001 + i * 64 for i, b in enumerate(blocks)),
        "blocks",
    )
    tables = {}
    for i in range(16):
        group = blocks[4 * i : 4 * i + 4]
        for col, code in enumerate(("TL", "H"), 2):
            rows = [
                [sum(b["counts"][col][cell][y] for b in group) for y in (0, 1)]
                for cell in range(512)
            ]
            bits = bytearray(64)
            for cell, (n, p) in enumerate(rows):
                if p and 4 * p >= n + p:
                    bits[cell // 8] |= 1 << (cell % 8)
            tables[f"{code}{i + 1:02d}"] = dict(
                first=group[0]["first"],
                last=group[-1]["first"] + 63,
                counts=rows,
                hex=bits.hex(),
                sha256=digest(bits),
            )
    packed = bytes.fromhex("".join(t["hex"] for t in tables.values()))
    return dict(tables=tables, tables_sha256=digest(packed)), packed


def main(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES)
    blocks = [None] * 64
    with ProcessPoolExecutor(8) as pool:
        jobs = {pool.submit(stage, root, True, STABLE_CODES, i): i for i in range(64)}
        for count, job in enumerate(as_completed(jobs), 1):
            i = jobs[job]
            blocks[i] = job.result()
            print(count, "verified", blocks[i]["first"], flush=True)
    meta, packed = freeze(blocks)
    (root / "blocks.json").write_bytes((json.dumps(blocks) + "\n").encode())
    (root / "calibration.json").write_bytes((json.dumps(meta) + "\n").encode())
    (root / "frozen.bin").write_bytes(packed)
    print("frozen", digest(packed), flush=True)
    stage(root, False, STABLE_CODES)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
