"""Distinguish state reunion from equality of outputs."""

import lzma
import sys
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_203 import transition
from p4_neighbour_transfer import WIDTH, N
from time_space import STABLE_CODES, check, compile_test, digest, verify

SOURCE = "654dd160df63150413eb8187dd05570d42546b21a31f708e3458ce1bd202563c"
SPAN = 180 * N


def cases():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_second_fields/runs.xz").read_bytes()
    )
    check(digest(raw) == SOURCE, "source")
    return [raw[i : i + WIDTH] for i in range(0, len(raw), WIDTH)]


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_field_reunion", [b[:148].hex() for b in cases()])
    raw = bytes.fromhex("".join(lines))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def analyze(root, out):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        len(raw) == 512 * SPAN
        and digest(raw) == (root / "sha256.txt").read_text().strip(),
        "length",
    )
    blocks = cases()
    rows = []
    for i, old in enumerate(blocks):
        d = 1 + 2 * (i // 128)
        mask = i // 2 % 64
        for probe in range(2):
            pos = (2 * i + probe) * SPAN
            data = raw[pos : pos + SPAN]
            j = 148 + probe * 2 * N
            check(
                data[32::180] == old[j : j + 2 * N : 2]
                and data[156::180] == old[j + 1 : j + 2 * N : 2],
                "replay",
            )
            for cell in range(16):
                transition(old, data[:180], cell, 0)
            if mask & 12 == 12:
                continue
            start = (2 * (i | 24) + probe) * SPAN
            target = raw[start : start + SPAN]
            reunion = signal = bit = None
            for t in range(151, 513):
                a = (t - 151) * 180
                if data[a : a + 148] == target[a : a + 148]:
                    if not reunion:
                        reunion = t
                else:
                    check(not reunion, "lost reunion")
                x, y = data[a + 32], target[a + 32]
                if not signal and x != y:
                    signal = t
                if not bit and (x >= 84) != (y >= 84):
                    bit = t
            rows.append(
                dict(
                    delay=d,
                    mask=mask,
                    target=mask | 12,
                    receiver="IO"[i % 2],
                    probe=probe,
                    primary=int(mask & 51 == 51),
                    reunion=reunion,
                    signal_diff=signal,
                    bit_diff=bit,
                    changed151=" ".join(
                        str(k) for k in range(148) if data[k] != target[k]
                    ),
                )
            )
    out.mkdir(parents=True, exist_ok=True)
    save(out, "pairs.csv", rows)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
