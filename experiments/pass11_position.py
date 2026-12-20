"""PASS 11: move a single long gap while preserving all other gap lengths."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path

from pass11 import N, check, verify, write
from pass11_rare import START, gain, run_arm
from pass11_rare_check import audit
from pass11_timing import span

POSITIONS = (6, 11, 16, 21, 26)


def schedule(m):
    # First bit at offset 15. Insert 496 additional zeros after pulse m.
    unit = bytes(15) + b"\x01"
    return unit * m + bytes(496) + unit * (32 - m) + bytes(16)


def measure(folder, row, m, tape, expected_gaps=None):
    data = (folder / "trace.bin").read_bytes()
    check(data == (folder / "fixed.bin").read_bytes(), "fixed state")
    bits, exits = audit(data, str(m), None, tape)
    check(len(exits) == row["drops"], "loss count")
    if exits:
        check(exits[0] == (row["first"], row["gain_exit"]), "first exit")
    post = bits[START:]
    ones = [t for t in range(START + 1, N + 1) if bits[t - 1]]
    gaps = [b - a - 1 for a, b in zip(ones, ones[1:])]
    check(len(ones) == 32 and ones[0] == 192 and ones[-1] == 1184, "endpoints")
    if expected_gaps is None:
        expected_gaps = [15] * 30 + [511]
    check(sorted(gaps) == expected_gaps and gaps[m - 1] == 511, "spacing")
    up, down = (post.count(pair) for pair in (b"\x00\x01", b"\x01\x00"))
    check(up == down == 32, "transitions")
    y = data[133::148]
    check(sum(y[START + 3 :]) == 32, "copy count")
    before = ones[m - 1]
    end = before + 511
    check(before == 176 + 16 * m and ones[m] == end + 1, "gap bounds")
    check(bits[end : end + 96] == (b"\1" + bytes(15)) * 6, "recovery emissions")
    check(y[end : end + 96] == (bytes(3) + b"\1" + bytes(12)) * 6, "recovery copies")
    lag = data[136::148]
    lost = [t for t, _ in exits if before < t <= end]
    locked = lag[before - 1] == 3
    at_risk = locked and lag[end - 1] == 255
    recovery = None
    if at_risk:
        recovery = next((i for i, value in enumerate(lag[end : end + 96], 1) if value == 3), None)

    def g(t):
        return gain(data[(t - 1) * 148 : t * 148], 3)

    row.update(
        m=m,
        before=before,
        up=up,
        down=down,
        max_gap=max(gaps),
        received=sum(y[START + 3 :]),
        received_with_prefix=sum(y[START:]),
        lag_before=lag[before - 1],
        lag_end=lag[end - 1],
        gain_before=g(before),
        gain_end=g(end),
        prior=sum(t <= before for t, _ in exits),
        losses=len(lost),
        loss_latency=lost[0] - before if lost else None,
        held=(lost[0] - before - 1 if lost else 511) if locked else None,
        during_returns=sum(lag[i - 1] == 255 and lag[i] != 255 for i in range(before, end)),
        changes=sum(a != b and 255 not in (a, b) for a, b in zip(lag[START - 1 :], lag[START:])),
        recovery_eligible=at_risk,
        recovery96=recovery,
        final=lag[-1],
    )
    return data, y[START : START + 3]


def block(job):
    out, number = job
    root = out / str(number)
    root.mkdir()
    records, errors, earlier = [], [], []
    for m in POSITIONS:
        try:
            verify()
            tape = schedule(m)
            row, common, _ = run_arm(root, number, str(m), tape)
            verify()
            data, carry = measure(root / str(m), row, m, tape)
            for prev, old, initial in earlier:
                # The earlier arm skips the pulse 16 ticks after its last pre-gap pulse.
                length = (176 + 16 * prev + 15) * 148
                check(
                    common + carry == initial and data[:length] == old[:length],
                    f"prefix {prev}/{m}",
                )
            earlier.append((m, data, common + carry))
            records.append(row)
        except Exception as exc:
            errors.append(dict(seed=number, m=m, error=repr(exc)))
            write(root / "errors.json", errors)
    print(number, len(records), errors, flush=True)
    return records, errors


def differences(values):
    return dict(
        n=len(values),
        negative=sum(v < 0 for v in values),
        equal=values.count(0),
        positive=sum(v > 0 for v in values),
        range_median=span(values),
    )


def summarize(groups, positions=POSITIONS):
    paired = [g for g in groups if g[0]["lag176"] == g[0]["lag_before"] == g[-1]["lag_before"] == 3]
    primary = differences([g[-1]["held"] - g[0]["held"] for g in paired])
    recovery = differences(
        [
            g[-1]["recovery96"] - g[0]["recovery96"]
            for g in paired
            if g[0]["recovery96"] and g[-1]["recovery96"]
        ]
    )
    n = len(paired)
    strong = 5 * max(primary["negative"], primary["positive"]) >= 4 * n
    arms = {}
    for i, m in enumerate(positions):
        rows = [g[i] for g in groups]
        agg = {
            key: span([r[key] for r in rows if r[key] is not None])
            for key in ("gain_before", "gain_end", "loss_latency", "held", "recovery96")
        }
        for key in ("prior", "losses", "during_returns", "changes", "drops", "recovery_eligible"):
            agg[key] = sum(r[key] for r in rows)
        agg.update(
            locked=sum(r["lag_before"] == 3 for r in rows),
            censored=sum(r["held"] == 511 for r in rows),
            recovered=sum(r["recovery96"] is not None for r in rows),
            final3=sum(r["final"] == 3 for r in rows),
        )
        arms[m] = agg
    return dict(
        primary=primary,
        recovery=recovery,
        positions=arms,
        historical_failures=sum(r["audio_fail"] for g in groups for r in g),
        verdict="inconclusive" if n < 20 else ("confirmed" if strong else "not met"),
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
        blocks = list(pool.map(block, [(args.out, s) for s in range(61001, 61025)]))
    verify()
    rows = [r for group, _ in blocks for r in group]
    errors = [e for _, fail in blocks for e in fail]
    if rows:
        with (args.out / "position.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    if errors or len(rows) != 120:
        write(args.out / "errors.json", errors)
        raise SystemExit("Incomplete: see errors.json")
    report = summarize([g for g, _ in blocks])
    write(args.out / "position.json", report)
    print(report)


if __name__ == "__main__":
    main()
