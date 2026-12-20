"""PASS 11: paired recency test with a fixed 433..943 silence."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path

from pass11 import N, check, verify, write
from pass11_position import differences, measure, span, summarize
from pass11_rare import START, gain, run_arm

ORDER = (14, 11, 8, 5, 2)
CONTROL = 0


def schedule(k):
    if k == CONTROL:
        pre = [192 + 16 * i for i in range(16)]
    else:
        pre = [192 + 8 * i + 120 * (i >= k) for i in range(16)]
    tape = bytearray(N - START)
    for t in pre + list(range(944, 1185, 16)):
        tape[t - START - 1] = 1
    return bytes(tape)


def inspect(folder, row, k, tape):
    gaps = [7] * 14 + [15] * 15 + [127, 511] if k else None
    data, carry = measure(folder, row, 16, tape, gaps)
    em = bytes(x & 1 for x in data[132::148])
    pre = [t for t in range(177, 433) if em[t - 1]]
    intervals = [b - a for a, b in zip(pre, pre[1:])]
    expected = [8] * 15 if k else [16] * 15
    if k:
        expected[k - 1] = 128
    check(intervals == expected and pre[0] == 192 and pre[-1] == 432, "pre-gap pattern")
    check(
        em[432:943] == bytes(511) and em[943:] == (b"\1" + bytes(15)) * 16 + b"\0",
        "post-gap pattern",
    )
    y = data[133::148]
    check(sum(y[179:432]) == 15 and y[432:943] == bytes(2) + b"\1" + bytes(508), "responses")
    check(sum(y[943:]) == 16, "post-gap copies")
    row.update(
        k=k, mean_age=sum(432 - t for t in pre) / 16, gain435=gain(data[434 * 148 : 435 * 148], 3)
    )
    return data, carry


def paired_block(job, arms, make_tape, inspect_trace):
    root, number = job
    root = root / str(number)
    root.mkdir()
    records, errors, earlier = [], [], []
    for k, arm in arms:
        try:
            verify()
            tape = make_tape(k)
            row, common, _ = run_arm(root, number, arm, tape)
            verify()
            data, carry = inspect_trace(root / arm, row, k, tape)
            for other, old, initial in earlier:
                first = next(i for i, (a, b) in enumerate(zip(tape, other)) if a != b)
                length = (START + first) * 148
                check(common + carry == initial and data[:length] == old[:length], "paired prefix")
            earlier.append((tape, data, common + carry))
            records.append(row)
        except Exception as exc:
            errors.append(dict(seed=number, arm=arm, error=repr(exc)))
            write(root / "errors.json", errors)
    print(number, len(records), errors, flush=True)
    return records, errors


def block(job):
    arms = [(k, f"k{k}" if k else "regular") for k in (*ORDER, CONTROL)]
    return paired_block(job, arms, schedule, inspect)


def report(groups):
    result = summarize([g[:-1] for g in groups], ORDER)
    centers = [[g[2], g[-1]] for g in groups]
    secondary = summarize(centers, (8, 0))
    result["positions"][0] = secondary["positions"][0]
    result["center_minus_regular"] = differences(
        [
            c["held"] - r["held"]
            for c, r in centers
            if c["lag176"] == c["lag_before"] == r["lag_before"] == 3
        ]
    )
    for i, k in enumerate((*ORDER, CONTROL)):
        result["positions"][k]["gain435"] = span([g[i]["gain435"] for g in groups])
    result["historical_failures"] = sum(r["audio_fail"] for g in groups for r in g)
    return result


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
        blocks = list(pool.map(block, [(args.out, s) for s in range(71001, 71025)]))
    verify()
    rows = [r for group, _ in blocks for r in group]
    errors = [e for _, fail in blocks for e in fail]
    if rows:
        with (args.out / "recency.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    if errors or len(rows) != 144:
        write(args.out / "errors.json", errors)
        raise SystemExit("Incomplete: see errors.json")
    results = report([g for g, _ in blocks])
    write(args.out / "recency.json", results)
    print(results)


if __name__ == "__main__":
    main()
