"""14_ancla_redes (RQ3, enmienda 1: ancla adulta; D-041)

Modo `preparar`:
  - Lee los ficheros por participante de SWOW (EN: R100; RP: R70) y asigna cada participante,
    por hash con semilla fija, a la parte de RED (80 %) o de ANCLA (20 %).
  - Reconstruye la tabla cue-respuesta (R1-R3) de la parte de red, para todos los estímulos de SWOW,
    y comprueba que la reconstrucción con TODOS los participantes reproduce la tabla oficial.
  - Extrae R1 y R2 de los participantes del ancla para nuestros estímulos y escribe los pares únicos
    que hay que traducir (reutilizando la traducción de los niños cuando el par coincide).
Modo `medidas` (después de traducir):
  - Espacios PPMI de la parte de red (mismo procedimiento que swow.ppmi_space).
  - Para niños y adultos del ancla: percentil (rango medio, D-040) estímulo-respuesta en la red propia
    y estímulo equivalente-traducción en la otra red; asociación directa en cada red; percentil del
    vecino de forma (D-039) en la red española.

Licencia de SWOW (CC BY-NC-ND): las tablas reconstruidas y las respuestas/traducciones de los adultos
NO se publican; se guardan en data/private/ancla/ (fuera de git). Al repositorio solo van estadísticos.
Uso: python 14_ancla_redes.py preparar | medidas
S11 (D-044): RQ3_SEMILLA=S11-20261117 python 14_ancla_redes.py preparar | medidas -> data/private/ancla_s11/ y
tablas con sufijo _s11; reutiliza también las traducciones del primer ancla (mismo pair_id).
"""
import hashlib
import os
import sys
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, str(Path(__file__).parent))
import swow  # noqa: E402

ROOT = swow.ROOT
SEED = os.environ.get("RQ3_SEMILLA", "20261117")
S11 = SEED != "20261117"
SUF = "_s11" if S11 else ""
PRIV0 = ROOT / "data/private/ancla"
PRIV = ROOT / ("data/private/ancla_s11" if S11 else "data/private/ancla")
PRIV.mkdir(parents=True, exist_ok=True)
FRAC_ANCLA = 0.2
FILES = {"en": ("SWOW-EN18.zip", "SWOW-EN.R100.20180827.csv"), "es": ("SWOW-RP22.zip", "SWOWRP.R70.20220426.csv")}
BASURA = {"", "na", "no more responses", "unknown word", "#missing"}
MODELO = "Claude (Anthropic), claude-opus-5-5 según el entorno de Cowork"
FECHA_TRAD = "2026-11-17"
OTHER = {"en": "es", "es": "en"}


def plain(s):
    return unicodedata.normalize("NFKD", str(s).strip().lower()).encode("ascii", "ignore").decode()


def ancla(pid, seed=None):
    return int(hashlib.sha1(f"{seed or SEED}|{pid}".encode()).hexdigest(), 16) % 1000 < FRAC_ANCLA * 1000


def ancla0(pid):
    return ancla(pid, "20261117")


def ancla0_ids():
    return set(pd.read_csv(PRIV0 / "traduccion_ancla.csv", usecols=["pair_id"]).pair_id)


def leer(lang):
    zf, member = FILES[lang]
    swow.check_zip(zf)
    with zipfile.ZipFile(swow.SWOW_DIR / zf).open(member) as f:
        d = pd.read_csv(f, usecols=["participantID", "cue", "R1", "R2", "R3"], dtype=str, keep_default_na=False)
    d["cue"] = d.cue.str.lower()
    d["parte"] = np.where([ancla(p) for p in d.participantID], "ancla", "red")
    return d


def tabla(d):
    t = pd.concat([d[["cue", r]].rename(columns={r: "response"}) for r in ("R1", "R2", "R3")])
    t["response"] = t.response.str.lower()
    t = t[~t.response.isin(BASURA)]
    return t.groupby(["cue", "response"]).size().rename("R123").reset_index()


