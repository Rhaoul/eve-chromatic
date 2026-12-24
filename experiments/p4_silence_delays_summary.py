"""Audit P4 delay sweeps and classify falling diffusion up to emission."""

import json
import lzma
import struct
import sys
from pathlib import Path
from p4_silence_delays import FIRST, PLAN
from p4_4d_silence_summary import opening
from cell_stability_summary import save
from time_space import check, digest


def audit(key, q, diff, data, last):
    cut = key["cut"]
    expected, s0 = opening(q, diff)
    first, take, death, rev, x, e = zip(*struct.iter_unpack(">HHHHBB", data))
    check(list(first) == [t + cut - 20 if t else 0 for t in expected], "first emission")
    check(
        all(bool(a or h) == (not t or bool(r)) for a, h, t, r in zip(x, e, death, rev)),
        "endpoint",
    )
    check(death[0] == cut and all(t != cut for t in death[1:]), "cut")
    alive = [not t for t in death]
    m = next((i for i, v in enumerate(alive) if v), None)
    stable = 1 + max((i for i, v in enumerate(alive) if not v), default=-1)
    s = first[m] - cut - 1 if m is not None and first[m] else None
    row = dict(
        **key,
        q=q,
        offset=q - 4 * diff[0],
        M=m,
        stable=stable if stable < 256 else None,
        S=s,
        S0=s0,
        first=first[m] if m is not None else None,
        take=take[m] if m is not None else None,
        death_below=death[m - 1] if m else None,
        inversions=sum(v and not u for v, u in zip(alive, alive[1:])),
        survivors=sum(alive),
        revivals=sum(bool(r) for r in rev),
        late_deaths=sum(bool(f and t > f) for f, t in zip(first, death)),
    )
    for suffix, clock in [("", s), ("0", s0)]:
        threshold = 2 * clock + 3 if clock is not None else None
        row["error" + suffix] = (
            m - threshold if m is not None and threshold is not None else None
        )
        row["fp" + suffix] = (
            alive[threshold:].count(False) if threshold is not None else None
        )
        row["fn" + suffix] = (
            alive[:threshold].count(True) if threshold is not None else None
        )
    row.update(
        end_D=None,
        local_drop=None,
        net_drop=None,
        both_net=None,
        dM=None,
        dS=None,
        step_error=None,
    )
    if s is not None:
        row.update(
            end_D=diff[s],
            local_drop=int(any(diff[i] < diff[i - 1] for i in range(1, s + 1))),
            net_drop=int(diff[s] < diff[0]),
        )
    if last and None not in (m, s, last["M"], last["S"]):
        row["both_net"] = row["net_drop"] * last["net_drop"]
        row["dM"] = m - last["M"]
        row["dS"] = s - last["S"]
        row["step_error"] = row["dM"] - 2 * row["dS"]
    return row


def decode(n, d, block, cuts, rows):
    pos = 2 + (513 * 148 if n == FIRST else 0)
    prior = block[pos]
    check(
        prior in (0, 1) and prior == int(0 < int.from_bytes(block[:2], "big") <= d),
        "prior",
    )
    pos += 1
    for b in (3, 4):
        states = [block[pos + 148 * i : pos + 148 * (i + 1)] for i in range(4)]
        pos += 592
        expired = prior
        last = 0
        for i, p in enumerate(states, 1):
            expired = expired or not (p[0] or p[2])
            if not expired and not p[0]:
                last = i
        for i in [4, last] if 0 < last < 4 else [4]:
            p = states[i - 1]
            group = (
                "extra"
                if i != 4
                else "reset"
                if expired
                else "active"
                if p[0]
                else "silent"
            )
            w = p[3]
            D = (p[60] * w + p[4] * (64 - w)) // 128
            key = dict(seed=n, delay=d, base=b, cut=d + i, group=group, D=D)
            cuts.append(
                dict(**key, x=p[0], energy=p[2], prior=prior, testable=int(D < 64))
            )
            if D >= 64:
                continue
            end = pos + 2 * (512 - d - i)
            diff = [
                (left * w + right * (64 - w)) // 128
                for left, right in struct.iter_unpack("BB", block[pos:end])
            ]
            check(diff[0] == D, "diffusion")
            pos = end
            previous = None
            for q in [*range(4 * D, 256, 4), 255]:
                previous = audit(key, q, diff, block[pos : pos + 2560], previous)
                rows.append(previous)
                pos += 2560
    check(pos == len(block), "block length")


def summarize(rows):
    groups = {}
    for r in rows:
        if not r["offset"]:
            continue
        for field in ("all", "local_drop", "net_drop", "both_net"):
            if field == "all" or r[field]:
                groups.setdefault((r["delay"], r["group"], field), []).append(r)
    stats = []
    for (d, group, field), samples in sorted(groups.items()):
        record = dict(
            delay=d,
            group=group,
            subset=field,
            seeds=len({r["seed"] for r in samples}),
            cuts=len({(r["seed"], r["base"]) for r in samples}),
            steps=len(samples),
            plus_one=sum(r["dS"] == 1 for r in samples),
            flat=sum(r["dS"] == 0 for r in samples),
            other=sum(r["dS"] not in (0, 1, None) for r in samples),
            missing=sum(r["dS"] is None for r in samples),
        )
        for key in ("error", "error0", "step_error"):
            record[key + "_count"] = sum(r[key] not in (0, None) for r in samples)
        for key in (
            "survivors",
            "inversions",
            "late_deaths",
            "revivals",
            "fp",
            "fn",
            "fp0",
            "fn0",
        ):
            record[key] = sum(r[key] or 0 for r in samples)
        stats.append(record)
    return stats


def analyze(root, out):
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    meta = json.loads((root / "parity.json").read_text())
    check(
        digest(raw) == meta["sha256"]
        and sum(meta["sizes"]) == len(raw)
        and len(meta["tests"]) == 8,
        "archive",
    )
    pos = 0
    rows, cuts = [], []
    for (n, d), size in zip(PLAN, meta["sizes"], strict=True):
        decode(n, d, raw[pos : pos + size], cuts, rows)
        pos += size
    out.mkdir(parents=True, exist_ok=True)
    save(out, "cuts.csv", cuts)
    save(out, "map.csv", rows)
    save(out, "summary.csv", summarize(rows))
    exceptions = [
        r
        for r in rows
        if any(
            r[k] != 0
            for k in (
                "error",
                "error0",
                "fp",
                "fn",
                "fp0",
                "fn0",
                "inversions",
                "late_deaths",
                "revivals",
            )
        )
        or (r["offset"] and r["step_error"] != 0)
    ]
    if exceptions:
        save(out, "exceptions.csv", exceptions)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
