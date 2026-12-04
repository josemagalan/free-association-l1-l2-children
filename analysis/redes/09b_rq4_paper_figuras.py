"""09b_rq4_paper_figuras · figuras del artículo (Fig. 1-3) y del suplementario (Fig. S1-S3) de RQ4.
Borrador para la discusión entre autores (preliminar). Inglés. PNG 300 ppp + PDF en results/figures/.
Paleta y marcas según la guía de visualización del proyecto: categórica azul/naranja/aqua
(validada para 3 series, todos los pares), secuencial azul de un solo tono, rejilla recesiva."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from scipy.cluster.hierarchy import leaves_list, linkage  # noqa: E402
from scipy.spatial.distance import squareform  # noqa: E402
from scipy.stats import rankdata, spearmanr  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
P, T, F = ROOT / "results/paper", ROOT / "results/tables", ROOT / "results/figures"
F.mkdir(parents=True, exist_ok=True)

# ---- estilo ----
fams = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Liberation Sans" if "Liberation Sans" in fams else "DejaVu Sans"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e4df"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"           # categóricos 1-3
SEQ = ["#f4f8fd", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
CMAP = LinearSegmentedColormap.from_list("blue_seq", SEQ)
POSC = {"verbo": S1, "sustantivo": S2, "adjetivo": S3}
# D-055: in Figure 1 (manuscript Fig. 5) the category strip uses greys, so blue/orange keep meaning language
POSG = {"verbo": "#2f2e2b", "sustantivo": "#8a8984", "adjetivo": "#d3d1cb"}
POSN = {"verbo": "Verb", "sustantivo": "Noun", "adjetivo": "Adjective"}
plt.rcParams.update({
    "font.family": FONT, "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
    "figure.dpi": 150, "pdf.fonttype": 42, "legend.frameon": False})
MM = 1 / 25.4


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)


def panel(ax, letter, x=-0.14):
    ax.text(x, 1.06, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")


def save(fig, name):
    fig.savefig(F / f"{name}.png", bbox_inches="tight", facecolor="white")
    fig.savefig(F / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("→", name)


a1 = pd.read_csv(T / "rq4_a1.csv").iloc[0]
a2 = pd.read_csv(T / "rq4_a2.csv").iloc[0]
cur = pd.read_csv(T / "rq4_a2_cursos.csv")
a3 = pd.read_csv(T / "rq4_a3.csv")
sens = pd.read_csv(T / "rq4_sens.csv", keep_default_na=False)
boot = pd.read_csv(P / "rq4_boot_cursos.csv")
nul2 = pd.read_csv(T / "rq4_a2_nula.csv").T_nula.values
nul1 = pd.read_csv(P / "rq4_mantel_nula.csv").rsa_nula.values
M = np.load(P / "rq4_matrices.npz", allow_pickle=True)
al = pd.read_csv(P / "rq4_alineacion_espacios.csv")
con = pd.read_csv(T / "rq4_a3_conceptos.csv")
r1 = pd.read_csv(T / "rq4_revision_a2_r1.csv").iloc[0]
rp = pd.read_csv(T / "rq4_revision_a2_sinpersona.csv").iloc[0]
md = pd.read_csv(T / "redes_rq4_spacy_md.csv")

# ================= Figure 1: shared organization =================
es, en = M["es"].copy(), M["en"].copy()
C = es.shape[0]
iu = np.triu_indices(C, 1)


def pct(m):
    out = np.full_like(m, np.nan)
    v = m[iu]
    r = (rankdata(v) - 0.5) / len(v)
    out[iu] = r
    out[(iu[1], iu[0])] = r
    return out


pe, pn = pct(es), pct(en)
dist = 1 - es.copy()
np.fill_diagonal(dist, 0)
order = leaves_list(linkage(squareform(np.clip((dist + dist.T) / 2, 0, None), checks=False), "average"))
pos = M["pos"][order]
fig = plt.figure(figsize=(175 * MM, 78 * MM))
boxes = [[0.035, 0.24, 0.27, 0.62], [0.335, 0.24, 0.27, 0.62]]
for k, (mat, title) in enumerate(((pe, "Spanish (L1) responses"), (pn, "English (L2) responses"))):
    ax = fig.add_axes(boxes[k])
    im = ax.imshow(mat[np.ix_(order, order)], cmap=CMAP, vmin=0, vmax=1, interpolation="nearest")
    ax.set_title(title, color=INK, pad=12)
    ax.set_xticks([]); ax.set_yticks([])
    for sp_ in ax.spines.values():
        sp_.set_visible(False)
    for q, p_ in enumerate(pos):  # franja de categoría gramatical del estímulo
        ax.add_patch(plt.Rectangle((q - 0.5, -3.2), 1, 2.2, color=POSG[p_], clip_on=False, lw=0))
        ax.add_patch(plt.Rectangle((-3.2, q - 0.5), 2.2, 1, color=POSG[p_], clip_on=False, lw=0))
    ax.set_xlim(-3.4, C - 0.5); ax.set_ylim(C - 0.5, -3.4)
    panel(ax, "AB"[k], x=-0.04)
cax = fig.add_axes([0.06, 0.12, 0.22, 0.03])
cb = fig.colorbar(im, cax=cax, orientation="horizontal")
cb.set_label("Concept-pair similarity (percentile within matrix)", color=INK2, fontsize=7)
cb.outline.set_visible(False)
handles = [plt.Rectangle((0, 0), 1, 1, color=POSG[k]) for k in POSG]
fig.legend(handles, [POSN[k] for k in POSG], loc="center left", ncol=3, bbox_to_anchor=(0.33, 0.135),
           title="Cue category", title_fontsize=7, handlelength=1.2, columnspacing=1.2)
ax = fig.add_axes([0.725, 0.24, 0.255, 0.62])
hb = ax.hexbin(pe[iu], pn[iu], gridsize=20, cmap=CMAP, mincnt=1, linewidths=0.2, edgecolors="white")
ax.set_xlabel("Similarity in Spanish (percentile)")
ax.set_ylabel("Similarity in English (percentile)")
ax.set_title(f"{len(iu[0]):,} concept pairs", color=INK, pad=12)
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
apa = lambda v: f"{v:.2f}".replace("0.", ".", 1)  # noqa: E731  (D-055: APA, no leading zero)
pm = "< .001" if a1.p_mantel_restringido < 0.001 else "= " + f"{a1.p_mantel_restringido:.3f}"[1:]
ax.text(0.04, 0.96, f"RSA = {apa(a1.rsa)}\n95% CI [{apa(a1.ic_inf)}, {apa(a1.ic_sup)}]\nrestricted Mantel $p$ {pm}",
        transform=ax.transAxes, va="top", fontsize=6.8, color=INK,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))
panel(ax, "C", x=-0.3)
hcax = fig.add_axes([0.995, 0.24, 0.011, 0.62])  # D-055: density scale for the hexagons
hcb = fig.colorbar(hb, cax=hcax, orientation="vertical")
hcb.set_label("Concept pairs per hexagon", color=INK2, fontsize=7)
hcb.outline.set_visible(False)
save(fig, "fig1_rq4_shared_organization")

# ================= Figure 2: grade =================
fig = plt.figure(figsize=(175 * MM, 118 * MM))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 0.9], hspace=0.62, wspace=0.32)
ax = fig.add_subplot(gs[0, 0])
g = np.array([4, 5, 6])
lo = [boot[f"rsa_{k}"].quantile(.025) for k in g]
hi = [boot[f"rsa_{k}"].quantile(.975) for k in g]
ax.vlines(g, lo, hi, color=S1, lw=1.6, zorder=3)
ax.plot(g, cur.rsa_igualada, "-o", color=S1, lw=2, ms=5.5, zorder=4, label="Equalized responses (95% bootstrap CI)")
ax.plot(g, cur.rsa_bruta, "--o", color=MUTED, mfc="white", lw=1.2, ms=5, zorder=3, label="Raw (more English responses in higher grades)")
ax.set_xticks(g, ["4th", "5th", "6th"]); ax.set_xlim(3.7, 6.3)
ax.set_ylabel("RSA, Spanish ~ English"); ax.set_xlabel("Grade")
ax.set_ylim(0, 0.75); grid(ax); ax.legend(loc="upper left", fontsize=6.5)
panel(ax, "A", x=-0.2)
ax = fig.add_subplot(gs[0, 1])
ax.hist(nul2, bins=40, color="#9ec5f4", edgecolor="white", lw=0.4, zorder=2)
ax.axvline(a2.T_6menos4, color=S2, lw=2, zorder=3)
ax.set_xlim(-0.26, 0.42)
ax.text(a2.T_6menos4 + 0.015, ax.get_ylim()[1] * 0.95, f"observed\nT = {a2.T_6menos4:.2f}\np = {a2.p_permutacion_bilateral:.3f}",
        color=INK, fontsize=7, va="top")
ax.set_xlabel("T = RSA(6th) − RSA(4th) with grades permuted"); ax.set_ylabel("Permutations (1000)")
grid(ax); panel(ax, "B", x=-0.2)
ax = fig.add_subplot(gs[1, :])
sw = sens.set_index(["sensibilidad", "analisis"])
rows = [("Main analysis (spaCy lg)", a2.T_6menos4, a2.ic_boot_inf, a2.ic_boot_sup, f"permutation p = {a2.p_permutacion_bilateral:.3f}; bootstrap CI", S1),
        ("Good-equivalence pairs only", *sw.loc[("S3_solo_buenas", "A2 (6º−4º)"), ["estimacion", "ic_inf", "ic_sup"]].astype(float), "jackknife CI", INK2),
        ("SWOW space", *sw.loc[("S1_swow", "A2 (6º−4º)"), ["estimacion", "ic_inf", "ic_sup"]].astype(float), "jackknife CI", INK2),
        ("First responses only (post hoc)", r1.T_6menos4, np.nan, np.nan, f"permutation p = {r1.p_permutacion:.2f}", INK2),
        ("Without generic 'person' responses (post hoc)", rp.T_6menos4, np.nan, np.nan, f"permutation p = {rp.p_permutacion:.2f}", INK2)]
for k, (lab, est, l, h, note, col) in enumerate(rows):
    y = len(rows) - 1 - k
    if not np.isnan(l):
        ax.hlines(y, l, h, color=col, lw=1.6)
    ax.plot(est, y, "o", color=col, ms=5.5, mfc=col if k == 0 else "white", mew=1.4)
    ax.text(0.47, y, note, fontsize=6.8, color=INK2, va="center")
ax.axvline(0, color=MUTED, lw=0.8)
ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1])
ax.set_xlim(-0.15, 0.85); ax.set_xticks([-0.1, 0, 0.1, 0.2, 0.3, 0.4])
ax.set_xlabel("T = RSA(6th) − RSA(4th)")
grid(ax, "x"); panel(ax, "C", x=-0.34)
save(fig, "fig2_rq4_grade")

# ================= Figure 3: concept alignment =================
fig = plt.figure(figsize=(175 * MM, 80 * MM))
gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1], wspace=0.75)
ax = fig.add_subplot(gs[0, 0])
c = con.copy()
c["concrecion"] = c.concept_id.map(al.set_index("concept_id").concrecion)
for p_, col in POSC.items():
    s_ = c[c.categoria == p_]
    ax.scatter(s_.concrecion, s_.alineacion, s=10 + 5 * np.sqrt(s_.n_resp_en), color=col, edgecolor="white", lw=0.6,
               zorder=3, label=POSN[p_], alpha=0.95)
b, a = np.polyfit(c.concrecion, c.alineacion, 1)
xs = np.linspace(c.concrecion.min(), c.concrecion.max(), 50)
ax.plot(xs, a + b * xs, color=MUTED, lw=1.2, zorder=2)
ok = c[c.n_resp_en >= 5].sort_values("alineacion")
lab_rows = pd.concat([ok.head(5), ok.tail(5)])
fig.canvas.draw()
tr = ax.transData
placed = []
for _, r in lab_rows.sort_values("alineacion").iterrows():
    x0, y0 = tr.transform((r.concrecion, r.alineacion))
    tx, ty = x0 + 9, y0 + 14
    for (px, py) in placed:   # empuja hacia arriba si choca con una etiqueta ya colocada (unidades de píxel)
        if abs(tx - px) < 75 and abs(ty - py) < 16:
            ty = py + 16
    placed.append((tx, ty))
    xd, yd = tr.inverted().transform((tx, ty))
    manual = {"cool": (18, -14), "full": (-26, 24), "hard": (6, 34), "day": (16, 16), "steel": (8, 12)}  # grupo apiñado
    w = r.cue_en.lower()
    if w in manual:
        ax.annotate(w, (r.concrecion, r.alineacion), xytext=manual[w], textcoords="offset points", fontsize=6.5,
                    color=INK2, va="center", ha="right" if manual[w][0] < 0 else "left",
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5, shrinkA=0, shrinkB=2))
        continue
    ax.annotate(w, (r.concrecion, r.alineacion), xytext=(xd, yd), textcoords="data", fontsize=6.5,
                color=INK2, va="center", arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5, shrinkA=0, shrinkB=2))
ax.set_xlabel("Concreteness (1 = abstract, 5 = concrete)")
ax.set_ylabel("Cross-language alignment of the concept")
ax.set_xlim(1.4, 5.4); ax.set_ylim(0.12, 0.77)
grid(ax); ax.legend(loc="lower left", title="Cue category", title_fontsize=7)
panel(ax, "A", x=-0.17)
ax = fig.add_subplot(gs[0, 1])
lab = {"orto_sim": "Orthographic similarity (cognate)", "concrecion": "Concreteness",
       "equiv_dudosa": "Doubtful equivalence", "pos_sustantivo": "Noun (vs verb)", "pos_adjetivo": "Adjective (vs verb)",
       "log_n_en": "log English responses", "log_n_es": "log Spanish responses"}
q = a3.drop_duplicates("coeficiente").set_index("coeficiente").loc[list(lab)]
for k, (name, r) in enumerate(q.iterrows()):
    y = len(q) - 1 - k
    col = S1 if name == "concrecion" else (INK2 if r.termino != "covariable" else MUTED)
    ax.hlines(y, r.ic_inf, r.ic_sup, color=col, lw=1.6)
    ax.plot(r.b, y, "o", color=col, ms=5.5, mfc=col if name == "concrecion" else "white", mew=1.4)
    if pd.notna(r.p_holm) and name != "pos_adjetivo":
        txt = f"Holm p = {r.p_holm:.3f}" if r.p_holm >= .001 else "Holm p < .001"
        if name == "pos_sustantivo":
            txt += " (category, 2 df)"
        ax.text(0.13, y, txt, fontsize=6.3, color=INK2, va="center")
ax.axvline(0, color=MUTED, lw=0.8)
ax.set_yticks(range(len(q)), [lab[n] for n in q.index][::-1])
ax.set_xlim(-0.2, 0.2); ax.set_xticks([-0.2, -0.1, 0, 0.1])
ax.set_xlabel("Coefficient (95% CI, HC3)")
grid(ax, "x"); panel(ax, "B", x=-1.1)
save(fig, "fig3_rq4_concept_alignment")

# ================= Figure S1: robustness across spaces =================
fig, axs = plt.subplots(1, 2, figsize=(150 * MM, 58 * MM), gridspec_kw=dict(wspace=0.45))
ax = axs[0]
mdt = md[md.curso == "todos"].iloc[0] if (md.curso == "todos").any() else md.iloc[0]
swa = sw.loc[("S1_swow", "A1")]
spaces = [("spaCy lg (main)", a1.rsa, a1.ic_inf, a1.ic_sup, S1), ("spaCy md", mdt.rsa, mdt.ic_inf, mdt.ic_sup, S2),
          ("SWOW (adult associations)", float(swa.estimacion), float(swa.ic_inf), float(swa.ic_sup), S3)]
for k, (lab_, e, l, h, col) in enumerate(spaces):
    y = 2 - k
    ax.hlines(y, l, h, color=col, lw=1.8); ax.plot(e, y, "o", color=col, ms=6)
    ax.text(h + 0.02, y, f"{e:.2f}", fontsize=7, va="center", color=INK2)
ax.set_yticks([2, 1, 0], [s[0] for s in spaces]); ax.set_xlim(0, 0.8)
ax.set_xlabel("RSA, Spanish ~ English (95% CI, jackknife)"); grid(ax, "x"); panel(ax, "A", x=-0.75)
ax = axs[1]
swg = [float(x) for x in sw.loc[("S1_swow", "A2 (6º−4º)"), "detalle"].split("= ")[1].split("/")]
mdg = md[md.curso.astype(str).isin(["4", "5", "6"])].rsa_igualada.values
for vals, col, lab_ in ((cur.rsa_igualada.values, S1, "spaCy lg"), (mdg, S2, "spaCy md"), (swg, S3, "SWOW")):
    ax.plot(g, vals, "-o", color=col, lw=2, ms=5, label=lab_)
ax.set_xticks(g, ["4th", "5th", "6th"]); ax.set_xlim(3.7, 6.3); ax.set_ylim(0, 0.45)
ax.set_xlabel("Grade"); ax.set_ylabel("RSA with equalized responses"); grid(ax); ax.legend(loc="lower right")
panel(ax, "B", x=-0.25)
save(fig, "figS1_rq4_robustness_spaces")

# ================= Figure S2: null distribution A1 =================
fig, ax = plt.subplots(figsize=(85 * MM, 55 * MM))
ax.hist(nul1, bins=50, color="#9ec5f4", edgecolor="white", lw=0.4, zorder=2)
ax.axvline(a1.rsa, color=S2, lw=2)
ax.text(a1.rsa - 0.01, ax.get_ylim()[1] * 0.9, f"observed\nRSA = {a1.rsa:.2f}", ha="right", fontsize=7, va="top")
ax.set_xlabel("RSA under restricted permutation\n(concept labels shuffled within list × category)")
ax.set_ylabel("Permutations (5000)"); grid(ax)
save(fig, "figS2_rq4_mantel_null")

# ================= Figure S3: concept alignment robustness =================
fig, axs = plt.subplots(1, 2, figsize=(150 * MM, 62 * MM), gridspec_kw=dict(wspace=0.4))
ax = axs[0]
ax.scatter(al.alineacion, al.alineacion_swow, s=14, color=S1, edgecolor="white", lw=0.5, zorder=3)
rho = spearmanr(al.alineacion, al.alineacion_swow, nan_policy="omit")[0]
ax.text(0.03, 0.97, f"Spearman ρ = {rho:.2f}", transform=ax.transAxes, va="top", fontsize=7)
ax.set_xlabel("Concept alignment, spaCy lg"); ax.set_ylabel("Concept alignment, SWOW"); grid(ax, "both")
panel(ax, "A", x=-0.22)
ax = axs[1]
ax.scatter(al.n_resp_en, al.alineacion, s=14, color=S1, edgecolor="white", lw=0.5, zorder=3)
ax.set_xscale("log"); ax.axvline(5, color=MUTED, lw=0.8, ls="--")
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator  # noqa: E402
ax.xaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 20, 50])); ax.xaxis.set_major_formatter(FixedFormatter(["1", "2", "5", "10", "20", "50"]))
ax.xaxis.set_minor_locator(NullLocator())
ax.text(5.4, 0.225, "5 responses", fontsize=6.5, color=INK2)
rho2 = spearmanr(al.n_resp_en, al.alineacion)[0]
ax.text(0.03, 0.97, f"Spearman ρ = {rho2:.2f}", transform=ax.transAxes, va="top", fontsize=7)
ax.set_xlabel("English responses (log scale)"); ax.set_ylabel("Concept alignment, spaCy lg")
grid(ax, "both"); panel(ax, "B", x=-0.22)
save(fig, "figS3_rq4_alignment_robustness")
