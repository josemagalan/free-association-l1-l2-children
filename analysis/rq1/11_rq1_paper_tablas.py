"""11_rq1_paper_tablas · tablas del artículo (inglés) y cifras del texto de RQ1.
v2 (2026-11-18): añade la Tabla 4 (normas de edad de adquisición; PH7, D-045, y PH7b, D-046) y amplía S1, S3, S4, S5 y S7.
Borrador para la discusión entre autores (preliminar). Lee results/tables/rq1_*.csv y data/processed/rq1/*.csv;
escribe results/paper/rq1_table*.csv y results/paper/rq1_numeros.json. Ninguna cifra se teclea a mano.
Uso (desde la raíz del repositorio): python analysis/rq1/11_rq1_paper_tablas.py"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
T, D, P = ROOT / "results/tables", ROOT / "data/processed/rq1", ROOT / "results/paper"
P.mkdir(parents=True, exist_ok=True)

FOCAL = ["curso_c", "aoa_z", "conc_z", "freq_z", "cognado_num"]
LAB = {"curso_c": "Grade (per grade)", "curso_f5": "Grade 5 (vs 4)", "curso_f6": "Grade 6 (vs 4)",
       "aoa_z": "Age of acquisition, Spanish (per SD)", "conc_z": "Concreteness (per SD)",
       "freq_z": "Word frequency (per SD)", "cognado_num": "Cognate (yes vs no)",
       "cog_bin": "Cognate, binary (yes vs no)", "orto_z": "Orthographic similarity (per SD)",
       "fam_z": "Familiarity, GPT (per SD)", "glas_z": "Age of acquisition, English Glasgow (per SD)",
       "kup_z": "Age of acquisition, English US (per SD)", "es_z": "Age of acquisition, Spanish (per SD)",
       "equivdudosa": "Doubtful equivalence (vs good)", "equivno_equivalente": "Non-equivalent (vs good)",
       "catverbo": "Verb (vs noun)", "catadjetivo": "Adjective (vs noun)", "orden2": "Second slot (vs first)"}


def pv(p):
    if pd.isna(p):
        return "—"
    return "< .001" if p < 0.001 else f"{p:.3f}".replace("0.", ".", 1)


def orci(r, d=2):
    return f"{r['or']:.{d}f} [{r['or_inf']:.{d}f}, {r['or_sup']:.{d}f}]"


def short(r):
    """OR (p Holm) compacto para tablas anchas."""
    ph = r["p_holm"] if not pd.isna(r["p_holm"]) else r["p"]
    return f"{r['or']:.2f} ({pv(ph)})"


a1 = pd.read_csv(T / "rq1_a1.csv")
a2 = pd.read_csv(T / "rq1_a2.csv")
a3 = pd.read_csv(T / "rq1_a3.csv")
a3j = pd.read_csv(T / "rq1_a3_conjunto.csv")
sens = pd.read_csv(T / "rq1_sens.csv")
ph = pd.read_csv(T / "rq1_posthoc.csv")
e1 = pd.read_csv(T / "rq1_e1.csv")
e2 = pd.read_csv(T / "rq1_e2.csv")
ph5 = pd.read_csv(T / "rq1_ph5_frecuencia_por_curso.csv")
ph6 = pd.read_csv(T / "rq1_ph6_gam.csv")  # PH6: GAMM de linealidad (10c_rq1_gam.R, D-034)
dg = pd.read_csv(T / "rq1_diag.csv").set_index("prueba")["valor"]
opt = pd.read_csv(T / "rq1_a1_optimizadores.csv")
obs = pd.read_csv(D / "rq1_obs.csv")
it = pd.read_csv(D / "rq1_items.csv")
# PH7 (D-045) y PH7b (D-046): normas alternativas de edad de adquisición
p7 = pd.read_csv(T / "rq1_ph7_aoa_en.csv")
p7c = pd.read_csv(T / "rq1_ph7_aoa_en_comparacion.csv").set_index("norma")
p7b = pd.read_csv(T / "rq1_ph7b_aoa_l2.csv")
p7bc = pd.read_csv(T / "rq1_ph7b_aoa_l2_comparacion.csv").set_index("norma")
kup = pd.read_csv(ROOT / "data/external/normas_en/kuperman2012_aoa_estimulos_en.tsv", sep="\t")
rcn = pd.read_csv(ROOT / "data/external/rodriguezcuadrado2022/rc2022_aoa_l2_estimulos.tsv", sep="\t")
it["kup_aoa"] = it.concept_id.map(kup.set_index("concept_id").kup_aoa)
it["rc_aoa"] = it.concept_id.map(rcn.set_index("concept_id").rc_aoa_l2)
assert it.kup_aoa.notna().sum() == 95 and it.rc_aoa.notna().sum() == 47

# ---------- Tabla 1: descriptivos por curso (medias por niño) ----------
ch = obs.groupby(["child_id", "grade", "lang"]).agg(acc=("acceso", "mean")).reset_index()
pr = obs[obs.acceso == 1].groupby(["child_id", "grade", "lang"]).agg(dep=("prof", "mean")).reset_index()
ch = ch.merge(pr, on=["child_id", "grade", "lang"], how="left")
rows = []
for g in [4, 5, 6, "All"]:
    s = ch if g == "All" else ch[ch.grade == g]
    r = {"Grade": f"{g}th" if g != "All" else "All", "Children": s.child_id.nunique()}
    for lang, name in [("en", "English"), ("es", "Spanish")]:
        x = s[s.lang == lang]
        r[f"Access, {name}"] = f"{x.acc.mean():.2f} ({x.acc.std():.2f})"
        r[f"Second response, {name}"] = f"{x.dep.mean():.2f} ({x.dep.std():.2f})"
    rows.append(r)
t1 = pd.DataFrame(rows)[["Grade", "Children", "Access, English", "Access, Spanish", "Second response, English", "Second response, Spanish"]]
t1.to_csv(P / "rq1_table1_descriptives.csv", index=False)

# ---------- Tabla 2: A1 ----------
imp = a1[a1.analisis == "A1_acceso_EN_imp"].set_index("termino")
cc = a1[a1.analisis == "A1_acceso_EN_S1_completos"].set_index("termino")
rows = []
for k in FOCAL + ["equivdudosa", "equivno_equivalente", "catverbo", "catadjetivo"]:
    r, c = imp.loc[k], cc.loc[k]
    rows.append({"Predictor": LAB[k] + ("" if k in FOCAL else " (control)"), "OR [95% CI]": orci(r), "p": pv(r["p"]),
                 "Holm p": pv(r["p_holm"]) if k in FOCAL else "—",
                 "AME (pp)": f"{r['ame_pp']:+.1f}" if k in FOCAL else "—",
                 "Complete cases: OR [95% CI]": orci(c), "LRT p": pv(c["lrt_p"]) if k in FOCAL else "—"})
pd.DataFrame(rows).to_csv(P / "rq1_table2_access_english.csv", index=False)

# ---------- Tabla 3: A2 ----------
ai = a2[a2.analisis == "A2_acceso_conjunto_imp"].set_index("termino")
ac = a2[a2.analisis == "A2_acceso_conjunto_S1_completos"].set_index("termino")
rows = []
for k in FOCAL:
    en, es, df = ai.loc[f"lenguaen:{k}"], ai.loc[f"lenguaes:{k}"], ai.loc[f"dif_EN-ES:{k}"]
    dc = ac.loc[f"dif_EN-ES:{k}"]
    h3 = k in ("curso_c", "cognado_num")
    rows.append({"Predictor": LAB[k], "OR English [95% CI]": orci(en), "OR Spanish [95% CI]": orci(es),
                 "Ratio EN/ES [95% CI]": orci(df), "p": pv(df["p"]), "Holm p (H3)": pv(df["p_holm"]) if h3 else "—",
                 "Complete cases: ratio, p": f"{dc['or']:.2f}, {pv(dc['p'])}"})
pd.DataFrame(rows).to_csv(P / "rq1_table3_language_contrast.csv", index=False)

# ---------- Tabla 4: normas de edad de adquisición (PH7, PH7b; post hoc) ----------
NORMS = [("All (95)", "Spanish (Alonso et al., 2015; Spanish adults)", "84 (11 imputed)", a1, "A1_acceso_EN_imp", None),
         ("All (95)", "English, US (Kuperman et al., 2012; US adults)", "95", p7, "PH7_K1_kuperman_95", None),
         ("All (95)", "English, UK (Glasgow Norms; UK adults)", "73 (22 imputed)", p7, "PH7_G1_glasgow_imputada_95", None),
         ("Common (45)", "Spanish (Spanish adults)", "45", p7b, "PH7b_L2_comunes45_ES", "ES"),
         ("Common (45)", "English, US (US adults)", "45", p7b, "PH7b_L2_comunes45_Kuperman", "Kuperman"),
         ("Common (45)", "English, UK (UK adults)", "45", p7b, "PH7b_L2_comunes45_Glasgow", "Glasgow"),
         ("Common (45)", "English as L2 (Rodríguez-Cuadrado et al., 2023; Spanish adult learners)", "45", p7b,
          "PH7b_L2_comunes45_L2_RC2022", "L2_RC2022")]
rows = []
for blk, lab, cov, df, key, cmpk in NORMS:
    x = df[df.analisis == key].set_index("termino")
    rows.append({"Cues": blk, "Age-of-acquisition norm (raters)": lab, "Cues with ratings": cov,
                 "AoA OR [95% CI]": orci(x.loc["aoa_z"]), "Cognate OR (Holm p)": short(x.loc["cognado_num"]),
                 "Frequency OR (Holm p)": short(x.loc["freq_z"]), "Grade OR": f"{x.loc['curso_c', 'or']:.2f}",
                 "ΔAIC": "—" if cmpk is None else f"{p7bc.loc[cmpk, 'delta_aic']:+.1f}".replace("+0.0", "0")})
pd.DataFrame(rows).to_csv(P / "rq1_table4_aoa_norms.csv", index=False)

# ---------- Tabla S1: sensibilidad y post hoc ----------
SPEC = [("A1 (main; 20 imputations)", a1, "A1_acceso_EN_imp", "SAP"),
        ("S1 Complete cases (84 items)", a1, "A1_acceso_EN_S1_completos", "SAP"),
        ("S2 Cognate binary", sens, "S2_cognado_binario", "SAP"),
        ("S3 Orthographic similarity instead of cognate", sens, "S3_orto_sim", "SAP"),
        ("S4 + familiarity", sens, "S4_mas_familiaridad", "SAP"),
        ("S5 Grade as factor", sens, "S5_curso_factor", "SAP"),
        ("S6 Per response slot", sens, "S6_por_hueco", "SAP"),
        ("S7 Good-equivalence pairs only (77)", sens, "S7_solo_buena", "SAP"),
        ("PH1a Cognate, grade only", ph, "PH1a_cognado_solo_curso", "Post hoc"),
        ("PH1b Cognate, grade + AoA", ph, "PH1b_cognado_mas_edad_adq", "Post hoc"),
        ("PH2 Without verb, class, simple", ph, "PH2_sin_verb_class_simple", "Post hoc"),
        ("PH3 + English AoA (Glasgow; 66 items)", ph, "PH3_mas_edad_adq_glasgow_completos", "Post hoc"),
        ("PH4 [NAME] = no response", ph, "PH4_nombre_sin_respuesta", "Post hoc"),
        ("PH7-K1 US English AoA (Kuperman)", p7, "PH7_K1_kuperman_95", "Post hoc"),
        ("PH7-G1 UK English AoA (Glasgow, imputed)", p7, "PH7_G1_glasgow_imputada_95", "Post hoc"),
        ("PH7-G2 Glasgow, complete cases (73 items)", p7, "PH7_G2_glasgow_completos_73", "Post hoc"),
        ("PH7-K2 Kuperman, without verb, class, simple", p7, "PH7_K2_kuperman_sin_verb_class_simple", "Post hoc"),
        ("PH7-K3 Cognate, grade + Kuperman AoA", p7, "PH7_K3_cognado_mas_kuperman", "Post hoc"),
        ("PH7-K5 Spanish + Kuperman AoA (84 items)", p7, "PH7_K5_ES_mas_kuperman_84", "Post hoc"),
        ("PH7b-L1 Learner AoA (47 items)", p7b, "PH7b_L1_aoa_L2_completos_47", "Post hoc"),
        ("PH7b-L4 Learner AoA, without simple (46 items)", p7b, "PH7b_L4_aoa_L2_sin_simple_46", "Post hoc"),
        ("PH7b-L3a Learner + Kuperman AoA (47 items)", p7b, "PH7b_L3a_aoa_L2_mas_kuperman_47", "Post hoc"),
        ("PH7b-L3b Learner + Spanish AoA (45 items)", p7b, "PH7b_L3b_aoa_L2_mas_ES_45", "Post hoc"),
        ("PH7b-L5 Learner AoA, imputed (95 items)", p7b, "PH7b_L5_aoa_L2_imputada_95", "Post hoc")]
rows = []
for lab, df, key, kind in SPEC:
    x = df[df.analisis == key].set_index("termino")
    r = {"Analysis": lab, "Type": kind}
    for k, col in [("curso_c", "Grade"), ("aoa_z", "AoA"), ("conc_z", "Concreteness"), ("freq_z", "Frequency")]:
        if k in x.index:
            r[col] = short(x.loc[k])
        elif k == "curso_c" and "curso_f (2 gl, D1)" in x.index:
            r[col] = f"F = {x.loc['curso_f (2 gl, D1)', 'est']:.1f} ({pv(x.loc['curso_f (2 gl, D1)', 'p'])})"
        else:
            r[col] = "—"
    cog = [c for c in ["cognado_num", "cog_bin", "orto_z"] if c in x.index]
    r["Cognate"] = short(x.loc[cog[0]]) + (" ‡" if cog[0] == "orto_z" else "") if cog else "—"
    extra = [c for c in ["fam_z", "glas_z", "kup_z", "es_z"] if c in x.index]
    r["Other"] = "; ".join(f"{LAB[c].split(' (')[0]} {short(x.loc[c])}" for c in extra) or "—"
    rows.append(r)
pd.DataFrame(rows).to_csv(P / "rq1_tableS1_sensitivity.csv", index=False)

# ---------- Tabla S2: profundidad ----------
rows = []
de = a3[a3.analisis == "A3_prof_EN_imp"].set_index("termino")
dj = a3j[a3j.analisis == "A3_prof_conjunto_imp"].set_index("termino")
for k in FOCAL:
    rows.append({"Predictor": LAB[k], "English model: OR [95% CI]": orci(de.loc[k]), "Holm p": pv(de.loc[k, "p_holm"]),
                 "Joint: OR Spanish [95% CI]": orci(dj.loc[f"lenguaes:{k}"]), "p (Spanish)": pv(dj.loc[f"lenguaes:{k}", "p"]),
                 "Ratio EN/ES, p": f"{dj.loc[f'dif_EN-ES:{k}', 'or']:.2f}, {pv(dj.loc[f'dif_EN-ES:{k}', 'p'])}"})
pd.DataFrame(rows).to_csv(P / "rq1_tableS2_second_response.csv", index=False)

# ---------- Tabla S3: E1 y PH5 ----------
rows = []
for _, r in e1.iterrows():
    v = r["termino"].split(":")[1]
    il = {"aoa_z": "age of acquisition (ES)", "conc_z": "concreteness", "freq_z": "word frequency", "cognado_num": "cognate"}
    rows.append({"Interaction": f"Grade × {il[v]}", "b (logit) [95% CI]": f"{r['est']:+.2f} [{r['ic_inf']:+.2f}, {r['ic_sup']:+.2f}]",
                 "p": pv(r["p"]), "Holm p": pv(r["p_holm"])})
k4 = p7[(p7.analisis == "PH7_K4_kuperman_curso_x_frecuencia") & (p7.termino == "curso_c:freq_z")].iloc[0]
rows.append({"Interaction": "Grade × word frequency, with English US AoA (PH7-K4, post hoc)",
             "b (logit) [95% CI]": f"{k4['est']:+.2f} [{k4['ic_inf']:+.2f}, {k4['ic_sup']:+.2f}]", "p": pv(k4["p"]), "Holm p": "—"})
t3 = pd.DataFrame(rows)
t3.to_csv(P / "rq1_tableS3_grade_interactions.csv", index=False)
pd.DataFrame({"Grade": [f"{int(g)}th" for g in ph5.curso], "Frequency OR per SD": ph5.or_por_de.map(lambda x: f"{x:.2f}"),
              "Frequency AME (pp)": ph5.ame_pp.map(lambda x: f"{x:+.1f}"), "Raw English access": ph5.acceso_bruto.map(lambda x: f"{x:.2f}")}
             ).to_csv(P / "rq1_tableS3b_frequency_by_grade.csv", index=False)

# ---------- Tabla S4: predictores del ítem ----------
VARS = [("es_edad_adquisicion", "Age of acquisition, Spanish", "Alonso et al. (2015); 1–11 scale"),
        ("en_brys_concrecion", "Concreteness", "Brysbaert et al. (2014), English word; 1–5"),
        ("zipf_en", "Frequency, English", "wordfreq 3.1.1, Zipf"),
        ("zipf_es", "Frequency, Spanish", "wordfreq 3.1.1, Zipf (joint model)"),
        ("cognado_num", "Cognate status", "Team coding: 0 no, 0.5 partial, 1 cognate"),
        ("orto_sim", "Orthographic similarity", "1 − normalized Levenshtein (S3)"),
        ("gpt_familiaridad", "Familiarity", "GPT-4o estimates, Martínez et al. (S4)"),
        ("en_glasgow_edad_adquisicion", "Age of acquisition, English UK", "Glasgow Norms, UK adults; 1–7 (imputation; PH3, PH7)"),
        ("kup_aoa", "Age of acquisition, English US", "Kuperman et al. (2012), US adults; years (PH7)"),
        ("rc_aoa", "Age of acquisition, English as L2", "Rodríguez-Cuadrado et al. (2023), Spanish adult learners; years (PH7b)")]
rows = []
for v, lab, src in VARS:
    x = it[v]
    rows.append({"Variable": lab, "Source / scale": src, "Items": int(x.notna().sum()), "Mean (SD)": f"{x.mean():.2f} ({x.std():.2f})",
                 "Range": f"{x.min():.2f}–{x.max():.2f}"})
pd.DataFrame(rows).to_csv(P / "rq1_tableS4_item_predictors.csv", index=False)
cv = ["es_edad_adquisicion", "en_glasgow_edad_adquisicion", "kup_aoa", "rc_aoa", "en_brys_concrecion", "zipf_en", "cognado_num", "tasa_en", "tasa_es"]
cn = ["AoA ES", "AoA EN-UK", "AoA EN-US", "AoA L2", "Concreteness", "Frequency EN", "Cognate", "Access EN", "Access ES"]
cm = it[cv].corr(method="spearman")
cmf = pd.DataFrame([[("" if j > i else ("—" if i == j else f"{cm.iloc[i, j]:.2f}")) for j in range(len(cv))] for i in range(len(cv))], columns=cn)
cmf.insert(0, "Measure", cn)
cmf.to_csv(P / "rq1_tableS5_item_correlations.csv", index=False)

# ---------- Tabla S6: E2 ----------
e2s = e2.sort_values("blup", ascending=False)
pd.DataFrame({"Than predicted": e2s.grupo.map({"mas_accesible": "More accessible", "menos_accesible": "Less accessible"}),
              "English cue": e2s.cue_en, "Spanish cue": e2s.cue_es, "Item intercept (logit)": e2s.blup.map(lambda x: f"{x:+.2f}"),
              "Raw English access": e2s.tasa_en.map(lambda x: f"{x:.2f}"),
              "Equivalence": e2s.equivalencia.map({"buena": "good", "dudosa": "doubtful", "no_equivalente": "non-equivalent"}),
              "Cognate": e2s.cognado.map({"no": "no", "cognado": "yes", "parcial": "partial"})}
             ).to_csv(P / "rq1_tableS6_items.csv", index=False)

# ---------- Tabla S7: ajustes ----------
si = (T / "rq1_sessioninfo.txt").read_text().splitlines()
rv = next(l for l in si if l.startswith("R version")).split(" (")[0]
def hum(x):
    for a, b in [("curso_c", "grade"), ("concept_id", "concept"), ("child_id", "child"), ("0 + es", "0 + Spanish"), ("0 + en", "0 + English"), ("1 + en", "1 + English")]:
        x = x.replace(a, b)
    return x


st = pd.DataFrame([
    ("Unit", "Child × concept; 2752 English and 2758 Spanish observations"),
    ("Response", "Non-empty and not coded as uninterpretable, invented derivation of the cue or word of the other language (final coding, D-052); [NAME], repetitions and misspellings count"
     if os.environ.get("RQ1_CODIFICACION", "final") == "final" else
     "Non-empty and not marked as non-word in the preliminary automatic check; [NAME] counts; L1 intrusions count"),
    ("Access / second response", "≥ 1 response / both responses given access"),
    ("Model", "Logistic GLMM, lme4 glmer, bobyqa; random effects selected on imputation 1 with a pre-specified fallback rule"),
    ("Random effects, A1", hum(imp["estructura"].iloc[0])),
    ("Random effects, A2", hum(ai["estructura"].iloc[0]) + " (English as a 0/1 dummy)"),
    ("Random effects, A3 (English; joint)", f"{hum(de['estructura'].iloc[0])}; {hum(dj['estructura'].iloc[0])}"),
    ("Imputation", "mice PMM, m = 20, 20 iterations, item level; includes item access rates; seed 20261106"),
    ("Inference", "Wald tests pooled with Rubin's rules; LRT in complete cases; Holm over 5 focal predictors"),
    ("Linearity check (PH6, post hoc)", "mgcv GAM, ML, complete cases (84 items); thin-plate smooths (k = 5) of age of acquisition, "
     "concreteness and frequency, one at a time and jointly, and a frequency smooth per grade; random intercepts for concept and child "
     "and an uncorrelated random grade slope by concept; compared with the same model with linear terms (edf, AIC)"),
    ("Alternative AoA norms (PH7, PH7b, post hoc)", "A1 refitted with the Spanish norm replaced by English US (Kuperman et al., 2012; 95 items), "
     "English UK (Glasgow; imputed with the A1 imputation model, m = 20) or English-as-L2 ratings by Spanish adult learners "
     "(Rodríguez-Cuadrado et al., 2023; complete cases, 47 items); same predictors, controls, random effects and Holm correction; "
     "norms compared by AIC on the 45 items with all four norms (same random-effect structure)"),
    ("Software", f"{rv}; lme4 2.0.6; mice 3.19.0; blme 1.0.8; DHARMa 0.5.0; {ph6.software.iloc[0].split('; ')[1]} (PH6)"),
], columns=["Setting", "Value"])
st.to_csv(P / "rq1_tableS7_settings.csv", index=False)

# ---------- cifras del texto ----------
def g(df, key, term, col):
    return float(df[(df.analisis == key) & (df.termino == term)][col].iloc[0])


N = {"n_children": int(obs.child_id.nunique()), "n_en": int((obs.lang == "en").sum()), "n_es": int((obs.lang == "es").sum()),
     "acc_en": obs[obs.lang == "en"].acceso.mean(), "acc_es": obs[obs.lang == "es"].acceso.mean(),
     "dep_en": obs[obs.lang == "en"].prof.mean(), "dep_es": obs[obs.lang == "es"].prof.mean(),
     "acc_en_grade": [obs[(obs.lang == "en") & (obs.grade == k)].acceso.mean() for k in (4, 5, 6)],
     "dep_en_grade": [obs[(obs.lang == "en") & (obs.grade == k)].prof.mean() for k in (4, 5, 6)],
     "n_grade": [int(obs[obs.grade == k].child_id.nunique()) for k in (4, 5, 6)],
     "es_noacc": int(dg["es_obs_sin_acceso"]), "es_noacc_children": int(dg["es_ninos_con_alguna_sin_acceso"]),
     "n_aoa_missing": int(it.es_edad_adquisicion.isna().sum()),
     "n_cog": int((it.cognado == "cognado").sum()), "n_partial": int((it.cognado == "parcial").sum()),
     "rho_aoa_conc": dg["rho_aoa_concrecion_84items"], "rho_aoa_cog": dg["rho_aoa_cognado_84items"], "rho_aoa_glas": dg["rho_aoa_es_aoa_glasgow"],
     "vif_max": float(dg[[i for i in dg.index if i.startswith("VIF_")]].max()), "dharma_ks": dg["DHARMa_uniformidad_KS_p"],
     "dharma_disp": dg["DHARMa_dispersion_ratio"], "dharma_disp_p": dg["DHARMa_dispersion_p"],
     "opt_maxdiff": float(opt[FOCAL].max().sub(opt[FOCAL].min()).max())}
for k in FOCAL:
    for col in ["or", "or_inf", "or_sup", "p", "p_holm", "ame_pp"]:
        N[f"a1_{k}_{col}"] = g(a1, "A1_acceso_EN_imp", k, col)
    for col in ["or", "lrt_p", "p_holm"]:
        N[f"s1_{k}_{col}"] = g(a1, "A1_acceso_EN_S1_completos", k, col)
    for lang in ("en", "es"):
        for col in ["or", "or_inf", "or_sup", "p"]:
            N[f"a2_{lang}_{k}_{col}"] = g(a2, "A2_acceso_conjunto_imp", f"lengua{lang}:{k}", col)
    for col in ["or", "or_inf", "or_sup", "p", "p_holm"]:
        N[f"a2_dif_{k}_{col}"] = g(a2, "A2_acceso_conjunto_imp", f"dif_EN-ES:{k}", col)
        N[f"a2cc_dif_{k}_{col}"] = g(a2, "A2_acceso_conjunto_S1_completos", f"dif_EN-ES:{k}", col)
        N[f"a3_{k}_{col}"] = g(a3, "A3_prof_EN_imp", k, col)
    for lang in ("en", "es"):
        for col in ["or", "p"]:
            N[f"a3j_{lang}_{k}_{col}"] = g(a3j, "A3_prof_conjunto_imp", f"lengua{lang}:{k}", col)
N["a1_adj_or"] = g(a1, "A1_acceso_EN_imp", "catadjetivo", "or"); N["a1_adj_p"] = g(a1, "A1_acceso_EN_imp", "catadjetivo", "p")
for key, nm in [("PH1a_cognado_solo_curso", "ph1a"), ("PH1b_cognado_mas_edad_adq", "ph1b"), ("PH2_sin_verb_class_simple", "ph2"),
                ("PH3_mas_edad_adq_glasgow_completos", "ph3"), ("PH4_nombre_sin_respuesta", "ph4")]:
    for term in ["cognado_num", "aoa_z", "freq_z", "glas_z"]:
        sub = ph[(ph.analisis == key) & (ph.termino == term)]
        if len(sub):
            for col in ["or", "or_inf", "or_sup", "p", "p_holm"]:
                N[f"{nm}_{term}_{col}"] = float(sub[col].iloc[0])
N["ph3_items"] = int(ph[ph.analisis == "PH3_mas_edad_adq_glasgow_completos"].n_items.iloc[0])
for _, r in e1.iterrows():
    v = r["termino"].split(":")[1]
    for col in ["est", "ic_inf", "ic_sup", "p", "p_holm"]:
        N[f"e1_{v}_{col}"] = float(r[col])
N["ph5_ame"] = ph5.ame_pp.tolist(); N["ph5_or"] = ph5.or_por_de.tolist()
g6 = ph6[ph6.comprobacion != "ref_lineal_OR"]
N["ph6_edf_max"] = float(g6.edf.max()); N["ph6_daic_min"] = float(g6.delta_aic.min()); N["ph6_daic_max"] = float(g6.delta_aic.max())
N["ph6_items"] = int(g6.n_items.iloc[0])
N["ph6_freq_grade_p"] = [float(g6[(g6.comprobacion == "c_frecuencia_por_curso") & (g6.termino == f"freq_z, curso {k}")].p_suavizado.iloc[0]) for k in (4, 5, 6)]
N["s5_d1_p"] = float(sens[sens.termino == "curso_f (2 gl, D1)"].p.iloc[0])
sd = sens[sens.focal & (sens.termino == "freq_z")].set_index("analisis")["p_holm"]
N["freq_holm_sens"] = {k: float(v) for k, v in sd.items()}
N["freq_holm_s1"] = N["s1_freq_z_p_holm"]
N["e2_top"] = e2s[e2s.grupo == "mas_accesible"].cue_en.str.lower().tolist()
N["e2_bottom"] = e2s[e2s.grupo == "menos_accesible"].cue_en.str.lower().tolist()[::-1]
# PH7 y PH7b: todas las filas focales, con claves cortas
CORTO = {"PH7_K1_kuperman_95": "k1", "PH7_K2_kuperman_sin_verb_class_simple": "k2", "PH7_K3_cognado_mas_kuperman": "k3",
         "PH7_K4_kuperman_curso_x_frecuencia": "k4", "PH7_K5_ES_mas_kuperman_84": "k5", "PH7_G1_glasgow_imputada_95": "g1",
         "PH7_G2_glasgow_completos_73": "g2", "PH7b_L1_aoa_L2_completos_47": "l1", "PH7b_L4_aoa_L2_sin_simple_46": "l4",
         "PH7b_L3a_aoa_L2_mas_kuperman_47": "l3a", "PH7b_L3b_aoa_L2_mas_ES_45": "l3b", "PH7b_L5_aoa_L2_imputada_95": "l5",
         "PH7b_L2_comunes45_ES": "c45es", "PH7b_L2_comunes45_Glasgow": "c45glas", "PH7b_L2_comunes45_Kuperman": "c45kup",
         "PH7b_L2_comunes45_L2_RC2022": "c45l2"}
for df in (p7, p7b):
    for _, r in df[df.termino.isin(FOCAL + ["kup_z", "es_z", "curso_c:freq_z"])].iterrows():
        if r["analisis"] not in CORTO:
            continue
        t = r["termino"].replace("curso_c:freq_z", "gradexfreq")
        for col in ["or", "or_inf", "or_sup", "p", "p_holm", "est", "ic_inf", "ic_sup"]:
            N[f"{CORTO[r['analisis']]}_{t}_{col}"] = float(r[col])
    for a, c in CORTO.items():
        sub = df[df.analisis == a]
        if len(sub):
            N[f"{c}_items"] = int(sub.n_items.iloc[0])
for nm in ["ES", "Glasgow", "Kuperman"]:
    N[f"ph7_daic66_{nm}"] = float(p7c.loc[nm, "delta_aic"])
for nm in ["ES", "Glasgow", "Kuperman", "L2_RC2022"]:
    N[f"ph7b_daic45_{nm}"] = float(p7bc.loc[nm, "delta_aic"])
for k in ["rho_ES_Kuperman", "rho_Glasgow_Kuperman", "rho_Kuperman_cognado", "rho_Kuperman_freq_en"]:
    N[f"ph7_{k}"] = float(p7c.loc[k, "valor"])
for k in ["rho_L2_Kuperman", "rho_L2_Glasgow", "rho_L2_ES", "rho_L2_cognado", "rho_L2_freq_en", "rho_L2_tasa_acceso_en",
          "tasa_acceso_en_cubiertos", "tasa_acceso_en_no_cubiertos"]:
    N[f"ph7b_{k}"] = float(p7bc.loc[k, "valor"])
N["l2_n_cog_covered"] = int(((it.cognado != "no") & it.rc_aoa.notna()).sum())
N = {k: (None if isinstance(v, float) and np.isnan(v) else round(v, 6) if isinstance(v, float) else v) for k, v in N.items()}
(P / "rq1_numeros.json").write_text(json.dumps(N, indent=1, ensure_ascii=False, allow_nan=False))
print("tablas y cifras escritas en", P)
