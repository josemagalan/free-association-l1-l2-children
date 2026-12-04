"""06c_cercania_relativa (PROTOTIPO, capa de redes RQ3)

Las redes SWOW-EN18 y SWOW-RP22 no son comparables en escala (tamaño, densidad, nº de
participantes por cue), así que el coseno bruto no se puede comparar entre redes.
Se usa la **cercanía relativa**: percentil (rango medio, D-040) del coseno estímulo-respuesta entre
los cosenos del estímulo con todos los nodos de la misma red (1 = la respuesta es de los nodos más
cercanos al estímulo; 0,5 = como un nodo al azar).

Contraste descriptivo de RQ3 (mediación del L1):
   ventaja_otra = percentil en la red de la OTRA lengua (vía traducción) − percentil en la red propia
   Mediación del L1 ⇒ ventaja_otra mayor en las respuestas en inglés que en las respuestas en
   español (control). Se resume por lengua y curso con IC bootstrap por niño (2000 réplicas).
Exploratorio: no sustituye al modelo mixto del plan de análisis.

Modo `llm` (por defecto, traducción v2) o `wordnet` (prototipo), como en 06b. En modo llm se
añaden tres sensibilidades (columna `subconjunto`): sin los pares cuya traducción coincide con un
estímulo de la otra lengua, sin las traducciones que el LLM marcó como dudosas y sin las que el
revisor dejó como ambiguas («Revisar», D-037).

Uso      : python 06c_cercania_relativa.py [llm|wordnet]
Entradas : data/processed/redes/pares_swow{SUF}.csv, responses_long.csv, items.csv, SWOW
Salidas  : data/processed/redes/pares_swow_rel{SUF}.csv, results/tables/redes_rq3_exploratorio{SUF}.csv
"""
import hashlib
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import swow  # noqa: E402

ROOT = swow.ROOT
OTHER = {"en": "es", "es": "en"}
MODO = sys.argv[1] if len(sys.argv) > 1 else "llm"
assert MODO in ("llm", "wordnet"), MODO
SUF = "" if MODO == "llm" else "_wordnet"
RNG = np.random.default_rng(20261106)
B = 2000


def plain(s):
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


cuecov = pd.read_csv(ROOT / "results/tables/redes_cobertura_cues.csv", keep_default_na=False)
cue_map = cuecov.set_index(["concept_id", "lang"]).swow_form.to_dict()
ps = pd.read_csv(ROOT / f"data/processed/redes/pares_swow{SUF}.csv", keep_default_na=False)
ps["cerc_otra_primera"] = pd.to_numeric(ps.cerc_otra_primera.replace("", np.nan))
items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")

cache = {}


def pct(lang, cue, resp):
    if not cue or not resp:
        return np.nan
    cues, x = swow.ppmi_space(lang)
    ic, ir = cues.get_indexer([cue, resp])
    if ic < 0 or ir < 0:
        return np.nan
    if (lang, ic) not in cache:
        cache[(lang, ic)] = np.sort((x @ x[ic].T).toarray().ravel())
    sims = cache[(lang, ic)]
    s = float(x[ic].multiply(x[ir]).sum())
    # rango medio (D-040): con side="left" los empates (sobre todo coseno 0) recibían el percentil más bajo
    return (np.searchsorted(sims, s, side="left") + np.searchsorted(sims, s, side="right")) / 2 / len(sims)


ps["pct_propia"] = [pct(p.lang, cue_map[(p.concept_id, p.lang)], p.resp_swow) for p in ps.itertuples()]
ps["pct_otra"] = [pct(OTHER[p.lang], cue_map[(p.concept_id, OTHER[p.lang])], p.trad_primera)
                  for p in ps.itertuples()]
ps["ventaja_otra"] = ps.pct_otra - ps.pct_propia
ps.to_csv(ROOT / f"data/processed/redes/pares_swow_rel{SUF}.csv", index=False)

rl = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
rl = rl[rl.is_missing.astype(str).str.upper() == "FALSE"].copy()
rl["pair_id"] = ["P" + hashlib.sha1(f"{l}|{c}|{plain(r)}".encode()).hexdigest()[:8]
                 for l, c, r in zip(rl.lang, rl.concept_id, rl.response_raw)]
extra = ["coincide_estimulo", "revisar", "ambigua_revisor", "fuera_rq3"] if MODO == "llm" else []
tok = rl.merge(ps[["pair_id", "pct_propia", "pct_otra", "ventaja_otra"] + extra], on="pair_id")
# comparaciones entre lenguas: solo parejas equivalentes (D-014) y con ambos percentiles
tok = tok[tok.concept_id.map(items.equivalencia).ne("no_equivalente") & tok.ventaja_otra.notna()]
if MODO == "llm":  # D-037: fuera de RQ3 los excluidos en la revisión (ya sin traducción)
    assert not (tok.fuera_rq3.astype(str) == "True").any()
subsets = [("todos", tok)]
if MODO == "llm":
    subsets += [("sin_coincide_estimulo", tok[tok.coincide_estimulo == ""]),
                ("sin_dudosas", tok[tok.revisar.astype(str) == "False"]),
                ("sin_ambiguas_revisor", tok[tok.ambigua_revisor.astype(str) == "False"])]


def boot_mean(d, col):
    by = d.groupby("child_id")[col].agg(["sum", "size"])
    s, n = by["sum"].values, by["size"].values
    idx = RNG.integers(0, len(by), (B, len(by)))
    reps = s[idx].sum(1) / n[idx].sum(1)
    return d[col].mean(), *np.percentile(reps, [2.5, 97.5])


rows = []
for sub, tk in subsets:
  groups = [((l, "todos"), g) for l, g in tk.groupby("lang")] + \
           [((l, str(gr)), g) for (l, gr), g in tk.groupby(["lang", "grade"])]
  for (lang, grade), d in groups:
    for col in ("pct_propia", "pct_otra", "ventaja_otra"):
        m, lo, hi = boot_mean(d, col)
        rows.append(dict(subconjunto=sub, lang=lang, grade=grade, medida=col, media=m, ic_inf=lo, ic_sup=hi,
                         respuestas=len(d), ninos=d.child_id.nunique()))
  # diferencia de ventajas EN − ES (niño como unidad de remuestreo; mismos niños en ambas lenguas)
  for grade, d in [("todos", tk)] + [(str(g), x) for g, x in tk.groupby("grade")]:
    w = d.groupby(["child_id", "lang"]).ventaja_otra.agg(["sum", "size"]).unstack()
    w = w.dropna()
    s_en, n_en, s_es, n_es = (w[("sum", "en")].values, w[("size", "en")].values,
                              w[("sum", "es")].values, w[("size", "es")].values)
    est = s_en.sum() / n_en.sum() - s_es.sum() / n_es.sum()
    idx = RNG.integers(0, len(w), (B, len(w)))
    reps = s_en[idx].sum(1) / n_en[idx].sum(1) - s_es[idx].sum(1) / n_es[idx].sum(1)
    lo, hi = np.percentile(reps, [2.5, 97.5])
    rows.append(dict(subconjunto=sub, lang="en−es", grade=grade, medida="dif_ventaja_otra", media=est,
                     ic_inf=lo, ic_sup=hi, respuestas=len(d), ninos=len(w)))
out = pd.DataFrame(rows).round(3)
out.to_csv(ROOT / f"results/tables/redes_rq3_exploratorio{SUF}.csv", index=False)
print(out.to_string(index=False))
