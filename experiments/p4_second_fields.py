"""Second-rank factorial transfer at a frozen first rank."""

import lzma
import sys
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_neighbour_transfer import WIDTH, N, response
from time_space import STABLE_CODES, check, compile_test, digest, verify

SOURCE = "0e929f57e2f1b9f408cd5f1dec0a9ccba6b6aeb5dfddb80ccc3add97838e85eb"
FIELDS = ("Q6", "Q10", "X6", "X10", "E6", "E10")


def archive():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_charge_transfer/runs.xz").read_bytes()
    )
    check(digest(raw) == SOURCE, "history")
    return {
        d: [
            raw[i : i + WIDTH]
            for i in range((d - 1) * 12 * WIDTH, d * 12 * WIDTH, WIDTH)
        ]
        for d in (1, 3)
    }


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    jobs = [f"{d} {v[0][:148].hex()} {v[1][:148].hex()}" for d, v in archive().items()]
    lines = twice(root, "p4_second_fields", jobs)
    check(all(len(x) == 256 * WIDTH for x in lines), "size")
    data = bytes.fromhex("".join(lines))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(data))
    (out / "sha256.txt").write_text(digest(data) + "\n")
    return out


def analyze(root, out):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == 256 * WIDTH,
        "archive",
    )
    rows = []
    for index, (d, old) in enumerate(archive().items()):
        start = index * 128 * WIDTH
        blocks = [raw[i : i + WIDTH] for i in range(start, start + 128 * WIDTH, WIDTH)]
        for mask in range(64):
            for h in range(2):
                block = blocks[mask * 2 + h]
                expected = bytearray(old[2 + h][:148])
                for k, field in enumerate(FIELDS):
                    j = 4 * int(field[1:]) + "XQE".index(field[0])
                    if mask & (1 << k):
                        expected[j] = old[1 - h][j]
                check(
                    expected == block[:148]
                    and block[149] == 64
                    and block[149 + 2 * N] == 128,
                    "exchange",
                )
                if mask in (0, 1, 2, 3, 63):
                    check(
                        block == old[2 * (5 if mask == 63 else mask + 1) + h],
                        "historical replay",
                    )
        for metric in ("bit", "signal"):
            traces = [response(b, metric == "bit") for b in blocks]
            refs = [response(b, metric == "bit") for b in old[:2]]
            for horizon in (64, N):
                successes = []
                matches = []
                for mask in range(64):
                    row = dict(
                        delay=d,
                        metric=metric,
                        horizon=horizon,
                        mask=mask,
                        fields="+".join(
                            f for k, f in enumerate(FIELDS) if mask & (1 << k)
                        )
                        or "R1",
                    )
                    for h, label in enumerate(("O_to_I", "I_to_O")):
                        x = traces[2 * mask + h][:horizon]
                        target = traces[126 + h][:horizon]
                        row[label] = int(x == refs[1 - h][:horizon])
                        row[label + "_R2"] = int(x == target)
                        row[label + "_first_diff"] = next(
                            (
                                151 + i
                                for i, (a, b) in enumerate(zip(x, target))
                                if a != b
                            ),
                            None,
                        )
                        for t in (174, 196):
                            row[label + "_" + str(t)] = x[t - 151]
                    for name, group, success in [
                        ("donor", successes, row["I_to_O"] and row["O_to_I"]),
                        ("R2", matches, row["I_to_O_R2"] and row["O_to_I_R2"]),
                    ]:
                        row[name] = int(success)
                        row[name + "_minimal"] = int(
                            success and not any(m & mask == m for m in group)
                        )
                        if success:
                            group.append(mask)
                    rows.append(row)
    out.mkdir(parents=True, exist_ok=True)
    save(out, "pairs.csv", rows)
    save(out, "minimal.csv", [r for r in rows if r["donor_minimal"] or r["R2_minimal"]])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
