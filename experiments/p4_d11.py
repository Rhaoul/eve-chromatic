"""Replay the archived P4 delay-11 cohort without changing any input."""

import json
import lzma
import sys
from pathlib import Path
from distance import twice
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "a4ed91eec1e9aab68d55f4d935814dc4762f7bc878121693f4ceed9f9199084f"
LIVE = (774052, 774117)
SIZE = 773 * 180


def cohort():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_received/test/scan.txt.xz").read_bytes()
    )
    check(digest(raw) == SOURCE, "source")
    cases = {}
    for line in raw.splitlines():
        if not line.startswith(b"L,"):
            continue
        _, n, d, death, h, t, cut = line.split(b",")
        if d != b"11":
            continue
        b = bytes.fromhex(h.decode())
        if b[60:63] == bytes([102, 179, 12]):
            cases[int(n)] = (int(death), b, int(t), bytes.fromhex(cut.decode()))
    check(
        len(cases) == 78
        and tuple(n for n, v in cases.items() if not v[0]) == LIVE
        and sum(v[0] == 23 for v in cases.values()) == 76,
        "cohort",
    )
    return cases


def collect(root):
    verify()
    cases = cohort()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=774001)
    lines = twice(root, "p4_d11", list(map(str, cases)))
    traces = {n: bytes.fromhex(line) for n, line in zip(cases, lines, strict=True)}
    raw = b"".join(traces.values())
    dead = sorted(set(cases) - set(LIVE))
    tests = []
    for n in (*LIVE, dead[0], dead[-1]):
        tests.append(parity((root, n, "P", 4, 11, cases[n][0])))
        data = (root / f"{n}-P-4-11.bin").read_bytes()
        check(
            data[:-296]
            == b"".join(traces[n][i : i + 148] for i in range(180, SIZE, 180)),
            "SM83",
        )
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.bin.xz").write_bytes(lzma.compress(raw, preset=3))
    (out / "parity.json").write_text(
        json.dumps(
            dict(source=SOURCE, sha256=digest(raw), seeds=list(cases), tests=tests),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
