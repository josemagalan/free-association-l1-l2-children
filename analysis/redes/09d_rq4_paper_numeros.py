"""09d_rq4_paper_numeros · cifras clave de RQ4 para el texto del borrador (results/paper/rq4_numeros.json).
El texto del borrador las lee de aquí: no se teclea ninguna cifra."""
import json
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
T, P = ROOT / "results/tables", ROOT / "results/paper"
a1 = pd.read_csv(T / "rq4_a1.csv").iloc[0]
a2 = pd.read_csv(T / "rq4_a2.csv").iloc[0]
cur = pd.read_csv(T / "rq4_a2_cursos.csv")
a3 = pd.read_csv(T / "rq4_a3.csv").drop_duplicates("coeficiente").set_index("coeficiente")
sens = pd.read_csv(T / "rq4_sens.csv", keep_default_na=False).set_index(["sensibilidad", "analisis"])
rv1 = pd.read_csv(T / "rq4_revision_a1.csv", keep_default_na=False).set_index("analisis")
r1 = pd.read_csv(T / "rq4_revision_a2_r1.csv").iloc[0]
rp = pd.read_csv(T / "rq4_revision_a2_sinpersona.csv").iloc[0]
rv3 = pd.read_csv(T / "rq4_revision_a3.csv").set_index("analisis")
con = pd.read_csv(T / "rq4_a3_conceptos.csv")
al = pd.read_csv(P / "rq4_alineacion_espacios.csv")
rsa07 = pd.read_csv(T / "redes_rq4_rsa.csv")
md = pd.read_csv(T / "redes_rq4_spacy_md.csv")
lg07 = pd.read_csv(T / "redes_rq4_spacy_lg.csv")
r = lambda x, k=2: round(float(x), k)  # noqa: E731
n = dict(
    n_children=58, n_concepts=int(a1.conceptos), n_pairs=int(a1.conceptos * (a1.conceptos - 1) / 2),
    n_resp_es=int(a1.respuestas_es), n_resp_en=int(a1.respuestas_en),
    a1_rsa=r(a1.rsa), a1_lo=r(a1.ic_inf), a1_hi=r(a1.ic_sup), a1_p=float(a1.p_mantel_restringido),
    a1_null_mean=r(a1.nula_media), a1_null_p95=r(a1.nula_p95),
    a1_corr=r(lg07[(lg07.comparacion == "ninos_ES~ninos_EN") & (lg07.curso == "todos")].rsa_corregida.iloc[0]),
    a1_rel_es=r(lg07[(lg07.comparacion == "ninos_ES~ninos_EN") & (lg07.curso == "todos")].fiab_es.iloc[0]),
    a1_rel_en=r(lg07[(lg07.comparacion == "ninos_ES~ninos_EN") & (lg07.curso == "todos")].fiab_en.iloc[0]),
    a1_cue_ref=r(rv1.at["referencia: RSA estímulos ES ~ EN", "estimacion"]),
    a1_adult_ref=r(rsa07[rsa07.comparacion == "adultos_ES~adultos_EN"].rsa.iloc[0]),
    a1_partial=r(rv1.at["A1 RSA parcial | matrices de estímulos ES y EN", "estimacion"]),
    a1_nocue=r(rv1.at["A1 sin respuestas que son estímulos del conjunto", "estimacion"]),
    a1_nocue_pct=rv1.at["A1 sin respuestas que son estímulos del conjunto", "detalle"].split()[1],
    a1_noperson=r(rv1.at["A1 sin respuestas genéricas «persona»", "estimacion"]),
    a1_swow=r(sens.loc[("S1_swow", "A1"), "estimacion"]), a1_swow_lo=r(sens.loc[("S1_swow", "A1"), "ic_inf"]),
    a1_swow_hi=r(sens.loc[("S1_swow", "A1"), "ic_sup"]), a1_good=r(sens.loc[("S3_solo_buenas", "A1"), "estimacion"]),
    a1_md=r(md[md.curso == "todos"].rsa.iloc[0]),
    g_eq=[r(x) for x in cur.rsa_igualada], g_raw=[r(x) for x in cur.rsa_bruta], g_en=[int(x) for x in cur.respuestas_en],
    a2_T=r(a2.T_6menos4), a2_p=r(a2.p_permutacion_bilateral, 3), a2_boot_lo=r(a2.ic_boot_inf), a2_boot_hi=r(a2.ic_boot_sup),
    a2_jk_lo=r(a2.ic_jk_inf), a2_jk_hi=r(a2.ic_jk_sup), a2_nconc=int(a2.conceptos_en_igualacion),
    a2_null_sd=r(a2.nula_sd), a2_minmed=int(a2.mediana_min_respuestas_en),
    a2_swow=r(sens.loc[("S1_swow", "A2 (6º−4º)"), "estimacion"]), a2_swow_lo=r(sens.loc[("S1_swow", "A2 (6º−4º)"), "ic_inf"]),
    a2_swow_hi=r(sens.loc[("S1_swow", "A2 (6º−4º)"), "ic_sup"]), a2_good=r(sens.loc[("S3_solo_buenas", "A2 (6º−4º)"), "estimacion"]),
    a2_r1_T=r(r1.T_6menos4), a2_r1_p=r(r1.p_permutacion), a2_np_T=r(rp.T_6menos4), a2_np_p=r(rp.p_permutacion),
    a3_mean=r(con.alineacion.mean()), a3_min=r(con.alineacion.min()), a3_max=r(con.alineacion.max()),
    a3_r2=r(pd.read_csv(T / "rq4_a3.csv").r2.iloc[0]),
    a3_conc=r(a3.at["concrecion", "b"], 3), a3_conc_lo=r(a3.at["concrecion", "ic_inf"], 3), a3_conc_hi=r(a3.at["concrecion", "ic_sup"], 3),
    a3_conc_holm=float(a3.at["concrecion", "p_holm"]), a3_orto=r(a3.at["orto_sim", "b"], 3), a3_orto_holm=r(a3.at["orto_sim", "p_holm"], 3),
    a3_pos_holm=r(a3.at["pos_sustantivo", "p_holm"], 3), a3_eq_holm=r(a3.at["equiv_dudosa", "p_holm"], 3),
    a3_swow=r(sens.loc[("S1_swow", "A3 concrecion"), "estimacion"], 3),
    a3_null=r(rv3.at["A3 con alineación − nula (respuestas EN barajadas)", "b_concrecion"], 3),
    a3_val=r(rv3.at["A3 + extremidad de valencia y activación (GPT-4o)", "b_concrecion"], 3),
    a3_n5=r(rv3.at["A3 con ≥ 5 respuestas EN (de 08c)", "b_concrecion"], 3),
    a3_rho_null=r(rv3.rho_concrecion_nula.iloc[0]),
    a3_rho_spaces=r(spearmanr(al.alineacion, al.alineacion_swow, nan_policy="omit")[0]),
    a3_rho_n=r(spearmanr(al.n_resp_en, al.alineacion)[0]),
)
ok = con[con.n_resp_en >= 5].sort_values("alineacion")
n["top"] = [f"{a.lower()}/{b.lower()}" for a, b in zip(ok.tail(6).cue_es[::-1], ok.tail(6).cue_en[::-1])]
n["bottom"] = [f"{a.lower()}/{b.lower()}" for a, b in zip(ok.head(6).cue_es, ok.head(6).cue_en)]
json.dump(n, open(P / "rq4_numeros.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(n, ensure_ascii=False)[:1500])
