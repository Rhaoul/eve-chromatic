"""Confirm the fixed VBlank phase independently of the original audio cadence rule."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

from pass11 import N, check, digest, synthetic_case, tick, verify, write

KINDS = ("L", "R", "I", "off", "on")


class Phase:
    def __init__(self):
        self.rows = []
        self.origins = []
        self.samples = []
        self.margins = []

    def sample(self, s, n, vb):
        check(len(s.reads) == len(s.rows) == len(s.outputs) == n, f"deadline tick {n}")
        origin, audio = s.reads[-1], s.outputs[-1]
        check(origin == (6 * n - 5) % 256 and vb == (6 * n) % 256, f"phase tick {n}")
        if self.samples:
            check(
                (vb - self.samples[-1]) % 256 == (origin - self.origins[-1]) % 256 == 6,
                f"interval tick {n}",
            )
        check((audio - origin) % 256 <= 5, f"late audio tick {n}")
        row = s.state()
        check(len(row) == 148 and tick(row) == n and row == s.rows[-1], f"state tick {n}")
        self.rows.append(row)
        self.origins.append(origin)
        self.samples.append(vb)
        self.margins.append((vb - audio) % 256)

    def report(self, audio_hash):
        fixed = digest(b"".join(self.rows))
        check(len(self.rows) == N and fixed == audio_hash, "phase trace")
        return dict(
            fixed_sha256=fixed, margins=dict(Counter(self.margins)), intervals=len(self.samples) - 1
        )

    def archive(self, folder):
        (folder / "fixed.bin").write_bytes(b"".join(self.rows))
        with (folder / "phase.csv").open("w") as log:
            log.write("tick,entry_mod256,fixed_mod256,margin_vb\n")
            for n, (a, b, m) in enumerate(zip(self.origins, self.samples, self.margins), 1):
                log.write(f"{n},{a},{b},{m}\n")


def guards():
    row = bytes(140) + (1).to_bytes(4, "little") + bytes(4)
    for vb, audio, state, reason in [
        (7, 4, row, "phase"),
        (6, 7, row, "late audio"),
        (6, 4, b"x" + row[1:], "state"),
    ]:
        s = SimpleNamespace(reads=[1], outputs=[audio], rows=[row], state=lambda: state)
        try:
            Phase().sample(s, 1, vb)
        except ValueError as exc:
            check(str(exc) == f"{reason} tick 1", "unexpected guard")
        else:
            raise AssertionError(f"accepted {reason}")


def case(job):
    out, number, kind = job
    try:
        verify()
        data = synthetic_case(out, kind, number, Phase)
        verify()
        return data
    except Exception as exc:
        error = dict(seed=number, error=repr(exc))
        write(out / f"{kind}_error.json", error)
        return error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    guards()
    verify()
    jobs = []
    args.out.mkdir(parents=True)
    for b in range(8):
        folder = args.out / str(b)
        folder.mkdir()
        jobs.extend((folder, 31001 + 5 * b + i, k) for i, k in enumerate(KINDS))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(case, jobs))
    verify()
    records = []
    for (_, number, kind), result in zip(jobs, results):
        if "error" in result:
            records.append(dict(seed=number, kind=kind, error=result["error"]))
            continue
        for arm in ["direct"] if kind in ("off", "on") else ["direct", "S", "J"]:
            r = result[arm]
            records.append(
                dict(
                    seed=number,
                    kind=kind,
                    arm=arm,
                    audio_sha256=r["trace_sha256"],
                    fixed_sha256=r["phase"]["fixed_sha256"],
                    margin=r["phase"]["margins"],
                    intervals=r["phase"]["intervals"],
                    audio_intervals=r["audio_intervals"],
                    first_bad_audio=r["first_bad_audio"],
                    saved=r["save_tick"],
                    resume16=r["after16_sha256"],
                    tape=r["tape_sha256"],
                    y=r["y_sha256"],
                    locked=r["locked"],
                    entries=r["entries"],
                    drops=r["drops"],
                    active480=r["active480"],
                    active720=r["active720"],
                    loss=r["loss"],
                    recovery=r["recovery"],
                )
            )
    passed = len(records) == 88 and all("error" not in r for r in records)
    write(args.out / "phase.json", dict(fixed_pass=passed, records=records))
    check(passed, "incomplete or failed phase campaign, see phase.json")
    print(
        "Fixed phase OK. Historical audio failures:",
        sum(r["first_bad_audio"] is not None for r in records),
    )


if __name__ == "__main__":
    main()
