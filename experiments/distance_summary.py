"""Spatial separation of the selected K9 pairs, strictly before substitution."""

import json
import lzma
import sys
from pathlib import Path
from cell_stability_summary import save
from distance import ARCHIVE, PAIR_SHA, STEPS, cohort
from depth_pack import OFFSETS
from depth_summary import read_block, check, digest

LAGS = (0, 1, 2, 4, 8, 16, 32, 281)
MODES = ("signals", "mean", "state")


def load(root, trials):
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "rings.bin.xz").read_bytes())
    check(
        meta["pair_sha256"] == PAIR_SHA and meta["rings_sha256"] == digest(raw),
        "archive",
    )
    width = 80 * STEPS
    check(len(raw) == width * len(trials), "truncated histories")
    data = {}
    for i, (k, z) in enumerate(zip(trials, meta["checks"], strict=True)):
        section = raw[i * width : (i + 1) * width]
        check(z["trial"] == k and digest(section) == z["ring_sha256"], "trial")
        data[k] = [section[j : j + 80] for j in range(0, width, 80)]
    return data


def local(frame):
    return bytes(frame[j] for j in OFFSETS)


def validate(data, trials):
    meta = json.loads((ARCHIVE / "parity.json").read_text())
    seen = set()
    for lot, z in enumerate(meta, 1):
        for n, case, d, prefix, stream in read_block(ARCHIVE, lot, z):
            if case != "P4":
                continue
            key = f"{n} P4 {d} {22 - d}"
            if key not in trials:
                continue
            frames = data[key]
            index = len(prefix) // 7
            check(prefix == b"".join(map(local, frames[:index])), "prefix")
            for frame, (now, v, _, _, *issues) in zip(frames[index:], stream):
                check(
                    local(frame) == now and (frame[56] + frame[8]) // 2 == v,
                    "K7 and V1",
                )
            check(" ".join(map(str, issues)) == trials[key], "outcomes")
            seen.add(key)
    check(seen == set(trials), "trial coverage")


