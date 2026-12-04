"""09_rq4_paper_datos · datos para las figuras y tablas del artículo y del suplementario (RQ4).
No hace inferencia nueva salvo la descomposición por curso del bootstrap de A2 (mismas reglas que
08_rq4.a2) y recalcular la nula de Mantel (misma semilla) para poder dibujarla.
Salidas en results/paper/: rq4_matrices.npz, rq4_pares.csv, rq4_mantel_nula.csv,
rq4_boot_cursos.csv, rq4_alineacion_espacios.csv
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rq4_comun import ROOT, Datos  # noqa: E402

spec = importlib.util.spec_from_file_location("rq4", HERE / "08_rq4.py")
rq4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rq4)
OUT = ROOT / "results/paper"
OUT.mkdir(parents=True, exist_ok=True)
SEED = rq4.SEED

d = Datos("lg")
allm = np.ones(len(d.tok), bool)
me, mn = d.matrix(allm, "es"), d.matrix(allm, "en")
it = d.items.loc[d.concepts]
np.savez_compressed(OUT / "rq4_matrices.npz", es=me, en=mn, concepts=np.array(d.concepts),
                    cue_es=it.cue_es.values, cue_en=it.cue_en.values, pos=it.pos_prevista.values,
                    lista=it.list.values)
i, j = d.iu
pd.DataFrame(dict(c1=np.array(d.concepts)[i], c2=np.array(d.concepts)[j], sim_es=me[i, j], sim_en=mn[i, j],
                  misma_lista=it.list.values[i] == it.list.values[j],
                  misma_categoria=it.pos_prevista.values[i] == it.pos_prevista.values[j])
             ).to_csv(OUT / "rq4_pares.csv", index=False, float_format="%.5f")

# nula de Mantel restringida (misma semilla y procedimiento que 08_rq4.a1)
rng = np.random.default_rng(SEED)
lst = it.list.astype(str).values
pos = it.pos_prevista.values
strata = [np.flatnonzero((lst == a) & (pos == b)) for a, b in sorted(set(zip(lst, pos)))]
null = np.empty(rq4.N_MANTEL)
for k in range(rq4.N_MANTEL):
    p = np.arange(d.C)
    for ix in strata:
        p[ix] = rng.permutation(ix)
    null[k] = d.rsa(me, mn[np.ix_(p, p)])
pd.DataFrame(dict(rsa_nula=null)).to_csv(OUT / "rq4_mantel_nula.csv", index=False, float_format="%.5f")
print("Mantel: obs %.4f, p = %.4f" % (d.rsa(me, mn), (1 + (null >= d.rsa(me, mn)).sum()) / (1 + len(null))))

# bootstrap por curso (mismo esquema que 08_rq4.a2: niños dentro de curso × grupo, 500 réplicas, 10 submuestras)
brng = np.random.default_rng(SEED + 2)
tok_of = [np.flatnonzero(d.kid_i == k) for k in range(len(d.kids))]
strata_k = {}
for k in range(len(d.kids)):
    strata_k.setdefault((d.kid_grade[k], d.kid_group[k]), []).append(k)
rows = []
for b in range(rq4.N_BOOT_A2):
    pick = np.concatenate([brng.choice(v, len(v), replace=True) for v in strata_k.values()])
    idx = np.concatenate([tok_of[k] for k in pick])
    bd = rq4._subset(d, idx)
    bd.kid_i = np.concatenate([np.full(len(tok_of[k]), jj) for jj, k in enumerate(pick)])
    bd.kid_grade = d.kid_grade[pick]
    r = bd.equalized_rsas(bd.kid_grade, brng, rq4.N_SUB_PERM).mean(0)
    rows.append(dict(rep=b, rsa_4=r[0], rsa_5=r[1], rsa_6=r[2], T=r[2] - r[0]))
bc = pd.DataFrame(rows)
bc.to_csv(OUT / "rq4_boot_cursos.csv", index=False, float_format="%.5f")
print("T bootstrap (debe coincidir con rq4_a2.csv):", bc["T"].quantile([.025, .975]).round(4).tolist())

# alineación por concepto en los dos espacios
_, con_lg = rq4.a3(d, np.random.default_rng(SEED), n_perm=1)
ds = Datos("swow")
_, con_sw = rq4.a3(ds, np.random.default_rng(SEED), n_perm=1)
al = con_lg.set_index("concept_id")[["cue_es", "cue_en", "categoria", "alineacion", "n_resp_en", "n_resp_es"]]
al["alineacion_swow"] = con_sw.set_index("concept_id").alineacion
al["concrecion"] = d.items.loc[al.index, "en_brys_concrecion"]
al.reset_index().to_csv(OUT / "rq4_alineacion_espacios.csv", index=False, float_format="%.4f")
print("ρ alineación lg ~ swow = %.3f" % spearmanr(al.alineacion, al.alineacion_swow, nan_policy="omit")[0])
