"""13_rq3_datos (RQ3; SAP sdd/plans/rq3.md, D-036, T2)

Tabla por respuesta (niño × concepto × orden) para los modelos de RQ3 (13_rq3_modelos.R):
  - pct_propia, pct_otra (06c) y su versión logit (recorte a [0,005; 0,995]);
    ventaja_logit = logit(pct_otra) − logit(pct_propia)  (VD de A1);
  - pct_otra_max: percentil del máximo entre traducción y alternativa (S3);
  - cerc, cerc_otra: cosenos brutos; z_propia_red, z_otra_red: z del coseno respecto a los cosenos
    del estímulo con todos los nodos de su red (S6b);
  - arista, arista_otra (A2);
  - banderas: coincide_estimulo (S1), revisar / ambigua_revisor (S2), es_estimulo (S7),
    equivalencia (S4), resp_order (S5);
  - A3: pct_vecino = percentil, en SWOW-RP, de la cercanía entre el vecino de forma del estímulo
    inglés (D-039) y la respuesta en español: la traducción en las respuestas inglesas y la propia
    respuesta en las españolas (control). conjunto_vecino = principal / sensibilidad.
Fuera: respuestas vacías y pares fuera de RQ3 (no interpretables, sin traducción, excluidos en la
revisión; D-037, D-038). Las filas sin percentil quedan con NaN (se filtran en R según el análisis).

Entradas: data/processed/responses_long.csv, items.csv, redes/pares_swow_rel.csv,
          redes/llm/traduccion_llm_v2.csv, redes/vecinos_forma.csv, SWOW
Salida  : data/processed/redes/rq3_respuestas.csv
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
EPS = 0.005


def plain(s):
    return unicodedata.normalize("NFKD", str(s).strip().lower()).encode("ascii", "ignore").decode()


def logit(p):
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


cache = {}


def sims_sorted(lang, word):
    cues, x = swow.ppmi_space(lang)
    i = cues.get_indexer([word])[0]
    if i < 0:
        return None, None
    if (lang, i) not in cache:
        cache[(lang, i)] = np.sort((x @ x[i].T).toarray().ravel())
    return i, cache[(lang, i)]


def pct_pair(lang, a, b):
    """Percentil de cos(a, b) entre los cosenos de a con todos los nodos (como 06c)."""
    if not a or not b:
        return np.nan
    cues, x = swow.ppmi_space(lang)
    ia, s = sims_sorted(lang, a)
    ib = cues.get_indexer([b])[0]
    if ia is None or ib < 0:
        return np.nan
    v = float(x[ia].multiply(x[ib]).sum())
    return (np.searchsorted(s, v, side="left") + np.searchsorted(s, v, side="right")) / 2 / len(s)


def pct_val(lang, a, v):
    if not a or pd.isna(v):
        return np.nan
    ia, s = sims_sorted(lang, a)
    if ia is None:
        return np.nan
    return (np.searchsorted(s, v, side="left") + np.searchsorted(s, v, side="right")) / 2 / len(s)


items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
cuecov = pd.read_csv(ROOT / "results/tables/redes_cobertura_cues.csv", keep_default_na=False)
cue_map = cuecov.set_index(["concept_id", "lang"]).swow_form.to_dict()
ps = pd.read_csv(ROOT / "data/processed/redes/pares_swow_rel.csv", keep_default_na=False)
for c in ("cerc", "cerc_otra_primera", "cerc_otra_max", "pct_propia", "pct_otra", "ventaja_otra"):
    ps[c] = pd.to_numeric(ps[c].replace("", np.nan))
tr = pd.read_csv(ROOT / "data/processed/redes/llm/traduccion_llm_v2.csv", keep_default_na=False)
tr = tr.set_index("pair_id")
ps = ps[ps.fuera_rq3.astype(str) != "True"].copy()

# S3: percentil del máximo entre traducción y alternativa
ps["pct_otra_max"] = [pct_val(OTHER[p.lang], cue_map[(p.concept_id, OTHER[p.lang])], p.cerc_otra_max)
                      for p in ps.itertuples()]
# S6b: z del coseno respecto a los cosenos del estímulo con TODOS los nodos de la red (análogo
# paramétrico del percentil). Estandarizar con las respuestas de los niños anula la diferencia entre
# lenguas por construcción (revisado el 2026-11-17).
def zred(lang, cue, v):
    if not cue or pd.isna(v):
        return np.nan
    i, srt = sims_sorted(lang, cue)
    if i is None:
        return np.nan
    return (v - srt.mean()) / srt.std()


ps["z_propia_red"] = [zred(p.lang, cue_map[(p.concept_id, p.lang)], p.cerc) for p in ps.itertuples()]
ps["z_otra_red"] = [zred(OTHER[p.lang], cue_map[(p.concept_id, OTHER[p.lang])], p.cerc_otra_primera)
                    for p in ps.itertuples()]
# S7: la respuesta es uno de los 95 estímulos de su lengua (otro concepto)
est = {"en": set(items.cue_en.map(plain)), "es": set(items.cue_es.map(plain))}
ps["interpretacion"] = ps.pair_id.map(tr.interpretacion)
ps["es_estimulo"] = [plain(i) in est[l] for i, l in zip(ps.interpretacion, ps.lang)]

# A3: vecino de forma
vec = pd.read_csv(ROOT / "data/processed/redes/vecinos_forma.csv")
vec = vec.merge(items.reset_index()[["concept_id", "cue_en"]], on="cue_en")
vmap = vec.set_index("concept_id")
ps["vecino"] = ps.concept_id.map(vmap.vecino).fillna("")
ps["conjunto_vecino"] = ps.concept_id.map(vmap.conjunto).fillna("")
ps["palabra_es"] = np.where(ps.lang == "en", ps.trad_primera, ps.resp_swow)
ps["pct_vecino"] = [pct_pair("es", swow.to_swow(v, "es") or v, w) if v else np.nan
                    for v, w in zip(ps.vecino, ps.palabra_es)]
# el vecino como respuesta literal (la propia palabra española, o su traducción)
ps["es_vecino"] = [bool(v) and plain(w) == plain(v) for v, w in zip(ps.vecino, ps.palabra_es)]

# tokens
rl = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
rl = rl[rl.is_missing.astype(str).str.upper() == "FALSE"].copy()
rl["pair_id"] = ["P" + hashlib.sha1(f"{l}|{c}|{plain(r)}".encode()).hexdigest()[:8]
                 for l, c, r in zip(rl.lang, rl.concept_id, rl.response_raw)]
keep = ["pair_id", "pct_propia", "pct_otra", "pct_otra_max", "z_propia_red", "z_otra_red", "cerc", "cerc_otra_primera", "arista", "arista_otra",
        "coincide_estimulo", "revisar", "ambigua_revisor", "es_estimulo", "vecino", "conjunto_vecino", "pct_vecino",
        "es_vecino"]
d = rl.merge(ps[keep], on="pair_id", how="inner")
d = d.rename(columns={"cerc_otra_primera": "cerc_otra"})
d["equivalencia"] = d.concept_id.map(items.equivalencia)
d["pos"] = d.concept_id.map(items.pos_prevista)
d["curso_c"] = d.grade.astype(int) - 5
d["lengua"] = np.where(d.lang == "en", 0.5, -0.5)
d["logit_propia"] = logit(d.pct_propia)
d["logit_otra"] = logit(d.pct_otra)
d["ventaja_logit"] = d.logit_otra - d.logit_propia
d["logit_otra_max"] = logit(d.pct_otra_max)
d["ventaja_logit_max"] = d.logit_otra_max - d.logit_propia
d["logit_vecino"] = logit(d.pct_vecino)
for c in ("arista", "arista_otra", "revisar", "ambigua_revisor", "es_estimulo", "es_vecino"):
    d[c] = d[c].astype(str).eq("True").astype(int)
cols = ["child_id", "grade", "curso_c", "group", "list", "lang", "lengua", "concept_id", "cue", "resp_order", "pair_id",
        "equivalencia", "pos", "pct_propia", "pct_otra", "pct_otra_max", "logit_propia", "logit_otra", "ventaja_logit",
        "ventaja_logit_max", "z_propia_red", "z_otra_red", "cerc", "cerc_otra", "arista", "arista_otra", "coincide_estimulo", "revisar",
        "ambigua_revisor", "es_estimulo", "vecino", "conjunto_vecino", "pct_vecino", "logit_vecino", "es_vecino"]
d = d[cols].sort_values(["child_id", "lang", "concept_id", "resp_order"])
d.to_csv(ROOT / "data/processed/redes/rq3_respuestas.csv", index=False)

a1 = d[d.equivalencia.ne("no_equivalente") & d.ventaja_logit.notna()]
print("Respuestas:", len(d), "| A1 (85 conceptos, ambos percentiles):", len(a1), a1.groupby("lang").size().to_dict(),
      "conceptos:", a1.concept_id.nunique(), "niños:", a1.child_id.nunique())
print(a1.groupby("lang")[["pct_propia", "pct_otra", "ventaja_logit"]].mean().round(3))
a3 = d[d.vecino.ne("") & d.pct_vecino.notna()]
print("A3:", a3.groupby(["conjunto_vecino", "lang"]).size().to_dict())
print(a3.groupby(["conjunto_vecino", "lang"]).pct_vecino.mean().round(3))
print(a3[a3.conjunto_vecino == "principal"].groupby(["cue", "lang"]).pct_vecino.agg(["mean", "size"]).round(3).to_string())
print("es_vecino:", d[d.vecino.ne("")].groupby(["lang", "cue"]).es_vecino.sum().loc[lambda s: s > 0].to_dict())