def read(frame, r, mode):
    indices = (16 - r, r) if r < 8 else (8,)
    if mode == "state":
        return tuple(
            v for i in indices for v in (*frame[4 * i : 4 * i + 4], frame[64 + i])
        )
    signals = tuple(frame[4 * i] for i in indices)
    return (sum(signals) // len(indices),) if mode == "mean" else signals


def cumulative(frames, radius, lag, mode):
    # Independent extraction by physical cell index, without rank-wise comparison.
    cells = [i for i in range(1, 16) if min(i, 16 - i) <= radius]
    values = bytearray()
    for frame in frames[-(lag + 1) :]:
        for i in cells:
            if mode == "signals":
                values.append(frame[4 * i])
            elif mode == "mean":
                if i <= 8:
                    values.append((frame[4 * i] + frame[64 - 4 * i]) // 2)
            else:
                values.extend(frame[4 * i : 4 * i + 4])
                values.append(frame[64 + i])
    return values


def diagram(root, pairs, data):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="692" viewBox="0 0 960 692" role="img" aria-labelledby="title desc">',
        '<title id="title">Écarts de signal dans les 22 paires P4</title>',
        '<desc id="desc">Rang 2 sur les 25 derniers ticks et le présent, puis rang 3 sur le dernier tick et le présent. Seule la paire 17 nécessite de remonter à 25 ticks au rang 2.</desc>',
        '<rect width="960" height="692" fill="#f8fafc"/>',
        '<g font-family="sans-serif" fill="#152942" text-anchor="middle">',
    ]

    def label(x, y, msg, size=14):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{msg}</text>')

    label(480, 31, "Quand les deux trajectoires se distinguent-elles ?", 23)
    label(409, 64, "Rang 2 · ticks avant la décision", 16)
    label(797, 64, "Rang 3")
    label(49, 92, "Paire")
    label(897, 64, "Rang 2")
    label(897, 92, "Retard min.")
    cols = [(2, 25 - i, 96 + 25 * i) for i in range(26)] + [(3, 1, 784), (3, 0, 810)]
    for _, lag, x in cols:
        label(x, 92, lag, 13)
    for i, p in enumerate(pairs):
        a, b = data[p["positive"]], data[p["negative"]]
        y = 114 + 24 * i
        if i % 2 == 0:
            svg.append(
                f'<rect x="14" y="{y - 12}" width="932" height="24" fill="#eaf0f6"/>'
            )
        label(49, y + 5, i + 1)
        ranks = []
        for r, lag, x in cols:
            diff = read(a[-1 - lag], r, "signals") != read(b[-1 - lag], r, "signals")
            if diff and r == 2:
                ranks.append(lag)
            color = ("#006f71" if r == 2 else "#a94a19") if diff else "#cfdae4"
            svg.append(
                f'<circle cx="{x}" cy="{y}" r="{8 if diff else 3}" fill="{color}"/>'
            )
        label(897, y + 5, min(ranks) if ranks else "—")
    label(
        480,
        665,
        "Grand point = signaux différents au tick indiqué. Petit point = égalité. Le retard 0 désigne le présent.",
        15,
    )
    svg.append("</g></svg>")
    (root / "lags.svg").write_bytes(("\n".join(svg) + "\n").encode())


def main(root):
    pairs, trials = cohort()
    data = load(root, trials)
    validate(data, trials)
    rows = []
    per_pair = []
    grid = []
    for number, p in enumerate(pairs, 1):
        a, b = data[p["positive"]], data[p["negative"]]
        check(list(map(local, a)) == list(map(local, b)), "complete local history")
        for frames in (a, b):
            w, g, h = local(frames[-2])[4:]
            t = (w * g + (64 - w) * h) // 64
            check(
                (local(frames[-1]) + bytes([t, *read(frames[-1], 2, "mean")])).hex()
                == p["state"],
                "K9",
            )
        for mode in MODES:
            nearest = {}
            for r in range(1, 9):
                diff = []
                for lag, (left, right) in enumerate(zip(reversed(a), reversed(b))):
                    x, y = read(left, r, mode), read(right, r, mode)
                    if x != y:
                        diff.append((lag, x, y))
                if diff:
                    nearest[r] = diff[0][0]
                row = dict(
                    pair=number,
                    mode=mode,
                    rank=r,
                    different=len(diff),
                    max_abs=max(
                        (abs(x - y) for _, v, w in diff for x, y in zip(v, w)),
                        default=0,
                    ),
                )
                for label, idx in (("nearest", 0), ("earliest", -1)):
                    lag, x, y = diff[idx] if diff else ("", (), ())
                    row[label] = lag
                    row[label + "_positive"] = " ".join(map(str, x))
                    row[label + "_negative"] = " ".join(map(str, y))
                rows.append(row)
            per_pair.append(
                dict(
                    pair=number,
                    positive=p["positive"],
                    negative=p["negative"],
                    mode=mode,
                    now=min((r for r, k in nearest.items() if not k), default=""),
                    history=min(nearest, default=""),
                    rank2_lag=nearest.get(2, ""),
                )
            )
            for radius in range(1, 9):
                for lag in LAGS:
                    flag = any(r <= radius and k <= lag for r, k in nearest.items())
                    check(
                        flag
                        == (
                            cumulative(a, radius, lag, mode)
                            != cumulative(b, radius, lag, mode)
                        ),
                        "cumulative radius",
                    )
                    grid.append((mode, radius, lag, int(flag)))
    save(root, "ranks.csv", rows)
    save(root, "pairs.csv", per_pair)
    diagram(root, pairs, data)
    save(
        root,
        "grid.csv",
        [
            dict(
                mode=m,
                radius=r,
                lag=k,
                separated=sum(v for mode, i, j, v in grid if (m, r, k) == (mode, i, j)),
            )
            for m in MODES
            for r in range(1, 9)
            for k in LAGS
        ],
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
