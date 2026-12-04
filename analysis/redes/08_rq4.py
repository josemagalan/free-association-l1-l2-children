"""08_rq4 · RQ4 según el SAP (docs/analysis-plans/rq4.md; D-030). Exploratorio planificado.

Uso: python3 08_rq4.py {a1|a2|a3|sens|todo}
  a1   organización compartida: RSA, IC jackknife de niño, Mantel restringido (5000)
  a2   curso: T = RSA(6º) − RSA(4º) con respuestas igualadas (100 submuestras); permutación
       del curso (1000) dentro del grupo de listas; IC bootstrap de niños (curso × grupo, 500)
       e IC jackknife de niño (conservador); guarda la nula en rq4_a2_nula.csv
  a3   alineación por concepto ~ orto_sim + concreción + equivalencia + categoría
       + log n respuestas EN/ES; MCO HC3; p por permutación (5000) + Holm
  sens S1 (SWOW) y S3 (solo parejas buenas) para A1-A2 y S1 para A3
Salidas: results/tables/rq4_a1.csv, rq4_a2.csv, rq4_a2_cursos.csv, rq4_a3.csv,
         rq4_a3_conceptos.csv, rq4_sens.csv
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from rq4_comun import ROOT, Datos, jackknife_se  # noqa: E402

TAB = ROOT / "results/tables"
SEED = 20261106
N_MANTEL, N_PERM_A2, N_SUB_PERM, N_SUB_EST, N_PERM_A3, N_BOOT_A2 = 5000, 1000, 10, 100, 5000, 500
t0 = time.time()


def log(msg):
    print(f"[{time.time() - t0:5.0f} s] {msg}", flush=True)


# ---------------------------------------------------------------- A1
def a1(d, rng):
    m = np.ones(len(d.tok), bool)
    me, mn = d.matrix(m, "es"), d.matrix(m, "en")
    est = d.rsa(me, mn)
    jk = [d.rsa_mask(d.kid_i != k) for k in range(len(d.kids))]
    se = jackknife_se(jk)
    lst = d.items.loc[d.concepts, "list"].astype(str).values
    pos = d.items.loc[d.concepts, "pos_prevista"].values
    strata = [np.flatnonzero((lst == a) & (pos == b)) for a, b in sorted(set(zip(lst, pos)))]
    null = np.empty(N_MANTEL)
    for i in range(N_MANTEL):
        p = np.arange(d.C)
        for ix in strata:
            p[ix] = rng.permutation(ix)
        null[i] = d.rsa(me, mn[np.ix_(p, p)])
    pval = (1 + np.sum(null >= est)) / (1 + N_MANTEL)
    return dict(rsa=est, ic_inf=est - 1.96 * se, ic_sup=est + 1.96 * se, ee_jackknife=se,
                p_mantel_restringido=pval, nula_media=null.mean(), nula_p95=np.percentile(null, 95),
                conceptos=d.C, respuestas_es=int((d.lang_i == 0).sum()), respuestas_en=int((d.lang_i == 1).sum()))


# ---------------------------------------------------------------- A2
def a2(d, rng, n_perm=N_PERM_A2, n_boot=N_BOOT_A2):
    """Revisión tier 2 (2026-11-06): el estadístico observado se calcula con las 100 submuestras
    (la versión con 10 dependía de la semilla: p entre 0,01 y 0,07); la nula sigue con 10
    submuestras por permutación, lo que la hace algo más ancha (conservador). Se guarda la
    distribución nula, se añade un IC por bootstrap de niños estratificado por curso × grupo y se
    informa cuántos conceptos entran en la igualación."""
    grades = (4, 5, 6)
    est_sub = d.equalized_rsas(d.kid_grade, keys=d.token_keys(N_SUB_EST, SEED))
    nmin = d._last_nmin
    est = est_sub.mean(0)
    T = est[2] - est[0]
    keys10 = d.token_keys(N_SUB_PERM, SEED + 1)
    T10 = d.equalized_rsas(d.kid_grade, keys=keys10).mean(0)
    null = np.empty(n_perm)
    for i in range(n_perm):
        g = d.kid_grade.copy()
        for grp in np.unique(d.kid_group):
            ix = np.flatnonzero(d.kid_group == grp)
            g[ix] = rng.permutation(g[ix])
        r = d.equalized_rsas(g, rng, N_SUB_PERM).mean(0)
        null[i] = r[2] - r[0]
    p = (1 + np.sum(np.abs(null) >= abs(T))) / (1 + n_perm)
    pd.DataFrame(dict(T_nula=null)).to_csv(TAB / "rq4_a2_nula.csv", index=False, float_format="%.5f")
    # jackknife de niño (conservador): mismas claves por respuesta
    jk = []
    for k in range(len(d.kids)):
        keep = d.kid_i != k
        sub = _subset(d, keep)
        r = sub.equalized_rsas(sub.kid_grade, keys=keys10[:, keep]).mean(0)
        jk.append(r[2] - r[0])
    se = jackknife_se(jk)
    # bootstrap de niños estratificado por curso × grupo
    brng = np.random.default_rng(SEED + 2)
    tok_of = [np.flatnonzero(d.kid_i == k) for k in range(len(d.kids))]
    strata = {}
    for k in range(len(d.kids)):
        strata.setdefault((d.kid_grade[k], d.kid_group[k]), []).append(k)
    boots = np.empty(n_boot)
    for b in range(n_boot):
        pick = np.concatenate([brng.choice(v, len(v), replace=True) for v in strata.values()])
        idx = np.concatenate([tok_of[k] for k in pick])
        newkid = np.concatenate([np.full(len(tok_of[k]), j) for j, k in enumerate(pick)])
        bd = _subset(d, idx)
        bd.kid_i = newkid
        bd.kid_grade = d.kid_grade[pick]
        r = bd.equalized_rsas(bd.kid_grade, brng, N_SUB_PERM).mean(0)
        boots[b] = r[2] - r[0]
    usados = int(((nmin[0] > 0) & (nmin[1] > 0)).sum())
    res = dict(T_6menos4=T, p_permutacion_bilateral=p, permutaciones=n_perm,
               nula_media=null.mean(), nula_sd=null.std(),
               ic_boot_inf=np.percentile(boots, 2.5), ic_boot_sup=np.percentile(boots, 97.5),
               boot_media=boots.mean(), boot_ee=boots.std(), n_boot=n_boot,
               ic_jk_inf=T - 1.96 * se, ic_jk_sup=T + 1.96 * se, ee_jackknife=se,
               T_10sub_semilla_original=T10[2] - T10[0], conceptos_en_igualacion=usados,
               mediana_min_respuestas_en=float(np.median(nmin[1])))
    cursos = []
    for j, gr in enumerate(grades):
        m = d.kid_grade[d.kid_i] == gr
        rel = [_split_rel(d, m, L, np.random.default_rng(SEED + 3)) for L in ("es", "en")]
        raw = d.rsa_mask(m)
        cursos.append(dict(curso=gr, rsa_igualada=est[j], rsa_igualada_p025=np.percentile(est_sub[:, j], 2.5),
                           rsa_igualada_p975=np.percentile(est_sub[:, j], 97.5), rsa_bruta=raw,
                           fiab_es=rel[0], fiab_en=rel[1], rsa_bruta_corregida=raw / np.sqrt(rel[0] * rel[1]),
                           respuestas_es=int((m & (d.lang_i == 0)).sum()), respuestas_en=int((m & (d.lang_i == 1)).sum())))
    return res, cursos


def _split_rel(d, mask, L, rng, n=100):
    """Fiabilidad por mitades de niños (Spearman-Brown) de la matriz de la lengua L con los tokens `mask`."""
    rs = []
    for _ in range(n):
        h = np.zeros(len(d.kids), bool)
        for grp in np.unique(d.kid_group):
            ix = rng.permutation(np.flatnonzero(d.kid_group == grp))
            h[ix[: len(ix) // 2]] = True
        a = mask & h[d.kid_i]
        b = mask & ~h[d.kid_i]
        rs.append(d.rsa(d.matrix(a, L), d.matrix(b, L)))
    r = np.nanmean(rs)
    return 2 * r / (1 + r)


def _subset(d, keep):
    """Copia ligera de Datos con solo los tokens `keep` (para el jackknife)."""
    import copy
    s = copy.copy(d)
    for a in ("lang_i", "ci", "ri", "kid_i"):
        setattr(s, a, getattr(d, a)[keep])
    return s


# ---------------------------------------------------------------- A3
def a3(d, rng, n_perm=N_PERM_A3):
    m = np.ones(len(d.tok), bool)
    me, mn = d.matrix(m, "es"), d.matrix(m, "en")
    from scipy.stats import spearmanr
    align = np.array([spearmanr(np.delete(me[i], i), np.delete(mn[i], i), nan_policy="omit")[0]
                      for i in range(d.C)])
    it = d.items.loc[d.concepts]
    n_en = np.bincount(d.ci[d.lang_i == 1], minlength=d.C)
    n_es = np.bincount(d.ci[d.lang_i == 0], minlength=d.C)
    z = lambda x: (x - np.nanmean(x)) / np.nanstd(x)  # noqa: E731
    X = pd.DataFrame(dict(
        orto_sim=z(it.orto_sim.values.astype(float)),
        concrecion=z(it.en_brys_concrecion.values.astype(float)),
        equiv_dudosa=(it.equivalencia == "dudosa").astype(float).values,
        pos_sustantivo=(it.pos_prevista == "sustantivo").astype(float).values,
        pos_adjetivo=(it.pos_prevista == "adjetivo").astype(float).values,
        log_n_en=z(np.log(n_en)), log_n_es=z(np.log(n_es))), index=d.concepts)
    terms = {"orto_sim": ["orto_sim"], "concrecion": ["concrecion"], "equivalencia": ["equiv_dudosa"],
             "categoria": ["pos_sustantivo", "pos_adjetivo"]}
    y = align

    def fit(Xdf):
        Xm = np.column_stack([np.ones(len(Xdf)), Xdf.values])
        XtX_inv = np.linalg.inv(Xm.T @ Xm)
        b = XtX_inv @ Xm.T @ y
        e = y - Xm @ b
        h = np.einsum("ij,jk,ik->i", Xm, XtX_inv, Xm)
        cov = XtX_inv @ (Xm.T * (e / (1 - h)) ** 2) @ Xm @ XtX_inv   # HC3
        r2 = 1 - e.var() / y.var()
        return b, cov, r2

    def wald(b, cov, cols):
        ix = [1 + list(X.columns).index(c) for c in cols]
        bb, cc = b[ix], cov[np.ix_(ix, ix)]
        return float(bb @ np.linalg.solve(cc, bb))

    b, cov, r2 = fit(X)
    rows = []
    for t, cols in terms.items():
        w_obs = wald(b, cov, cols)
        null = np.empty(n_perm)
        for i in range(n_perm):
            Xp = X.copy()
            Xp[cols] = X[cols].values[rng.permutation(d.C)]
            bp, cp, _ = fit(Xp)
            null[i] = wald(bp, cp, cols)
        p = (1 + np.sum(null >= w_obs)) / (1 + n_perm)
        for c in cols:
            j = 1 + list(X.columns).index(c)
            se = np.sqrt(cov[j, j])
            rows.append(dict(termino=t, coeficiente=c, b=b[j], ee_hc3=se, ic_inf=b[j] - 1.96 * se,
                             ic_sup=b[j] + 1.96 * se, wald=w_obs, gl=len(cols), p_permutacion=p))
    for c in ("log_n_en", "log_n_es"):
        j = 1 + list(X.columns).index(c)
        se = np.sqrt(cov[j, j])
        rows.append(dict(termino="covariable", coeficiente=c, b=b[j], ee_hc3=se, ic_inf=b[j] - 1.96 * se,
                         ic_sup=b[j] + 1.96 * se))
    res = pd.DataFrame(rows)
    # Holm sobre los 4 términos
    pt = res.dropna(subset=["p_permutacion"]).drop_duplicates("termino")[["termino", "p_permutacion"]]
    pt = pt.sort_values("p_permutacion").reset_index(drop=True)
    holm = np.minimum(1, np.maximum.accumulate([(len(pt) - i) * p for i, p in enumerate(pt.p_permutacion)]))
    res["p_holm"] = res.termino.map(dict(zip(pt.termino, holm)))
    res["r2"] = r2
    res["n_conceptos"] = d.C
    # tabla por concepto
    def vecinos(mat, i, col):
        s = np.nan_to_num(mat[i].copy(), nan=-np.inf)
        s[i] = -np.inf
        return "|".join(d.items.at[d.concepts[j], col] for j in np.argsort(-s)[:5])
    con = pd.DataFrame(dict(concept_id=d.concepts, cue_es=it.cue_es.values, cue_en=it.cue_en.values,
                            alineacion=align, orto_sim=it.orto_sim.values, cognado=it.cognado.values,
                            equivalencia=it.equivalencia.values, categoria=it.pos_prevista.values,
                            n_resp_en=n_en, n_resp_es=n_es,
                            vecinos_es=[vecinos(me, i, "cue_es") for i in range(d.C)],
                            vecinos_en=[vecinos(mn, i, "cue_en") for i in range(d.C)]))
    return res, con.sort_values("alineacion")


def guardar(df, name):
    df.to_csv(TAB / name, index=False, float_format="%.4f")
    log(f"→ results/tables/{name}")


if __name__ == "__main__":
    que = sys.argv[1] if len(sys.argv) > 1 else "todo"
    if que in ("a1", "a2", "a3", "todo"):
        d = Datos("lg")
        log(f"datos lg: {len(d.tok)} respuestas, {d.C} conceptos, {len(d.kids)} niños")
    if que in ("a1", "todo"):
        guardar(pd.DataFrame([a1(d, np.random.default_rng(SEED))]), "rq4_a1.csv")
    if que in ("a2", "todo"):
        res, cursos = a2(d, np.random.default_rng(SEED))
        guardar(pd.DataFrame([res]), "rq4_a2.csv")
        guardar(pd.DataFrame(cursos), "rq4_a2_cursos.csv")
    if que in ("a3", "todo"):
        res, con = a3(d, np.random.default_rng(SEED))
        guardar(res, "rq4_a3.csv")
        guardar(con, "rq4_a3_conceptos.csv")
    if que == "sens":
        rows = []
        for nombre, kw in (("S1_swow", dict(espacio="swow")), ("S3_solo_buenas", dict(espacio="lg", solo_buenas=True))):
            ds = Datos(**kw)
            r1 = a1(ds, np.random.default_rng(SEED)) if nombre == "S3_solo_buenas" else None
            if r1 is None:  # SWOW: sin Mantel (las sensibilidades no tienen contraste propio)
                m = np.ones(len(ds.tok), bool)
                est = ds.rsa_mask(m)
                se = jackknife_se([ds.rsa_mask(ds.kid_i != k) for k in range(len(ds.kids))])
                r1 = dict(rsa=est, ic_inf=est - 1.96 * se, ic_sup=est + 1.96 * se)
            rows.append(dict(sensibilidad=nombre, analisis="A1", estimacion=r1["rsa"], ic_inf=r1["ic_inf"],
                             ic_sup=r1["ic_sup"]))
            est_sub = ds.equalized_rsas(ds.kid_grade, keys=ds.token_keys(N_SUB_EST, SEED)).mean(0)
            k10 = ds.token_keys(N_SUB_PERM, SEED + 1)
            jk = []
            for k in range(len(ds.kids)):
                keep = ds.kid_i != k
                sub = _subset(ds, keep)
                r = sub.equalized_rsas(sub.kid_grade, keys=k10[:, keep]).mean(0)
                jk.append(r[2] - r[0])
            se = jackknife_se(jk)
            T = est_sub[2] - est_sub[0]
            rows.append(dict(sensibilidad=nombre, analisis="A2 (6º−4º)", estimacion=T, ic_inf=T - 1.96 * se,
                             ic_sup=T + 1.96 * se, detalle=f"4º/5º/6º = {est_sub[0]:.3f}/{est_sub[1]:.3f}/{est_sub[2]:.3f}"))
            if nombre == "S1_swow":
                res3, _ = a3(ds, np.random.default_rng(SEED), n_perm=1000)
                for r in res3.drop_duplicates("coeficiente").itertuples():
                    rows.append(dict(sensibilidad=nombre, analisis=f"A3 {r.coeficiente}", estimacion=r.b,
                                     ic_inf=r.ic_inf, ic_sup=r.ic_sup,
                                     detalle=f"p_perm={r.p_permutacion:.4f}" if pd.notna(r.p_permutacion) else ""))
            log(f"{nombre} hecho")
        guardar(pd.DataFrame(rows), "rq4_sens.csv")
