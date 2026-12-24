"""Paired pulse grid and reciprocal state substitutions on P4 silent traces."""

import json
import lzma
import sys
from itertools import product
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_field_reunion import SPAN
from time_space import STABLE_CODES, check, compile_test, digest, verify

SOURCE = "27303e798f33a77902ae49b707b717c998ec2c71843785e2ca23272ddd06993b"
WAITS = (0, 64, 256, 512)
GRID = list(product((1, 2, 4, 8, 16, 32, 64), range(16)))
MAIN = (64, 8)


def cohort():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_field_reunion/runs.xz").read_bytes()
    )
    check(digest(raw) == SOURCE, "history")
    pairs = {}
    for i in range(512):
        if i & 48 == 48:
            continue
        a, b = [raw[j * SPAN : (j + 1) * SPAN] for j in (i, i | 48)]
        if a[32::180] == b[32::180] and a[-180:-32] != b[-180:-32]:
            check(i % 4 == 3, "receiver and prior probe")
            pairs[1 + 2 * (i // 256), i // 4 % 64] = (a[-180:-32], b[-180:-32])
    check(len(pairs) == 20, "selection")
    return pairs


def exchanges(a, b):
    check(a[140:] == b[140:], "clock and RNG")
    groups = {name: range(j, 64, 4) for j, name in enumerate(("X", "Q", "E", "W"))}
    groups.update({f"cell{i}": range(i * 4, i * 4 + 4) for i in range(16)})
    groups.update(pool=range(64, 80), predictor=range(80, 140), all=range(140))
    groups.update({f"byte{i}": [i] for i in range(80) if a[i] != b[i]})
    for name, indices in groups.items():
        x, y = bytearray(a), bytearray(b)
        for i in indices:
            x[i], y[i] = b[i], a[i]
        idx = set(indices)
        check(
            all(
                (x[i], y[i]) == ((b[i], a[i]) if i in idx else (a[i], b[i]))
                for i in range(148)
            ),
            "swap",
        )
        yield name, bytes(x), bytes(y)


def batch(root, out, name, commands, width, collect):
    keys = list(dict.fromkeys(commands))
    path = out / (name + ".xz")
    if collect:
        lines = twice(
            root,
            "p4_latent",
            [f"{kind} {site} {amp} {state.hex()}" for kind, state, amp, site in keys],
        )
        check(all(len(x) == width * 2 for x in lines), "width")
        raw = bytes.fromhex("".join(lines))
        path.write_bytes(lzma.compress(raw, preset=2))
    else:
        raw = lzma.decompress(path.read_bytes())
    check(len(raw) == width * len(keys), "layout")
    info = dict(count=len(keys), sha256=digest(raw))
    return {k[1:]: raw[i * width : (i + 1) * width] for i, k in enumerate(keys)}, info


def signal(x, bit):
    return bytes(int(v >= 84) for v in x) if bit else x


def response(free, pulse, bit):
    return tuple(
        y - x for x, y in zip(signal(free, bit), signal(pulse, bit), strict=True)
    )


def diff(a, b):
    return [i for i, (x, y) in enumerate(zip(a, b, strict=True), 1) if x != y]


def mirror(s):
    p = bytearray(s)
    for i in range(16):
        j = (-i) % 16
        p[4 * i : 4 * i + 3] = s[4 * j : 4 * j + 3]
        p[4 * i + 3] = 64 - s[4 * j + 3]
        p[64 + i] = s[64 + j]
    return bytes(p)


def compare(a, b, x, y, bit):
    free = diff(signal(a, bit), signal(b, bit))
    events = diff(response(a, x, bit), response(b, y, bit))
    first = events[0] if events else None
    return dict(
        first=first,
        last=events[-1] if events else None,
        ticks=len(events),
        ticks64=sum(i <= 64 for i in events),
        free_first=free[0] if free else None,
        before_free=int(bool(first and (not free or first < free[0]))),
    )


def run(root, out, collect):
    pairs = cohort()
    if collect:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    out.mkdir(parents=True, exist_ok=True)
    source = out if collect else root
    metadata = {"source": SOURCE}
    states = list(dict.fromkeys(s for p in pairs.values() for s in p))
    free, metadata["free"] = batch(
        root, source, "free", ((0, s, 0, 0) for s in states), 148 * 1024, collect
    )
    paths = {s: s + free[s, 0, 0] for s in states}

    def cut(s, w):
        return paths[s][148 * w : 148 * (w + 1)]

    def baseline(s, w):
        return paths[s][148 * (w + 1) + 32 : 148 * (w + 513) : 148]

    jobs = (
        (1, cut(s, w), amp, site) for s, w, (amp, site) in product(states, WAITS, GRID)
    )
    pulses, metadata["grid"] = batch(root, source, "grid", jobs, 512, collect)
    grid, locations, fields, swaps, summary = [], [], [], [], []
    canonical = list(
        dict.fromkeys(min(pair, tuple(map(mirror, pair))) for pair in pairs.values())
    )
    if collect:
        # Send two independent copies, bypassing normal deduplication.
        commands = [
            f"1 8 {amp} {s.hex()}" for s in states for amp in (0, 64) for _ in range(2)
        ]
        controls = twice(root, "p4_latent", commands)
        check(controls[::2] == controls[1::2], "negative controls")
    plan = []
    for (d, m), (a, b) in pairs.items():
        key = dict(delay=d, mask=m, target=m | 12)
        check(
            all(cut(a, t)[144:] == cut(b, t)[144:] for t in range(1025)),
            "RNG",
        )
        equal = [t for t in range(1025) if cut(a, t) == cut(b, t)]
        check(not equal or equal == list(range(equal[0], 1025)), "reunion")
        active = []
        for i in range(148):
            times = diff(paths[a][i::148], paths[b][i::148])
            if times:
                fields.append(
                    dict(
                        **key,
                        byte=i,
                        A=a[i],
                        B=b[i],
                        first=511 + times[0],
                        last=511 + times[-1],
                        ticks=len(times),
                    )
                )
                if a[i] != b[i]:
                    active.append(i)
        loc = dict(
            **key,
            pair_id=list(dict.fromkeys(pairs.values())).index((a, b)) + 1,
            mirror_id=canonical.index(min((a, b), (mirror(a), mirror(b)))) + 1,
            changed=" ".join(map(str, active)),
            reunion=512 + equal[0] if equal else None,
        )
        for label, bit in (("signal", False), ("bit", True)):
            times = diff(
                signal(paths[a][180::148], bit), signal(paths[b][180::148], bit)
            )
            loc[label + "_free"] = 512 + times[0] if times else None
        locations.append(loc)
        probes = {MAIN}
        for label, bit in (("signal", False), ("bit", True)):
            chosen = None
            begin = len(grid)
            for w in WAITS:
                u, v = baseline(a, w), baseline(b, w)
                for amp, site in GRID:
                    x, y = pulses[cut(a, w), amp, site], pulses[cut(b, w), amp, site]
                    result = compare(u, v, x, y, bit)
                    if cut(a, w) == cut(b, w):
                        check(not result["ticks"], "reunited states")
                    first = result["first"]
                    free_date = loc[label + "_free"]
                    result["before_any_free"] = int(
                        bool(first and (not free_date or 512 + w + first < free_date))
                    )
                    for column, trace in zip(
                        ("free_A", "pulse_A", "free_B", "pulse_B"), (u, x, v, y)
                    ):
                        result[column] = trace[first - 1] if first else None
                    if not w and chosen is None and result["ticks"]:
                        chosen = (amp, site)
                        probes.add(chosen)
                    grid.append(
                        dict(**key, metric=label, wait=w, amp=amp, site=site, **result)
                    )
            loc[label + "_probe"] = str(chosen) if chosen else None
            for w in WAITS:
                active_rows = [r for r in grid[begin:] if r["wait"] == w and r["ticks"]]
                summary.append(
                    dict(
                        **key,
                        metric=label,
                        wait=w,
                        positive=len(active_rows),
                        weakest=min((r["amp"] for r in active_rows), default=None),
                        weak=sum(r["amp"] <= 8 for r in active_rows),
                        sites=" ".join(
                            map(str, sorted({r["site"] for r in active_rows}))
                        ),
                        before_any_free=sum(r["before_any_free"] for r in active_rows),
                        latest_wait=max(
                            (r["wait"] for r in grid[begin:] if r["ticks"]),
                            default=None,
                        ),
                    )
                )
        for amp, site in sorted(probes):
            for name, x, y in exchanges(a, b):
                plan.append((key, a, b, amp, site, name, x, y))
    jobs = (
        (1, s, u, site)
        for _, _, _, amp, site, _, x, y in plan
        for s in (x, y)
        for u in (0, amp)
    )
    replay, metadata["transfer"] = batch(root, source, "transfer", jobs, 512, collect)
    for key, a, b, amp, site, name, x, y in plan:
        for s in (a, b):
            check(
                replay[s, 0, site] == baseline(s, 0)
                and replay[s, amp, site] == pulses[s, amp, site],
                "free and pulse",
            )
        for label, bit in (("signal", False), ("bit", True)):
            u, v, p, q = [
                response(replay[s, 0, site], replay[s, amp, site], bit)
                for s in (a, b, x, y)
            ]
            if name == "all":
                check((p, q) == (v, u), "full transfer")
            swaps.append(
                dict(
                    **key,
                    metric=label,
                    amp=amp,
                    site=site,
                    group=name,
                    distinct=int(u != v),
                    changed=int(x != a),
                    A_to_B=int(u != v and q == u),
                    B_to_A=int(u != v and p == v),
                    both=int(u != v and (p, q) == (v, u)),
                    contrast=int(p != q),
                    new=int(u == v and p != q),
                )
            )
    if collect:
        verify()
        (out / "parity.json").write_text(json.dumps(metadata, indent=2) + "\n")
    else:
        check(metadata == json.loads((root / "parity.json").read_text()), "archive")
    for name, rows in [
        ("locations", locations),
        ("fields", fields),
        ("grid", grid),
        ("swaps", swaps),
        ("summary", summary),
    ]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    run(
        path,
        path / "analysis" if len(sys.argv) == 2 else Path(sys.argv[2]),
        len(sys.argv) == 2,
    )
