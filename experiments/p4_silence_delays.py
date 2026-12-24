"""Collect paired delay sweeps and check intact controls."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from itertools import product
from pathlib import Path
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 778001
DELAYS = (10, 14, 15, 16, 17, 18, 20, 32)
PLAN = list(product(range(FIRST, FIRST + 32), DELAYS))


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
    exe = root / "grid.exe"
    subprocess.run(
        [
            "gcc",
            "-std=c99",
            "-Wall",
            "-Wextra",
            "-pedantic",
            "-Werror",
            "-O2",
            "-I",
            root,
            "-I",
            "experiments",
            "experiments/p4_silence_delays.c",
            "-o",
            exe,
        ],
        check=True,
    )

    def run(key):
        n, d = key
        line = f"{n} {d}\n".encode()
        raw = subprocess.check_output([exe], input=line)
        check(raw == subprocess.check_output([exe], input=line), "repeat")
        return bytes.fromhex(raw.decode())

    with ThreadPoolExecutor(16) as pool:
        blocks = []
        for i, data in enumerate(pool.map(run, PLAN), 1):
            blocks.append(data)
            if i % 32 == 0:
                print(i, flush=True)
    jobs = [
        (root, FIRST, "P", 4, d, int.from_bytes(data[:2], "big"))
        for d, data in zip(DELAYS, blocks)
    ]
    with ProcessPoolExecutor(4) as pool:
        tests = list(pool.map(parity, jobs))
    for d, data in zip(DELAYS, blocks):
        ref = (root / f"{FIRST}-P-4-{d}.bin").read_bytes()
        check(ref[-515 * 148 : -2 * 148] == data[2 : 2 + 513 * 148], "reference")
    verify()
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(blocks)
    (out / "runs.bin.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "parity.json").write_text(
        json.dumps(
            dict(sha256=digest(raw), sizes=list(map(len, blocks)), tests=tests),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
