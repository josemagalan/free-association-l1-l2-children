"""Prototipo ejecutado el 2026-11-06 con la versión WordNet del fichero de pares, hoy
pares_swow_wordnet.csv (idéntico al pares_swow.csv de esa fecha), que es el que se lee aquí.
07c_rq4_spacy (PROTOTIPO EXPLORATORIO, robustez de RQ4)

Repite el núcleo de 07a con **otro espacio de palabras, independiente de SWOW**: vectores
distribucionales monolingües de spaCy 3.8 (releases de GitHub de explosion/spacy-models):
  - `md` (es_core_news_md, en_core_web_md): 20 000 vectores únicos (las palabras raras heredan
    el vector de una frecuente) → primera prueba de robustez.
  - `lg` (es_core_news_lg: 500 000 vectores; en_core_web_lg: 342 918): espacio principal
    propuesto para el contraste niños ES~EN (D-029).
Uso: python3 07c_rq4_spacy.py [lg|md]

  - Vector de una respuesta: el de la forma normalizada; si no tiene, el del lema; si no, el
    de la forma SWOW (solo para recuperar tildes). En las de varias palabras, la media de las
    palabras con vector.
  - Centroide por concepto, matriz coseno concepto × concepto por lengua y RSA (Spearman),
    con los mismos 85 conceptos, el mismo jackknife de niño, la misma igualación del nº de
    respuestas por curso y la misma fiabilidad por mitades que 07a.
  - Referencia distribucional: matriz coseno entre los vectores de los propios estímulos.
  - Acuerdo entre métodos: RSA entre la matriz spaCy y la matriz SWOW de cada lengua.
Entradas : responses_long.csv, redes/traducciones_auto.csv, redes/pares_swow.csv, items.csv
Salidas  : results/tables/redes_rq4_spacy_{md,lg}.csv
"""
import hashlib
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import spacy
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
RNG = np.random.default_rng(20261106)
B_SPLIT, B_SUB = 200, 100
SIZE = sys.argv[1] if len(sys.argv) > 1 else "lg"   # "md" (recortado: 20 000 vectores) o "lg" (D-029)
assert SIZE in ("md", "lg")
MODELS = {"es": f"es_core_news_{SIZE}", "en": f"en_core_web_{SIZE}"}
t0 = time.time()


def plain(s):
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
concepts = sorted(items.index[items.equivalencia != "no_equivalente"])
C = len(concepts)
cidx = {c: i for i, c in enumerate(concepts)}
iu = np.triu_indices(C, 1)

nlp = {L: spacy.load(m, exclude=["parser", "ner", "tagger", "lemmatizer", "attribute_ruler",
                                 "morphologizer", "senter", "tok2vec"]) for L, m in MODELS.items()}


def vec(L, text):
    v = nlp[L].vocab
    if " " not in text:
        return v[text].vector if v.has_vector(text) else None
    ws = [v[w].vector for w in text.split() if v.has_vector(w)]
    return np.mean(ws, axis=0) if ws else None


tr = pd.read_csv(ROOT / "data/processed/redes/traducciones_auto.csv", keep_default_na=False)
tr = tr[tr.excluida == ""]
sw = pd.read_csv(ROOT / "data/processed/redes/pares_swow_wordnet.csv", keep_default_na=False).set_index("pair_id").resp_swow
pv = {}
for p in tr.itertuples():
    for cand in (p.resp_norm, p.resp_lema, sw.get(p.pair_id, "")):
        if cand:
            v = vec(p.lang, cand)
            if v is not None and np.linalg.norm(v) > 0:
                pv[p.pair_id] = v / np.linalg.norm(v)
                break
tr = tr.assign(ok=tr.pair_id.isin(pv))
cov = pd.DataFrame({L: dict(pares=d.ok.mean(), respuestas=(d.n_tokens * d.ok).sum() / d.n_tokens.sum())
                    for L, d in tr.groupby("lang")}).T
print("Cobertura de spaCy (proporción con vector):\n", cov.round(3).to_string())

rl = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
rl = rl[rl.is_missing.astype(str).str.upper() == "FALSE"].copy()
rl["pair_id"] = ["P" + hashlib.sha1(f"{l}|{c}|{plain(r)}".encode()).hexdigest()[:8]
                 for l, c, r in zip(rl.lang, rl.concept_id, rl.response_raw)]
tok = rl[rl.pair_id.isin(pv) & rl.concept_id.isin(cidx)].copy()
tok["ci"] = tok.concept_id.map(cidx)
P = {L: {p: i for i, p in enumerate(sorted(tok.loc[tok.lang == L, "pair_id"].unique()))} for L in ("en", "es")}
V = {L: np.vstack([pv[p] for p in sorted(P[L], key=P[L].get)]) for L in ("en", "es")}
tok["ri"] = [P[l][p] for l, p in zip(tok.lang, tok.pair_id)]