def ppmi(d):
    """Igual que swow.ppmi_space, pero a partir de una tabla cue-response-R123."""
    cues = pd.Index(sorted(d.cue.unique()))
    d = d[d.response.isin(cues)]
    i, j = cues.get_indexer(d.cue), cues.get_indexer(d.response)
    m = sp.csr_matrix((d.R123.astype(float).values, (i, j)), shape=(len(cues), len(cues)))
    p = sp.diags(1 / np.maximum(m.sum(1).A1, 1)) @ m
    col = p.sum(0).A1 / p.shape[0]
    p = p.tocoo()
    pmi = np.log2(p.data / col[p.col])
    keep = pmi > 0
    x = sp.csr_matrix((pmi[keep], (p.row[keep], p.col[keep])), shape=p.shape)
    norms = np.sqrt(x.multiply(x).sum(1).A1)
    x = sp.diags(1 / np.maximum(norms, 1e-12)) @ x
    return cues, x.tocsr()


def preparar():
    cc = pd.read_csv(ROOT / "results/tables/redes_cobertura_cues.csv", keep_default_na=False)
    items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
    trn = pd.read_csv(ROOT / "data/processed/redes/llm/traduccion_llm_v2.csv", keep_default_na=False)
    trn["k"] = [f"{l}|{plain(e)}|{plain(r)}" for l, e, r in zip(trn.lang, trn.estimulo, trn.respuesta)]
    reuse = trn.drop_duplicates("k").set_index("k")
    resumen, pares = [], []
    for L in ("en", "es"):
        d = leer(L)
        # comprobación: con todos los participantes se reproduce la tabla oficial
        tod = tabla(d).merge(swow.strength(L), on=["cue", "response"], how="outer", suffixes=("_rec", "_of")).fillna(0)
        r = np.corrcoef(tod.R123_rec, tod.R123_of)[0, 1]
        iguales = (tod.R123_rec == tod.R123_of).mean()
        if r < 0.99:
            sys.exit(f"{L}: la reconstrucción no reproduce la tabla oficial (r = {r:.4f})")
        # mismos estímulos que la red oficial (la reconstrucción añadía variantes como «colour»)
        red = tabla(d[d.parte == "red"])
        red = red[red.cue.isin(set(swow.strength(L).cue))]
        red.to_csv(PRIV / f"strength_red_{L}.csv.gz", index=False)
        cmap = cc[(cc.lang == L) & (cc.swow_form != "")].set_index("swow_form").concept_id
        a = d[(d.parte == "ancla") & d.cue.isin(cmap.index)]
        tok = pd.concat([a[["participantID", "cue", r_]].rename(columns={r_: "respuesta"}).assign(resp_order=k + 1)
                         for k, r_ in enumerate(("R1", "R2"))])
        tok = tok[~tok.respuesta.str.lower().isin(BASURA)].copy()
        tok["concept_id"] = tok.cue.map(cmap)
        tok["lang"] = L
        tok["estimulo"] = tok.concept_id.map(items.cue_en if L == "en" else items.cue_es)
        tok["estimulo_otra"] = tok.concept_id.map(items.cue_es if L == "en" else items.cue_en)
        tok["pair_id"] = ["A" + hashlib.sha1(f"{L}|{c}|{plain(x)}".encode()).hexdigest()[:8]
                          for c, x in zip(tok.concept_id, tok.respuesta)]
        tok.to_csv(PRIV / f"ancla_tokens_{L}.csv", index=False)
        u = (tok.groupby(["pair_id", "lang", "concept_id", "estimulo", "estimulo_otra"])
             .agg(respuesta=("respuesta", lambda s: s.str.strip().str.lower().value_counts().index[0]),
                  n_tokens=("respuesta", "size")).reset_index())
        u["k"] = [f"{l}|{plain(e)}|{plain(x)}" for l, e, x in zip(u.lang, u.estimulo, u.respuesta)]
        u["reutiliza"] = u.k.isin(reuse.index)
        if S11:
            u["reutiliza_ancla"] = ~u.reutiliza & u.pair_id.isin(ancla0_ids())
        pares.append(u)
        resumen.append(dict(lang=L, participantes=d.participantID.nunique(),
                            participantes_ancla=d.loc[d.parte == "ancla", "participantID"].nunique(),
                            cor_reconstruccion=round(r, 5), prop_celdas_identicas=round(iguales, 4),
                            pares_red=len(red), estimulos=tok.concept_id.nunique(), tokens_ancla=len(tok),
                            participantes_ancla_por_estimulo=round(a.groupby("cue").size().median(), 1),
                            pares_unicos=len(u), reutilizados=int(u.reutiliza.sum()),
                            **(dict(reutilizados_ancla=int(u.reutiliza_ancla.sum()),
                                    participantes_ancla_en_ancla0=round(d.loc[d.parte == "ancla", "participantID"]
                                                                        .drop_duplicates().map(ancla0).mean(), 4))
                               if S11 else {})))
    u = pd.concat(pares)
    u.to_csv(PRIV / "pares_ancla.csv", index=False)
    nuevos = u[~u.reutiliza & ~(u.reutiliza_ancla if S11 else False)].sort_values(["lang", "estimulo", "respuesta"])
    nuevos[["pair_id", "lang", "estimulo", "estimulo_otra", "respuesta", "n_tokens"]].to_csv(
        PRIV / "pares_ancla_a_traducir.csv", index=False)
    res = pd.DataFrame(resumen)
    res.to_csv(ROOT / f"results/tables/rq3_ancla_preparacion{SUF}.csv", index=False)
    print(res.to_string(index=False))
    print("A traducir:", len(nuevos), nuevos.groupby("lang").size().to_dict())


