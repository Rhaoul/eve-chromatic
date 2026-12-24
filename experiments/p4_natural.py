"""Collect verified, intact P4 trajectories with a silent-cell mask."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from pathlib import Path
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 779001
DELAYS = (0, 10, 14, 15, 16, 17, 18, 20, 32)
SIZE = 2 + 513 * 150


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
    exe = root / "natural.exe"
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
            "experiments/p4_natural.c",
            "-o",
            exe,
        ],
        check=True,
    )
    out = root / "analysis"
    out.mkdir()

    def run(n):
        line = f"{n}\n".encode()
        raw = subprocess.check_output([exe], input=line)
        check(raw == subprocess.check_output([exe], input=line), "repeat")
        data = bytes.fromhex(raw.decode())
        check(len(data) == SIZE * 33, "size")
        (out / f"{n}.xz").write_bytes(lzma.compress(data, preset=2))
        return digest(data)

    with ThreadPoolExecutor(6) as pool:
        hashes = list(pool.map(run, range(FIRST, FIRST + 64)))
    raw = lzma.decompress((out / f"{FIRST}.xz").read_bytes())
    jobs = [
        (root, FIRST, "P", 4, d, int.from_bytes(raw[d * SIZE : d * SIZE + 2], "big"))
        for d in DELAYS
    ]
    with ProcessPoolExecutor(4) as pool:
        tests = list(pool.map(parity, jobs))
    for d in DELAYS:
        ref = (root / f"{FIRST}-P-4-{d}.bin").read_bytes()
        block = raw[d * SIZE + 2 : (d + 1) * SIZE]
        check(
            ref[-515 * 148 : -2 * 148]
            == b"".join(block[i + 2 : i + 150] for i in range(0, len(block), 150)),
            "reference",
        )
    verify()
    (out / "parity.json").write_text(
        json.dumps(dict(sha256=hashes, tests=tests), indent=2) + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
