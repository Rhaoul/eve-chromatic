"""Tickwise trace, energetic balance and spatial divergence for one archived pair."""

import json
import lzma
import sys
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_mobile import FIRST
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "725d4d2971a1162029847ac8b92f84b84c4e5e01ebcfe2dd60a384fe71baffba"
TICKS = range(16, 513)
ARMS = (0, 203, 204)


def archived():
    raw = lzma.decompress(Path("docs/reports/data/p4_mobile/01.txt.xz").read_bytes())
    check(digest(raw) == SOURCE, "mobile grid")
    n, d, t, N, pre, data = raw.splitlines()[0].split()
    check((int(n), int(d), int(t)) == (FIRST, 1, 16), "trial")
    return (
        int(N),
        bytes.fromhex(pre.decode()),
        {
            v: (int(data[v * 5 : v * 5 + 2], 16), int(data[v * 5 + 2 : v * 5 + 5], 16))
            for v in ARMS[1:]
        },
    )


def transition(prev, row, i, v):
    j = 4 * i
    x, q, e, w = prev[j : j + 4]
    pool = prev[64 + i]
    left, right = (v, v) if v and not i else (prev[(j - 4) % 64], prev[(j + 4) % 64])
    stimulus = row[148 + i]
    take = min(12, 4 + x // 16, pool, 255 - e) if x else 0
    basal = min(e + take, 2)
    avail = e + take - basal
    diffuse = (left * w + right * (64 - w) + 64 * x) // 128
    drive = diffuse - x // 4 + stimulus - q // 4 + avail // 8
    signal = min(max(drive, 0), 255, 16 * avail + 15) if avail else 0
    activity = signal // 16
    charge = max(0, min(255, q - 8 + signal // 8))
    weight = w
    if avail >= 32 and signal > x:
        if left - right >= 8:
            weight = min(56, w + 1)
        if right - left >= 8:
            weight = max(8, w - 1)
    energy = avail - activity
    resource = min(64, pool - take + 6)
    check(
        bytes([signal, charge, energy, weight]) == row[j : j + 4]
        and resource == row[64 + i]
        and take == row[164 + i],
        "cell transition",
    )
    return dict(
        left=left,
        right=right,
        stimulus=stimulus,
        uptake=take,
        basal=basal,
        available=avail,
        diffusion=diffuse if avail else None,
        drive=drive if avail else None,
        activity=activity,
        signal=signal,
        charge=charge,
        energy=energy,
        weight=weight,
        pool=resource,
    )


def analyze(raw, old, out):
    N, pre, expected = old
    check(raw[:148] == pre and len(raw) == 148 + 3 * len(TICKS) * 180, "cut")
    data = iter(raw[i : i + 180] for i in range(148, len(raw), 180))
    traces = {}
    cells = {}
    deaths = {}
    local = []
    neighbours = []
    for arm in ARMS:
        prev = pre
        first = 0
        uptake = basal = activity = 0
        for t in TICKS:
            row = next(data)
            traces[arm, t] = row
            for i in range(16):
                measure = transition(prev, row, i, arm if t == 16 else 0)
                if i == 0:
                    cells[arm, t] = measure
                elif i in (1, 15):
                    w = prev[4 * i + 3]
                    neighbours.append(
                        dict(
                            arm=arm or "N",
                            tick=t,
                            cell=i,
                            pre_signal=prev[4 * i],
                            pre_weight=w,
                            outer_weight=(64 - w if i == 1 else w),
                            **measure,
                        )
                    )
            item = cells[arm, t]
            uptake += item["uptake"]
            basal += item["basal"]
            activity += item["activity"]
            check(pre[2] + uptake - basal - activity == row[2], "balance")
            if first:
                check(row[0] == row[2] == 0, "absorbing")
            if not first and row[0] == row[2] == 0:
                first = t
            local.append(
                dict(
                    arm=arm or "N",
                    tick=t,
                    **item,
                    total_uptake=uptake,
                    total_basal=basal,
                    total_activity=activity,
                )
            )
            prev = row
        deaths[arm] = first
        if arm:
            check((traces[arm, 16][0], first) == expected[arm], "archived arm")
        else:
            check(first == N, "N")
    flags = {}
    diffs = []
    for t in TICKS:
        a, b = traces[203, t], traces[204, t]

        def record(name, different):
            flags.setdefault(name, [])
            if different:
                flags[name].append(t)
            return int(different)

        for k, value in cells[203, t].items():
            record(k, value != cells[204, t][k])
        mask = sum(
            record(f"cell{i}", a[4 * i : 4 * i + 4] != b[4 * i : 4 * i + 4]) << i
            for i in range(16)
        )
        diffs.append(
            dict(
                tick=t,
                cell_mask=mask,
                cells=mask.bit_count(),
                bytes_changed=sum(x != y for x, y in zip(a[:148], b[:148])),
                organism=record("organism", a[:64] != b[:64]),
                resources=record("resources", a[64:80] != b[64:80]),
                predictor=record("predictor", a[80:140] != b[80:140]),
                clock=record("clock", a[140:144] != b[140:144]),
                rng=record("rng", a[144:148] != b[144:148]),
                inputs=record("inputs", a[148:164] != b[148:164]),
                uptakes=record("uptakes", a[164:] != b[164:]),
                payload=record("payload", a[:148] != b[:148]),
                feedback=record(
                    "feedback",
                    t > 16
                    and any(
                        cells[203, t][k] != cells[204, t][k] for k in ("left", "right")
                    ),
                ),
            )
        )
    save(out, "local.csv", local)
    save(out, "neighbours.csv", neighbours)
    save(out, "differences.csv", diffs)
    save(
        out,
        "first.csv",
        [
            dict(
                field=k,
                first=v[0] if v else None,
                last=v[-1] if v else None,
                ticks=len(v),
            )
            for k, v in flags.items()
        ],
    )
    print("extinction", deaths)
    return traces


def main(root, out):
    old = archived()
    if out is None:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
        (line,) = twice(root, "p4_203", [str(FIRST)])
        N, encoded = line.split()
        check(int(N) == old[0], "natural death")
        raw = bytes.fromhex(encoded)
        data_path = root / f"{FIRST}-P-4-1.bin"
        test = parity((root, FIRST, "P", 4, 1, old[0]))
        data = data_path.read_bytes()
        check(
            digest(data) == test["sha256"] and data[274 * 148 : 275 * 148] == old[1],
            "SM83 cut",
        )
        verify()
        out = root / "analysis"
        out.mkdir()
        traces = analyze(raw, old, out)
        for t in TICKS:
            check(
                data[(259 + t) * 148 : (260 + t) * 148] == traces[0, t][:148],
                "N own reads",
            )
        (out / "runs.bin.xz").write_bytes(lzma.compress(raw))
        meta = dict(source_sha256=SOURCE, native_sha256=digest(raw), test=test)
        (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")
    else:
        raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
        meta = json.loads((root / "parity.json").read_text())
        check(
            meta["native_sha256"] == digest(raw) and meta["source_sha256"] == SOURCE,
            "archive",
        )
        out.mkdir(parents=True, exist_ok=True)
        analyze(raw, old, out)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
