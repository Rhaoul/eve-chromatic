"""Show all amplitudes of the first seed, contrasting two intact delays."""

import csv
import sys
from pathlib import Path


def draw(root):
    with (root / "trials.csv").open() as fp:
        rows = [
            r
            for r in csv.DictReader(fp)
            if r["seed"] == "764001" and r["d"] in ("1", "3") and r["phase"] == "risk"
        ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 790" font-family="Arial,sans-serif" fill="#192d3e">',
        "<title>Survie selon les lectures imposées au cours de deux trajectoires P4</title>",
        '<rect width="1080" height="790" fill="#f8fafc"/>',
    ]

    def label(x, y, s, size=17, bold=400):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}">{s}</text>'
        )

    def bar(x, y, w, h, fill):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    label(36, 43, "P4   /   Graine 764001", 26, 700)
    label(
        36,
        75,
        "Chaque ligne repart de la trajectoire intacte. Une seule lecture symétrique est imposée.",
        18,
    )
    for x, color, caption in [
        (36, "#dae3eb", "Extinction"),
        (235, "#08786f", "Survie à 512"),
        (469, "#bc470c", "Premier signal positif (A)"),
    ]:
        bar(x, 97, 16, 16, color)
        label(x + 24, 111, caption)
    label(804, 111, "R = première survie")
    for d, top in (("1", 157), ("3", 435)):
        part = [r for r in rows if r["d"] == d]
        label(
            36,
            top,
            "Délai " + d + "   ·   extinction naturelle au tick " + part[0]["D"],
            20,
            700,
        )
        for x, s in [(36, "Tick"), (94, "Charge"), (180, "Énergie"), (1001, "R")]:
            label(x, top + 34, s, 15, 700)
        for v in (0, 32, 64, 96, 128, 160, 192, 224, 255):
            label(275 + v * 2.7, top + 34, str(v), 15)
        for i, r in enumerate(part):
            y = top + 48 + 34 * i
            for x, k in [(36, "t"), (98, "q"), (196, "e"), (1000, "R")]:
                label(x, y + 17, r[k] or "—", 17)
            bar(282, y, 256 * 2.7, 21, "#dae3eb")
            for span in r["spans"].split():
                a, b = map(int, span.split("-"))
                bar(282 + a * 2.7, y, (b - a + 1) * 2.7, 21, "#08786f")
            if r["A"]:
                bar(282 + int(r["A"]) * 2.7 - 1, y - 3, 3, 27, "#bc470c")
    label(282, 775, "Amplitude v imposée aux deux lectures, de 0 à 255", 16)
    (root / "frontier.svg").write_text(
        "\n".join(svg + ["</svg>"]) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
