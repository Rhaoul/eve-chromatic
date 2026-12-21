"""Post hoc check of critical ticks, coverage, and unsimplified death times."""

import csv
import gzip
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1])
src = (out / "substitutions.c").read_text()
# Keep the original preparation, reference and naive audit, omit the optimised path.
header = (
    src[: src.index("static int splice")]
    + src[src.index("static int audit") : src.index("int main(")]
)
(out / "audit_steps.h").write_text(header.replace("static int death[2];", ""))
exe = out / "audit.exe"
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
        out,
        "experiments/substitutions_audit.c",
        "-o",
        exe,
    ],
    check=True,
)
with (out / "pairs.csv").open() as f:
    pairs = [r for r in csv.DictReader(f) if bool(int(r["N"])) != bool(int(r["J"]))]
keys = {(r["seed"], r["case"], r["d"]) for r in pairs}
tasks = "".join(f"{r['seed']} {r['case'][0]} {r['case'][1:]} {r['d']}\n" for r in pairs)
result = subprocess.check_output([exe], input=tasks.encode()).decode().splitlines()
counts = Counter()
ticks = {}
for r in pairs:
    x = int(r["U1"], 16) & int(r["V1"], 16)
    counts["unique"] += x.bit_count() == 1
    tick = x.bit_length()
    ticks[r["seed"], r["case"], r["d"]] = tick
    counts[f"lead_{max(int(r['N']), int(r['J'])) - int(r['d']) - tick}"] += 1
with gzip.open(out / "runs.csv.gz", "rt") as f:
    i = 0
    for row in csv.reader(f):
        key = tuple(row[:3])
        if key not in keys:
            continue
        if result[i] != ",".join(row[-2:]):
            raise ValueError(row)
        i += 1
        length, s, base, n, j, u, v = map(int, row[3:])
        switched = bool(n) != bool(u) and bool(j) != bool(v)
        covered = s <= ticks[key] < s + length
        counts["coverage_mismatch"] += switched != covered
        counts[f"switched_{length}"] += switched
if len(result) != i or i != 128 * len(pairs):
    raise ValueError("length")
counts.update(pairs=len(pairs), checks=i * 2)
print(counts)
(out / "audit.json").write_text(json.dumps(counts, indent=2, sort_keys=True) + "\n")
