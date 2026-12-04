"""09c_rq4_paper_tablas · tablas del artículo (Table 1-2) y del suplementario (Table S1-S4) de RQ4, en inglés,
leídas de results/tables (no se teclea ninguna cifra). Salida: results/paper/table*.csv"""
import os
import platform
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CODIFICACION = os.environ.get("RQ4_CODIFICACION", "final")
T, P = ROOT / "results/tables", ROOT / "results/paper"
a1 = pd.read_csv(T / "rq4_a1.csv").iloc[0]
a2 = pd.read_csv(T / "rq4_a2.csv").iloc[0]
cur = pd.read_csv(T / "rq4_a2_cursos.csv")
a3 = pd.read_csv(T / "rq4_a3.csv")
sens = pd.read_csv(T / "rq4_sens.csv", keep_default_na=False)
rv1 = pd.read_csv(T / "rq4_revision_a1.csv", keep_default_na=False)
r1 = pd.read_csv(T / "rq4_revision_a2_r1.csv").iloc[0]
rp = pd.read_csv(T / "rq4_revision_a2_sinpersona.csv").iloc[0]
rv3 = pd.read_csv(T / "rq4_revision_a3.csv")
con = pd.read_csv(T / "rq4_a3_conceptos.csv")
al = pd.read_csv(P / "rq4_alineacion_espacios.csv").set_index("concept_id")
boot = pd.read_csv(P / "rq4_boot_cursos.csv")
f2 = lambda x: f"{x:.2f}"  # noqa: E731


def limpia(df):
    """«p = < .001» → «p < .001»; «p=0.0020» → «p = .002»."""
    import re
    return df.map(lambda v: re.sub(r"p=0?(\.\d+)", lambda m: "p = " + f"{float(m.group(1)):.3f}".lstrip("0"),
                                   v.replace("= < ", "< ")) if isinstance(v, str) else v)

ci = lambda l, h: f"[{l:.2f}, {h:.2f}]"  # noqa: E731
ci3 = lambda l, h: f"[{l:.3f}, {h:.3f}]"  # noqa: E731
pf = lambda p: "< .001" if p < .001 else f"{p:.3f}".lstrip("0")  # noqa: E731

# Table 1 · summary
t1 = pd.DataFrame([
    ["A1 Shared organization", "RSA, Spanish ~ English (85 concepts, 3570 pairs)", f2(a1.rsa), ci(a1.ic_inf, a1.ic_sup) + " (jackknife)",
     f"restricted Mantel p = {pf(a1.p_mantel_restringido)}"],
    ["A2 Change with grade", "T = RSA(6th) − RSA(4th), equalized responses", f2(a2.T_6menos4),
     ci(a2.ic_boot_inf, a2.ic_boot_sup) + " (bootstrap)", f"permutation p = {pf(a2.p_permutacion_bilateral)}"],
    ["A3 Concept alignment", "Concreteness (per SD) in OLS model", f"{a3.set_index('coeficiente').at['concrecion', 'b']:.3f}",
     ci3(*a3.set_index("coeficiente").loc["concrecion", ["ic_inf", "ic_sup"]]) + " (HC3)",
     f"permutation p, Holm = {pf(a3.set_index('coeficiente').at['concrecion', 'p_holm'])}"],
], columns=["Analysis", "Estimate", "Value", "95% CI", "Test"])
t1 = limpia(t1)
t1.to_csv(P / "table1_rq4_summary.csv", index=False)

# Table 2 · A3 model
lab = {"orto_sim": "Orthographic similarity (cognate status), per SD", "concrecion": "Concreteness, per SD",
       "equiv_dudosa": "Doubtful translation equivalence (vs good)", "pos_sustantivo": "Noun (vs verb)",
       "pos_adjetivo": "Adjective (vs verb)", "log_n_en": "log number of English responses, per SD (covariate)",
       "log_n_es": "log number of Spanish responses, per SD (covariate)"}
q = a3.drop_duplicates("coeficiente").set_index("coeficiente").loc[list(lab)]
t2 = pd.DataFrame(dict(Predictor=[lab[k] for k in q.index], b=q.b.map(lambda x: f"{x:.3f}"),
                       **{"95% CI (HC3)": [ci3(l, h) for l, h in zip(q.ic_inf, q.ic_sup)],
                          "Permutation p": [pf(p) if pd.notna(p) else "—" for p in q.p_permutacion],
                          "Holm p": [pf(p) if pd.notna(p) else "—" for p in q.p_holm]}))
t2.loc[t2.Predictor.str.startswith(("Noun", "Adjective")), ["Permutation p", "Holm p"]] = \
    t2.loc[t2.Predictor.str.startswith(("Noun", "Adjective")), ["Permutation p", "Holm p"]].map(lambda s: s + " (joint, 2 df)")
