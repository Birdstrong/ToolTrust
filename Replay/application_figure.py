"""Supplementary comparison. Run replay.py first. Application panels use archived aggregates."""

from pathlib import Path
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
import csv

root = Path(__file__).resolve().parent
out = root / "output"
app = list(csv.DictReader((root / "application.csv").open()))
val = list(csv.DictReader((out / "metrics.csv").open()))
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 7.2,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    }
)
fig, ax = plt.subplots(figsize=(7.12, 1.96))
ax.set(xlim=(0, 3), ylim=(-0.3, 6.3))
ax.axis("off")
ink = "#173750"


def txt(x, y, v, b=False, a="left", col=ink, sz=7):
    ax.text(
        x,
        y,
        v,
        va="center",
        ha=a,
        weight="bold" if b else "normal",
        color=col,
        fontsize=sz,
    )


for i, (title, metric, den, keys, labels) in enumerate(
    [
        (
            "Paired imports",
            "Exact",
            48,
            "proposal verify fixed repair bounds full",
            "Proposal|Verify only|Fixed|Targeted|Threshold|Full",
        ),
        (
            "Six fields · HTTP",
            "Added",
            20,
            "fixed target edge full",
            "Fixed|First disputed|Greedy|Full",
        ),
        (
            "Locked replay",
            "Selected",
            142,
            "fixed target ig edge look full",
            "Fixed|First disputed|Info. gain|Greedy|Two-step|Full",
        ),
    ]
):
    txt(i + 0.01, 5.91, "abc"[i], True, sz=10)
    txt(i + 0.115, 5.91, title, True, sz=8.1)
    txt(i + 0.01, 5.08, "Policy")
    txt(i + 0.588, 5.08, metric + " / " + str(den), a="center")
    txt(i + 0.957, 5.08, "Reads", a="right")
    ax.plot([i + 0.01, i + 0.96], [4.75] * 2, color=ink, lw=0.55)
    for j, (k, label) in enumerate(zip(keys.split(), labels.split("|"))):
        x = next(
            x
            for x in (app if i < 2 else val)
            if x["policy"] == k and (i == 2 or x["study"] == ["paired", "six"][i])
        )
        n = int(x["include"] if i == 2 else x["positive"]) + (
            int(x["negative_or_empty"]) if i == 0 else 0
        )
        y = 4.3 - j * 0.8
        l = i + 0.39
        txt(i + 0.01, y, label, k in ("repair", "look"))
        ax.plot([l, l + 0.245], [y, y], color="#c0d0da", lw=1.3)
        ax.plot(
            l + 0.245 * n / den,
            y,
            "D" if k == "look" else "o",
            color="#b44e2c" if k in ("repair", "edge", "look") else "#286c91",
            ms=4.5,
        )
        txt(i + 0.77, y, str(n), True, "right")
        txt(i + 0.957, y, f"{int(x['reads']):,}", a="right")
fig.subplots_adjust(0, 0, 1, 1)
for ext in ("pdf", "png", "svg"):
    fig.savefig(out / ("budget2." + ext), dpi=300)
fig.savefig(out / "application.png", dpi=145)