CONF = {"a": "alta", "m": "media", "b": "baja"}
SUELTO = ("aislad", "letra suelta", "conjunción aislada")


def traducciones_ancla():
    """Une los lotes del ancla y las traducciones reutilizadas de los niños."""
    rows = []
    for f in sorted((PRIV / "lotes").glob("lote_*.txt")):
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            p = line.split("|")
            if len(p) != 6 or p[4] not in CONF:
                sys.exit(f"{f.name}:{i}: línea mal formada: {line!r}")
            rows.append(dict(pair_id=p[0], interpretacion=p[1].strip(), traduccion=p[2].strip(),
                             alternativa=p[3].strip(), confianza=CONF[p[4]], nota=p[5].strip()))
    t = pd.DataFrame(rows, columns=["pair_id", "interpretacion", "traduccion", "alternativa", "confianza", "nota"])
    u = pd.read_csv(PRIV / "pares_ancla.csv", keep_default_na=False)
    ra = u.reutiliza_ancla.astype(str) == "True" if S11 else pd.Series(False, index=u.index)
    nuevos = u[(u.reutiliza.astype(str) != "True") & ~ra]
    assert set(t.pair_id) == set(nuevos.pair_id) and t.pair_id.is_unique, "lotes del ancla incompletos"
    t = nuevos.merge(t, on="pair_id")
    t["interpretacion"] = [r if i == "=" else i for i, r in zip(t.interpretacion, t.respuesta)]
    trn = pd.read_csv(ROOT / "data/processed/redes/llm/traduccion_llm_v2.csv", keep_default_na=False)
    trn["k"] = [f"{l}|{plain(e)}|{plain(r)}" for l, e, r in zip(trn.lang, trn.estimulo, trn.respuesta)]
    trn = trn.drop_duplicates("k").set_index("k")
    re_ = u[u.reutiliza.astype(str) == "True"].copy()
    for c in ("interpretacion", "traduccion", "alternativa", "confianza", "nota"):
        re_[c] = re_.k.map(trn[c])
    re_["fuera_nino"] = re_.k.map(trn.fuera_rq3).astype(str) == "True"
    t["fuera_nino"] = False
    t["origen"], re_["origen"] = "nuevo", "ninos"
    if S11:
        a0 = pd.read_csv(PRIV0 / "traduccion_ancla.csv", keep_default_na=False).set_index("pair_id")
        r0 = u[ra].copy()
        for c in ("interpretacion", "traduccion", "alternativa", "confianza", "nota", "fuera_nino"):
            r0[c] = r0.pair_id.map(a0[c])
        r0["fuera_nino"] = r0.fuera_nino.astype(str) == "True"
        r0["origen"] = "ancla0"
        t = pd.concat([t, r0], ignore_index=True)
    t = pd.concat([t, re_], ignore_index=True)
    t["revisar"] = t.confianza.ne("alta")
    t["fuera_rq3"] = (t.interpretacion.eq("") | t.traduccion.eq("") | t.fuera_nino
                      | t.nota.str.contains("|".join(SUELTO)))
    t["reutiliza"] = t.origen == "ninos"
    t["instrucciones"] = np.where(t.reutiliza, "v2 (niños, con revisión humana)", "v2 (sin revisión humana)")
    t["modelo"], t["fecha"] = MODELO, np.where(t.reutiliza, "2026-11-10", FECHA_TRAD)
    (t if S11 else t.drop(columns="origen")).to_csv(PRIV / "traduccion_ancla.csv", index=False)
    return t


