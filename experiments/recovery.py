"""Paired pulse timing study on frozen PASS 10, including full PyBoy controls."""

import csv
import gzip
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from extinction import compile_host, schedule
from pass11 import Session, check, digest, seed, verify
from pass11_phase import Phase

B = dict(C=14, S=15, P=4, R=12)


def native(out):
    compile_host(out)
    src = Path("experiments/extinction.c").read_text(encoding="utf8")
    header = (
        src[: src.index("static const char *names")]
        + src[src.index("static FILE *trace") : src.index("static void trial")]
    )
    (out / "extinction_step.h").write_text(header, encoding="utf8")
    exe = out / "recovery.exe"
    subprocess.run(
        [
            "gcc",
            "-std=c99",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-pedantic",
            "-I",
            out,
            "experiments/recovery.c",
            "-o",
            exe,
        ],
        check=True,
    )
    data = subprocess.check_output([exe])
    check(data == subprocess.check_output([exe]), "repeat")
    data = data.replace(b"\r\n", b"\n")
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, mtime=0))
    return data


def parity(args):
    out, number, h, dose, d, expected = args
    name = f"{number}-{h}-{dose}-{d}"
    path = out / (name + ".bin")
    subprocess.run(
        [out / "recovery.exe", h, str(dose), str(d), path, str(number)],
        check=True,
        stdout=subprocess.PIPE,
    )
    data = path.read_bytes()
    prefix = schedule(h, 0, 0)[:-544]
    bits = prefix + "1" * dose + "".join(str(int(t == d)) for t in range(1, 513)) + "10"
    check(len(data) == 148 * len(bits), "length")
    s = Session(seed(number))
    phase = Phase()
    try:
        while s.initial is None:
            s.advance()
        for i, bit in enumerate(bits):
            for f in range(6):
                while True:
                    s.advance(int(bit) if f == 0 else 0)
                    vb = s.gb.memory[s.addr["frames"]]
                    if i or f or vb or s.gb.memory[s.addr["ready"]]:
                        break
                check(vb == (6 * i + f + 1) % 256, "VBlank")
            phase.sample(s, i + 1, s.gb.memory[s.addr["frames"]])
            row = phase.rows[-1]
            check(row[133] == int(bit), f"{name} input {i + 1}")
            check(row == data[148 * i : 148 * (i + 1)], f"{name} state {i + 1}")
    finally:
        s.gb.stop(save=False)
    measured = phase.rows[-514:-2]
    death = next((t for t, r in enumerate(measured, 1) if r[0] == r[2] == 0), 0)
    check(death == expected, "CSV death tick")
    print(name, len(bits), "OK", flush=True)
    return dict(
        seed=number,
        history=h,
        dose=dose,
        delay=d,
        death=death,
        ticks=len(bits),
        sha256=digest(data),
    )


def groups(raw):
    pairs = {}
    for row in csv.DictReader(raw.decode().splitlines()):
        key = (int(row.pop("seed")), row.pop("h"), int(row.pop("dose")))
        d = int(row.pop("delay"))
        table = pairs.setdefault(key, {})
        check(d not in table, "duplicate")
        baseline = bytes.fromhex(row.pop("baseline_hex"))
        table[d] = dict(baseline=baseline, **{k: int(v) for k, v in row.items()})
    check(len(pairs) == 1024, "size")
    for s in range(732001, 732065):
        for h, b in B.items():
            for dose in (b - 1, b, b + 1, 56):
                table = pairs[s, h, dose]
                check(set(table) == set(range(33)), "delays")
                ref = table[0]["baseline"]
                check(len(ref) == 128, "baseline")
                for d in range(1, 33):
                    r = table[d]
                    check(
                        bytes(r[k] for k in ("x", "q", "e", "pool"))
                        == ref[4 * d - 4 : 4 * d],
                        "pair",
                    )
                    if table[0]["death"] and table[0]["death"] <= d:
                        check(r["death"] == table[0]["death"], "late pulse")
    return pairs


def main(out):
    verify()
    out.mkdir(parents=True)
    data = native(out)
    pairs = groups(data)
    cases = {
        (h, b, d) for h, b in [*B.items(), ("P", 3), ("P", 56)] for d in (0, 1, 13, 32)
    }
    for h, b in B.items():
        table = pairs[732001, h, b]
        saved = [d for d in range(1, 33) if table[0]["death"] and not table[d]["death"]]
        if saved:
            for d in (min(saved) - 1, min(saved), max(saved), max(saved) + 1):
                if 1 <= d <= 32:
                    cases.add((h, b, d))

    def job(s, h, dose, d):
        return (out, s, h, dose, d, pairs[s, h, dose][d]["death"])

    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(parity, [job(732001, *c) for c in sorted(cases)]))
        # Post hoc: all transitions of the three-block example, plus its control.
        extra = list(pool.map(parity, [job(732034, "R", 12, d) for d in range(14)]))
    verify()
    (out / "parity.json").write_text(
        json.dumps(
            dict(csv_sha256=digest(data), tests=results, exploratory=extra), indent=2
        )
        + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
