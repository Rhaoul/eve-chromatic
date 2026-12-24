"""Collect paired energy sweeps beyond 4D on the host."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from p4_4d_energy import cohort
from time_space import STABLE_CODES, check, compile_test, digest, verify


def collect(root):
    verify()
    states = cohort()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=777001)
    exe = root / "silence.exe"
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
            "experiments/p4_4d_silence.c",
            "-o",
            exe,
        ],
        check=True,
    )

    def run(state):
        n, b, D, pre, _ = state
        line = f"{n} {b} {pre.hex()}\n".encode()
        raw = subprocess.check_output([exe], input=line)
        check(raw == subprocess.check_output([exe], input=line), "repeat")
        data = bytes.fromhex(raw.decode())
        check(len(data) == 984 + (256 - 4 * D) * 2560, "size")
        return data

    with ThreadPoolExecutor(12) as pool:
        blocks = []
        for i, data in enumerate(pool.map(run, states), 1):
            blocks.append(data)
            if i % 10 == 0:
                print(i, flush=True)
    verify()
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(blocks)
    (out / "runs.bin.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "parity.json").write_text(
        json.dumps(dict(sha256=digest(raw), keys=[s[:3] for s in states]), indent=2)
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