t2.to_csv(P / "table2_rq4_concept_alignment_model.csv", index=False)

# Table S1 · sensitivity and post hoc
sw = sens.set_index(["sensibilidad", "analisis"])
g = lambda k: sw.loc[k]  # noqa: E731
rows = [
    ["A1", "Main (spaCy lg)", "SAP", f2(a1.rsa), ci(a1.ic_inf, a1.ic_sup), ""],
    ["A1", "S1: SWOW space", "SAP", f2(float(g(("S1_swow", "A1")).estimacion)), ci(float(g(("S1_swow", "A1")).ic_inf), float(g(("S1_swow", "A1")).ic_sup)), ""],
    ["A1", "S3: good-equivalence pairs only (77)", "SAP", f2(float(g(("S3_solo_buenas", "A1")).estimacion)), ci(float(g(("S3_solo_buenas", "A1")).ic_inf), float(g(("S3_solo_buenas", "A1")).ic_sup)), ""],
]
for _, r in rv1.iterrows():
    if r.analisis.startswith("A1 RSA (referencia)"):
        continue
    name = {"A1 RSA parcial | matrices de estímulos ES y EN": "Partial RSA controlling cue-word matrices (ES, EN)",
            "referencia: RSA estímulos ES ~ EN": "Reference: cue-word matrices ES ~ EN (same space)",
            "A1 sin respuestas que son estímulos del conjunto": "Without responses that are other cues of the set",
            "A1 sin respuestas genéricas «persona»": "Without generic 'person/persona/gente' responses"}[r.analisis]
    det = str(r.detalle).replace("excluidas", "excluded").replace("de las respuestas", "of responses")
    rows.append(["A1", name, "post hoc", f2(r.estimacion), "", det])
rows += [
    ["A2", "Main (spaCy lg): T", "SAP", f2(a2.T_6menos4), ci(a2.ic_boot_inf, a2.ic_boot_sup) + " bootstrap; " + ci(a2.ic_jk_inf, a2.ic_jk_sup) + " jackknife", f"permutation p = {pf(a2.p_permutacion_bilateral)}; {int(a2.conceptos_en_igualacion)} of 85 concepts in equalization"],
    ["A2", "S1: SWOW space", "SAP", f2(float(g(("S1_swow", "A2 (6º−4º)")).estimacion)), ci(float(g(("S1_swow", "A2 (6º−4º)")).ic_inf), float(g(("S1_swow", "A2 (6º−4º)")).ic_sup)) + " jackknife", g(("S1_swow", "A2 (6º−4º)")).detalle.replace("4º/5º/6º", "4th/5th/6th")],
    ["A2", "S3: good-equivalence pairs only", "SAP", f2(float(g(("S3_solo_buenas", "A2 (6º−4º)")).estimacion)), ci(float(g(("S3_solo_buenas", "A2 (6º−4º)")).ic_inf), float(g(("S3_solo_buenas", "A2 (6º−4º)")).ic_sup)) + " jackknife", g(("S3_solo_buenas", "A2 (6º−4º)")).detalle.replace("4º/5º/6º", "4th/5th/6th")],
    ["A2", "First responses only", "post hoc", f2(r1.T_6menos4), "", f"permutation p = {pf(r1.p_permutacion)}; 4th/5th/6th = {r1.rsa_4:.3f}/{r1.rsa_5:.3f}/{r1.rsa_6:.3f}"],
    ["A2", "Without generic 'person' responses", "post hoc", f2(rp.T_6menos4), "", f"permutation p = {pf(rp.p_permutacion)}; 4th/5th/6th = {rp.rsa_4:.3f}/{rp.rsa_5:.3f}/{rp.rsa_6:.3f}"],
]
names3 = {"A3 modelo del SAP": "Main model (spaCy lg)",
          "A3 con alineación − nula (respuestas EN barajadas)": "Alignment minus null (English responses shuffled across concepts)",
          "A3 + extremidad de valencia y activación (GPT-4o)": "+ valence extremity and arousal (GPT-4o estimates)",
          "A3 con ≥ 5 respuestas EN (de 08c)": "Concepts with ≥ 5 English responses"}
sw3 = sens[(sens.sensibilidad == "S1_swow") & (sens.analisis == "A3 concrecion")].iloc[0]
rows.append(["A3 (concreteness b)", "S1: SWOW space", "SAP", f"{float(sw3.estimacion):.3f}", ci3(float(sw3.ic_inf), float(sw3.ic_sup)), sw3.detalle.replace("p_perm", "permutation p")])
for _, r in rv3.iterrows():
    rows.append(["A3 (concreteness b)", names3[r.analisis], "SAP" if r.analisis == "A3 modelo del SAP" else "post hoc",
                 f"{r.b_concrecion:.3f}", ci3(r.b_concrecion - 1.96 * r.ee_hc3, r.b_concrecion + 1.96 * r.ee_hc3), f"permutation p = {pf(r.p_permutacion)}; n = {int(r.n)}"])
