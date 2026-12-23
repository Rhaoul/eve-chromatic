"""Equal-sum interventions on naturally weighted receivers in the P4 ring."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from itertools import product
from pathlib import Path

from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 766001
DELAYS = (1, 10, 22, 32)


def grid(lot):
    first = FIRST + 8 * lot
    return product(range(first, first + 8), range(1, 33), range(16))


def run(root, lot):
    cmd = [root / "asym.exe", str(lot)]
    raw = subprocess.check_output(cmd)
    check(raw == subprocess.check_output(cmd), "native repeat")
    raw = raw.replace(b"\r\n", b"\n")
    controls = {}
    for line, (n, d, i) in zip(raw.splitlines(), grid(lot), strict=True):
        fields = line.split()
        check(tuple(map(int, fields[:3])) == (n, d, i) and len(fields) == 27, "order")
        if (n - FIRST) % 16 == 0 and d in DELAYS and i == 0:
            controls[root, n, "P", 4, d, int(fields[4])] = bytes.fromhex(
                fields[5].decode()
            )
    (root / "analysis" / f"{lot + 1:02d}.txt.xz").write_bytes(
        lzma.compress(raw, preset=2)
    )
    print("verified lot", lot + 1, flush=True)
    return digest(raw), controls


def main(root):
    verify()
    root.mkdir(parents=True)
    dest = root / "analysis"
    dest.mkdir()
    compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
    # Only the generated host header in this new build directory is edited.
    header = root / "ablated.h"
    text = header.read_text()
    check(text.count("override_reads && i == 0") == 2, "read sites")
    header.write_text(
        text.replace("override_reads && i == 0", "override_reads && i == receiver")
    )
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
            "experiments/p4_asym.c",
            "-o",
            root / "asym.exe",
        ],
        check=True,
    )
    hashes = []
    jobs = {}
    with ThreadPoolExecutor(8) as pool:
        for sha, tests in pool.map(lambda lot: run(root, lot), range(8)):
            hashes.append(sha)
            jobs.update(tests)
    check(len(jobs) == 16, "coverage")
    with ProcessPoolExecutor(5) as pool:
        checks = list(pool.map(parity, jobs))
    for job, z in zip(jobs, checks, strict=True):
        _, n, _, _, d, _ = job
        data = (root / f"{n}-P-4-{d}.bin").read_bytes()
        check(
            digest(data) == z["sha256"] and data[281 * 148 : 282 * 148] == jobs[job],
            "SM83",
        )
    verify()
    (dest / "parity.json").write_text(
        json.dumps(dict(hashes=hashes, tests=checks), indent=2) + "\n"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
