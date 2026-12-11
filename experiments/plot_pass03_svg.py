"""Generate a zero-dependency SVG figure of PASS 03 mycelium weight differentiation."""

import csv
import math
from pathlib import Path
import sys


def load_profiles(csv_path):
    rows = list(csv.DictReader(csv_path.open("r", encoding="ascii")))
    profiles = {}
    for r in rows:
        if r["condition"] == "plastic" and r["probe"] == "probe-pulse0":
            key = (r["history"], int(r["seed"]))
            profiles[key] = [int(v) - 32 for v in r["w_profile"].split()]
    return profiles


def ring_panel(cx, cy, radius, title, subtitle, deltas):
    parts = [
        f'<text x="{cx}" y="{cy - radius - 26}" text-anchor="middle" '
        f'font-family="monospace" font-size="13" font-weight="bold" fill="#1f2937">{title}</text>',
        f'<text x="{cx}" y="{cy - radius - 11}" text-anchor="middle" '
        f'font-family="monospace" font-size="10" fill="#4b5563">{subtitle}</text>',
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="#d1d5db" stroke-width="1.5"/>',
    ]
    for i, d in enumerate(deltas):
        ang = -math.pi / 2 + 2 * math.pi * i / 16.0
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        # Tangent arrow showing polarization direction (d > 0 => clockwise / listens left)
        if abs(d) >= 2:
            sign = 1.0 if d > 0 else -1.0
            mag = min(14.0, 4.0 + 10.0 * abs(d) / 24.0)
            tx = -math.sin(ang) * sign
            ty = math.cos(ang) * sign
            x2 = x + tx * mag
            y2 = y + ty * mag
            color = "#2563eb" if d > 0 else "#dc2626"
            parts.append(
                f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>'
            )
        fill = "#e5e7eb"
        if d > 0:
            alpha = 0.25 + 0.75 * min(1.0, d / 24.0)
            fill = f"rgba(37,99,235,{alpha:.2f})"
        elif d < 0:
            alpha = 0.25 + 0.75 * min(1.0, -d / 24.0)
            fill = f"rgba(220,38,38,{alpha:.2f})"
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{fill}" stroke="#111827" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{x:.1f}" y="{y + 3.2:.1f}" text-anchor="middle" '
            f'font-family="monospace" font-size="8.5" fill="#111827">{i}</text>'
        )
    return "\n".join(parts)


def main():
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("docs/reports/data/pass03/summary.csv")
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("docs/reports/data/pass03/mycelium_differentiation.svg")
    profiles = load_profiles(csv_path)

    panels = [
        (135, 135, "wave-cw", "bias +23.94 (CW)", profiles[("wave-cw", 1)]),
        (375, 135, "wave-ccw", "bias -23.94 (CCW)", profiles[("wave-ccw", 1)]),
        (615, 135, "source-0", "motif biphasique", profiles[("source-0", 1)]),
        (255, 345, "source-0-8", "double motif 0 & 8", profiles[("source-0-8", 1)]),
        (495, 345, "iso-random (s=401)", "controle stochastique", profiles[("iso-random", 401)]),
    ]

    body = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="750" height="465" viewBox="0 0 750 465">',
        '<rect width="750" height="465" fill="#ffffff"/>',
        '<text x="375" y="26" text-anchor="middle" font-family="monospace" font-size="15" '
        'font-weight="bold" fill="#111827">E2 / PASS 03 — Polarisation structurale (w_L - 32) apres 512 ticks</text>',
    ]
    for cx, cy, title, sub, deltas in panels:
        body.append(ring_panel(cx, cy, 68, title, sub, deltas))
    body.append(
        '<text x="375" y="450" text-anchor="middle" font-family="monospace" font-size="10.5" fill="#374151">'
        'Bleu: w_L &gt; 32 (ecoute gauche / sens horaire)  |  Rouge: w_L &lt; 32 (ecoute droite / sens anti-horaire)  |  Gris: neutre (32)</text>'
    )
    body.append("</svg>\n")
    out_path.write_text("\n".join(body), encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
