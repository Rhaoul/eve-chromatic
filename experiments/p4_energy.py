"""Cross one initial energy edit with two read values on frozen P4 states."""

import json
import lzma
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from distance import twice
from p4_grid import FIRST, grid
from p4_grid_summary import local
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "643096148223b389f23985a1b78663d6240299cc042e86362bca1f1f31575a67"
ARMS = tuple(product((4, 5), (53, 54)))
FIELDS = "death left right x22 e22 a22 x23 e23 a23 x24 e24 a24 x512 e512 first_uptake".split()


def cohort():
    raw = lzma.decompress(Path("docs/reports/data/p4_grid/runs.txt.xz").read_bytes())
    check(digest(raw) == SOURCE, "P4 source")
    items = {}
    for (n, d), line in zip(grid(), raw.splitlines(), strict=True):
        sn, sd, death, hexstate, *values = line.split()
        check((int(sn), int(sd)) == (n, d), "grid order")
        pre = bytes.fromhex(hexstate.decode())
        if (
            pre[0] == 0
            and 105 <= pre[1] <= 107
            and pre[2] in (4, 5)
            and pre[3] == 32
            and pre[64] == 64
            and d != 21
        ):
            items[n, d] = (pre, int(death), list(map(int, values)))
    check(
        len(items) == 8776 and sum(pre[2] == 4 for pre, _, _ in items.values()) == 8613,
        "cohort",
    )
    return items


def decode(items, lines):
    for ((n, d), (pre, natural, old)), line in zip(items.items(), lines, strict=True):
        sn, sd, N, hexstate, *values = line.split()
        check(
            (int(sn), int(sd), int(N)) == (n, d, natural)
            and bytes.fromhex(hexstate) == pre,
            "starting state",
        )
        check(len(values) == 62, "arm width")
        fields = iter(values)
        arms = {}
        finals = []
        for e, v in ARMS:
            r = {name: int(next(fields)) for name in FIELDS}
            if e == pre[2]:
                i = 11 * (v - 53)
                check(
                    [r[f] for f in FIELDS[:9] + FIELDS[12:14]] == old[i : i + 11],
                    "original arm",
                )
            s, u = local((pre[0], pre[1], e, pre[3], pre[64]), v, v, 0)
            z, b = local(s, r["left"], r["right"], 128 * int(d == 22))
            check(
                (s[0], s[2], u, z[0], z[2], b) == tuple(r[k] for k in FIELDS[3:9]),
                "transition",
            )
            check(bool(r["death"]) == (r["x512"] == r["e512"] == 0), "terminal")
            if e == 5:
                final = bytes.fromhex(next(fields))
                check(
                    len(final) == 148
                    and (final[0], final[2]) == (r["x512"], r["e512"]),
                    "payload",
                )
                finals.append(final)
            arms[e, v] = r
        yield n, d, pre[2], natural, arms, finals[0] == finals[1]


def main(out):
    verify()
    items = cohort()
    out.mkdir(parents=True)
    compile_test(out, STABLE_CODES, crossed=True, abc_first=FIRST)
    lines = twice(out, "p4_energy", [f"{n} {d}" for n, d in items])
    jobs = {}
    for n, d, original, N, _, _ in decode(items, lines):
        jobs.setdefault(((n - FIRST) // 64, original), (out, n, "P", 4, d, N))
    print("native and archival checks passed", len(jobs), flush=True)
    with ProcessPoolExecutor(6) as pool:
        tests = list(pool.map(parity, jobs.values()))
    for z in tests:
        n, d = z["seed"], z["delay"]
        data = (out / f"{n}-P-4-{d}.bin").read_bytes()
        check(
            digest(data) == z["sha256"]
            and data[280 * 148 : 281 * 148] == items[n, d][0],
            "SM83 cut",
        )
    verify()
    dest = out / "analysis"
    dest.mkdir()
    raw = ("\n".join(lines) + "\n").encode()
    (dest / "runs.txt.xz").write_bytes(lzma.compress(raw, preset=3))
    meta = dict(source_sha256=SOURCE, native_sha256=digest(raw), tests=tests)
    (dest / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
