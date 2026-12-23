"""Fixed-state host interventions on the archived ABC22 observations."""

import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from abc22 import key
from abc22_tape import SHA, archived, cohort
from cell_stability_summary import save
from distance import twice
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIELDS = "death divergence x22 e22 uptake22 x23 e23 uptake23 x512 e512".split()
VALUES = range(52, 56)


def decode(items, labels, lines):
    with Path("docs/reports/data/abc22_tape/donors.csv").open() as f:
        donors = {r["trial"]: r for r in csv.DictReader(f)}
    rows = []
    states = {}
    for (addr, n, d, k, times, test), line in zip(items, lines, strict=True):
        fields = line.split()
        sn, sd, base, N, J, U, V, left, right = map(int, fields[:9])
        donor = donors[addr]
        check((sn, sd) == (n, d) and (N, J, U, V) == times, "reference outcomes")
        check(
            [base, left, right] == [int(donor[j]) for j in ("base", "tl", "tr")], "tape"
        )
        raw = bytes.fromhex(fields[9])
        pre, frames = raw[:148], raw[148:]
        check(
            len(frames) == 117 and key(frames, 104) == k == bytes.fromhex(donor["key"]),
            "union",
        )
        check(
            bytes(pre[i] for i in (0, 1, 2, 64, 3, 60, 4, 56, 8, 52, 12, 48, 16))
            == frames[-13:],
            "cut",
        )
        states[addr] = pre
        check(len(fields) == 50, "width")
        for value in VALUES:
            i = 10 + (value - 52) * 10
            row = dict(
                trial=addr,
                target=labels[addr],
                value=value,
                **dict(zip(FIELDS, map(int, fields[i : i + 10]), strict=True)),
            )
            check(
                bool(row["death"]) == (row["x512"] == row["e512"] == 0),
                "terminal state",
            )
            if value == left == right:
                check(row["death"] == U, "natural donor replay")
            rows.append(row)
    return states, rows


def summary(out, pairs, labels, rows):
    data = {(r["trial"], r["value"]): r for r in rows}
    check(len(data) == 1440, "grid")
    profiles = []
    for addr, y in labels.items():
        times = [data[addr, v]["death"] for v in VALUES]
        contrast = ("both_live", "induced", "prevented", "both_dead")[
            2 * bool(times[1]) + bool(times[2])
        ]
        profiles.append(
            dict(
                trial=addr,
                target=y,
                contrast=contrast,
                **dict(zip(("t52", "t53", "t54", "t55"), times)),
            )
        )
    ok = {r["trial"] for r in profiles if r["contrast"] == "prevented"}
    result = dict(pairs_both_prevented=sum(p in ok and q in ok for p, q in pairs))
    for group in ("all", 0, 1):
        chosen = [r for r in profiles if group == "all" or r["target"] == group]
        group_rows = [r for r in rows if group == "all" or r["target"] == group]
        result[str(group)] = dict(
            contrasts=Counter(r["contrast"] for r in chosen),
            profiles=Counter("/".join(str(r[f"t{v}"]) for v in VALUES) for r in chosen),
            deaths={v: Counter(r[f"t{v}"] for r in chosen) for v in VALUES},
            first_difference={
                v: Counter(r["divergence"] for r in group_rows if r["value"] == v)
                for v in (53, 55)
            },
        )
    save(out, "arms.csv", rows)
    save(out, "profiles.csv", profiles)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result, flush=True)


def main(root, out):
    pairs, labels = cohort()
    items = list(archived(labels))
    if out is None:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=760001)
        lines = twice(root, "abc22_fixed", [f"{n} {d}" for _, n, d, *_ in items])
        states, rows = decode(items, labels, lines)
        jobs = [
            ((root, n, "P", 4, d, times[0]), addr)
            for addr, n, d, k, times, test in items
            if test
        ]
        check(len(jobs) == 32, "coverage")
        with ProcessPoolExecutor(6) as pool:
            tests = list(pool.map(parity, [job for job, addr in jobs]))
        for (job, addr), z in zip(jobs, tests, strict=True):
            _, n, _, _, d, _ = job
            data = (root / f"{n}-P-4-{d}.bin").read_bytes()
            check(
                digest(data) == z["sha256"]
                and data[280 * 148 : 281 * 148] == states[addr],
                "SM83 cut",
            )
        verify()
        out = root / "analysis"
        out.mkdir()
        raw = ("\n".join(lines) + "\n").encode()
        (out / "runs.txt").write_bytes(raw)
        meta = dict(pair_sha256=SHA, native_sha256=digest(raw), tests=tests)
        (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")
    else:
        raw = (root / "runs.txt").read_bytes().replace(b"\r\n", b"\n")
        meta = json.loads((root / "parity.json").read_text())
        check(
            meta["native_sha256"] == digest(raw) and meta["pair_sha256"] == SHA,
            "archive",
        )
        states, rows = decode(items, labels, raw.decode().splitlines())
        out.mkdir(parents=True, exist_ok=True)
    summary(out, pairs, labels, rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
