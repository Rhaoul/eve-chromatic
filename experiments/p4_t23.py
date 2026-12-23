"""Audit the two P4 exceptions and both tick 23 branches through tick 512."""

import json
import lzma
import sys
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_grid import FIRST
from p4_grid_summary import local
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SEEDS = (762104, 762873)
SOURCE = "f76a2824b23ba5e022df4a2e2016e7df5993bbef0b3eaee0fd6c625f07744b8a"


def exceptions():
    raw = lzma.decompress(Path("docs/reports/data/p4_energy/runs.txt.xz").read_bytes())
    check(digest(raw) == SOURCE, "energy archive")
    result = {}
    for line in raw.splitlines():
        f = line.split()
        # Four arms in order (4,53), (4,54), (5,53), (5,54).
        if tuple(int(f[i]) for i in (4, 19, 34, 50)) != (23, 0, 0, 0):
            check(int(f[1]) == 10 and int(f[34]) == 24, "historical exception")
            result[int(f[0])] = (
                int(f[2]),
                bytes.fromhex(f[3].decode()),
                list(map(int, f[34:49])),
                bytes.fromhex(f[49].decode()),
            )
    check(tuple(result) == SEEDS, "cohort")
    return result


def decode(raw, old):
    samples = []
    results = []
    for n, line in zip(SEEDS, raw.decode().splitlines(), strict=True):
        seed, N, encoded = line.split()
        payload = bytes.fromhex(encoded)
        natural, pre, expected, final = old[n]
        check((int(seed), int(N)) == (n, natural) and payload[:148] == pre, "natural")
        check(len(payload) == 148 + 149 * (1 + 2 * 490), "coverage")
        cut = payload[148:297]
        check(cut[60] == cut[4] == 49, "natural reads")
        for i, v in enumerate((49, 50)):
            start = 297 + i * 490 * 149
            trace = {22: cut}
            trace.update(
                {
                    23 + j: payload[k : k + 149]
                    for j, k in enumerate(range(start, start + 490 * 149, 149))
                }
            )
            death = uptake = 0
            for t, row in trace.items():
                if death:
                    check(row[0] == row[2] == 0, "absorbing")
                if not death and row[0] == row[2] == 0:
                    death = t
                if t >= 23 and row[148] and not uptake:
                    uptake = t
                if t in (23, 24):
                    p = trace[t - 1]
                    left, right = (v, v) if t == 23 else (p[60], p[4])
                    state, taken = local((*p[:4], p[64]), left, right, 0)
                    check(
                        state == (*row[:4], row[64]) and taken == row[148],
                        "local transition",
                    )
                samples.append(
                    dict(
                        seed=n,
                        value=v,
                        t=t,
                        x=row[0],
                        charge=row[1],
                        energy=row[2],
                        pool=row[64],
                        uptake=row[148],
                    )
                )
            if v == 49:
                measured = [death, cut[60], cut[4]]
                for t in (22, 23, 24):
                    measured.extend(trace[t][k] for k in (0, 2, 148))
                measured.extend((trace[512][0], trace[512][2], uptake))
                check(
                    measured == expected and trace[512][:148] == final, "historical arm"
                )
            results.append(
                dict(
                    seed=n,
                    value=v,
                    death=death,
                    first_uptake=uptake,
                    x512=trace[512][0],
                    energy512=trace[512][2],
                    criterion=int(
                        death == 24 if v == 49 else death == 0 and uptake == 24
                    ),
                )
            )
    return samples, results


def main(root, out):
    old = exceptions()
    if out is None:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
        lines = twice(root, "p4_t23", list(map(str, SEEDS)))
        raw = ("\n".join(lines) + "\n").encode()
        samples, results = decode(raw, old)
        tests = []
        for n in SEEDS:
            z = parity((root, n, "P", 4, 10, old[n][0]))
            data = (root / f"{n}-P-4-10.bin").read_bytes()
            check(
                digest(data) == z["sha256"]
                and data[280 * 148 : 281 * 148] == old[n][1],
                "SM83",
            )
            tests.append(z)
        verify()
        out = root / "analysis"
        out.mkdir()
        (out / "runs.txt.xz").write_bytes(lzma.compress(raw))
        meta = dict(source_sha256=SOURCE, native_sha256=digest(raw), tests=tests)
        (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")
    else:
        raw = lzma.decompress((root / "runs.txt.xz").read_bytes())
        meta = json.loads((root / "parity.json").read_text())
        check(
            meta["native_sha256"] == digest(raw) and meta["source_sha256"] == SOURCE,
            "archive",
        )
        samples, results = decode(raw, old)
        out.mkdir(parents=True, exist_ok=True)
    save(out, "ticks.csv", samples)
    save(out, "outcomes.csv", results)
    print(results)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
