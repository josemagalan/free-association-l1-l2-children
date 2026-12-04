"""Figure 3 of the manuscript (RQ2): meaning relation of the responses by language and grade (D-055).

Replaces the ggplot figure that 21_rq2_modelos.R used to write. Same data (results/tables/rq2_descriptivos.csv,
dimension sig_n1: responses analysed, with uninterpretable responses, invented derivations and other-language
words excluded), with:
  - a palette for relation types that does not reuse the blue/orange of the language code
    (violet and yellow, validated with the dataviz guide's script: CVD ΔE 39.5, normal vision 43.9;
    grey for "no meaning relation"); white gaps between segments; legible in grey through the labels;
  - the number of responses under each bar (grade 4 English responses are a strongly selected subset);
  - above each bar, the share of paradigmatic responses among related responses, the denominator used in the
    text and in Table 3.
Writes results/figures/rq2_tipo.{png,pdf}."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
T, F = ROOT / "results/tables", ROOT / "results/figures"
fams = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Liberation Sans" if "Liberation Sans" in fams else "DejaVu Sans"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e4df"
COL = {"PAR": "#6a4ce2", "SIN": "#f2a600", "OTR": "#b5b3ad"}
TXT = {"PAR": "white", "SIN": INK, "OTR": INK}
LAB = {"PAR": "Paradigmatic", "SIN": "Syntagmatic", "OTR": "No meaning relation"}
plt.rcParams.update({
    "font.family": FONT, "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
    "figure.dpi": 150, "pdf.fonttype": 42, "legend.frameon": False})
MM = 1 / 25.4

d = pd.read_csv(T / "rq2_descriptivos.csv")
d = d[d.dimension == "sig_n1"]
assert set(d.valor) == {"PAR", "SIN", "OTR"}

fig, axs = plt.subplots(1, 2, figsize=(170 * MM, 72 * MM), sharey=True, gridspec_kw={"wspace": 0.08})
for ax, (lang, title) in zip(axs, [("es", "Spanish (L1)"), ("en", "English (L2)")]):
    for g in (4, 5, 6):
        x = d[(d.lengua == lang) & (d.curso == g)].set_index("valor")
        n = int(x.n.iloc[0])
        assert abs(x.prop.sum() - 1) < 1e-4 and (x.n == n).all()
        bottom = 0.0
        for v in ("PAR", "SIN", "OTR"):
            p = float(x.loc[v, "prop"])
            ax.bar(g, p, bottom=bottom, width=0.62, color=COL[v], edgecolor="white", linewidth=1.0, zorder=2)
            ax.text(g, bottom + p / 2, f"{100 * p:.0f}%", ha="center", va="center", fontsize=7, color=TXT[v])
            bottom += p
        rel = float(x.loc["PAR", "frec"]) / (float(x.loc["PAR", "frec"]) + float(x.loc["SIN", "frec"]))
        ax.text(g, 1.035, f"{100 * rel:.0f}%", ha="center", va="bottom", fontsize=7, color=INK2)
        ax.text(g, -0.075, f"n = {n:,}", ha="center", va="top", fontsize=6.5, color=INK2)
    ax.set_xticks([4, 5, 6]); ax.set_xticklabels(["4", "5", "6"])
    ax.tick_params(axis="x", length=0, pad=2)
    ax.set_xlim(3.45, 6.55); ax.set_ylim(0, 1.0)
    ax.set_title(title, loc="left", pad=22)
    ax.spines["bottom"].set_visible(False)
    ax.set_xlabel("Grade", labelpad=13)
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
axs[0].set_ylabel("Proportion of responses")
axs[0].set_yticks([0, 0.25, 0.5, 0.75, 1.0]); axs[0].set_yticklabels(["0", ".25", ".50", ".75", "1"])
axs[1].tick_params(axis="y", length=0)
fig.legend(handles=[Patch(facecolor=COL[v], edgecolor="none", label=LAB[v]) for v in ("PAR", "SIN", "OTR")],
           loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.02), handlelength=1.2, columnspacing=1.6)
fig.text(0.5, -0.085, "Above each bar: paradigmatic responses as a share of related (paradigmatic + syntagmatic) responses.",
         ha="center", va="top", fontsize=6.5, color=INK2)
for ext in ("png", "pdf"):
    fig.savefig(F / f"rq2_tipo.{ext}", bbox_inches="tight", facecolor="white")
print("→ rq2_tipo")