limpia(pd.DataFrame(rows, columns=["Analysis", "Variant", "Status", "Estimate", "95% CI", "Notes"])).to_csv(P / "tableS1_rq4_sensitivity.csv", index=False)

# Table S2 · per grade
s2 = pd.DataFrame(dict(Grade=["4th", "5th", "6th"],
                       **{"Spanish responses": cur.respuestas_es, "English responses": cur.respuestas_en,
                          "RSA raw": cur.rsa_bruta.map(f2),
                          "Reliability ES / EN (split-half)": [f"{a:.2f} / {b:.2f}" for a, b in zip(cur.fiab_es, cur.fiab_en)],
                          "RSA raw, disattenuated": cur.rsa_bruta_corregida.map(f2),
                          "RSA equalized": cur.rsa_igualada.map(f2),
                          "95% CI (bootstrap)": [ci(boot[f"rsa_{k}"].quantile(.025), boot[f"rsa_{k}"].quantile(.975)) for k in (4, 5, 6)]}))
s2.to_csv(P / "tableS2_rq4_by_grade.csv", index=False)

# Table S3 · per concept
c = con.copy()
c["alignment_swow"] = c.concept_id.map(al.alineacion_swow)
c["concreteness"] = c.concept_id.map(al.concrecion)
pos = {"verbo": "verb", "sustantivo": "noun", "adjetivo": "adjective"}
eq = {"buena": "good", "dudosa": "doubtful"}
s3 = pd.DataFrame({"Spanish cue": c.cue_es, "English cue": c.cue_en, "Category": c.categoria.map(pos),
                   "Equivalence": c.equivalencia.map(eq), "Cognate": c.cognado.map({"cognado": "yes", "parcial": "partial", "no": "no"}),
                   "Concreteness": c.concreteness.map(f2), "Spanish responses": c.n_resp_es, "English responses": c.n_resp_en,
                   "Alignment (spaCy lg)": c.alineacion.map(f2), "Alignment (SWOW)": c.alignment_swow.map(lambda x: "" if pd.isna(x) else f2(x)),
                   "Nearest cues, Spanish": c.vecinos_es.str.replace("|", ", "), "Nearest cues, English": c.vecinos_en.str.replace("|", ", ")})
s3 = s3.sort_values("Alignment (spaCy lg)", ascending=False)
s3.to_csv(P / "tableS3_rq4_concepts.csv", index=False)

# Table S4 · settings and software
s4 = pd.DataFrame([
    ["Children / concepts", "58 children (grades 4-6); 85 concept pairs with good or doubtful equivalence (10 non-equivalent excluded)"],
    ["Responses", ("Non-empty responses; excluded masked names, uninterpretable responses, invented derivations of the cue and words of the other language (final coding, D-052)"
                   if CODIFICACION == "final" else
                   "Non-empty responses; excluded masked names, words flagged as non-words and words of the other language (preliminary automatic flags)")],
    ["Word vectors (main)", "spaCy 3.8.18, es_core_news_lg 3.8.0 (fastText, OSCAR + Wikipedia; GPL-3.0) and en_core_web_lg 3.8.0 (OSCAR, Wikipedia, OpenSubtitles, WMT News; MIT)"],
    ["Word vectors (sensitivity)", "PPMI rows of SWOW-EN18 v1.0 and SWOW-RP22 v1.0 (R123); spaCy md 3.8.0"],
    ["Concept profile", "Mean of unit-normalized response vectors; cosine between profiles"],
    ["RSA", "Spearman correlation of upper triangles (3570 pairs)"],
    ["A1 inference", "Jackknife over children; restricted Mantel test, 5000 permutations within list × cue category"],
    ["A2 equalization", "Responses per (language, concept) subsampled to the minimum across grades; 100 subsamples (estimate), 10 (permutations)"],
    ["A2 inference", "1000 permutations of grade within list group; child bootstrap stratified by grade × group (500); jackknife (conservative)"],
    ["A3 model", "OLS, HC3 SE; permutation of each predictor (5000; Wald statistic); Holm over 4 terms"],
    ["Seeds", "20261106 (+1, +2, +3 for derived streams); results identical across runs and PYTHONHASHSEED values"],
    ["Software", "Python {}, ".format(platform.python_version()) + ", ".join(f"{m} {metadata.version(m)}" for m in ("spacy", "numpy", "scipy", "pandas", "matplotlib"))],
], columns=["Item", "Setting"])
s4.to_csv(P / "tableS4_rq4_settings.csv", index=False)
print("tablas escritas:", sorted(p.name for p in P.glob("table*.csv")))
