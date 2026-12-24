"""Count nested silent cuts, keeping episode and seed identities."""

import json
import lzma
import sys
import struct
from collections import defaultdict
from pathlib import Path
from p4_natural import FIRST, SIZE, DELAYS
from cell_stability_summary import save
from time_space import check, digest


def trajectories(root):
    meta = json.loads((root / "parity.json").read_text())
    check(
        len(meta["sha256"]) == 64
        and [r["delay"] for r in meta["tests"]] == list(DELAYS),
        "plan",
    )
    for n, h in enumerate(meta["sha256"], FIRST):
        raw = lzma.decompress((root / f"{n}.xz").read_bytes())
        check(digest(raw) == h and len(raw) == SIZE * 33, "archive")
        for d in range(33):
            block = raw[d * SIZE : (d + 1) * SIZE]
            yield n, d, int.from_bytes(block[:2], "big"), block[2:]


def episodes(n, d, stop, data):
    masks = [v for (v,) in struct.iter_unpack(">H148x", data)]
    for i in range(16):
        j = 2 + 4 * i
        x = data[j::150]
        e = data[j + 2 :: 150]
        start = None
        dead = 0
        for t, (a, b, mask) in enumerate(zip(x, e, masks, strict=True)):
            silent = not a and b > 0
            if silent != bool(mask & (1 << i)) or (dead and (a or b)):
                raise ValueError((n, d, i, t))
            if not (a or b) and not dead:
                dead = t
            if silent and start is None:
                start = t
            if start is not None and (not silent or t == 512):
                if start < t:
                    outcome = "return" if a else "censored" if b else "death"
                    diffusion = []
                    for c in range(start, t):
                        z = 150 * c + 2
                        w = data[z + 4 * i + 3]
                        left = data[z + 4 * ((i - 1) % 16)]
                        right = data[z + 4 * ((i + 1) % 16)]
                        diffusion.append((left * w + right * (64 - w)) // 128)
                    yield dict(
                        seed=n,
                        delay=d,
                        cell=i,
                        start=start,
                        end=t,
                        outcome=outcome,
                        post_start=int(start >= d + 1),
                        diffusion=" ".join(map(str, diffusion)),
                    )
                start = None
        if not i:
            check(dead == stop, "death date")


def cuts(row):
    d = row["delay"]
    values = list(map(int, row["diffusion"].split()))
    local = False
    for i in reversed(range(len(values))):
        c = row["start"] + i
        if i + 1 < len(values) and values[i] > values[i + 1]:
            local = True
        yield dict(
            seed=row["seed"],
            delay=d,
            cell=row["cell"],
            start=row["start"],
            cut=c,
            offset=c - d,
            end=row["end"],
            outcome=row["outcome"],
            post=int(c >= d + 1),
            post_start=row["post_start"],
            readings=len(values) - i,
            D=values[i],
            final=values[-1],
            local=int(local),
            net=int(values[-1] < values[i]),
        )


def analyze(root, out):
    groups = defaultdict(list)
    events = []
    drops = []
    for args in trajectories(root):
        for row in episodes(*args):
            events.append(row)
            for r in cuts(row):
                key = tuple(r[k] for k in ("delay", "cell", "post", "outcome"))
                groups[key].append(r)
                if r["local"]:
                    drops.append(r)
    totals = []
    for (d, i, post, outcome), g in sorted(groups.items()):
        z = dict(
            delay=d,
            cell=i,
            post=post,
            outcome=outcome,
            cuts=len(g),
            comparable=sum(r["readings"] >= 2 for r in g),
        )
        for key in ["all", "local", "net"]:
            b = [r for r in g if key == "all" or r[key]]
            z[key] = len(b)
            z[key + "_episodes"] = len({(r["seed"], r["start"]) for r in b})
            z[key + "_seeds"] = len({r["seed"] for r in b})
        totals.append(z)
    out.mkdir(parents=True, exist_ok=True)
    save(out, "episodes.csv", events)
    save(out, "summary.csv", totals)
    if drops:
        save(out, "drops.csv", drops)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
