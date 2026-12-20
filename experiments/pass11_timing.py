"""PASS 11: compare timing patterns at fixed effective and received counts."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
from statistics import median

from e6_pass10_probe import xorshift32
from pass11 import N, check, verify, write
from pass11_rare import START, run_arm
from pass11_rare_check import audit

ARMS = "PABG"


def schedule(number, arm):
    if arm == "P":
        positions = range(15, 1024, 32)
    elif arm == "G":
        positions = [base + 16 * k for base in (15, 767) for k in range(16)]
    elif arm == "B":
        positions = [62 + 128 * k + h for k in range(8) for h in range(4)]
    elif arm == "A":
        rng = number ^ 0x511AC0DE
        keys = []
        for i in range(960):
            rng = xorshift32(rng)
            keys.append((rng, i))
        indices = sorted(i for _, i in sorted(keys)[:30])
        positions = [15, 1007] + [17 + i + v for i, v in enumerate(indices)]
    else:
        raise ValueError(arm)
    tape = bytearray(N - START)
    for pos in positions:
        tape[pos] = 1
    return bytes(tape)


def measure(folder, row, tape):
    data = (folder / "trace.bin").read_bytes()
    check(data == (folder / "fixed.bin").read_bytes(), "fixed phase")
    _, exits = audit(data, row["arm"], None, tape)
    check(len(exits) == row["drops"], "loss count")
    if exits:
        check(exits[0] == (row["first"], row["gain_exit"]), "first exit")
    y = data[133::148]
    check(tape[-3:] == bytes(3) and y[START + 3 :] == tape[:-3], "received tape")
    starts = tape.count(b"\0\1")
    check(starts == (8 if row["arm"] == "B" else 32), "onsets")
    check(sum(tape) == sum(y[START + 3 :]) == 32, "counts")
    if row["arm"] != "B":
        check(tape.find(1) == 15 and tape.rfind(1) == 1007, "endpoints")
    lag = data[136::148]
    delay = None
    if lag[431] != 255 and lag[942] == 255:
        delay = next((i for i, value in enumerate(lag[943:], 1) if value != 255), None)
    ret = row["first_return"]
    row.update(
        onsets=starts,
        longest_zero=max(map(len, tape.split(b"\1"))),
        received=sum(y[START + 3 :]),
        received_with_prefix=sum(y[START:]),
        changes=sum(a != b and 255 not in (a, b) for a, b in zip(lag[START - 1 :], lag[START:])),
        lag432=lag[431],
        lag943=lag[942],
        final=lag[-1],
        recovery944=delay,
        return_delay=ret - row["first"] if ret else None,
    )
    return y[START : START + 3]


def block(job):
    out, number = job
    root = out / str(number)
    root.mkdir()
    prefix = None
    records, errors = [], []
    for arm in ARMS:
        try:
            verify()
            tape = schedule(number, arm)
            row, common, _ = run_arm(root, number, arm, tape)
            verify()
            common += measure(root / arm, row, tape)
            if prefix is None:
                prefix = common
            check(common == prefix, "paired prefix")
            records.append(row)
        except Exception as exc:
            errors.append(dict(seed=number, arm=arm, error=repr(exc)))
            write(root / "errors.json", errors)
    print(number, len(records), errors, flush=True)
    return records, errors


def span(values):
    return [min(values), median(values), max(values)] if values else None


def summarize(rows):
    eligible = {}
    for r in rows:
        if r["lag176"] == 3:
            eligible.setdefault(r["seed"], {})[r["arm"]] = r
    contrasts = {}
    for a in "GAB":
        counts = Counter(
            "".join("1" if p[k]["drops"] else "0" for k in (a, "P")) for p in eligible.values()
        )
        contrasts[a + "P"] = {k: counts[k] for k in ("00", "01", "10", "11")}
    arms = {}
    for a in ARMS:
        group = [p[a] for p in eligible.values()]
        first = [r["first"] for r in group if r["drops"]]
        candidates = [r for r in group if r["lag432"] != 255 and r["lag943"] == 255]
        recovered = [r["recovery944"] for r in candidates if r["recovery944"]]
        arms[a] = dict(
            dropped=len(first),
            exits=sum(r["drops"] for r in group),
            first_elapsed=span([t - START for t in first]),
            first_windows=[
                sum(lo <= v <= hi for v in first)
                for lo, hi in ((177, 432), (433, 943), (944, 1200))
            ],
            returned=sum(bool(r["returns"]) for r in group),
            return_delay=span([r["return_delay"] for r in group if r["returns"]]),
            active=sum(r["active"] for r in group),
            final_active=sum(r["final"] != 255 for r in group),
            changes=sum(r["changes"] for r in group),
            silence=span([r["longest_zero"] for r in group]),
            candidates=len(candidates),
            recovered=len(recovered),
            recovery_delay=span(recovered),
        )
    n = len(eligible)
    gp = contrasts["GP"]
    strong = 5 * gp["10"] >= 4 * n and gp["01"] == 0
    return dict(
        eligible=n,
        arms=arms,
        contrasts=contrasts,
        historical_failures=sum(r["audio_fail"] for r in rows),
        verdict="inconclusive" if n < 20 else ("confirmed" if strong else "rejected"),
    )


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    verify()
    args.out.mkdir(parents=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        blocks = list(pool.map(block, [(args.out, s) for s in range(51001, 51025)]))
    verify()
    rows = [r for group, _ in blocks for r in group]
    errors = [e for _, fail in blocks for e in fail]
    if rows:
        with (args.out / "timing.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    if errors or len(rows) != 96:
        write(args.out / "errors.json", errors)
        raise SystemExit("Incomplete: see errors.json")
    report = summarize(rows)
    write(args.out / "timing.json", report)
    print(report)


if __name__ == "__main__":
    main()