def medidas():
    items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
    cc = pd.read_csv(ROOT / "results/tables/redes_cobertura_cues.csv", keep_default_na=False)
    cue_map = cc.set_index(["concept_id", "lang"]).swow_form.to_dict()
    esp, edges, cache = {}, {}, {}
    for L in ("en", "es"):
        st = pd.read_csv(PRIV / f"strength_red_{L}.csv.gz", keep_default_na=False, dtype={"cue": str, "response": str})
        esp[L] = ppmi(st)
        edges[L] = set(zip(st.cue, st.response))

    def srt(L, w):
        cues, x = esp[L]
        i = cues.get_indexer([w])[0]
        if i < 0:
            return None, None
        if (L, i) not in cache:
            cache[(L, i)] = np.sort((x @ x[i].T).toarray().ravel())
        return i, cache[(L, i)]

    def medir(L, cue, w):
        """(coseno, percentil con rango medio) de w respecto a cue en la red L (parte de red)."""
        if not cue or not w:
            return np.nan, np.nan
        cues, x = esp[L]
        ic, s = srt(L, cue)
        iw = cues.get_indexer([w])[0]
        if ic is None or iw < 0:
            return np.nan, np.nan
        v = float(x[ic].multiply(x[iw]).sum())
        return v, (np.searchsorted(s, v, "left") + np.searchsorted(s, v, "right")) / 2 / len(s)

    vec = pd.read_csv(ROOT / "data/processed/redes/vecinos_forma.csv")
    vec = vec.merge(items.reset_index()[["concept_id", "cue_en"]], on="cue_en").set_index("concept_id")
    est = {"en": set(items.cue_en.map(plain)), "es": set(items.cue_es.map(plain))}

    def fila(L, cid, interp, extra_own, trad):
        O = OTHER[L]
        c, co = cue_map.get((cid, L), ""), cue_map.get((cid, O), "")
        r = None
        for w in [interp.lower() if interp else ""] + list(extra_own):
            if w:
                r = swow.to_swow(w, L)
                if r:
                    break
        t = swow.to_swow(trad.lower(), O) if trad else None
        cp, pp = medir(L, c, r)
        cot, po = medir(O, co, t)
        v = vec.vecino.get(cid, "")
        w_es = t if L == "en" else r
        _, pv = medir("es", swow.to_swow(v, "es") or v, w_es) if v else (np.nan, np.nan)
        return dict(resp_swow=r or "", trad_swow=t or "", cerc=cp, pct_propia=pp, cerc_otra=cot, pct_otra=po,
                    arista=int(bool(r) and (c, r) in edges[L]), arista_otra=int(bool(t) and (co, t) in edges[O]),
                    vecino=v, conjunto_vecino=vec.conjunto.get(cid, ""), pct_vecino=pv,
                    es_estimulo=int(plain(interp) in est[L]), palabra_es=(trad if L == "en" else interp))

    # niños: mismas respuestas que la v1 (rq3_respuestas.csv), medidas en las redes de la parte de red
    k = pd.read_csv(ROOT / "data/processed/redes/rq3_respuestas.csv", keep_default_na=False)
    trn = pd.read_csv(ROOT / "data/processed/redes/llm/traduccion_llm_v2.csv", keep_default_na=False).set_index("pair_id")
    aut = pd.read_csv(ROOT / "data/processed/redes/traducciones_auto.csv", keep_default_na=False).set_index("pair_id")
    mk = {}
    for p in k.drop_duplicates("pair_id").itertuples():
        mk[p.pair_id] = fila(p.lang, p.concept_id, trn.interpretacion[p.pair_id],
                             (aut.resp_norm.get(p.pair_id, ""), aut.resp_lema.get(p.pair_id, "")),
                             trn.traduccion[p.pair_id])
    mk = pd.DataFrame.from_dict(mk, orient="index")
    kn = k[["child_id", "grade", "curso_c", "lang", "lengua", "concept_id", "resp_order", "pair_id", "equivalencia",
            "coincide_estimulo", "revisar", "ambigua_revisor"]].join(mk, on="pair_id")
    kn["grupo"], kn["participante"] = "ninos", kn.child_id
    # adultos del ancla
    t = traducciones_ancla()
    ta = t[~t.fuera_rq3].set_index("pair_id")
    ma = {p: fila(r.lang, r.concept_id, r.interpretacion, (r.respuesta,), r.traduccion) for p, r in ta.iterrows()}
    ma = pd.DataFrame.from_dict(ma, orient="index")
    ma["coincide_estimulo"] = [("propio" if plain(tr) == plain(eo) else "otro" if plain(tr) in est[OTHER[l]] else "")
                               for tr, eo, l in zip(ta.traduccion, ta.estimulo_otra, ta.lang)]
    ma["revisar"] = ta.revisar.astype(int)
    tok = pd.concat([pd.read_csv(PRIV / f"ancla_tokens_{L}.csv", keep_default_na=False, dtype=str) for L in ("en", "es")])
    tok = tok[tok.pair_id.isin(ta.index)].copy()
    tok["resp_order"] = tok.resp_order.astype(int)
    an = tok[["participantID", "lang", "concept_id", "resp_order", "pair_id"]].join(ma, on="pair_id")
    an["grupo"], an["participante"] = "adultos", "A" + an.participantID.astype(str)
    an["equivalencia"] = an.concept_id.map(items.equivalencia)
    an["lengua"] = np.where(an.lang == "en", 0.5, -0.5)
    an["ambigua_revisor"] = 0
    d = pd.concat([kn, an.drop(columns="participantID")], ignore_index=True)
    eps = 0.005
    lg = lambda p: np.log(np.clip(p, eps, 1 - eps) / (1 - np.clip(p, eps, 1 - eps)))  # noqa: E731
    d["ventaja_logit"] = lg(d.pct_otra) - lg(d.pct_propia)
    d["logit_vecino"] = lg(d.pct_vecino)
    d["cero"] = ((d.cerc == 0) | (d.cerc_otra == 0)).astype(int)
    d["grupo_c"] = np.where(d.grupo == "ninos", 0.5, -0.5)
    d.to_csv(PRIV / "rq3_ancla_respuestas.csv", index=False)
    # resumen publicable (solo estadísticos agregados)
    A = d[d.equivalencia.ne("no_equivalente") & d.ventaja_logit.notna()]
    res = (A.groupby(["grupo", "lang"]).agg(respuestas=("ventaja_logit", "size"), participantes=("participante", "nunique"),
                                             conceptos=("concept_id", "nunique"), pct_propia=("pct_propia", "mean"),
                                             pct_otra=("pct_otra", "mean"), ventaja_logit=("ventaja_logit", "mean"),
                                             arista=("arista", "mean"), arista_otra=("arista_otra", "mean"),
                                             prop_cero=("cero", "mean"), prop_revisar=("revisar", "mean")).round(4))
    res.to_csv(ROOT / f"results/tables/rq3_ancla_descriptivos{SUF}.csv")
    print(res.to_string())
    print("Fuera del ancla:", int(t.fuera_rq3.sum()), "de", len(t), "pares; reutilizados:", int(t.reutiliza.sum()))


