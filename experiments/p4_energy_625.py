"""Swap only the energy byte of cell 5 after the last common input."""

import lzma
import sys
from pathlib import Path
from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_follow_601 import offsets
from time_space import verify, check, compile_test, STABLE_CODES, digest

SHA = "35540ac8d8b29eff78592df13588fe926f934bfbf624ca825d0267733108aec5"
N = 1132 - 625
SPAN = N * 180


def design():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_duration_613/runs.xz").read_bytes()
    )
    check(digest(raw) == SHA, "duration archive")
    pos = 0
    jobs, refs = {}, {}
    for d in (1, 3):
        limit = 520
        for n in [520, *range(520)]:
            if n != 520 and n >= limit:
                break
            pair = [[], []]
            for t in range(613, 1133):
                a, b = raw[pos : pos + 180], raw[pos + 180 : pos + 360]
                pos += 360
                if n == 13:
                    for side, state in enumerate((a, b)):
                        check(state[153] == (255 if t <= 625 else 0), "input history")
                        pair[side].append(state)
                if a[:148] == b[:148]:
                    break
            if n == 520:
                limit = t - 612
            if n == 13:
                check(len(pair[0]) == 520, "full reference")
                for h in (0, 1):
                    pre = pair[h][12][:148]
                    donor = pair[1 - h][12][:148]
                    edited = pre[:22] + donor[22:23] + pre[23:]
                    check(offsets(pre, edited) == [22], "energy only")
                    jobs[d, h, 0] = pre
                    jobs[d, h, 1] = edited
                    refs[d, h] = b"".join(pair[h][13:])
    check(pos == len(raw) and len(jobs) == 8, "archive layout")
    return jobs, refs


def collect(root, jobs):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    # This autonomous driver uses 601 only to request 512 steps of step(0).
    # All timing information is in the restored payload. Keep steps 1..507.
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


def analyze(root, out, jobs, refs):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == SPAN * len(jobs),
        "archive",
    )
    summary, ticks, terms = [], [], []
    for idx, ((d, h, swap), pre) in enumerate(jobs.items()):
        block = raw[idx * SPAN : (idx + 1) * SPAN]
        own = refs[d, h]
        donor = refs[d, 1 - h]
        if not swap:
            check(block == own, "intact")
        key = dict(delay=d, receiver="LH"[h], donor="HL"[h], swap=swap)
        records = []
        for j in range(0, SPAN, 180):
            t = 626 + j // 180
            row = block[j : j + 180]
            a, b = own[j : j + 180], donor[j : j + 180]
            check(
                row[144:148] == a[144:148] == b[144:148] and row[153] == 0, "rng/input"
            )
            for c in range(16):
                item = transition(pre, row, c, 0)
                if t <= 632 and 5 <= c <= 8:
                    x, q, e, w = pre[4 * c : 4 * c + 4]
                    terms.append(
                        dict(
                            **key,
                            tick=t,
                            cell=c,
                            x=x,
                            q=q,
                            e=e,
                            w=w,
                            mix=item["left"] * w + item["right"] * (64 - w) + 64 * x,
                            **item,
                        )
                    )
            rec = dict(
                **key,
                tick=t,
                donor_bytes=len(offsets(row, b)),
                receiver_bytes=len(offsets(row, a)),
                energy5=row[22],
                bit=int(row[32] >= 84),
            )
            for c in range(5, 9):
                rec[f"X{c}"] = row[4 * c]
            records.append(rec)
            pre = row
        ticks.extend(records)
        if not swap:
            continue
        origin = jobs[d, h, 0]
        source = jobs[d, 1 - h, 0]
        result = dict(
            **key,
            energy_before=origin[22],
            energy_after=jobs[d, h, 1][22],
            pool=origin[69],
            before=" ".join(map(str, offsets(origin, source))),
            after=" ".join(map(str, offsets(jobs[d, h, 1], source))),
            state_misses=sum(r["donor_bytes"] != 0 for r in records),
            full_block=int(block == donor),
            X5_626=records[0]["X5"],
            X8_632=records[6]["X8"],
        )
        for c in (5, 6, 7, 8, None):
            k = f"X{c}" if c else "bit"

            def series(path):
                return (
                    path[4 * c :: 180] if c else bytes(x >= 84 for x in path[32::180])
                )

            x, y, z = map(series, (block, own, donor))
            diffs = [(i, u - v) for i, (u, v) in enumerate(zip(x, y), 626) if u != v]
            result[k + "_first"] = diffs[0][0] if diffs else None
            result[k + "_last"] = diffs[-1][0] if diffs else None
            result[k + "_count"] = len(diffs)
            result[k + "_max"] = max((abs(v) for _, v in diffs), default=0)
            result[k + "_donor_misses"] = sum(u != v for u, v in zip(x, z))
        summary.append(result)
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)
    save(out, "terms.csv", terms)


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
