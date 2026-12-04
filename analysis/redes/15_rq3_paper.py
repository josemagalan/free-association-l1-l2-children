"""15_rq3_paper · material del artículo para RQ3 con ancla adulta (borrador para los autores; inglés).
Lee solo results/tables/rq3b_*.csv y rq3_ancla_*.csv (y, para los IC por conceptos de la figura 1A, los
datos privados por respuesta, de los que solo se publican medias). Escribe:
  results/paper/rq3_table1_main.csv, rq3_tableS1-S4_*.csv, rq3_numeros.json
  results/figures/fig1_rq3_anchor.{png,pdf}, figS1_rq3_edges.{png,pdf}
Paleta y estilo como 09b (RQ4) y 11b (RQ1)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
T, P, F = ROOT / "results/tables", ROOT / "results/paper", ROOT / "results/figures"
P.mkdir(parents=True, exist_ok=True)
F.mkdir(parents=True, exist_ok=True)
fams = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Liberation Sans" if "Liberation Sans" in fams else "DejaVu Sans"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e4df"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({
    "font.family": FONT, "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
    "figure.dpi": 150, "pdf.fonttype": 42, "legend.frameon": False})
MM = 1 / 25.4
LANG = {"en": "English (L2) responses", "es": "Spanish (L1) responses"}
GRP = {"ninos": "Children", "adultos": "Adults (held-out)"}


def r(x, k=2):
    return float(round(float(x), k))


a1 = pd.read_csv(T / "rq3b_a1.csv").set_index("termino")
a2 = pd.read_csv(T / "rq3b_a2.csv").set_index("termino")
a2c = pd.read_csv(T / "rq3b_a2_componentes.csv")
a3 = pd.read_csv(T / "rq3b_a3.csv")
pl = pd.read_csv(T / "rq3b_a3_placebo.csv")
cu = pd.read_csv(T / "rq3b_curso.csv").set_index("termino")
sens = pd.read_csv(T / "rq3b_sens.csv")
sa2 = pd.read_csv(T / "rq3b_sens_a2.csv")
cel = pd.read_csv(T / "rq3b_a1_celdas.csv")
prep = pd.read_csv(T / "rq3_ancla_preparacion.csv")
desc = pd.read_csv(T / "rq3_ancla_descriptivos.csv")
ceros = pd.read_csv(T / "rq3b_sens_ceros.csv").set_index("termino")
a3d = pd.read_csv(T / "rq3b_a3_descriptivos.csv")
items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
a3m = a3[a3.analisis.str.contains("principal")].iloc[0]

# ---------------- números del texto ----------------
N = {}
for k, t in (("a1", "lengua:grupo_c"), ("b1_ninos", "B1 ninos"), ("b1_adultos", "B1 adultos")):
    N[k] = r(a1.loc[t, "estimacion"]); N[k + "_inf"] = r(a1.loc[t, "ic_inf"]); N[k + "_sup"] = r(a1.loc[t, "ic_sup"])
N["a1_chisq"], N["a1_p"], N["a1_p_holm"] = r(a1.loc["lengua:grupo_c", "chisq"]), r(a1.loc["lengua:grupo_c", "p"], 3), r(a1.loc["lengua:grupo_c", "p_holm"], 3)
s11 = pd.read_csv(T / "rq3b_s11.csv")  # D-044: segunda partición del ancla
s_did = sens[(sens.termino == "lengua:grupo_c") & (sens.analisis != "A1-ancla")]
s_did = pd.concat([s_did, s11[(s11.termino == "lengua:grupo_c")].assign(analisis="S11 second split")], ignore_index=True)
s_logit = s_did[~s_did.analisis.str.startswith("S6")]
N["a1_sens_min"], N["a1_sens_max"] = r(s_logit.estimacion.min()), r(s_logit.estimacion.max())
N["a1_sens_pmin"] = r(s_did.p.min(), 3)
N["a1_sens_n"] = int(len(s_did))
g = lambda a, t: s11[(s11.analisis == a) & (s11.termino == t)].iloc[0]  # noqa: E731
for k, (a, t) in {"s11_a1": ("S11 A1-ancla", "lengua:grupo_c"), "s11_b1_ninos": ("S11 A1-ancla", "B1 ninos"),
                  "s11_b1_adultos": ("S11 A1-ancla", "B1 adultos"), "s11_a2": ("S11 A2-ancla", "red:lengua:grupo_c"),
                  "s11_a3": ("S11 A3-ancla por concepto (principal)", "DiD por concepto"),
                  "s11_a3_atip": ("S11 A3-ancla por concepto, solo respuestas que no son asociaciones adultas directas", "DiD por concepto")}.items():
    x = g(a, t)
    N[k], N[k + "_inf"], N[k + "_sup"] = r(x.estimacion), r(x.ic_inf), r(x.ic_sup)
    if not pd.isna(x.p):
        N[k + "_p"] = r(x.p, 3)
N["a2"], N["a2_inf"], N["a2_sup"] = r(a2.loc["red:lengua:grupo_c", "estimacion"]), r(a2.loc["red:lengua:grupo_c", "ic_inf"]), r(a2.loc["red:lengua:grupo_c", "ic_sup"])
N["a2_3"], N["a2_inf_3"], N["a2_sup_3"] = (r(a2.loc["red:lengua:grupo_c", k], 3) for k in ("estimacion", "ic_inf", "ic_sup"))  # D-055
N["a2_p"], N["a2_p_holm"] = r(a2.loc["red:lengua:grupo_c", "p"], 3), r(a2.loc["red:lengua:grupo_c", "p_holm"], 3)
for k, lab in (("a2_propia", "A2 red propia"), ("a2_otra", "A2 otra red")):
    x = a2c[a2c.analisis.str.startswith(lab)].iloc[0]
    N[k], N[k + "_inf"], N[k + "_sup"], N[k + "_p"] = r(x.estimacion), r(x.ic_inf), r(x.ic_sup), float(x.p)
N["a3"], N["a3_inf"], N["a3_sup"], N["a3_p"] = r(a3m.estimacion), r(a3m.ic_inf), r(a3m.ic_sup), r(a3m.p, 3)
N["a3_k"] = int(a3m.conceptos); N["a3_pos"] = a3m.nota
x = a3[a3.analisis.str.contains("no equivalentes")].iloc[0]
N["a3_eq"], N["a3_eq_p"], N["a3_eq_k"] = r(x.estimacion), r(x.p, 3), int(x.conceptos)
x = a3[a3.analisis.str.contains("no son asociaciones")].iloc[0]
N["a3_atip"], N["a3_atip_inf"], N["a3_atip_sup"], N["a3_atip_p"] = r(x.estimacion), r(x.ic_inf), r(x.ic_sup), r(x.p, 3)
pm = pl[pl.concept_id == "media"].iloc[0]
N["placebo_media"], N["placebo_p95"], N["placebo_p"] = r(pm.did_placebo_media), r(pm.did_placebo_p95), r(pm.p_concepto, 3)
N["curso"], N["curso_inf"], N["curso_sup"], N["curso_p"] = r(cu.loc["lengua:curso_c", "estimacion"]), r(cu.loc["lengua:curso_c", "ic_inf"]), r(cu.loc["lengua:curso_c", "ic_sup"]), r(cu.loc["lengua:curso_c", "p"], 3)
N["ceros_p"] = r(ceros.loc["red:lengua:grupo_c", "p"], 3)
for g in ("ninos", "adultos"):
    for l in ("en", "es"):
        c = cel[(cel.grupo == g) & (cel.lang == l)].iloc[0]
        N[f"v_{g}_{l}"] = r(c.ventaja_logit); N[f"ar_{g}_{l}"] = r(c.arista); N[f"aro_{g}_{l}"] = r(c.arista_otra)
        N[f"n_{g}_{l}"] = int(c.n); N[f"pp_{g}_{l}"] = r(c.pct_propia, 3); N[f"po_{g}_{l}"] = r(c.pct_otra, 3)
for l in ("en", "es"):
    p_ = prep[prep.lang == l].iloc[0]
    N[f"part_{l}"], N[f"part_ancla_{l}"] = int(p_.participantes), int(p_.participantes_ancla)
    N[f"tok_ancla_{l}"], N[f"pares_ancla_{l}"] = int(p_.tokens_ancla), int(p_.pares_unicos)
    N[f"rec_{l}"] = r(p_.cor_reconstruccion, 4)
    N[f"part_estimulo_{l}"] = float(p_.participantes_ancla_por_estimulo)
N["adultos_part"] = int(desc[desc.grupo == "adultos"].participantes.sum())
N["conceptos_a1"] = int(desc.conceptos.max())
N["conceptos_no_eq"] = int((items.equivalencia == "no_equivalente").sum())
tr = pd.read_csv(ROOT / "data/processed/redes/llm/traduccion_llm_v2.csv", keep_default_na=False)
N["trad_pares"], N["trad_revisadas"] = len(tr), int((tr.revision != "").sum())
N["trad_corregidas"], N["trad_fuera"] = int((tr.revision == "corregida").sum()), int((tr.fuera_rq3.astype(str) == "True").sum())
ta = pd.read_csv(ROOT / "data/private/ancla/traduccion_ancla.csv", keep_default_na=False)
N["trad_ancla_nuevas"] = int(ta.instrucciones.str.startswith("v2 (sin").sum())
N["trad_ancla_reutilizadas"] = int(ta.instrucciones.str.contains("niños").sum())
for g in ("ninos", "adultos"):
    for l in ("en", "es"):
        x = desc[(desc.grupo == g) & (desc.lang == l)].iloc[0]
        N[f"dudosas_{g}_{l}"], N[f"cero_{g}_{l}"], N[f"part_{g}_{l}"] = r(x.prop_revisar, 3), r(x.prop_cero, 3), int(x.participantes)
json.dump(N, open(P / "rq3_numeros.json", "w"), indent=1, ensure_ascii=False)

# tabla S5: descomposición de A2 por celdas (escala)
rows = []
lg = lambda q: np.log(q / (1 - q))
for g in ("adultos", "ninos"):
    for l in ("en", "es"):
        c = cel[(cel.grupo == g) & (cel.lang == l)].iloc[0]
        rows.append([GRP[g], LANG[l].split(" (")[0], int(c.n), f"{c.arista:.3f}", f"{c.arista_otra:.3f}",
                     f"{lg(c.arista_otra) - lg(c.arista):.2f}", f"{c.arista_otra / c.arista:.3f}"])
pd.DataFrame(rows, columns=["Group", "Response language", "Responses", "Own-network associate", "Other-network associate (translated)",
                            "Change (log-odds)", "Ratio other/own"]).to_csv(P / "rq3_tableS5_a2_cells.csv", index=False)

# ---------------- tablas ----------------
def fmt(e, lo, hi, d=2):
    # D-055: if a nonzero value rounds to zero, one more decimal (avoids "-0.00")
    if any(round(v, d) == 0 and v != 0 for v in (e, lo, hi)):
        d += 1
    return f"{e:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def fp(p):
    return "< .001" if p < 0.001 else f"{p:.3f}".lstrip("0")


t1 = [
    ["A1 (graded closeness)", "Language effect, children (other − own network)", fmt(N["b1_ninos"], N["b1_ninos_inf"], N["b1_ninos_sup"]), "", "logit"],
    ["", "Language effect, held-out adults", fmt(N["b1_adultos"], N["b1_adultos_inf"], N["b1_adultos_sup"]), "", "logit"],
    ["", "Difference (children − adults) in cross-network asymmetry", fmt(N["a1"], N["a1_inf"], N["a1_sup"]), f"{fp(N['a1_p'])} (Holm {fp(N['a1_p_holm'])})", "logit"],
    ["A2 (direct associates)", "Network × language × group", fmt(*a2.loc["red:lengua:grupo_c", ["estimacion", "ic_inf", "ic_sup"]]), f"{fp(N['a2_p'])} (Holm {fp(N['a2_p_holm'])})", "log-odds"],
    ["", "  own network only: language × group", fmt(N["a2_propia"], N["a2_propia_inf"], N["a2_propia_sup"]), fp(N["a2_propia_p"]), "log-odds"],
    ["", "  other network only: language × group", fmt(N["a2_otra"], N["a2_otra_inf"], N["a2_otra_sup"]), fp(N["a2_otra_p"]), "log-odds"],
    ["A3 (form route, exploratory)", f"Difference in differences per concept ({N['a3_k']} concepts)", fmt(N["a3"], N["a3_inf"], N["a3_sup"]), fp(N["a3_p"]), "logit"],
    ["", "  only responses that are not adult direct associates", fmt(N["a3_atip"], N["a3_atip_inf"], N["a3_atip_sup"]), fp(N["a3_atip_p"]), "logit"],
    ["Grade (children only)", "Language effect × grade", fmt(N["curso"], N["curso_inf"], N["curso_sup"]), fp(N["curso_p"]), "logit"],
]
pd.DataFrame(t1, columns=["Analysis", "Contrast", "Estimate [95% CI]", "p", "Scale"]).to_csv(P / "rq3_table1_main.csv", index=False)

LAB = {"S1": "Without translations matching a cue of the other language", "S2": "Without uncertain translations (both groups)",
       "S4": "Only good translation equivalents", "S5": "First response only", "S6": "Percentile difference (no logit)",
       "S7": "Without responses that are task cues", "S9": "Without pairs with zero cosine", "S10": "Without Peninsular-specific words",
       "S11": "Second random split of SWOW participants (other seed)"}
rows = [["Main analysis", fmt(*a1.loc["lengua:grupo_c", ["estimacion", "ic_inf", "ic_sup"]]), fp(N["a1_p"])]]
for _, x in s_did.iterrows():
    k = x.analisis.split()[0]
    rows.append([LAB.get(k, x.analisis), fmt(x.estimacion, x.ic_inf, x.ic_sup), fp(x.p)])
pd.DataFrame(rows, columns=["A1 sensitivity analysis", "Children − adults [95% CI]", "p"]).to_csv(P / "rq3_tableS1_a1_sensitivity.csv", index=False)
rows = [["Main analysis", fmt(*a2.loc["red:lengua:grupo_c", ["estimacion", "ic_inf", "ic_sup"]]), fp(N["a2_p"])]]
for _, x in sa2[sa2.termino == "red:lengua:grupo_c"].iterrows():
    rows.append([LAB.get(x.analisis, x.analisis), fmt(x.estimacion, x.ic_inf, x.ic_sup), fp(x.p)])
rows.append([LAB["S11"], fmt(N["s11_a2"], N["s11_a2_inf"], N["s11_a2_sup"]), fp(N["s11_a2_p"])])
pd.DataFrame(rows, columns=["A2 sensitivity analysis", "Network × language × group [95% CI]", "p"]).to_csv(P / "rq3_tableS2_a2_sensitivity.csv", index=False)
w = a3d.pivot_table(index=["concept_id", "vecino"], columns=["grupo", "lang"], values="pct_vecino").reset_index()
rows = []
for _, x in w.iterrows():
    cid = x[("concept_id", "")]
    pp_ = pl[pl.concept_id == cid]
    did = pp_.did_vecino.iloc[0] if len(pp_) else np.nan
    rows.append([f"{items.cue_en[cid]} → {x[('vecino', '')]}", {"buena": "good", "dudosa": "doubtful", "no_equivalente": "non-equivalent"}.get(items.equivalencia[cid], items.equivalencia[cid]),
                 f"{x[('ninos', 'en')]:.2f}", f"{x[('ninos', 'es')]:.2f}", f"{x[('adultos', 'en')]:.2f}",
                 "—" if pd.isna(x[("adultos", "es")]) else f"{x[('adultos', 'es')]:.2f}",
                 "—" if pd.isna(did) else f"{did:.2f}",
                 "—" if not len(pp_) else f"{pp_.did_placebo_p95.iloc[0]:.2f}"])
pd.DataFrame(rows, columns=["Cue → Spanish neighbour", "Equivalence", "Children EN", "Children ES", "Adults EN", "Adults ES",
                            "DiD (logit)", "Placebo 95th pct."]).to_csv(P / "rq3_tableS3_a3_concepts.csv", index=False)
rows = []
for l in ("en", "es"):
    rows.append(["SWOW-EN18" if l == "en" else "SWOW-RP22", N[f"part_{l}"], N[f"part_ancla_{l}"], N[f"part_estimulo_{l}"],
                 N[f"tok_ancla_{l}"], N[f"pares_ancla_{l}"], f"{N[f'rec_{l}']:.4f}"])
pd.DataFrame(rows, columns=["Network", "Participants", "Held-out (20%)", "Held-out per cue (median)", "Held-out responses (R1-R2)",
                            "Unique cue-response pairs", "Reconstruction r"]).to_csv(P / "rq3_tableS4_anchor.csv", index=False)

# ---------------- figura 1 ----------------
d = pd.read_csv(ROOT / "data/private/ancla/rq3_ancla_respuestas.csv", keep_default_na=False)
d = d[(d.equivalencia != "no_equivalente") & (d.ventaja_logit != "")]
d["ventaja_logit"] = d.ventaja_logit.astype(float)
rng = np.random.default_rng(20261117)


def boot_ci(sub):
    m = sub.groupby("concept_id").ventaja_logit.agg(["sum", "size"])
    s, n = m["sum"].values, m["size"].values
    idx = rng.integers(0, len(m), (2000, len(m)))
    reps = s[idx].sum(1) / n[idx].sum(1)
    return sub.ventaja_logit.mean(), *np.percentile(reps, [2.5, 97.5])


fig = plt.figure(figsize=(180 * MM, 66 * MM))
ax = fig.add_axes([0.06, 0.2, 0.25, 0.68])
for gi, g in enumerate(("adultos", "ninos")):
    for li, (l, col) in enumerate((("es", S2), ("en", S1))):
        m, lo, hi = boot_ci(d[(d.grupo == g) & (d.lang == l)])
        x = gi + (li - 0.5) * 0.28
        ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="o", color=col, ms=4.5, lw=1.1, capsize=0, zorder=3,
                    label=LANG[l] if gi == 0 else None)
ax.axhline(0, color=MUTED, lw=0.6)
ax.set_xticks([0, 1]); ax.set_xticklabels([GRP["adultos"], GRP["ninos"]])
ax.set_xlim(-0.6, 1.6)
ax.set_ylabel("Other − own network closeness (logit)")
ax.grid(axis="y", color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
ax.set_ylim(-0.92, 0.18)
ax.legend(loc="lower right", bbox_to_anchor=(1.02, 0.0))
ax.set_title("Cross-network difference", loc="left")
ax.text(-0.22, 1.04, "A", transform=ax.transAxes, fontsize=10, fontweight="bold")

ax = fig.add_axes([0.42, 0.2, 0.24, 0.68])
rows = [("Children", N["b1_ninos"], N["b1_ninos_inf"], N["b1_ninos_sup"], S1),
        ("Adults", N["b1_adultos"], N["b1_adultos_inf"], N["b1_adultos_sup"], MUTED),
        ("Children − adults", N["a1"], N["a1_inf"], N["a1_sup"], INK)]
for i, (lab, e, lo, hi, c) in enumerate(rows):
    ax.errorbar(e, -i, xerr=[[e - lo], [hi - e]], fmt="o", color=c, ms=4.5, lw=1.1, capsize=0, zorder=3)
sl = s_logit.reset_index(drop=True)
for j, x in sl.iterrows():
    ax.plot(x.estimacion, -2.35 - 0.09 * j, "|", color=MUTED, ms=5, mew=1)
ax.text(sl.estimacion.min() - 0.03, -2.75, "sensitivity\nanalyses", fontsize=6, color=MUTED, va="center", ha="right")
ax.axvline(0, color=MUTED, lw=0.6)
ax.set_yticks([0, -1, -2]); ax.set_yticklabels([r_[0] for r_ in rows])
ax.set_ylim(-3.2, 0.5)
ax.set_xlabel("Language effect (EN − ES), logit")
ax.grid(axis="x", color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
ax.set_title("Child − adult difference", loc="left")
ax.text(-0.42, 1.04, "B", transform=ax.transAxes, fontsize=10, fontweight="bold")

ax = fig.add_axes([0.76, 0.2, 0.22, 0.68])
pc = pl[pl.concept_id != "media"].copy()
pc["lab"] = [f"{items.cue_en[c]}→{v}" for c, v in zip(pc.concept_id, pc.vecino)]
pc = pc.sort_values("did_vecino").reset_index(drop=True)
for i, x in pc.iterrows():
    ax.plot([x.did_placebo_media, x.did_placebo_p95], [i, i], color=GRID, lw=3, solid_capstyle="butt", zorder=1)
    ax.plot(x.did_vecino, i, "o", color=S3, ms=4, zorder=3)
ax.errorbar(N["a3"], -1.3, xerr=[[N["a3"] - N["a3_inf"]], [N["a3_sup"] - N["a3"]]], fmt="D", color=INK, ms=4, lw=1.1, capsize=0)
ax.axvline(0, color=MUTED, lw=0.6)
ax.set_yticks(list(range(len(pc))) + [-1.3]); ax.set_yticklabels(list(pc.lab) + ["Mean"], fontsize=6.5)
ax.set_xlabel("Children − adults DiD, logit")
ax.set_title("Form route (exploratory)", loc="left")
# D-055: legend for panel C (green: observed DiD; band: placebo mean to 95th percentile; diamond: mean, 95% CI)
from matplotlib.lines import Line2D  # noqa: E402
hc = [Line2D([], [], marker="o", color=S3, ls="", ms=4, label="Observed DiD"),
      Line2D([], [], color=GRID, lw=3, label="Placebo: mean to 95th pct."),
      Line2D([], [], marker="D", color=INK, ls="-", lw=1.1, ms=4, label="Mean across concepts (95% CI)")]
ax.legend(handles=hc, loc="upper left", bbox_to_anchor=(-0.55, -0.27), fontsize=6, handlelength=1.6, borderaxespad=0)
ax.text(-0.5, 1.04, "C", transform=ax.transAxes, fontsize=10, fontweight="bold")
fig.savefig(F / "fig1_rq3_anchor.png", bbox_inches="tight", facecolor="white")
fig.savefig(F / "fig1_rq3_anchor.pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------- figura S1: aristas ----------------
fig, axs = plt.subplots(1, 2, figsize=(130 * MM, 55 * MM), sharey=True)
for ax, (net, col_k, tit) in zip(axs, (("own", "ar", "Own-language network"), ("other", "aro", "Other-language network (via translation)"))):
    for gi, g in enumerate(("adultos", "ninos")):
        for li, (l, c) in enumerate((("es", S2), ("en", S1))):
            v = N[f"{col_k}_{g}_{l}"]
            ax.bar(gi + (li - 0.5) * 0.36, v, width=0.34, color=c, label=LANG[l] if gi == 0 else None, zorder=3)
            ax.text(gi + (li - 0.5) * 0.36, v + 0.015, f"{v:.2f}", ha="center", fontsize=6.5, color=INK2)
    ax.set_xticks([0, 1]); ax.set_xticklabels([GRP["adultos"], GRP["ninos"]])
    ax.set_title(tit, loc="left"); ax.set_ylim(0, 1.0)
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
axs[0].set_ylabel("Proportion that are direct adult associates")
axs[1].legend(loc="upper right", ncol=1)
fig.tight_layout()
fig.savefig(F / "figS1_rq3_edges.png", bbox_inches="tight", facecolor="white")
fig.savefig(F / "figS1_rq3_edges.pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)
print(json.dumps(N, indent=1, ensure_ascii=False)[:1500])
