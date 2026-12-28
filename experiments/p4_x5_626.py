"""Isolated X5 swap in the two intact controls after 626."""

import lzma
import sys
from pathlib import Path
from collections import Counter

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_energy_625 import SPAN as OLD_SPAN
from p4_follow_601 import offsets
from time_space import verify, check, compile_test, STABLE_CODES, digest

SHA = "12a956e8f396e194067dcd0fc0f7f56db47383bd57e8ed81147a214057d7d83c"
SPAN = 506 * 180
DELAYS = (1, 3)


def design():
    raw = lzma.decompress(Path("docs/reports/data/p4_energy_625/runs.xz").read_bytes())
    check(digest(raw) == SHA and len(raw) == 8 * OLD_SPAN, "history")
    jobs, refs = {}, {}
    for i, d in enumerate(DELAYS):
        # The intact controls occupy blocks 0 and 2 at each delay.
        pair = [raw[j * OLD_SPAN : (j + 1) * OLD_SPAN] for j in (4 * i, 4 * i + 2)]
        for h, a in enumerate(pair):
            b = pair[1 - h]
            edited = a[:20] + b[20:21] + a[21:148]
            check(
                offsets(edited, a) == [20] and edited[22] == a[22] and a[20] == 69 + h,
                "signal only",
            )
            jobs[d, h, 0] = a[:148]
            jobs[d, h, 1] = edited
            refs[d, h] = a[180:]
    return jobs, refs


def collect(root, jobs):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    # 601 selects a block of 512 autonomous updates from the restored state.
    lines = twice(
        root, "p4_follow_601", ["601 " + state.hex() for state in jobs.values()]
    )
    check(all(len(x) == 512 * 360 for x in lines), "width")
    raw = b"".join(bytes.fromhex(x)[:SPAN] for x in lines)
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def stats(record, name, deltas):
    diff = [(i, x) for i, x in enumerate(deltas, 627) if x]
    record[name + "_count"] = len(diff)
    record[name + "_first"] = diff[0][0] if diff else None
    record[name + "_last"] = diff[-1][0] if diff else None
    record[name + "_max"] = max((abs(x) for _, x in diff), default=0)


def analyze(root, out, jobs, refs):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == SPAN * len(jobs),
        "archive",
    )
    runs = {key: raw[i * SPAN : (i + 1) * SPAN] for i, key in enumerate(jobs)}
    results, ticks, events = [], [], []
    for (d, h, swap), start in jobs.items():
        path = runs[d, h, swap]
        own, source = refs[d, h], refs[d, 1 - h]
        if not swap:
            check(path == own, "intact")
        prev = start
        key = dict(delay=d, receiver="LH"[h], donor="HL"[h])
        rows = []
        for j in range(0, SPAN, 180):
            t = 627 + j // 180
            x, a, b = [p[j : j + 180] for p in (path, own, source)]
            check(x[153] == 0 and x[144:148] == a[144:148] == b[144:148], "rng/input")
            for c in range(16):
                transition(prev, x, c, 0)
            prev = x
            if not swap:
                continue
            category = (
                ("common" if x[32] == a[32] else "new")
                if a[32] == b[32]
                else (
                    "donor"
                    if x[32] == b[32]
                    else "receiver"
                    if x[32] == a[32]
                    else "third"
                )
            )
            row = dict(
                **key,
                tick=t,
                category=category,
                energy=x[22],
                own_bytes=len(offsets(x, a)),
                donor_bytes=len(offsets(x, b)),
            )
            for c in range(5, 9):
                for label, state in (("", x), ("own_", a), ("donor_", b)):
                    row[label + "X" + str(c)] = state[4 * c]
            rows.append(row)
        if not swap:
            continue
        ticks.extend(rows)
        counts = Counter(r["category"] for r in rows)
        check(
            sum(counts[k] for k in ("donor", "receiver", "third")) == 49,
            "historical ticks",
        )
        result = dict(
            **key,
            X5=start[20],
            energy=start[22],
            initial_donor_offsets=" ".join(map(str, offsets(start, jobs[d, 1 - h, 0]))),
            X8_632=rows[5]["X8"],
        )
        for cat in ("donor", "receiver", "third", "common", "new"):
            result[cat + "_ticks"] = counts[cat]
        for label in ("own", "donor"):
            for c in range(5, 9):
                k = f"X{c}"
                stats(
                    result, label + "_" + k, [r[k] - r[label + "_" + k] for r in rows]
                )
            stats(
                result,
                label + "_bit",
                [int(r["X8"] >= 84) - int(r[label + "_X8"] >= 84) for r in rows],
            )
            result[label + "_reunion"] = next(
                (r["tick"] for r in rows if not r[label + "_bytes"]), None
            )
            result[label + "_end"] = rows[-1][label + "_bytes"]
        results.append(result)
    for d in DELAYS:
        for i in range(506):
            low, hl, high, lh = [
                runs[d, r, s][180 * i + 32] for r, s in ((0, 0), (0, 1), (1, 0), (1, 1))
            ]
            events.append(
                dict(
                    delay=d,
                    tick=627 + i,
                    L=low,
                    H=high,
                    H_to_L=hl,
                    L_to_H=lh,
                    historical=int(low != high),
                    reciprocal=int(low != high and hl == high and lh == low),
                    energy_at69=lh - low,
                    energy_at70=high - hl,
                )
            )
    save(out, "summary.csv", results)
    save(out, "ticks.csv", ticks)
    save(out, "X8.csv", events)


if __name__ == "__main__":
    verify()
    jobs, refs = design()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, refs)
    verify()
