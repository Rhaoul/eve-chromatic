"""Prespecified extension to five X/Q bytes on branch 21."""

import csv
import lzma
import sys
from pathlib import Path
from collections import Counter
from p4_cross_601 import prepare, LOCAL
from p4_chain_601 import archive, run, analyze
from time_space import verify, check, digest


def compare(out, groups):
    base = Path("docs/reports/data/p4_cross_601")
    check(
        digest(lzma.decompress((base / "runs.xz").read_bytes()))
        == "b776a7426af031092aad9fcd3dede7f4f826e11b99a3ed4fee244fe397e48af0",
        "first run",
    )
    with lzma.open(base / "swaps.csv.xz", "rt") as f:
        ref = {tuple(r[:5]): r[5:] for r in csv.reader(f)}
    counts = Counter()
    controls = 0
    file = out / "swaps.csv"
    with file.open() as f:
        for row in csv.DictReader(f):
            key = tuple(list(row.values())[:5])
            group = groups[key[-1]]
            if group is None or len(group) != 5 or group <= LOCAL:
                check(ref[key] == list(row.values())[5:], "historical control")
                controls += 1
                if group is None or len(group) != 5:
                    continue
            counts[
                key[3], row["fix"], row["reverse"], row["fix_raw"], row["reverse_raw"]
            ] += 1
    print(controls, "controls", counts)
    (out / "swaps.csv.xz").write_bytes(lzma.compress(file.read_bytes(), preset=2))


if __name__ == "__main__":
    verify()
    paths, _ = archive()
    jobs, tests, _, groups = prepare(paths, five=True)
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, paths, jobs, tests)
    compare(out, groups)
    verify()
