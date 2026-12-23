"""Evaluate the archived TL/H tables without fitting or using calibration counts."""

import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time_space import STABLE_CODES, check, compile_test, digest, stage, verify

SHA = "9879c844b357a3b398e09df33b727d6e9318d7fd50220b682c042368512b33c6"
NAMES = tuple(f"{k}{i:02d}" for i in range(1, 17) for k in ("TL", "H"))


def archive():
    path = Path("docs/reports/data/cell_stability/calibration.json")
    meta = json.loads(path.read_text())
    check(tuple(meta["tables"]) == NAMES, "order")
    data = bytearray()
    for name in NAMES:
        entry = meta["tables"][name]
        buf = bytes.fromhex(entry["hex"])
        check(len(buf) == 64 and digest(buf) == entry["sha256"], name)
        data.extend(buf)
    check(digest(data) == meta["tables_sha256"] == SHA, "historical tables")
    return bytes(data)


def main(root, depth=False, abc_first=None):
    verify()
    frozen = archive()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, depth=depth, abc_first=abc_first)
    with ProcessPoolExecutor(6 if depth else 8) as pool:
        jobs = {}
        for i in range(16):
            out = root / f"{i + 1:02d}"
            out.mkdir()
            for exe in ("test.exe", "recovery.exe"):
                shutil.copyfile(root / exe, out / exe)
            (out / "frozen.bin").write_bytes(frozen)
            jobs[
                pool.submit(stage, out, False, STABLE_CODES, i, True, depth, abc_first)
            ] = out
        for job in as_completed(jobs):
            job.result()
            out = jobs[job]
            check((out / "frozen.bin").read_bytes() == frozen, "unchanged")
            print("verified", out.name, flush=True)
    check(archive() == frozen, "archive unchanged")


if __name__ == "__main__":
    starts = {"--abc": 758001, "--abc22": 760001}
    mode = sys.argv[2] if len(sys.argv) > 2 else ""
    check(
        len(sys.argv) <= 3 and mode in ("", "--depth", *starts),
        "expected [--depth|--abc|--abc22]",
    )
    main(Path(sys.argv[1]), mode == "--depth", starts.get(mode))
