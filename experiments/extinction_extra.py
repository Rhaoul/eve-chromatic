"""Post hoc SM83 checks of two non-monotone pairs, separate from preregistration."""

import json
import sys
from pathlib import Path

from extinction import parity, verify

root = Path(sys.argv[1])
verify()
checks = [
    parity((root, h, k, d))
    for h, k, d in [("P", 4, 4), ("P", 4, 5), ("R", 2, 33), ("R", 2, 34)]
]
verify()
(root / "extra.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf8")
