"""Run from repository root with a fresh build directory. No human tapes."""

import csv
import gzip
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pass11 import Session, check, digest, seed, verify
from pass11_phase import Phase

PAT = ["M", "1/1", "4/4", "12/12", "4/12"]


def compile_host(out):
    src = Path("platforms/gbc/p10_main.c").read_text(encoding="utf8")
    check(
        digest(src.encode())
        == "fd0a59b37c8de735ffe9a1062566af8dc0f7170d4adf1caa0dd75649dbbfeeb2",
        "source",
    )
    header = "#include <stdint.h>\n#include <stdlib.h>\n#define EVE_STORAGE_PAYLOAD_LEN 148u\n"
    for start, stop in [
        ("#define P10_CELLS", "EveStorageMeta p10_meta"),
        ("static uint8_t p10_input", "static uint8_t p10_payload"),
        ("static uint8_t clip_u8", "void p10_load_state"),
        ("void e2_step", "static void on_vblank"),
    ]:
        i = src.index(start)
        header += src[i : src.index(stop, i)]
    (out / "p10_host.h").write_text(header, encoding="utf8")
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
            "experiments/extinction.c",
            "-o",
            out / "run.exe",
        ],
        check=True,
    )


def schedule(h, k, d):
    prefix = {
        "C": "",
        "S": "0" * 256,
        "P": "0" * 243 + "1" * 12 + "0",
        "R": "0" * 211 + "1" * 12 + "0" * 33,
    }[h]
    on, off = (96, 0) if not k else map(int, PAT[k].split("/"))
    pulses = ("1" * on + "0" * off) * 96
    stop = d + max(0, (d - 1) // on) * off
    stim = pulses[:stop]
    check(stim.count("1") == d, "dose")
    return prefix + stim.ljust(512, "0") + "1" + "0" * 31


def parity(job):
    out, h, k, d = job
    name = f"{h}-{k}-{d}"
    path = out / (name + ".bin")
    subprocess.run(
        [out / "run.exe", h, str(k), str(d), path], check=True, stdout=subprocess.PIPE
    )
    data = path.read_bytes()
    bits = schedule(h, k, d)
    check(len(data) == 148 * len(bits), "length")
    s = Session(seed(731001))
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
    print(name, len(bits), "OK", flush=True)
    return dict(history=h, pattern=PAT[k], dose=d, ticks=len(bits), sha256=digest(data))


def main(out):
    verify()
    out.mkdir(parents=True)
    compile_host(out)
    data = subprocess.check_output([out / "run.exe"]).replace(b"\r\n", b"\n")
    check(
        data == subprocess.check_output([out / "run.exe"]).replace(b"\r\n", b"\n"),
        "repeat",
    )
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, mtime=0))
    rows = list(csv.DictReader(data.decode().splitlines()))
    check(len(rows) == 64 * 4 * 481, "size")
    cases = {("S", k, 56) for k in range(5)} | {("S", 0, 0)}
    for h in "CSPR":
        cases.add((h, 0, 56))
        lethal = [
            int(r["dose"])
            for r in rows
            if r["seed"] == "731001"
            and r["h"] == h
            and r["pattern"] == "M"
            and int(r["dead512"])
        ]
        if lethal:
            cases.update((h, 0, d) for d in [min(lethal), max(0, min(lethal) - 1)])
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(parity, [(out, *c) for c in sorted(cases)]))
    verify()
    (out / "parity.json").write_text(
        json.dumps(dict(csv_sha256=digest(data), tests=results), indent=2) + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
