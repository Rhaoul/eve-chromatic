"""Run from the root with a fresh build directory. No human recordings."""

import csv
import gzip
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

from neighbours import CASES, check, compile_bench, digest, parity, verify

SEEDS = range(734001, 734065)


def compile_all(out):
    compile_bench(out)
    # Use the previous two runners as controls, changing only seed numbers.
    for source, exe in [
        (out / "reference.c", "recovery.exe"),
        (Path("experiments/neighbours.c"), "reference.exe"),
        (Path("experiments/substitutions.c"), "test.exe"),
    ]:
        local = out / source.name
        if source.name != "substitutions.c":
            code = source.read_text(encoding="utf8")
            check("733001" in code and "733064" in code, "seed range")
            local.write_text(
                code.replace("733001", "734001").replace("733064", "734064"),
                encoding="utf8",
            )
        else:
            local.write_bytes(source.read_bytes())
        subprocess.run(
            [
                "gcc",
                "-std=c99",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-pedantic",
                "-O2",
                "-I",
                out,
                local,
                "-o",
                out / exe,
            ],
            check=True,
        )


def controls(out):
    truth = {}
    ref = subprocess.check_output([out / "reference.exe"])
    for r in csv.DictReader(ref.decode().splitlines()):
        if r["arm"] not in ("N", "J"):
            continue
        key = int(r["seed"]), r["h"] + r["dose"], int(r["d"])
        vals = truth.setdefault(key, dict(base=int(r["ref"])))
        check(vals["base"] == int(r["ref"]), "control")
        vals[r["arm"]] = int(r["death"])
    check(len(truth) == 64 * 5 * 32, "reference")
    return truth


def native(out, truth):
    def run(s):
        args = [out / "test.exe", str(s)]
        raw = subprocess.check_output(args)
        check(raw == subprocess.check_output(args), f"repeat {s}")
        return raw.replace(b"\r\n", b"\n")

    header = b"seed,case,d,length,s,base,N,J,U,V\n"
    with ThreadPoolExecutor(4) as pool:
        data = header + b"".join(pool.map(run, SEEDS))
    lines = iter(data.decode().splitlines())
    next(lines)
    for (number, case, d), vals in sorted(
        truth.items(),
        key=lambda x: (x[0][0], [h + str(b) for h, b in CASES].index(x[0][1]), x[0][2]),
    ):
        for length in (1, 2, 4, 8):
            for s in range(1, 33):
                fields = next(lines).split(",")
                check(
                    fields[:8]
                    == list(
                        map(
                            str,
                            [
                                number,
                                case,
                                d,
                                length,
                                s,
                                vals["base"],
                                vals["N"],
                                vals["J"],
                            ],
                        )
                    ),
                    "reference grid",
                )
    check(next(lines, None) is None, "excess")
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
    return digest(data)


def main(out):
    verify()
    out.mkdir(parents=True)
    compile_all(out)
    truth = controls(out)
    jobs = {(734001, h, b, d) for h, b in CASES for d in (0, 1, 13, 32)}
    for number in SEEDS:
        if any(
            truth[number, "R12", d]["N"] and not truth[number, "R12", d]["J"]
            for d in range(1, 33)
        ):
            jobs.update((number, "R", 12, d) for d in range(1, 33))
            break

    def job(n, h, b, d):
        v = truth[n, h + str(b), d or 1]
        return out, n, h, b, d, v["N" if d else "base"]

    with ThreadPoolExecutor(1) as host, ProcessPoolExecutor(3) as emulator:
        calc = host.submit(native, out, truth)
        tests = list(emulator.map(parity, [job(*j) for j in sorted(jobs)]))
        sha = calc.result()
    verify()
    (out / "parity.json").write_text(
        json.dumps(dict(csv_sha256=sha, tests=tests), indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
