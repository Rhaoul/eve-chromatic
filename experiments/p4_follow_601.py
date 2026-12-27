"""Follow the residual X5/X6 differences without further intervention."""

import lzma
import sys
from pathlib import Path
from collections import Counter

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_x7_600 import design, offsets
from time_space import verify, check, digest, compile_test, STABLE_CODES

SHA = "1e3db9254e97355c026e140facaebebd6307ac636fd3cdd7215ff331f1bf8d59"
SPAN = 180 * 512


def collect(root, jobs, initial):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    inputs = [f"600 {k[2].hex()}" for k in jobs] + [
        f"601 {v[:148].hex()}" for v in initial
    ]
    lines = twice(root, "p4_follow_601", inputs)
    blocks = []
    for i, ref in enumerate(initial):
        block = bytes.fromhex(lines[i + len(jobs)])
        check(
            len(block) == SPAN and bytes.fromhex(lines[i]) == ref + block,
            "continuous replay",
        )
        blocks.append(block)
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(blocks)
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def stats(name, values, prior):
    ticks = [602 + i for i, v in enumerate(values) if v]
    prev = [prior] + values[:-1]
    return {
        name + "_first": ticks[0] if ticks else None,
        name + "_last": ticks[-1] if ticks else None,
        name + "_ticks": len(ticks),
        name + "_max": max(map(abs, values)),
        name + "_equal": next((602 + i for i, v in enumerate(values) if not v), None),
        name + "_starts": sum(bool(v) and not u for u, v in zip(prev, values)),
        name + "_end": values[-1],
    }


def analyze(root, out, initial, trials):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == SPAN * len(initial),
        "archive",
    )
    paths = []
    for i, pre in enumerate(initial):
        block = raw[i * SPAN : (i + 1) * SPAN]
        path = [pre]
        for j in range(0, SPAN, 180):
            row = block[j : j + 180]
            check(row[144:148] == raw[j + 144 : j + 148], "rng")
            for c in range(16):
                transition(pre, row, c, 0)
            path.append(row)
            pre = row
        paths.append(path)
    summary = []
    records = []
    for j, (d, m, s, h, *_) in enumerate(trials):
        own, swap, probe = paths[j * 3 : j * 3 + 3]
        donor, _, other = paths[(j ^ 1) * 3 : (j ^ 1) * 3 + 3]
        check(other == probe and offsets(swap[0], donor[0]) == [20, 24], "initial")
        key = dict(delay=d, mask=m, sign=s, receiver="AB"[h], donor="BA"[h])
        rows = []
        for t, (a, b, p, r) in enumerate(zip(swap, donor, probe, own), 601):
            changed = offsets(a, b)
            contrast = p[32] - a[32]
            target = p[32] - b[32]
            original = p[32] - r[32]
            match = (
                ("common" if target == original else "donor")
                if contrast == target
                else ("receiver" if contrast == original else "other")
            )
            rows.append(
                dict(
                    **key,
                    tick=t,
                    offsets=" ".join(map(str, changed)),
                    state=len(changed),
                    x5=a[20] - b[20],
                    x6=a[24] - b[24],
                    pair=int(a[20] != b[20] or a[24] != b[24]),
                    free=a[32],
                    source=b[32],
                    control=r[32],
                    probe=p[32],
                    response=contrast,
                    donor_response=target,
                    control_response=original,
                    error=contrast - target,
                    bit_error=int(b[32] >= 84) - int(a[32] >= 84),
                    match=match,
                )
            )
        records.extend(rows)
        result = dict(**key)
        for label in ("x5", "x6", "pair", "state", "error", "bit_error"):
            result.update(stats(label, [x[label] for x in rows[1:]], rows[0][label]))
        check(result["state_starts"] == 0, "deterministic reunion")
        counts = Counter(x["match"] for x in rows[1:])
        for label in ("common", "donor", "receiver", "other"):
            result[label + "_ticks"] = counts[label]
        summary.append(result)
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", records)
    (out / "ticks.csv.xz").write_bytes(
        lzma.compress((out / "ticks.csv").read_bytes(), preset=2)
    )


if __name__ == "__main__":
    verify()
    jobs, trials = design()
    old = lzma.decompress(Path("docs/reports/data/p4_x7_600/runs.xz").read_bytes())
    check(digest(old) == SHA and len(old) == len(jobs) * 180, "tick 601")
    initial = [old[i : i + 180] for i in range(0, len(old), 180)]
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, jobs, initial)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, initial, trials)
    verify()
