"""Prototipo ejecutado el 2026-11-06 con la versión WordNet del fichero de pares, hoy
pares_swow_wordnet.csv (idéntico al pares_swow.csv de esa fecha), que es el que se lee aquí.
07a_rq4_prototipo (PROTOTIPO EXPLORATORIO, RQ4: convergencia conceptual L1-L2)

¿Organizan los niños los conceptos de forma parecida en español y en inglés?

Método (prototipo; no confirmatorio):
  1. Cada respuesta del niño que es nodo de la red adulta de SU lengua se representa con su
     vector PPMI en esa red (SWOW-RP para el español, SWOW-EN para el inglés; `swow.py`).
     No hace falta traducir: cada lengua se representa en su propio espacio.
  2. Perfil de un concepto en una lengua = centroide (media ponderada por respuestas) de
     los vectores de sus respuestas.
  3. Matriz concepto × concepto en cada lengua = coseno entre centroides.
  4. RSA = correlación de Spearman entre los triángulos superiores de dos matrices.
     Solo parejas con equivalencia buena o dudosa (D-014: se excluyen las 10 no equivalentes).
Comparaciones:
  - niños ES vs niños EN (la pregunta), total y por curso;
  - referencias: adultos ES vs adultos EN (misma construcción: centroide de las respuestas
    adultas a cada estímulo, ponderado por frecuencia); niños vs adultos en cada lengua;
  - fiabilidad por mitades de cada matriz de niños (Spearman-Brown), para saber cuánto del
    resultado es ruido (pocas respuestas por concepto y curso) y corregir la atenuación;
  - IC del 95 % por jackknife de niño (se quita un niño cada vez; ±1,96 EE). El bootstrap con
    reemplazo se descartó: al repetir niños aumenta el ruido de los centroides y sesga la RSA a
    la baja (el IC no contenía la estimación); prueba de Mantel (permutando
    etiquetas de concepto, 2000 permutaciones) para niños ES vs EN.
  - Sensibilidad por curso: se iguala el nº de respuestas por (lengua, concepto) al mínimo de
    los tres cursos (100 submuestras), porque en 4º hay muchas menos respuestas en inglés.
  - ¿A qué adultos se parece más la organización de cada lengua? diferencia
    RSA(niños, adultos ES) − RSA(niños, adultos EN) en inglés, con el español como control
    (interacción), por curso. Es la versión estructural de RQ3.
  - Por concepto: solapamiento de los 5 vecinos más cercanos en ES y en EN.
Entradas : data/processed/responses_long.csv, data/processed/redes/pares_swow.csv,
           data/processed/items.csv, results/tables/redes_cobertura_cues.csv, SWOW
Salidas  : results/tables/redes_rq4_rsa.csv, results/tables/redes_rq4_vecinos.csv
"""
import hashlib
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).parent))
import swow  # noqa: E402

ROOT = swow.ROOT
RNG = np.random.default_rng(20261106)
B_PERM, B_SPLIT, B_SUB, K = 2000, 200, 100, 5
t0 = time.time()


def plain(s):
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
concepts = sorted(items.index[items.equivalencia != "no_equivalente"])
C = len(concepts)
cidx = {c: i for i, c in enumerate(concepts)}
iu = np.triu_indices(C, 1)

ps = pd.read_csv(ROOT / "data/processed/redes/pares_swow_wordnet.csv", keep_default_na=False)
ps = ps[ps.nodo.astype(str) == "True"]
rl = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
rl = rl[rl.is_missing.astype(str).str.upper() == "FALSE"].copy()
rl["pair_id"] = ["P" + hashlib.sha1(f"{l}|{c}|{plain(r)}".encode()).hexdigest()[:8]
                 for l, c, r in zip(rl.lang, rl.concept_id, rl.response_raw)]
tok = rl.merge(ps[["pair_id", "resp_swow"]], on="pair_id")
tok = tok[tok.concept_id.isin(cidx)]