def placebo(R=500):
    """Comprobación post hoc de A3 (no prevista en la enmienda; D-042). Estadístico = media entre conceptos de la
    diferencia en diferencias por concepto (la misma que el análisis principal de A3 por concepto); solo
    conceptos con las cuatro celdas (sin *costa*: no hay adultos hispanohablantes de *costar*).: el mismo contraste niños − adultos con
    palabras españolas al azar (de frecuencia parecida al vecino y sin parecido ortográfico con el
    estímulo) en lugar del vecino de forma. Si el contraste con el vecino es un artefacto de cómo se
    parecen en general las respuestas de cada grupo a las palabras españolas, también saldrá con ellas."""
    rng = np.random.default_rng(int(SEED))
    st = pd.read_csv(PRIV / "strength_red_es.csv.gz", keep_default_na=False, dtype={"cue": str, "response": str})
    cues, x = ppmi(st)
    freq = st.groupby("response").R123.sum().reindex(cues).fillna(0).values
    d = pd.read_csv(PRIV / "rq3_ancla_respuestas.csv", keep_default_na=False)
    d = d[d.conjunto_vecino == "principal"].copy()
    d["w"] = np.where(d.lang == "en", d.trad_swow, d.resp_swow)
    d = d[d.w != ""]
    d["iw"] = cues.get_indexer(d.w)
    d = d[d.iw >= 0]
    eps = 0.005
    lg = lambda p: np.log(np.clip(p, eps, 1 - eps) / (1 - np.clip(p, eps, 1 - eps)))  # noqa: E731
    pcue = {plain(c): c for c in cues}

    def did(sub, iv):
        s = np.sort((x @ x[iv].T).toarray().ravel())
        v = np.asarray(x[sub.iw.values].multiply(x[iv]).sum(1)).ravel()
        pct = (np.searchsorted(s, v, "left") + np.searchsorted(s, v, "right")) / 2 / len(s)
        m = pd.Series(lg(pct), index=sub.index).groupby([sub.grupo, sub.lang]).mean()
        if len(m) < 4:
            return np.nan
        return (m["ninos", "en"] - m["ninos", "es"]) - (m["adultos", "en"] - m["adultos", "es"])

    items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
    obs, null, info = {}, {}, []
    for cid, sub in d.groupby("concept_id"):
        v = swow.to_swow(sub.vecino.iloc[0], "es") or sub.vecino.iloc[0]
        iv = cues.get_indexer([v])[0]
        o = did(sub, iv)
        if np.isnan(o):
            continue
        obs[cid] = o
        f = freq[iv]
        e = plain(items.cue_en[cid])
        cand = np.where((freq >= f / 2) & (freq <= f * 2))[0]
        cand = [i for i in cand if i != iv and lev(plain(cues[i]), e) / max(len(e), len(cues[i])) > 0.5]
        pick = rng.choice(cand, size=R, replace=len(cand) < R)
        null[cid] = np.array([did(sub, i) for i in pick])
        info.append(dict(concept_id=cid, vecino=v, did_vecino=o, candidatos_placebo=len(cand),
                         did_placebo_media=np.nanmean(null[cid]), did_placebo_p95=np.nanpercentile(null[cid], 95),
                         p_concepto=(np.sum(null[cid] >= o) + 1) / (len(null[cid]) + 1)))
    ks = sorted(obs)
    o_mean = np.mean([obs[k] for k in ks])
    # distribución nula de la media entre conceptos: una palabra placebo por concepto en cada réplica
    nm = np.nanmean(np.column_stack([null[k][rng.permutation(len(null[k]))][:R] for k in ks]), axis=1)
    res = pd.DataFrame(info)
    res.loc[len(res)] = dict(concept_id="media", vecino="", did_vecino=o_mean, candidatos_placebo=np.nan,
                             did_placebo_media=np.nanmean(nm), did_placebo_p95=np.nanpercentile(nm, 95),
                             p_concepto=(np.sum(nm >= o_mean) + 1) / (len(nm) + 1))
    res.round(4).to_csv(ROOT / "results/tables/rq3b_a3_placebo.csv", index=False)
    print(res.round(3).to_string(index=False))


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


if __name__ == "__main__":
    {"preparar": preparar, "medidas": medidas, "placebo": placebo}[sys.argv[1]]()
