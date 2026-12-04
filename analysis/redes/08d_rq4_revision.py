"""08d_rq4_revision · comprobaciones POST HOC pedidas por la revisión tier 2 de RQ4 (2026-11-06).
No forman parte del SAP (D-030): se informan como post hoc.

Uso: python3 08d_rq4_revision.py {a1|a2_r1|a2_sinpersona|a3}
  a1            RSA parcial controlando las matrices de los propios estímulos (spaCy lg) y RSA sin
                las respuestas que son otros estímulos del conjunto (p. ej., big → small)
  a2_r1         A2 solo con la primera respuesta de cada niño
  a2_sinpersona A2 sin las respuestas genéricas person/people/persona/personas/gente
  a3            A3 con la alineación corregida por una nula de respuestas barajadas entre conceptos;
                A3 añadiendo valencia (extremidad) y activación (GPT-4o, Martínez et al.); A3 con
                ≥ 5 respuestas en inglés
Salida: results/tables/rq4_revision_<subcomando>.csv
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rq4_comun import ROOT, Datos  # noqa: E402

spec = importlib.util.spec_from_file_location("rq4", HERE / "08_rq4.py")
rq4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rq4)
TAB = ROOT / "results/tables"
SEED = rq4.SEED
GENERICAS = {"person", "people", "persona", "personas", "gente"}


def con_resp_norm(d):
    tr = pd.read_csv(ROOT / "data/processed/redes/traducciones_auto.csv", keep_default_na=False)
    m = tr.set_index("pair_id")
    return d.tok.pair_id.map(m.resp_norm).values, d.tok.pair_id.map(m.resp_lema).values


def subset_datos(d, keep):
    s = rq4._subset(d, keep)
    return s


def cue_matrices(d):
    import spacy
    out = {}
    for L, col, mod in (("es", "cue_es", "es_core_news_lg"), ("en", "cue_en", "en_core_web_lg")):
        nlp = spacy.load(mod, exclude=["parser", "ner", "tagger", "lemmatizer", "attribute_ruler",
                                       "morphologizer", "senter", "tok2vec"])
        V = np.vstack([nlp.vocab[w.strip().lower()].vector for w in d.items.loc[d.concepts, col]])
        V = V / np.linalg.norm(V, axis=1, keepdims=True)
        out[L] = V @ V.T
    return out


def partial_spearman(x, y, Z):
    rx, ry = rankdata(x), rankdata(y)
    Zr = np.column_stack([np.ones(len(x))] + [rankdata(z) for z in Z])
    ex = rx - Zr @ np.linalg.lstsq(Zr, rx, rcond=None)[0]
    ey = ry - Zr @ np.linalg.lstsq(Zr, ry, rcond=None)[0]
    return np.corrcoef(ex, ey)[0, 1]


def run_a1():
    d = Datos("lg")
    rows = []
    allm = np.ones(len(d.tok), bool)
    me, mn = d.matrix(allm, "es"), d.matrix(allm, "en")
    cm = cue_matrices(d)
    iu = d.iu
    rows.append(dict(analisis="A1 RSA (referencia)", estimacion=d.rsa(me, mn)))
    rows.append(dict(analisis="A1 RSA parcial | matrices de estímulos ES y EN",
                     estimacion=partial_spearman(me[iu], mn[iu], [cm["es"][iu], cm["en"][iu]])))
    rows.append(dict(analisis="referencia: RSA estímulos ES ~ EN", estimacion=d.rsa(cm["es"], cm["en"])))
    rn, rl_ = con_resp_norm(d)
    cues = {0: {w.strip().lower() for w in d.items.loc[d.concepts, "cue_es"]},
            1: {w.strip().lower() for w in d.items.loc[d.concepts, "cue_en"]}}
    es_estimulo = np.array([(a in cues[l]) or (b in cues[l]) for a, b, l in zip(rn, rl_, d.lang_i)])
    keep = ~es_estimulo
    rows.append(dict(analisis="A1 sin respuestas que son estímulos del conjunto", estimacion=d.rsa_mask(keep),
                     detalle=f"excluidas {es_estimulo.mean():.1%} de las respuestas"))
    gen = np.isin(rn, list(GENERICAS))
    rows.append(dict(analisis="A1 sin respuestas genéricas «persona»", estimacion=d.rsa_mask(~gen),
                     detalle=f"excluidas {gen.mean():.1%}"))
    out = pd.DataFrame(rows)
    out.to_csv(TAB / "rq4_revision_a1.csv", index=False, float_format="%.4f")
    print(out.to_string(index=False))


def run_a2(variant):
    d = Datos("lg")
    if variant == "r1":
        keep = d.tok.resp_order.astype(int).values == 1
    else:
        rn, _ = con_resp_norm(d)
        keep = ~np.isin(rn, list(GENERICAS))
    s = subset_datos(d, keep)
    rng = np.random.default_rng(SEED)
    est = s.equalized_rsas(s.kid_grade, keys=s.token_keys(100, SEED)).mean(0)
    T = est[2] - est[0]
    null = np.empty(1000)
    for i in range(1000):
        g = s.kid_grade.copy()
        for grp in np.unique(s.kid_group):
            ix = np.flatnonzero(s.kid_group == grp)
            g[ix] = rng.permutation(g[ix])
        r = s.equalized_rsas(g, rng, 10).mean(0)
        null[i] = r[2] - r[0]
    p = (1 + np.sum(np.abs(null) >= abs(T))) / 1001
    out = pd.DataFrame([dict(variante=variant, respuestas=int(keep.sum()), rsa_4=est[0], rsa_5=est[1], rsa_6=est[2],
                             T_6menos4=T, p_permutacion=p, nula_sd=null.std())])
    out.to_csv(TAB / f"rq4_revision_a2_{variant}.csv", index=False, float_format="%.4f")
    print(out.to_string(index=False))


def run_a3():
    d = Datos("lg")
    res, con = rq4.a3(d, np.random.default_rng(SEED), n_perm=1)  # solo para la alineación observada
    con = con.set_index("concept_id").loc[d.concepts]
    rng = np.random.default_rng(SEED + 5)
    # nula: se barajan las respuestas inglesas entre conceptos (se conserva cuántas tiene cada uno)
    allm = np.ones(len(d.tok), bool)
    me = d.matrix(allm, "es")
    en_ix = np.flatnonzero(d.lang_i == 1)
    nulls = []
    ci0 = d.ci.copy()
    for _ in range(100):
        d.ci = ci0.copy()
        d.ci[en_ix] = rng.permutation(ci0[en_ix])
        mn = d.matrix(allm, "en")
        nulls.append([spearmanr(np.delete(me[i], i), np.delete(mn[i], i), nan_policy="omit")[0] for i in range(d.C)])
    d.ci = ci0
    null_align = np.nanmean(np.array(nulls), 0)
    it = d.items.loc[d.concepts]
    gpt = pd.read_csv(ROOT / "data/external/martinez2025_gpt/gpt_estimaciones_estimulos_es.tsv", sep="\t")
    gpt["word"] = gpt.word.str.lower()
    g = gpt.set_index("word").reindex([w.strip().lower() for w in it.cue_es])
    z = lambda x: (x - np.nanmean(x)) / np.nanstd(x)  # noqa: E731
    base = pd.DataFrame(dict(
        orto_sim=z(it.orto_sim.values.astype(float)), concrecion=z(it.en_brys_concrecion.values.astype(float)),
        equiv_dudosa=(it.equivalencia == "dudosa").astype(float).values,
        pos_sus=(it.pos_prevista == "sustantivo").astype(float).values,
        pos_adj=(it.pos_prevista == "adjetivo").astype(float).values,
        log_n_en=z(np.log(con.n_resp_en.values)), log_n_es=z(np.log(con.n_resp_es.values))))

    def ols(y, X):
        ok = ~np.isnan(y) & ~np.isnan(X.values).any(1)
        y, Xv = y[ok], X.values[ok]
        Xm = np.column_stack([np.ones(len(y)), Xv])
        A = np.linalg.inv(Xm.T @ Xm)
        b = A @ Xm.T @ y
        e = y - Xm @ b
        h = np.einsum("ij,jk,ik->i", Xm, A, Xm)
        cov = A @ (Xm.T * (e / (1 - h)) ** 2) @ Xm @ A
        j = 1 + list(X.columns).index("concrecion")
        tobs = b[j] / np.sqrt(cov[j, j])
        # p por permutación de la concreción (2000)
        prng = np.random.default_rng(SEED + 6)
        cnt = 0
        for _ in range(2000):
            Xp = Xm.copy()
            Xp[:, j] = prng.permutation(Xp[:, j])
            Ap = np.linalg.inv(Xp.T @ Xp)
            bp = Ap @ Xp.T @ y
            ep = y - Xp @ bp
            hp = np.einsum("ij,jk,ik->i", Xp, Ap, Xp)
            cp = Ap @ (Xp.T * (ep / (1 - hp)) ** 2) @ Xp @ Ap
            cnt += abs(bp[j] / np.sqrt(cp[j, j])) >= abs(tobs)
        return b[j], np.sqrt(cov[j, j]), (1 + cnt) / 2001, int(ok.sum())

    rows = []
    y = con.alineacion.values
    rows.append(("A3 modelo del SAP", *ols(y, base)))
    rows.append(("A3 con alineación − nula (respuestas EN barajadas)", *ols(y - null_align, base)))
    X2 = base.assign(valencia_extremidad=z(np.abs(g.gpt_valencia.values - 5)), activacion=z(g.gpt_activacion.values))
    rows.append(("A3 + extremidad de valencia y activación (GPT-4o)", *ols(y, X2)))
    keep = con.n_resp_en.values >= 5
    rows.append(("A3 con ≥ 5 respuestas EN (de 08c)", *ols(y[keep], base[keep].reset_index(drop=True))))
    out = pd.DataFrame(rows, columns=["analisis", "b_concrecion", "ee_hc3", "p_permutacion", "n"])
    out["rho_concrecion_nula"] = spearmanr(it.en_brys_concrecion.values, null_align)[0]
    out["alineacion_nula_media"] = np.nanmean(null_align)
    out.to_csv(TAB / "rq4_revision_a3.csv", index=False, float_format="%.4f")
    print(out.to_string(index=False))


if __name__ == "__main__":
    q = sys.argv[1]
    {"a1": run_a1, "a2_r1": lambda: run_a2("r1"), "a2_sinpersona": lambda: run_a2("sinpersona"),
     "a3": run_a3}[q]()
