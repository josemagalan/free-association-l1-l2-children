"""11b_rq1_paper_figuras · figuras del artículo (Fig. 1-4) y del suplementario (Fig. S1-S3) de RQ1.
v2 (2026-11-18): Figura 4, normas de edad de adquisición (PH7, D-045; PH7b, D-046).
Borrador para la discusión entre autores (preliminar). Inglés. PNG 300 ppp + PDF en results/figures/.
Mismo estilo que 09b (RQ4): categórica azul/naranja/aqua validada, rejilla recesiva, marcas finas.
Uso (desde la raíz del repositorio): python analysis/rq1/11b_rq1_paper_figuras.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.transforms import blended_transform_factory as btf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
T, D, F = ROOT / "results/tables", ROOT / "data/processed/rq1", ROOT / "results/figures"
F.mkdir(parents=True, exist_ok=True)

fams = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Liberation Sans" if "Liberation Sans" in fams else "DejaVu Sans"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e4df"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"
EN, ES = S1, S2
plt.rcParams.update({
    "font.family": FONT, "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
    "figure.dpi": 150, "pdf.fonttype": 42, "legend.frameon": False})
MM = 1 / 25.4
rng = np.random.default_rng(20261106)

FOCAL = ["curso_c", "aoa_z", "conc_z", "freq_z", "cognado_num"]
LAB = {"curso_c": "Grade (+1)", "aoa_z": "Age of acquisition, ES (+1 SD)", "conc_z": "Concreteness (+1 SD)",
       "freq_z": "Word frequency (+1 SD)", "cognado_num": "Cognate (yes vs no)"}


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)


def panel(ax, letter, x=-0.14):
    ax.text(x, 1.06, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")


def save(fig, name):
    fig.savefig(F / f"{name}.png", bbox_inches="tight", facecolor="white")
    fig.savefig(F / f"{name}.pdf", bbox_inches="tight", facecolor="white", metadata={"CreationDate": None})
    plt.close(fig)
    print("→", name)


def logx(ax, ticks=(0.1, 0.25, 0.5, 1, 2, 4, 10, 25, 50)):
    ax.set_xscale("log")
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g}" for t in ticks])
    ax.minorticks_off()
    ax.axvline(1, color=MUTED, lw=0.8, zorder=1)
    grid(ax, "x")


def pv(p):
    return "p < .001" if p < 0.001 else f"p = {p:.3f}".replace("0.", ".", 1)


obs = pd.read_csv(D / "rq1_obs.csv")
it = pd.read_csv(D / "rq1_items.csv")
imp = pd.read_csv(D / "rq1_aoa_imp.csv")
a1 = pd.read_csv(T / "rq1_a1.csv")
a2 = pd.read_csv(T / "rq1_a2.csv")
sens = pd.read_csv(T / "rq1_sens.csv")
ph = pd.read_csv(T / "rq1_posthoc.csv")
e1 = pd.read_csv(T / "rq1_e1.csv")
e2 = pd.read_csv(T / "rq1_e2.csv")
ph5 = pd.read_csv(T / "rq1_ph5_frecuencia_por_curso.csv")

# ---------------- Figura 1: acceso y segunda respuesta por curso y lengua ----------------
ch = obs.groupby(["child_id", "grade", "lang"]).agg(acc=("acceso", "mean")).reset_index()
dep = obs[obs.acceso == 1].groupby(["child_id", "grade", "lang"]).agg(dep=("prof", "mean")).reset_index()
ch = ch.merge(dep, on=["child_id", "grade", "lang"], how="left")
fig, axs = plt.subplots(1, 2, figsize=(170 * MM, 66 * MM), gridspec_kw={"wspace": 0.32})
for ax, var, ttl, letter in [(axs[0], "acc", "Access (at least one response)", "A"),
                             (axs[1], "dep", "Second response, given access", "B")]:
    for k, (lang, col, mk, dx) in enumerate([("en", EN, "o", -0.17), ("es", ES, "^", 0.17)]):
        for g in (4, 5, 6):
            x = ch[(ch.lang == lang) & (ch.grade == g)][var].dropna()
            xs = g + dx + rng.uniform(-0.07, 0.07, len(x))
            ax.scatter(xs, x, s=7, color=col, alpha=0.35, lw=0, marker=mk, zorder=2)
            m, se = x.mean(), x.std() / np.sqrt(len(x))
            ax.errorbar(g + dx, m, yerr=1.96 * se, color=col, lw=1.6, capsize=0, zorder=3)
            ax.scatter(g + dx, m, s=34, color=col, marker=mk, edgecolor="white", lw=0.8, zorder=4)
        # D-055: no lines between grades (three classes, cross-sectional: not growth)
    ax.set_xticks([4, 5, 6]); ax.set_xticklabels(["4", "5", "6"]); ax.set_xlim(3.5, 6.5)
    ax.set_ylim(-0.02, 1.04); ax.set_ylabel("Proportion of cues (per child)"); ax.set_xlabel("Grade")
    ax.set_title(ttl, loc="left"); grid(ax); panel(ax, letter)
axs[0].legend(handles=[Line2D([], [], color=EN, marker="o", ls="", label="English (L2)"),
                       Line2D([], [], color=ES, marker="^", ls="", label="Spanish (L1)")], loc="lower right")
save(fig, "fig1_rq1_access_by_grade")

# ---------------- Figura 2: OR por lengua (A2) ----------------
ai = a2[a2.analisis == "A2_acceso_conjunto_imp"].set_index("termino")
fig, ax = plt.subplots(figsize=(150 * MM, 70 * MM))
y = np.arange(len(FOCAL))[::-1]
for j, k in enumerate(FOCAL):
    for lang, col, mk, dy in [("en", EN, "o", 0.15), ("es", ES, "^", -0.15)]:
        r = ai.loc[f"lengua{lang}:{k}"]
        lo, hi = max(r.or_inf, 0.08), min(r.or_sup, 70)
        ax.plot([lo, hi], [y[j] + dy] * 2, color=col, lw=1.6, solid_capstyle="round", zorder=2)
        ax.scatter(r["or"], y[j] + dy, s=30, color=col, marker=mk, edgecolor="white", lw=0.7, zorder=3)
    d = ai.loc[f"dif_EN-ES:{k}"]
    lab = f"EN/ES ratio {d['or']:.2f}, {pv(d['p'])}" + (" (H3)" if k in ("curso_c", "cognado_num") else "")
    ax.text(1.02, y[j], lab, transform=btf(ax.transAxes, ax.transData), fontsize=6.5, color=INK2, va="center")
logx(ax, (0.1, 0.25, 0.5, 1, 2, 4, 10, 25, 50))
ax.set_xlim(0.08, 70); ax.set_yticks(y); ax.set_yticklabels([LAB[k] for k in FOCAL]); ax.set_ylim(-0.6, len(FOCAL) - 0.4)
ax.set_xlabel("Odds ratio of access (log scale; 95% CI)")
ax.legend(handles=[Line2D([], [], color=EN, marker="o", lw=1.4, label="English (L2)"),
                   Line2D([], [], color=ES, marker="^", lw=1.4, label="Spanish (L1)")], loc="upper left", bbox_to_anchor=(0, 1.12), ncol=2)
save(fig, "fig2_rq1_language_contrast")

# ---------------- Figura 3: edad de adquisición, cognados y supresión ----------------
fig, axs = plt.subplots(1, 2, figsize=(180 * MM, 78 * MM), gridspec_kw={"width_ratios": [1.0, 0.85], "wspace": 1.05})
ax = axs[0]
im_mean = imp.groupby("concept_id").aoa.mean()
it["aoa_plot"] = it.es_edad_adquisicion.fillna(it.concept_id.map(im_mean))
it["imputed"] = it.es_edad_adquisicion.isna()
CC = {"no": "#b9b8b2", "parcial": S3, "cognado": S2}
CN = {"no": "Non-cognate", "parcial": "Partial cognate", "cognado": "Cognate"}
for c in ["no", "parcial", "cognado"]:
    s = it[it.cognado == c]
    for impd in (False, True):
        q = s[s.imputed == impd]
        ax.scatter(q.aoa_plot, q.tasa_en, s=22 if c != "no" else 16, zorder=3 if c != "no" else 2,
                   facecolor="white" if impd else CC[c], edgecolor=CC[c] if impd else "white", lw=0.9 if impd else 0.5)
lab_items = {"Verb": (8, 6), "Class": (8, -9), "Simple": (8, 4), "Kind": (8, 9), "Power": (8, -11), "Nice": (-26, 6),
             "Clay": (6, 2), "Pod": (6, 4), "Drink": (6, 2), "Decide": (6, -8)}
for _, r in it[it.cue_en.isin(lab_items)].iterrows():
    dx, dy = lab_items[r.cue_en]
    ax.annotate(r.cue_en.lower(), (r.aoa_plot, r.tasa_en), xytext=(dx, dy), textcoords="offset points", fontsize=6.5, color=INK2,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5, shrinkA=0, shrinkB=2))
ax.set_xlabel("Age of acquisition of the Spanish cue\n(1–11 scale; Alonso et al., 2015)")
ax.set_ylabel("Proportion of children with access in English")
ax.set_ylim(-0.02, 1.02); grid(ax); panel(ax, "A", -0.16)
hs = [Line2D([], [], ls="", marker="o", markersize=5, markerfacecolor=CC[c], markeredgecolor="white", label=CN[c]) for c in ["cognado", "parcial", "no"]]
hs.append(Line2D([], [], ls="", marker="o", markersize=5, markerfacecolor="white", markeredgecolor=MUTED, label="Imputed age (mean of 20)"))
ax.legend(handles=hs, loc="lower left", fontsize=6.5)
ax = axs[1]
SPEC = [("A1 (main)", a1, "A1_acceso_EN_imp", "cognado_num", "SAP"),
        ("S1 complete cases", a1, "A1_acceso_EN_S1_completos", "cognado_num", "SAP"),
        ("S2 binary cognate", sens, "S2_cognado_binario", "cog_bin", "SAP"),
        ("S7 good equivalence only", sens, "S7_solo_buena", "cognado_num", "SAP"),
        ("PH1a grade only", ph, "PH1a_cognado_solo_curso", "cognado_num", "PH"),
        ("PH1b grade + age of acquisition", ph, "PH1b_cognado_mas_edad_adq", "cognado_num", "PH"),
        ("PH2 without verb, class, simple", ph, "PH2_sin_verb_class_simple", "cognado_num", "PH"),
        ("PH3 + English age of acquisition", ph, "PH3_mas_edad_adq_glasgow_completos", "cognado_num", "PH"),
        ("PH4 [NAME] = no response", ph, "PH4_nombre_sin_respuesta", "cognado_num", "PH")]
yy = np.arange(len(SPEC))[::-1]
for j, (lab, df, key, term, kind) in enumerate(SPEC):
    r = df[(df.analisis == key) & (df.termino == term)].iloc[0]
    col = S2 if kind == "SAP" else INK2
    ax.plot([r.or_inf, min(r.or_sup, 110)], [yy[j]] * 2, color=col, lw=1.5, solid_capstyle="round", zorder=2)
    ax.scatter(r["or"], yy[j], s=28, zorder=3, facecolor=col if kind == "SAP" else "white", edgecolor=col, lw=1.1)
logx(ax, (0.5, 1, 2, 4, 10, 25, 100))
ax.set_xlim(0.4, 120); ax.set_yticks(yy); ax.set_yticklabels([s[0] for s in SPEC], fontsize=6.8)
ax.set_xlabel("Odds ratio for cognates\n(English access; log scale; 95% CI)"); panel(ax, "B", -0.95)
ax.legend(handles=[Line2D([], [], ls="", marker="o", markerfacecolor=S2, markeredgecolor=S2, label="Pre-specified (SAP)"),
                   Line2D([], [], ls="", marker="o", markerfacecolor="white", markeredgecolor=INK2, label="Post hoc (review)")],
          loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2, fontsize=6.5)
save(fig, "fig3_rq1_aoa_cognates")

# ---------------- Figura 4: normas de edad de adquisición (PH7, PH7b; post hoc) ----------------
p7 = pd.read_csv(T / "rq1_ph7_aoa_en.csv")
p7b = pd.read_csv(T / "rq1_ph7b_aoa_l2.csv")
p7bc = pd.read_csv(T / "rq1_ph7b_aoa_l2_comparacion.csv").set_index("norma")
NAT_ES, NAT_EN, L2C = S2, S1, S3
ROWS = [("Spanish", a1, "A1_acceso_EN_imp", NAT_ES, "o", None),
        ("English, US (Kuperman)", p7, "PH7_K1_kuperman_95", NAT_EN, "s", None),
        ("English, UK (Glasgow)", p7, "PH7_G1_glasgow_imputada_95", NAT_EN, "D", None),
        ("Spanish", p7b, "PH7b_L2_comunes45_ES", NAT_ES, "o", "ES"),
        ("English, US (Kuperman)", p7b, "PH7b_L2_comunes45_Kuperman", NAT_EN, "s", "Kuperman"),
        ("English, UK (Glasgow)", p7b, "PH7b_L2_comunes45_Glasgow", NAT_EN, "D", "Glasgow"),
        ("English as L2 (Spanish learners)", p7b, "PH7b_L2_comunes45_L2_RC2022", L2C, "^", "L2_RC2022")]
yy = np.array([7.6, 6.6, 5.6, 3.0, 2.0, 1.0, 0.0])
fig, axs = plt.subplots(1, 2, figsize=(178 * MM, 72 * MM), sharey=True, gridspec_kw={"wspace": 0.08})
for ax, term, ttl, ticks, xl in [(axs[0], "aoa_z", "Age of acquisition (+1 SD)", (0.1, 0.2, 0.5, 1), (0.08, 1.4)),
                                 (axs[1], "cognado_num", "Cognate (yes vs no)", (0.1, 0.25, 1, 4, 25), (0.08, 60))]:
    for j, (lab, df, key, col, mk, ck) in enumerate(ROWS):
        r = df[(df.analisis == key) & (df.termino == term)].iloc[0]
        ax.plot([max(r.or_inf, xl[0]), min(r.or_sup, xl[1])], [yy[j]] * 2, color=col, lw=1.6, solid_capstyle="round", zorder=2)
        ax.scatter(r["or"], yy[j], s=30, marker=mk, color=col, edgecolor="white", lw=0.7, zorder=3)
    logx(ax, ticks); ax.set_xlim(*xl); ax.set_title(ttl, loc="left")
    ax.axhline(4.3, color=GRID, lw=0.8)
axs[0].set_yticks(yy); axs[0].set_yticklabels([r[0] for r in ROWS], fontsize=6.8)
axs[0].set_ylim(-0.7, 8.9)
for ax in axs:
    ax.tick_params(axis="y", length=0)
tr = btf(axs[0].transAxes, axs[0].transData)
axs[0].text(-0.62, 8.35, "All 95 cues", transform=tr, fontsize=7, fontweight="bold", va="center")
axs[0].text(-0.62, 3.75, "45 cues with all four norms", transform=tr, fontsize=7, fontweight="bold", va="center")
for j, (lab, df, key, col, mk, ck) in enumerate(ROWS):
    if ck is not None:
        d = p7bc.loc[ck, "delta_aic"]
        axs[1].text(1.03, yy[j], "ΔAIC 0 (best)" if d == 0 else f"ΔAIC +{d:.1f}", transform=btf(axs[1].transAxes, axs[1].transData),
                    fontsize=6.5, color=INK2, va="center")
panel(axs[0], "A", -0.62); panel(axs[1], "B", -0.08)
fig.supxlabel("Odds ratio of access in English (log scale; 95% CI)", fontsize=7.5, y=-0.03)
save(fig, "fig4_rq1_aoa_norms")

# ---------------- Figura S1: sensibilidad de los cinco predictores ----------------
SP = [("A1 main", a1, "A1_acceso_EN_imp"), ("S1 complete cases", a1, "A1_acceso_EN_S1_completos"),
      ("S2 binary cognate", sens, "S2_cognado_binario"), ("S3 orthographic sim.", sens, "S3_orto_sim"),
      ("S4 + familiarity", sens, "S4_mas_familiaridad"), ("S5 grade as factor", sens, "S5_curso_factor"),
      ("S6 per slot", sens, "S6_por_hueco"), ("S7 good equivalence", sens, "S7_solo_buena"),
      ("PH4 [NAME] = none", ph, "PH4_nombre_sin_respuesta")]
fig, axs = plt.subplots(1, 5, figsize=(178 * MM, 62 * MM), sharey=True, gridspec_kw={"wspace": 0.12})
yy = np.arange(len(SP))[::-1]
for ax, k in zip(axs, FOCAL):
    for j, (lab, df, key) in enumerate(SP):
        alt = {"cognado_num": ["cognado_num", "cog_bin", "orto_z"]}.get(k, [k])
        sub = df[(df.analisis == key) & (df.termino.isin(alt))]
        if not len(sub):
            continue
        r = sub.iloc[0]
        ph_ = r.p_holm if not pd.isna(r.p_holm) else r.p
        col = S1 if ph_ < 0.05 else MUTED
        ax.plot([r.or_inf, r.or_sup], [yy[j]] * 2, color=col, lw=1.4, solid_capstyle="round", zorder=2)
        ax.scatter(r["or"], yy[j], s=18, zorder=3, facecolor=col if ph_ < 0.05 else "white", edgecolor=col, lw=1)
    ax.set_xscale("log"); ax.minorticks_off(); ax.axvline(1, color=MUTED, lw=0.8); grid(ax, "x")
    ticks = {"curso_c": (2, 5, 10, 25), "aoa_z": (0.2, 0.5, 1), "conc_z": (0.5, 1, 2), "freq_z": (0.5, 1, 2, 4),
             "cognado_num": (1, 4, 25, 100)}[k]
    ax.set_xticks(ticks); ax.set_xticklabels([f"{t:g}" for t in ticks]); ax.set_title(LAB[k].replace(", ES", "\n(ES)").replace(" (+1 SD)", "\n(+1 SD)"), fontsize=7)
axs[0].set_yticks(yy); axs[0].set_yticklabels([s[0] for s in SP], fontsize=6.8)
fig.supxlabel("Odds ratio (log scale; 95% CI). Filled blue: Holm p < .05", fontsize=7, y=-0.04)
save(fig, "figS1_rq1_sensitivity")

# ---------------- Figura S2: frecuencia por curso (E1, PH5) ----------------
fig, axs = plt.subplots(1, 2, figsize=(160 * MM, 60 * MM), gridspec_kw={"wspace": 0.75, "width_ratios": [0.8, 1]})
ax = axs[0]
# D-055: no line between grades (three classes)
ax.scatter(ph5.curso, ph5.ame_pp, s=34, color=S1, edgecolor="white", lw=0.8, zorder=3)
for _, r in ph5.iterrows():
    ax.annotate(f"OR {r.or_por_de:.2f}", (r.curso, r.ame_pp), xytext=(8, -3) if r.curso == 4 else (0, 7), textcoords="offset points",
                ha="left" if r.curso == 4 else "center", fontsize=6.5, color=INK2)
ax.set_xticks([4, 5, 6]); ax.set_xticklabels(["4", "5", "6"]); ax.set_xlim(3.6, 6.4); ax.set_ylim(0, 10)
ax.set_ylabel("Effect of +1 SD frequency\n(percentage points of access)"); ax.set_xlabel("Grade"); grid(ax); panel(ax, "A", -0.3)
ax = axs[1]
il = {"aoa_z": "Grade × age of acquisition", "conc_z": "Grade × concreteness", "freq_z": "Grade × frequency", "cognado_num": "Grade × cognate"}
yy = np.arange(len(e1))[::-1]
for j, (_, r) in enumerate(e1.iterrows()):
    v = r.termino.split(":")[1]
    col = S1 if r.p_holm < 0.05 else MUTED
    ax.plot([r.ic_inf, r.ic_sup], [yy[j]] * 2, color=col, lw=1.5, solid_capstyle="round")
    ax.scatter(r.est, yy[j], s=26, facecolor=col if r.p_holm < 0.05 else "white", edgecolor=col, lw=1, zorder=3)
    ax.text(1.02, yy[j], f"Holm {pv(r.p_holm)}", transform=btf(ax.transAxes, ax.transData), fontsize=6.5, color=INK2, va="center")
ax.axvline(0, color=MUTED, lw=0.8); grid(ax, "x")
ax.set_yticks(yy); ax.set_yticklabels([il[t.split(':')[1]] for t in e1.termino]); ax.set_xlabel("Interaction coefficient (logit per grade; 95% CI)")
panel(ax, "B", -0.62)
save(fig, "figS2_rq1_frequency_by_grade")

# ---------------- Figura S3: ítems más y menos accesibles de lo predicho (E2) ----------------
e2s = e2.sort_values("blup")
fig, ax = plt.subplots(figsize=(105 * MM, 88 * MM))
yy = np.arange(len(e2s))
cols = [S1 if b > 0 else S2 for b in e2s.blup]
ax.hlines(yy, 0, e2s.blup, color=cols, lw=1.4)
ax.scatter(e2s.blup, yy, s=22, color=cols, edgecolor="white", lw=0.6, zorder=3)
ax.set_yticks(yy); ax.set_yticklabels([f"{e} ({s.lower()})" for e, s in zip(e2s.cue_en.str.lower(), e2s.cue_es)], fontsize=6.6)
ax.axvline(0, color=MUTED, lw=0.8); grid(ax, "x")
ax.set_xlabel("Item random intercept (logit; mean of 20 imputations)")
save(fig, "figS3_rq1_items")
