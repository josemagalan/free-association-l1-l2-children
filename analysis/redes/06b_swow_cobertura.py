"""06b_swow_cobertura (PROTOTIPO, capa de redes RQ3-RQ4)

¿Sirven SWOW-EN18 y SWOW-RP22 como redes de referencia para nuestros datos?
  1. Cobertura de los 95 estímulos en cada red.
  2. Para cada par (lengua, estímulo, respuesta) del niño:
     - misma lengua: ¿la respuesta es un nodo de la red? ¿es una asociación adulta
       directa de ese estímulo? cercanía coseno PPMI estímulo-respuesta;
     - otra lengua (vía traducción): lo mismo con el estímulo traducido (pareja de
       cue_alignment) y la traducción de la respuesta.
       Modo `llm` (por defecto; D-028, D-035): traducción en contexto v2 (06f). `trad_primera`
       = la traducción elegida si es nodo (sin recurrir a la alternativa); `cerc_otra_max` =
       máximo entre traducción y alternativa. En la red propia se busca primero la
       interpretación (ortografía corregida, lema) y después la forma normalizada (06a).
       Los pares no interpretables o sin traducción quedan sin valor en la otra red.
       Modo `wordnet` (prototipo, 06a): primera candidata que es nodo o máxima entre candidatas.
  3. Resúmenes ponderados por respuestas (tokens), por lengua y curso.

Es exploratorio: sirve para decidir el diseño de RQ3/RQ4, no para contrastar hipótesis.
Uso      : python 06b_swow_cobertura.py [llm|wordnet]
Entradas : data/processed/redes/traducciones_auto.csv, data/processed/redes/llm/traduccion_llm_v2.csv,
           data/processed/items.csv, data/processed/responses_long.csv, data/external/swow/*.zip
Salidas  : data/processed/redes/pares_swow{SUF}.csv (privado: estadísticos derivados)
           results/tables/redes_cobertura_cues.csv, results/tables/redes_cobertura_pares{SUF}.csv
           con SUF = "" (llm) o "_wordnet"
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


def plain(s: str) -> str:
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


items = pd.read_csv(ROOT / "data/processed/items.csv")
tr = pd.read_csv(ROOT / "data/processed/redes/traducciones_auto.csv", keep_default_na=False)
if MODO == "llm":
    v2 = pd.read_csv(ROOT / "data/processed/redes/llm/traduccion_llm_v2.csv", keep_default_na=False)
    v2 = v2[["pair_id", "interpretacion", "traduccion", "alternativa", "coincide_estimulo",
             "no_interpretable", "sin_traduccion", "revisar", "fuera_rq3", "ambigua_revisor"]]
    tr = tr.merge(v2, on="pair_id", how="left", validate="one_to_one")
    assert tr.loc[tr.excluida == "", "traduccion"].notna().all(), "pares válidos sin traducción v2"
    tr = tr.fillna("")

# 1. estímulos
cue_rows = []
for it in items.itertuples():
    for lang, cue in (("en", it.cue_en), ("es", it.cue_es)):
        s = swow.to_swow(cue.strip().lower(), lang)
        cues, _ = swow.ppmi_space(lang)
        cue_rows.append(dict(concept_id=it.concept_id, lang=lang, cue=cue, swow_form=s or "",
                             en_red=s is not None and s in cues, equivalencia=it.equivalencia))
cuecov = pd.DataFrame(cue_rows)
cuecov.to_csv(ROOT / "results/tables/redes_cobertura_cues.csv", index=False)
print("Estímulos presentes como cue en la red adulta:")
print(cuecov.groupby("lang").en_red.agg(["sum", "size"]).to_string())
print("Ausentes:", cuecov[~cuecov.en_red][["lang", "cue"]].values.tolist())
cue_map = cuecov.set_index(["concept_id", "lang"]).swow_form.to_dict()

# 2. pares
edges = {l: set(map(tuple, swow.strength(l)[["cue", "response"]].values)) for l in ("en", "es")}
cueset = {l: set(swow.ppmi_space(l)[0]) for l in ("en", "es")}
rows = []
for p in tr[tr.excluida == ""].itertuples():
    L, O = p.lang, OTHER[p.lang]
    c, c_o = cue_map[(p.concept_id, L)], cue_map[(p.concept_id, O)]
    if MODO == "llm":
        r = (swow.to_swow(p.interpretacion.lower(), L) if p.interpretacion else None) \
            or swow.to_swow(p.resp_norm, L) or swow.to_swow(p.resp_lema, L)
        t1 = swow.to_swow(p.traduccion.lower(), O) if p.traduccion else None
        t2 = swow.to_swow(p.alternativa.lower(), O) if p.alternativa else None
        cands = [t for t in dict.fromkeys([t1, t2]) if t]
        nodes_o = [t for t in cands if t in cueset[O]]
        sims_o = [swow.cosine(O, c_o, t) for t in nodes_o] if c_o else []
        prim = t1 if (t1 and t1 in cueset[O]) else ""
        sim_prim = swow.cosine(O, c_o, prim) if (prim and c_o) else np.nan
        extra = dict(coincide_estimulo=p.coincide_estimulo, revisar=p.revisar,
                     ambigua_revisor=str(p.ambigua_revisor) == "True", fuera_rq3=str(p.fuera_rq3) == "True")
    else:
        r = swow.to_swow(p.resp_norm, L) or swow.to_swow(p.resp_lema, L)
        cands = [swow.to_swow(t, O) for t in p.traducciones.split("|") if t]
        cands = [t for t in dict.fromkeys(cands) if t]
        nodes_o = [t for t in cands if t in cueset[O]]
        sims_o = [swow.cosine(O, c_o, t) for t in nodes_o] if c_o else []
        prim = nodes_o[0] if nodes_o else ""
        sim_prim = sims_o[0] if sims_o else np.nan
        extra = {}
    rows.append(dict(
        pair_id=p.pair_id, lang=L, concept_id=p.concept_id, n_tokens=p.n_tokens,
        resp_swow=r or "", nodo=bool(r and r in cueset[L]), arista=bool(r and (c, r) in edges[L]),
        cerc=swow.cosine(L, c, r) if (r and c) else np.nan,
        trad_primera=prim, nodo_otra=bool(prim) if MODO == "llm" else bool(nodes_o),
        arista_otra=any((c_o, t) in edges[O] for t in cands),
        cerc_otra_primera=sim_prim,
        cerc_otra_max=max(sims_o) if sims_o else np.nan, **extra))
ps = pd.DataFrame(rows)
ps.to_csv(ROOT / f"data/processed/redes/pares_swow{SUF}.csv", index=False)

# 3. resumen por lengua y curso (ponderado por respuestas)
rl = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
rl = rl[rl.is_missing.astype(str).str.upper() == "FALSE"].copy()
rl["pair_id"] = ["P" + hashlib.sha1(f"{l}|{c}|{plain(r)}".encode()).hexdigest()[:8]
                 for l, c, r in zip(rl.lang, rl.concept_id, rl.response_raw)]
tok = rl.merge(ps.drop(columns=["lang", "concept_id", "n_tokens"]), on="pair_id", how="inner",
               suffixes=("", "_par"))
assert len(tok) == ps.n_tokens.sum(), (len(tok), ps.n_tokens.sum())


def summ(d):
    return pd.Series(dict(
        respuestas=len(d), nodo=d.nodo.mean(), arista=d.arista.mean(),
        cerc_media=d.cerc.mean(), cerc_n=d.cerc.notna().sum(),
        nodo_otra=d.nodo_otra.mean(), arista_otra=d.arista_otra.mean(),
        cerc_otra_primera=d.cerc_otra_primera.mean(), cerc_otra_max=d.cerc_otra_max.mean(),
        cerc_otra_n=d.cerc_otra_primera.notna().sum()))


tab = pd.concat([tok.groupby("lang").apply(summ).assign(grade="todos").reset_index(),
                 tok.groupby(["lang", "grade"]).apply(summ).reset_index()])
tab = tab.round(3)
tab.to_csv(ROOT / f"results/tables/redes_cobertura_pares{SUF}.csv", index=False)
print(tab.to_string(index=False))
