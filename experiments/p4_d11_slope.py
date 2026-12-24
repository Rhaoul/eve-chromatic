"""Collect paired silent cuts, checking historical branches during execution."""

import json
import lzma
import subprocess
import sys
from pathlib import Path
from p4_d11 import LIVE, SIZE
from p4_d11_energy import backgrounds, natural, WIDTH
from p4_d11_threshold import ARMS
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "f83d132a5bf8b52b8c8460a6bbff73fe9c11246f1975eb9ea13b1016c68ad3d0"


def cuts(seeds):
    states = backgrounds(seeds)
    result = {}
    for (n, base), (pre, trace) in states.items():
        result[n, base, 14] = pre
        for c in range(15, 23):
            j = (c - 15) * 180
            result[n, base, c] = trace[j : j + 148]
    return result


def collect(root):
    verify()
    old = natural()
    states = cuts(old)
    root.mkdir(parents=True)
    ref = Path("docs/reports/data/p4_d11_threshold")
    meta = json.loads((ref / "parity.json").read_text())
    hist = lzma.decompress((ref / "runs.bin.xz").read_bytes())
    check(
        digest(hist) == SOURCE
        and meta["seeds"] == list(old)
        and list(map(tuple, meta["arms"])) == ARMS,
        "controls",
    )
    controls = root / "controls.bin"
    with controls.open("wb") as fp:
        for i, n in enumerate(old):
            for base in (33, 34):
                for c in range(14, 23):
                    fp.write(states[n, base, c])
                j = (i * len(ARMS) + ARMS.index((base, 18))) * WIDTH
                fp.write(hist[j : j + 5 * WIDTH])
    compile_test(root, STABLE_CODES, crossed=True, abc_first=774001)
    exe = root / "slope.exe"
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
            "experiments/p4_d11_slope.c",
            "-o",
            exe,
        ],
        check=True,
    )

    def run():
        return subprocess.check_output(
            [exe, controls], input="".join(f"{n}\n" for n in old).encode()
        )

    raw = run()
    check(raw == run(), "repeat")
    raw = raw.replace(b"\r\n", b"\n")
    tests = []
    for n in (*LIVE, 774001, 774128):
        tests.append(parity((root, n, "P", 4, 11, 0 if n in LIVE else 23)))
        data = (root / f"{n}-P-4-11.bin").read_bytes()
        check(
            data[:-296] == b"".join(old[n][i : i + 148] for i in range(180, SIZE, 180)),
            "SM83",
        )
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.txt.xz").write_bytes(lzma.compress(raw, preset=3))
    (out / "parity.json").write_text(
        json.dumps(
            dict(source=SOURCE, sha256=digest(raw), seeds=list(old), tests=tests),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
