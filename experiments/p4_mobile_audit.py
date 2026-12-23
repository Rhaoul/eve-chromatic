"""Post hoc check without reusing states or suffixes for any amplitude."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from time_space import check, digest


def audit(root, number):
    src = root / "analysis"
    sha = json.loads((src / "parity.json").read_text())["hashes"][number - 1]
    raw = lzma.decompress((src / f"{number:02d}.txt.xz").read_bytes())
    check(digest(raw) == sha, "archive")
    requests = []
    expected = []
    for line in raw.splitlines():
        n, d, t, N, _, data = line.split()
        if 0 < int(N) < int(t):
            continue
        if any(
            data[i + 2 : i + 5] != b"000" and (not int(N) or data[i : i + 2] != b"00")
            for i in range(0, len(data), 5)
        ):
            requests.append(b" ".join((n, d, t)))
            expected.append(data)
    actual = subprocess.check_output(
        [root / "audit.exe"], input=b"\n".join(requests) + b"\n"
    )
    check(actual.splitlines() == expected, "full replay differs")
    return len(expected)


if __name__ == "__main__":
    root = Path(sys.argv[1])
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
            "experiments/p4_mobile_audit.c",
            "-o",
            root / "audit.exe",
        ],
        check=True,
    )
    with ThreadPoolExecutor(8) as pool:
        counts = list(pool.map(lambda n: audit(root, n), range(1, 9)))
    print(counts, sum(counts), "curves checked")
