"""PASS 11: paired intervention on the emission channel under exact lag-three copy."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
from statistics import median

from e6_pass10_probe import xorshift32
from pass11 import Session, N, capture, check, digest, inspect_trace, seed, verify, write
from pass11_phase import Phase

START = 176
ARMS = "NDRZUT"


def ranks(number):
    rng = number ^ 0xD11EC0DE
    result = []
    for _ in range(16):
        keys = []
        for i in range(64):
            rng = xorshift32(rng)
            keys.append((rng, i))
        block = [None] * 64
        for rank, (_, i) in enumerate(sorted(keys)):
            block[i] = rank
        result.extend(block)
    return result


class Channel(Session):
    def __init__(self, number, arm, schedule=None):
        super().__init__(seed(number))
        self.schedule = schedule
        self.arm = arm
        self.rank = ranks(number)
        self.raw = []
        self.effective = []
        self.count = 0
        self.pending = False
        self.cell = self.addr["organism"] + 32
        self.after("_e2_env_apply", self.present)
        self.gb.hook_register(
            0, self.gb.symbol_lookup("_e5_closed_loop_step")[1], self.restore, None
        )

    def present(self, _):
        i = len(self.raw)
        check(not self.pending and len(self.rows) == i, f"presentation {i + 1}")
        x = self.gb.memory[self.cell]
        self.raw.append(x)
        bit = int(x >= 84)
        if i >= START:
            if self.schedule is not None:
                bit = self.schedule[i - START]
            elif self.arm in ("D", "R"):
                bit = int(self.rank[i - START] < (32 if self.arm == "D" else 1))
            elif self.arm in ("Z", "U"):
                bit = int(self.arm == "U")
            elif self.arm == "T" and bit:
                bit = int(self.count % 16 == 0)
                self.count += 1
        self.effective.append(bit)
        self.pending = True
        if bit != int(x >= 84):
            self.gb.memory[self.cell] = 83 + bit

    def restore(self, _):
        check(self.pending, "missing presentation")
        if self.gb.memory[self.cell] != self.raw[-1]:
            self.gb.memory[self.cell] = self.raw[-1]
        check(self.gb.memory[self.cell] == self.raw[-1], "restore failed")
        self.pending = False

    def __getitem__(self, frame):
        # The button sees only the effective bit actually recorded by E5.
        t = 1 if frame == 0 else 2 + (frame - 1) // 6
        a = (self.rows[t - 4][132] & 1) if t > 3 else 0
        return a, a


def gain(row, lag):
    offset = 116 + lag * 2
    return int.from_bytes(row[114:116], "little") - int.from_bytes(
        row[offset : offset + 2], "little"
    )


def describe(s, folder):
    rows = s.rows
    em = bytes(r[132] & 1 for r in rows)
    natural = bytes(int(x >= 84) for x in s.raw)
    check(not s.pending and bytes(s.raw) == bytes(r[32] for r in rows), "raw signal")
    check(em == bytes(s.effective) and em[:START] == natural[:START], "emission")
    check(bytes(r[133] for r in rows) == bytes(3) + em[:-3], "copy")
    post = em[START:]
    if s.schedule is not None:
        check(post == s.schedule, "effective schedule")
    elif s.arm == "N":
        check(em == natural, "natural")
    elif s.arm == "T":
        keep = set([i for i in range(START, N) if natural[i]][::16])
        check(post == bytes(int(i in keep) for i in range(START, N)), "thinning")
    else:
        expected = {"D": 32, "R": 1, "Z": 0, "U": 64}[s.arm]
        check(all(sum(post[i : i + 64]) == expected for i in range(0, len(post), 64)), "density")
    losses = []
    returns = []
    active = 0
    with (folder / "channel.csv").open("w") as log:
        log.write("tick,x8,natural,effective,y,lag,gain3\n")
        for i, r in enumerate(rows):
            log.write(f"{i + 1},{r[32]},{natural[i]},{em[i]},{r[133]},{r[136]},{gain(r, 3)}\n")
            if i < START:
                continue
            prev = rows[i - 1][136]
            active += r[136] != 255
            if prev != 255 and r[136] == 255:
                g = gain(r, prev)
                check(g <= 768, f"exit gain {i + 1}")
                losses.append((i + 1, g))
            if prev == 255 and r[136] != 255 and losses:
                returns.append(i + 1)
    first, gap = losses[0] if losses else (None, None)
    last = em.rfind(b"\x01", 0, first - 1) if first else -1
    return dict(
        lag176=rows[START - 1][136],
        natural=sum(natural[START:]),
        emissions=sum(post),
        drops=len(losses),
        first=first,
        gain_exit=gap,
        elapsed=first - START if first else N - START,
        returns=len(returns),
        first_return=returns[0] if returns else None,
        active=active,
        since_last=first - 1 - last if last >= 0 else None,
        em_sha256=digest(em),
    )


def run_arm(root, number, arm, schedule=None):
    folder = root / arm
    folder.mkdir()
    s = Channel(number, arm, schedule)
    phase = Phase()
    try:
        frames = capture(s, folder, "copy", s, None, phase)
        stats = inspect_trace(s, frames, "copy", folder)
        timing = phase.report(stats["trace_sha256"])
        data = describe(s, folder)
        data.update(
            seed=number,
            arm=arm,
            trace_sha256=stats["trace_sha256"],
            audio_fail=not stats["strict_pass"],
            y_sha256=stats["y_sha256"],
        )
        write(folder / "result.json", dict(stats=stats, phase=timing, channel=data))
        return data, s.initial + b"".join(s.rows[:START]), bytes(s.effective)
    finally:
        s.gb.stop(save=False)
        phase.archive(folder)
        (folder / "trace.bin").write_bytes(b"".join(s.rows))


def block(job):
    out, number = job
    root = out / str(number)
    root.mkdir()
    result = []
    failures = []
    prefix = dense = None
    for arm in ARMS:
        try:
            verify()
            data, common, em = run_arm(root, number, arm)
            verify()
            if prefix is None:
                prefix = common
            check(common == prefix, "prefix mismatch")
            if arm == "D":
                dense = em
            if arm == "R":
                check(dense is not None and all(a <= b for a, b in zip(em, dense)), "not nested")
            result.append(data)
        except Exception as exc:
            failures.append(dict(seed=number, arm=arm, error=repr(exc)))
            write(root / "errors.json", failures)
    print(number, len(result), failures, flush=True)
    return result, failures


def summarize(records):
    pairs = {}
    for r in records:
        if r["lag176"] == 3:
            pairs.setdefault(r["seed"], {})[r["arm"]] = r
    n = len(pairs)
    contrasts = {}
    for a, b in ("RD", "ZD", "UD", "TN", "ND"):
        counts = Counter(
            ("1" if p[a]["drops"] else "0") + ("1" if p[b]["drops"] else "0")
            for p in pairs.values()
        )
        contrasts[a + b] = {k: counts[k] for k in ("00", "01", "10", "11")}
    arms = {}
    for a in ARMS:
        group = [p[a] for p in pairs.values()]
        times = [r["elapsed"] for r in group if r["drops"]]
        arms[a] = dict(
            dropped=len(times),
            returned=sum(bool(r["returns"]) for r in group),
            active=sum(r["active"] for r in group),
            emissions=sum(r["emissions"] for r in group),
            first_range=[min(times), median(times), max(times)] if times else None,
        )
    return dict(
        eligible=n,
        arms=arms,
        contrasts=contrasts,
        historical_failures=sum(r["audio_fail"] for r in records),
        verdict="inconclusive"
        if n < 20
        else ("confirmed" if contrasts["RD"]["10"] == n else "rejected"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    verify()
    args.out.mkdir(parents=True)
    jobs = [(args.out, i) for i in range(41001, 41025)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        blocks = list(pool.map(block, jobs))
    verify()
    errors = [e for _, fail in blocks for e in fail]
    records = [r for group, _ in blocks for r in group]
    if records:
        with (args.out / "rare.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
    if errors or len(records) != 144:
        write(args.out / "errors.json", errors)
        raise SystemExit("Incomplete: see errors.json")
    report = summarize(records)
    write(args.out / "rare.json", report)
    print(report)


if __name__ == "__main__":
    main()
