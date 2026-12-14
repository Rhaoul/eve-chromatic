"""Launch eve_p09.gbc interactively in PyBoy (window + 4-channel GBC APU audio).

Controls (PyBoy default keyboard mapping):
  A      (Z / A)      : stimulus pulse on sensory cell 0
  B      (X / S)      : toggle hardware audio mute (NR51)
  LEFT / RIGHT (Arrows): drive directional wave along the 16-cell ring
  DOWN   (Down Arrow) : induce famine (regen = 0)
  SELECT (Backspace)  : toggle organic ring view <-> 4-row diagnostic view
"""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path("build/gbc-emulator").resolve()))
from pyboy import PyBoy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "rom",
        type=Path,
        nargs="?",
        default=Path("build/p09-gbc/eve_p09.gbc"),
        help="Path to eve_p09.gbc (default: build/p09-gbc/eve_p09.gbc)",
    )
    parser.add_argument("--scale", type=int, default=4, help="Window scale factor")
    args = parser.parse_args()

    if not args.rom.exists():
        sys.exit(f"ROM not found: {args.rom}\nBuild it with: make gbc-p09")

    gb = PyBoy(
        str(args.rom),
        window="SDL2",
        scale=args.scale,
        cgb=True,
        sound_emulated=True,
        sound_volume=80,
        log_level="ERROR",
    )
    try:
        gb.set_emulation_speed(1)
        while gb.tick():
            pass
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    main()
