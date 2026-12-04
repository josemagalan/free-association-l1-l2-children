"""Tablas suplementarias nuevas tras D-052 y D-053 (en inglés, para el artículo).

1. results/paper/coding_comparison.csv: resultados principales de RQ1 y RQ4 con la codificación
   final (análisis principal, D-052) frente a las banderas automáticas (versión anterior;
   results/tables/banderas_auto/).
2. results/paper/rq1_tableS8_item_variance.csv: PH8, varianza entre ítems explicada (D-053).
Solo lee tablas; no hace inferencia.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "results/tables"
A = T / "banderas_auto"
OUT = ROOT / "results/paper"


def f2(x, d=2):
    return f"{x:.{d}f}".replace("-", "−")


def p3(x):
    return "< .001" if x < 0.001 else f"{x:.3f}"[1:]


rows = []
NOMBRES = {"curso_c": "Grade (per grade)", "aoa_z": "Age of acquisition, Spanish (per SD)",
           "conc_z": "Concreteness (per SD)", "freq_z": "Word frequency (per SD)",
           "cognado_num": "Cognate (yes vs no)"}
for etiqueta, carpeta in (("Preliminary automatic flags", A), ("Final coding (main)", T)):
    a1 = pd.read_csv(carpeta / "rq1_a1.csv")
    a1 = a1[a1.analisis == "A1_acceso_EN_imp"].set_index("termino")
    for k, nom in NOMBRES.items():
        r = a1.loc[k]
        rows.append(dict(question="RQ1", estimate=f"Access in English: {nom}, OR [95% CI] (Holm p)",
                         coding=etiqueta, value=f"{f2(r['or'])} [{f2(r.or_inf)}, {f2(r.or_sup)}] ({p3(r.p_holm)})"))
    r4 = pd.read_csv(carpeta / "rq4_a1.csv").iloc[0]
    rows.append(dict(question="RQ4", estimate="RSA Spanish ~ English [95% CI]", coding=etiqueta,
                     value=f"{f2(r4.rsa)} [{f2(r4.ic_inf)}, {f2(r4.ic_sup)}]"))
    rows.append(dict(question="RQ4", estimate="Responses analysed (Spanish / English)", coding=etiqueta,
                     value=f"{int(r4.respuestas_es)} / {int(r4.respuestas_en)}"))
    a2 = pd.read_csv(carpeta / "rq4_a2.csv").iloc[0]
    rows.append(dict(question="RQ4", estimate="Grade 6 − grade 4, equalized RSA (permutation p)", coding=etiqueta,
                     value=f"{f2(a2.T_6menos4)} ({p3(a2.p_permutacion_bilateral)})"))
    a3 = pd.read_csv(carpeta / "rq4_a3.csv").set_index("coeficiente").loc["concrecion"]
    rows.append(dict(question="RQ4", estimate="Concept alignment: concreteness b [95% CI] (Holm p)", coding=etiqueta,
                     value=f"{f2(a3.b, 3)} [{f2(a3.ic_inf, 3)}, {f2(a3.ic_sup, 3)}] ({p3(a3.p_holm)})"))
df = pd.DataFrame(rows)
wide = df.pivot_table(index=["question", "estimate"], columns="coding", values="value", aggfunc="first", sort=False)
wide = wide[["Final coding (main)", "Preliminary automatic flags"]].reset_index()
wide.columns = ["Question", "Estimate", "Final coding (main analysis)", "Preliminary automatic flags"]
wide.to_csv(OUT / "coding_comparison.csv", index=False)
print(wide.to_string(index=False))

v = pd.read_csv(T / "rq1_ph8_varianza_items.csv")
out = pd.DataFrame({
    "Model": ["Grade only", "Main model (grade + item predictors + controls)"],
    "Concept intercept variance": [f2(x) for x in v.var_intercepto_concepto],
    "Child intercept variance": [f2(x) for x in v.var_intercepto_nino],
    "Reduction in concept variance": ["—", f"{100 * v.reduccion_var_concepto.iloc[1]:.0f}%"],
    "Marginal R² (latent)": [f2(x) for x in v.r2_marginal],
    "Conditional R² (latent)": [f2(x) for x in v.r2_condicional],
})
out.to_csv(OUT / "rq1_tableS8_item_variance.csv", index=False)
print(out.to_string(index=False))

# 3. Flujo de codificación (de dónde sale la etiqueta final de cada par; columna `fuente`)
import json  # noqa: E402

q = pd.read_csv(ROOT / "data/processed/q2_codificacion.csv", keep_default_na=False)
nu = q[q.unanime_llm == 0]
fu = nu.fuente.str.split("+").str[0]
flujo = dict(
    n_pares=len(q), n_unanimes=int((q.unanime_llm == 1).sum()), n_no_unanimes=len(nu),
    no_unan_patron_validacion=int((fu == "patron_validacion").sum()),
    no_unan_revision=int(fu.isin(["revision_R1", "revision_R2", "revision_acuerdo", "tercero"]).sum()),
    no_unan_revision_tercero=int((fu == "tercero").sum()),
    no_unan_solo_regla_genericas=int((nu.fuente == "regla_genericas").sum()),
    unan_patron_validacion=int(((q.unanime_llm == 1) & q.fuente.str.startswith("patron_validacion")).sum()),
)
obs = pd.read_csv(ROOT / "data/processed/rq2/rq2_obs.csv", keep_default_na=False)
flujo["n_resp_nombre"] = int((obs.estado_lexico == "nombre").sum())
assert flujo["no_unan_patron_validacion"] + flujo["no_unan_revision"] + flujo["no_unan_solo_regla_genericas"] == len(nu)
# RQ3: el contraste principal selecciona sus respuestas por traducción y cobertura (no por estado léxico).
# Se cuentan las respuestas infantiles del contraste que la codificación final excluiría (D-054; no se reajusta).
r3 = pd.read_csv(ROOT / "data/processed/redes/rq3_respuestas.csv", keep_default_na=False)
r3 = r3[(r3.equivalencia != "no_equivalente") & (r3.ventaja_logit != "")]
r3 = r3.merge(q[["pair_id", "estado_lexico"]], on="pair_id", how="left")
flujo["rq3_ninos"] = len(r3)
flujo["rq3_ninos_fuera_final"] = int(r3.estado_lexico.isin(["no_palabra", "derivacion_inventada", "otra_lengua"]).sum())
(OUT / "coding_flow.json").write_text(json.dumps(flujo, indent=1), encoding="utf-8")
print(flujo)

# 4. Muestra analizada en cada pregunta (cuadro del método, D-054). Solo lee cifras ya publicadas.
J = {k: json.load(open(OUT / f"{k}_numeros.json", encoding="utf-8")) for k in ("rq1", "rq2", "rq3", "rq4")}
r1, r2, r3n, r4 = J["rq1"], J["rq2"], J["rq3"], J["rq4"]
it = pd.read_csv(ROOT / "data/processed/items.csv")
assert r3n["n_ninos_en"] + r3n["n_ninos_es"] == flujo["rq3_ninos"]
muestra = pd.DataFrame([
    ["RQ1 Access", "Child × cue observation", len(it), f"{r1['n_en']:,} / {r1['n_es']:,} observations",
     "Kept; equivalence as covariate; sensitivity analysis with good-equivalence pairs only (English model)"],
    ["RQ2 Relation type", "Response", len(it),
     f"{r2['n_analisis_en']:,} / {r2['n_analisis_es']:,} responses (no meaning relation, form relation); {r2['A2_n']:,} related responses in total (paradigmatic vs. syntagmatic)",
     "Kept; sensitivity analysis with good-equivalence pairs only (post hoc)"],
    ["RQ3 L1 mediation", "Response (children and held-out adults)", r3n["conceptos_a1"],
     f"Children {r3n['n_ninos_en']:,} / {r3n['n_ninos_es']:,}; adults {r3n['n_adultos_en']:,} / {r3n['n_adultos_es']:,} responses",
     "Excluded; also pairs whose cues are missing from either network; sensitivity analysis with good-equivalence pairs only"],
    ["RQ4 Conceptual organization", "Concept profile pooled over children", r4["n_concepts"],
     f"{r4['n_resp_en']:,} / {r4['n_resp_es']:,} responses", "Excluded; sensitivity analysis with good-equivalence pairs only"],
], columns=["Question", "Unit of analysis", "Cue pairs", "n (English / Spanish)", "Non-equivalent pairs"])
muestra.to_csv(OUT / "sample_by_question.csv", index=False)
print(muestra.to_string(index=False))

# 5. Componentes de varianza de los modelos principales (D-055; varianzas_componentes.R)
vc = pd.read_csv(T / "varianzas_componentes.csv", keep_default_na=False)
MOD = {"RQ1": "Access to an English association (main model)",
       "RQ2": {"A1": "No meaning relation", "A2": "Paradigmatic vs. syntagmatic (related responses)", "A3": "Any form relation"},
       "RQ3": "Cross-network difference (anchor design, main model)"}
GRP = {"concept_id": "Concept", "child_id": "Child", "participante": "Participant (child or adult)", "Residual": "Residual"}
TERM = {"(Intercept)": "Intercept", "curso_c": "Grade", "en": "English", "lengua": "Language", "grupo_c": "Group (children vs. adults)",
        "lengua:grupo_c": "Language × group"}
rows = []
for _, x in vc.iterrows():
    mod = MOD[x.pregunta] if x.pregunta != "RQ2" else MOD["RQ2"][x.modelo.split()[0]]
    t1, t2 = TERM.get(x.termino1, x.termino1), TERM.get(x.termino2, x.termino2)
    if x.termino2 != "":
        rows.append([x.pregunta, mod, GRP[x.grupo], f"Correlation: {t1}, {t2}", "", f"{float(x.dt_o_cor):.2f}"])
    else:
        rows.append([x.pregunta, mod, GRP[x.grupo], t1 if x.grupo != "Residual" else "", f"{float(x.varianza):.3f}", f"{float(x.dt_o_cor):.2f}"])
vct = pd.DataFrame(rows, columns=["Question", "Model", "Grouping factor", "Random effect", "Variance", "SD or correlation"])
for c in ("Question", "Model"):
    vct[c] = vct[c].where(vct[c] != vct[c].shift(), "")
vct.to_csv(OUT / "variance_components.csv", index=False)
print(vct.to_string(index=False))