# vectores de las respuestas, por lengua
V, ridx = {}, {}
for L in ("en", "es"):
    cues, x = swow.ppmi_space(L)
    words = sorted(tok.loc[tok.lang == L, "resp_swow"].unique())
    ridx[L] = {w: i for i, w in enumerate(words)}
    V[L] = x[cues.get_indexer(words)]
tok["ri"] = [ridx[l][w] for l, w in zip(tok.lang, tok.resp_swow)]
tok["ci"] = tok.concept_id.map(cidx)


def matrix(d, L):
    """Matriz coseno concepto × concepto a partir de las respuestas d (una lengua)."""
    w = sp.csr_matrix((np.ones(len(d)), (d.ci.values, d.ri.values)), shape=(C, V[L].shape[0]))
    cen = (w @ V[L]).toarray()
    n = np.linalg.norm(cen, axis=1)
    cen = cen / np.where(n > 0, n, np.nan)[:, None]
    return cen @ cen.T


def rsa(a, b):
    x, y = a[iu], b[iu]
    ok = ~(np.isnan(x) | np.isnan(y))
    return np.corrcoef(rankdata(x[ok]), rankdata(y[ok]))[0, 1]


def split_half(d, L):
    rs = []
    for _ in range(B_SPLIT):
        a_parts, b_parts = [], []
        for g, dg in d.groupby("group"):
            kids = RNG.permutation(dg.child_id.unique())
            h = set(kids[: len(kids) // 2])
            a_parts.append(dg[dg.child_id.isin(h)])
            b_parts.append(dg[~dg.child_id.isin(h)])
        rs.append(rsa(matrix(pd.concat(a_parts), L), matrix(pd.concat(b_parts), L)))
    r = np.nanmean(rs)
    return 2 * r / (1 + r)  # Spearman-Brown


# matrices adultas con la MISMA construcción: centroide de los vectores de las respuestas
# adultas a cada estímulo (ponderadas por su frecuencia R123), solo respuestas que son nodos
cue_map = pd.read_csv(ROOT / "results/tables/redes_cobertura_cues.csv", keep_default_na=False) \
    .set_index(["concept_id", "lang"]).swow_form.to_dict()
adult = {}
for L in ("en", "es"):
    cues, x = swow.ppmi_space(L)
    st = swow.strength(L)
    st = st[st.response.isin(cues)]
    cen = np.full((C, x.shape[1]), np.nan)
    for c in concepts:
        cue = cue_map[(c, L)]
        if not cue:
            continue
        r = st[st.cue == cue]
        if r.empty:
            continue
        v = sp.csr_matrix(r.R123.values.astype(float)) @ x[cues.get_indexer(r.response)]
        v = v.toarray().ravel()
        cen[cidx[c]] = v / np.linalg.norm(v)
    adult[L] = cen @ cen.T

def stats(de, dn):
    me, mn = matrix(de, "es"), matrix(dn, "en")
    r = {"ninos_ES~ninos_EN": rsa(me, mn),
         "ninos_ES~adultos_ES": rsa(me, adult["es"]), "ninos_ES~adultos_EN": rsa(me, adult["en"]),
         "ninos_EN~adultos_EN": rsa(mn, adult["en"]), "ninos_EN~adultos_ES": rsa(mn, adult["es"])}
    # ¿se parece la organización de cada lengua más a los adultos españoles que a los ingleses?
    r["EN: adultos_ES − adultos_EN"] = r["ninos_EN~adultos_ES"] - r["ninos_EN~adultos_EN"]
    r["ES: adultos_ES − adultos_EN (control)"] = r["ninos_ES~adultos_ES"] - r["ninos_ES~adultos_EN"]
    r["interacción EN − ES"] = r["EN: adultos_ES − adultos_EN"] - r["ES: adultos_ES − adultos_EN (control)"]
    return r, me, mn


def subsample_equal(d, nmin):
    """Submuestra por (lengua, concepto) hasta nmin respuestas: iguala la información entre cursos."""
    parts = []
    for (l, c), g in d.groupby(["lang", "concept_id"]):
        n = nmin.get((l, c), 0)
        if n:
            parts.append(g.sample(n=min(n, len(g)), random_state=int(RNG.integers(1 << 31))))
    return pd.concat(parts)


nmin = tok.groupby(["grade", "lang", "concept_id"]).size().unstack(0).fillna(0).min(1).astype(int).to_dict()
rows = []
for grade in ["todos", 4, 5, 6]:
    d = tok if grade == "todos" else tok[tok.grade.astype(str) == str(grade)]
    de, dn = d[d.lang == "es"], d[d.lang == "en"]
    est, me, mn = stats(de, dn)
    kids = d.child_id.unique()
    jk = pd.DataFrame([stats(de[de.child_id != k], dn[dn.child_id != k])[0] for k in kids])
    se = np.sqrt((len(kids) - 1) / len(kids) * ((jk - jk.mean()) ** 2).sum())
    for comp, v in est.items():
        row = dict(comparacion=comp, curso=grade, rsa=round(v, 3), ic_inf=round(v - 1.96 * se[comp], 3),
                   ic_sup=round(v + 1.96 * se[comp], 3))
        if comp == "ninos_ES~ninos_EN":
            rel_e, rel_n = split_half(de, "es"), split_half(dn, "en")
            row.update(fiab_es=round(rel_e, 3), fiab_en=round(rel_n, 3),
                       rsa_corregida=round(v / np.sqrt(rel_e * rel_n), 3),
                       respuestas_es=len(de), respuestas_en=len(dn))
            if grade == "todos":
                perm = []
                for _ in range(B_PERM):
                    p = RNG.permutation(C)
                    perm.append(rsa(me, mn[np.ix_(p, p)]))
                row["p_mantel"] = round((1 + np.sum(np.array(perm) >= v)) / (1 + B_PERM), 4)
            else:  # sensibilidad: misma cantidad de respuestas por concepto en los tres cursos
                sub = [rsa(matrix(subsample_equal(de, nmin), "es"), matrix(subsample_equal(dn, nmin), "en"))
                       for _ in range(B_SUB)]
                row.update(rsa_igualada=round(float(np.nanmean(sub)), 3),
                           rsa_igualada_p025=round(float(np.nanpercentile(sub, 2.5)), 3),
                           rsa_igualada_p975=round(float(np.nanpercentile(sub, 97.5)), 3))
        rows.append(row)
    print(f"curso {grade}: hecho ({time.time() - t0:.0f} s)", flush=True)
rows.append(dict(comparacion="adultos_ES~adultos_EN", curso="—", rsa=round(rsa(adult["es"], adult["en"]), 3)))
out = pd.DataFrame(rows)
out.to_csv(ROOT / "results/tables/redes_rq4_rsa.csv", index=False)
pd.set_option("display.width", 250)
print(out.to_string(index=False))

# vecinos por concepto (todos los cursos)
me, mn = matrix(tok[tok.lang == "es"], "es"), matrix(tok[tok.lang == "en"], "en")
vec = []
for i, c in enumerate(concepts):
    def top(m):
        s = m[i].copy()
        s[i] = -np.inf
        s = np.nan_to_num(s, nan=-np.inf)
        return list(np.argsort(-s)[:K])
    te, tn = top(me), top(mn)
    vec.append(dict(concept_id=c, cue_es=items.at[c, "cue_es"], cue_en=items.at[c, "cue_en"],
                    cognado=items.at[c, "cognado"], equivalencia=items.at[c, "equivalencia"],
                    solape_vecinos=len(set(te) & set(tn)) / K,
                    vecinos_es="|".join(items.at[concepts[j], "cue_es"] for j in te),
                    vecinos_en="|".join(items.at[concepts[j], "cue_en"] for j in tn)))
vec = pd.DataFrame(vec).sort_values("solape_vecinos")
vec.to_csv(ROOT / "results/tables/redes_rq4_vecinos.csv", index=False)
print(f"\nSolape medio de vecinos (k={K}): {vec.solape_vecinos.mean():.3f}; "
      f"azar ≈ {K / (C - 1):.3f}")
print(vec.groupby("cognado").solape_vecinos.agg(["mean", "size"]).round(3).to_string())
print(f"Tiempo total: {time.time() - t0:.0f} s")