def matrix(d, L):
    cen = np.zeros((C, V[L].shape[1]))
    np.add.at(cen, d.ci.values, V[L][d.ri.values])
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
        a, b = [], []
        for _, dg in d.groupby("group"):
            kids = RNG.permutation(dg.child_id.unique())
            h = set(kids[: len(kids) // 2])
            a.append(dg[dg.child_id.isin(h)])
            b.append(dg[~dg.child_id.isin(h)])
        rs.append(rsa(matrix(pd.concat(a), L), matrix(pd.concat(b), L)))
    r = np.nanmean(rs)
    return 2 * r / (1 + r)


def subsample_equal(d, nmin):
    parts = []
    for (l, c), g in d.groupby(["lang", "concept_id"]):
        n = nmin.get((l, c), 0)
        if n:
            parts.append(g.sample(n=min(n, len(g)), random_state=int(RNG.integers(1 << 31))))
    return pd.concat(parts)


# referencia distribucional: vectores de los propios estímulos
cue_m = {}
for L, col in (("es", "cue_es"), ("en", "cue_en")):
    m = np.full((C, 300), np.nan)
    for c in concepts:
        w = items.at[c, col].strip().lower()
        v = vec(L, w)
        if v is not None:
            m[cidx[c]] = v / np.linalg.norm(v)
    cue_m[L] = m @ m.T

# matrices SWOW de 07a para el acuerdo entre métodos
sys.path.insert(0, str(Path(__file__).parent))
import swow  # noqa: E402
ps = pd.read_csv(ROOT / "data/processed/redes/pares_swow_wordnet.csv", keep_default_na=False)
ps = ps[ps.nodo.astype(str) == "True"]
swmat = {}
for L in ("en", "es"):
    cues, x = swow.ppmi_space(L)
    d = rl[(rl.lang == L) & rl.concept_id.isin(cidx)].merge(ps[["pair_id", "resp_swow"]], on="pair_id")
    rows = cues.get_indexer(d.resp_swow)
    cen = np.zeros((C, x.shape[1]))
    for ci, r in zip(d.concept_id.map(cidx), rows):
        cen[ci] += x[r].toarray().ravel()
    n = np.linalg.norm(cen, axis=1)
    cen = cen / np.where(n > 0, n, np.nan)[:, None]
    swmat[L] = cen @ cen.T

nmin = tok.groupby(["grade", "lang", "concept_id"]).size().unstack(0).fillna(0).min(1).astype(int).to_dict()
out = []
for grade in ["todos", 4, 5, 6]:
    d = tok if grade == "todos" else tok[tok.grade.astype(str) == str(grade)]
    de, dn = d[d.lang == "es"], d[d.lang == "en"]
    me, mn = matrix(de, "es"), matrix(dn, "en")
    est = rsa(me, mn)
    kids = d.child_id.unique()
    jk = np.array([rsa(matrix(de[de.child_id != k], "es"), matrix(dn[dn.child_id != k], "en")) for k in kids])
    se = np.sqrt((len(kids) - 1) / len(kids) * np.sum((jk - jk.mean()) ** 2))
    rel_e, rel_n = split_half(de, "es"), split_half(dn, "en")
    row = dict(comparacion="ninos_ES~ninos_EN", curso=grade, rsa=est, ic_inf=est - 1.96 * se,
               ic_sup=est + 1.96 * se, fiab_es=rel_e, fiab_en=rel_n, rsa_corregida=est / np.sqrt(rel_e * rel_n),
               respuestas_es=len(de), respuestas_en=len(dn))
    if grade != "todos":
        sub = [rsa(matrix(subsample_equal(de, nmin), "es"), matrix(subsample_equal(dn, nmin), "en"))
               for _ in range(B_SUB)]
        row.update(rsa_igualada=np.nanmean(sub), rsa_igualada_p025=np.nanpercentile(sub, 2.5),
                   rsa_igualada_p975=np.nanpercentile(sub, 97.5))
    else:
        perm = [rsa(me, mn[np.ix_(p, p)]) for p in (RNG.permutation(C) for _ in range(2000))]
        row["p_mantel"] = (1 + np.sum(np.array(perm) >= est)) / 2001
        out += [dict(comparacion="ninos_ES~estimulos_ES", curso=grade, rsa=rsa(me, cue_m["es"])),
                dict(comparacion="ninos_EN~estimulos_EN", curso=grade, rsa=rsa(mn, cue_m["en"])),
                dict(comparacion="estimulos_ES~estimulos_EN", curso="—", rsa=rsa(cue_m["es"], cue_m["en"])),
                dict(comparacion="spaCy~SWOW (ES, niños)", curso=grade, rsa=rsa(me, swmat["es"])),
                dict(comparacion="spaCy~SWOW (EN, niños)", curso=grade, rsa=rsa(mn, swmat["en"]))]
    out.insert(0 if grade == "todos" else len(out), row)
    print(f"curso {grade}: hecho ({time.time() - t0:.0f} s)", flush=True)
res = pd.DataFrame(out)
p_m = res.pop("p_mantel")
res = res.round(3)
res["p_mantel"] = p_m.round(4)
res.to_csv(ROOT / f"results/tables/redes_rq4_spacy_{SIZE}.csv", index=False)
pd.set_option("display.width", 250)
print(res.to_string(index=False))
