"""Generate host-only read substitutions. Compare native and SM83 intact traces."""

import csv
import gzip
import json
import subprocess
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

from recovery import compile_host, check, digest, parity, verify

CASES = [("R", 12), ("S", 15), ("S", 16), ("P", 4), ("C", 14)]


def compile_bench(out):
    compile_host(out)
    src = Path("experiments/extinction.c").read_text(encoding="utf8")
    wrapper = (
        src[: src.index("static const char *names")]
        + src[src.index("static FILE *trace") : src.index("static void trial")]
    )
    (out / "extinction_step.h").write_text(wrapper, encoding="utf8")
    # Change only the seed range in the reference runner.
    old = Path("experiments/recovery.c").read_text(encoding="utf8")
    old = old.replace("732001", "733001").replace("732064", "733064")
    (out / "reference.c").write_text(old, encoding="utf8")
    hdr = (out / "p10_host.h").read_text(encoding="utf8")
    for side, index in [("l", "left"), ("r", "right")]:
        original = f"uint8_t x_{side} = state->cells[{index}].signal;"
        check(hdr.count(original) == 1, "read site")
        hdr = hdr.replace(
            original,
            f"uint8_t x_{side} = (override_reads && i == 0) ? incoming_{side} : state->cells[{index}].signal;",
        )
    (out / "ablated.h").write_text(hdr, encoding="utf8")
    (out / "instrument.h").write_text(
        wrapper.replace("p10_host.h", "ablated.h"), encoding="utf8"
    )
    for f, exe in [
        (out / "reference.c", "recovery.exe"),
        (Path("experiments/neighbours.c"), "neighbours.exe"),
    ]:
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
                f,
                "-o",
                out / exe,
            ],
            check=True,
        )


def blocks(ds):
    return sum(i - 1 not in ds for i in ds)


def main(out):
    verify()
    out.mkdir(parents=True)
    compile_bench(out)
    ref = subprocess.check_output([out / "recovery.exe"])
    truth = {}
    for row in csv.DictReader(ref.decode().splitlines()):
        key = (int(row["seed"]), row["h"], int(row["dose"]), int(row["delay"]))
        if key[1:3] in CASES:
            truth[key] = row
    check(len(truth) == 64 * 5 * 33, "reference")
    data = subprocess.check_output([out / "neighbours.exe"])
    check(data == subprocess.check_output([out / "neighbours.exe"]), "repeat")
    data = data.replace(b"\r\n", b"\n")
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, mtime=0))
    seen = set()
    for r in csv.DictReader(data.decode().splitlines()):
        if r["arm"] != "N":
            continue
        s, h, b, d = int(r["seed"]), r["h"], int(r["dose"]), int(r["d"])
        key = (s, h, b, d)
        seen.add(key)
        check(
            r["ref"] == truth[s, h, b, 0]["death"]
            and all(
                r[k] == truth[key][k]
                for k in ("x", "q", "e", "pool", "death", "final_x", "final_e")
            ),
            str(key),
        )
    check(len(seen) == 64 * 5 * 32, "intact")
    jobs = {(733001, h, b, d) for h, b in CASES for d in (0, 1, 13, 32)}
    for s in range(733001, 733065):
        if (
            int(truth[s, "R", 12, 0]["death"])
            and blocks(
                {d for d in range(1, 33) if not int(truth[s, "R", 12, d]["death"])}
            )
            >= 2
        ):
            jobs.update((s, "R", 12, d) for d in range(1, 33))
            break
    with ProcessPoolExecutor(4) as pool:
        tests = list(
            pool.map(
                parity, [(out, *job, int(truth[job]["death"])) for job in sorted(jobs)]
            )
        )
    verify()
    (out / "parity.json").write_text(
        json.dumps(dict(csv_sha256=digest(data), tests=tests), indent=2) + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
