"""Funciones comunes de RQ4 (SAP: docs/analysis-plans/rq4.md; D-029, D-030).

Carga las respuestas válidas con su vector en un espacio (`lg` = spaCy lg, principal;
`swow` = PPMI de SWOW, sensibilidad) y calcula matrices concepto × concepto de forma rápida
y vectorizada (para permutaciones).
"""
import hashlib
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
LANGS = ("es", "en")
# D-052: "final" (codificación de D-048, análisis principal desde el 2026-12-02) o "auto"
# (banderas automáticas, como en la versión del 2026-11-06; sensibilidad)
CODIFICACION = __import__("os").environ.get("RQ4_CODIFICACION", "final")
EXCLUIR_ESTADO = {"no_palabra", "derivacion_inventada", "otra_lengua", "nombre"}


def plain(s):
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


class Datos:
    """Tokens (respuestas) con índice de concepto, niño, curso, grupo y fila de vector."""

    def __init__(self, espacio="lg", solo_buenas=False):
        self.espacio = espacio
        items = pd.read_csv(ROOT / "data/processed/items.csv").set_index("concept_id")
        keep = items.equivalencia.isin(["buena"] if solo_buenas else ["buena", "dudosa"])
        self.items = items
        self.concepts = sorted(items.index[keep])
        self.C = len(self.concepts)
        self.cidx = {c: i for i, c in enumerate(self.concepts)}
        self.iu = np.triu_indices(self.C, 1)

        tr = pd.read_csv(ROOT / "data/processed/redes/traducciones_auto.csv", keep_default_na=False)
        if CODIFICACION == "final":
            # D-052: respuestas válidas según la codificación final (D-048): fuera no-palabras,
            # derivaciones inventadas y palabras de la otra lengua (D-013, D-018) y [NOMBRE] (SAP)
            q2 = pd.read_csv(ROOT / "data/processed/q2_codificacion.csv", keep_default_na=False)
            validos = set(q2.pair_id[~q2.estado_lexico.isin(EXCLUIR_ESTADO)])
            tr = tr[tr.pair_id.isin(validos)]
        else:
            # versión de 2026-11-06 (D-030): banderas automáticas
            tr = tr[tr.excluida == ""]
        # "auto" reproduce la versión del 2026-11-06, que usaba el fichero del prototipo (traducción WordNet;
        # idéntico a pares_swow_wordnet.csv, ver results/tables/banderas_auto/README.md)
        sw = pd.read_csv(ROOT / ("data/processed/redes/pares_swow_wordnet.csv" if CODIFICACION == "auto"
                                 else "data/processed/redes/pares_swow.csv"), keep_default_na=False)
        sw = sw.set_index("pair_id")
        vecs, self.V = {}, {}
        if espacio == "lg":
            import spacy
            nlp = {L: spacy.load(m, exclude=["parser", "ner", "tagger", "lemmatizer", "attribute_ruler",
                                             "morphologizer", "senter", "tok2vec"])
                   for L, m in (("es", "es_core_news_lg"), ("en", "en_core_web_lg"))}

            def vec(L, text):
                v = nlp[L].vocab
                ws = [v[w].vector for w in text.split() if v.has_vector(w)]
                if not ws or (" " not in text and not v.has_vector(text)):
                    return None
                return np.mean(ws, axis=0)

            for p in tr.itertuples():
                for cand in (p.resp_norm, p.resp_lema, sw.resp_swow.get(p.pair_id, "")):
                    if cand:
                        v = vec(p.lang, cand)
                        if v is not None and np.linalg.norm(v) > 0:
                            vecs[p.pair_id] = v / np.linalg.norm(v)
                            break
            ok = set(vecs)
        elif espacio == "swow":
            import swow
            ok = set(sw.index[sw.nodo.astype(str) == "True"]) & set(tr.pair_id)
        else:
            raise ValueError(espacio)

        rl = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
        rl = rl[rl.is_missing.astype(str).str.upper() == "FALSE"].copy()
        rl["pair_id"] = ["P" + hashlib.sha1(f"{l}|{c}|{plain(r)}".encode()).hexdigest()[:8]
                         for l, c, r in zip(rl.lang, rl.concept_id, rl.response_raw)]
        tok = rl[rl.pair_id.isin(ok) & rl.concept_id.isin(self.cidx)].copy()
        self.ridx = {}
        for L in LANGS:
            pids = sorted(tok.loc[tok.lang == L, "pair_id"].unique())
            self.ridx[L] = {p: i for i, p in enumerate(pids)}
            if espacio == "lg":
                self.V[L] = np.vstack([vecs[p] for p in pids]).astype(np.float64)
            else:
                cues, x = swow.ppmi_space(L)
                rows = cues.get_indexer(sw.loc[pids, "resp_swow"])
                self.V[L] = x[rows].tocsr()
        tok["ri"] = [self.ridx[l][p] for l, p in zip(tok.lang, tok.pair_id)]
        tok["ci"] = tok.concept_id.map(self.cidx)
        self.tok = tok.reset_index(drop=True)
        # arrays para la parte vectorizada
        self.lang_i = (self.tok.lang == "en").values.astype(int)   # 0 = es, 1 = en
        self.ci = self.tok.ci.values
        self.ri = self.tok.ri.values
        kids = sorted(self.tok.child_id.unique())
        self.kids = np.array(kids)
        self.kid_i = self.tok.child_id.map({k: i for i, k in enumerate(kids)}).values
        info = self.tok.drop_duplicates("child_id").set_index("child_id")
        self.kid_grade = info.loc[kids, "grade"].astype(int).values
        self.kid_group = info.loc[kids, "group"].values

    # ---- matrices ----
    def matrix(self, mask, L):
        """Matriz coseno concepto × concepto con los tokens de `mask` (booleano) en la lengua L."""
        li = LANGS.index(L)
        m = mask & (self.lang_i == li)
        W = np.zeros((self.C, len(self.ridx[L])))
        np.add.at(W, (self.ci[m], self.ri[m]), 1.0)
        V = self.V[L]
        cen = np.asarray((V.T @ W.T)).T if sp.issparse(V) else W @ V
        n = np.linalg.norm(cen, axis=1)
        cen = cen / np.where(n > 0, n, np.nan)[:, None]
        return cen @ cen.T

    def rsa(self, a, b):
        x, y = a[self.iu], b[self.iu]
        ok = ~(np.isnan(x) | np.isnan(y))
        return np.corrcoef(rankdata(x[ok]), rankdata(y[ok]))[0, 1]

    def rsa_mask(self, mask):
        return self.rsa(self.matrix(mask, "es"), self.matrix(mask, "en"))

    # ---- igualación por curso ----
    def token_keys(self, n_sub, seed):
        """Claves aleatorias FIJAS por respuesta (n_sub × respuestas). Con claves fijas, quitar un
        niño no cambia qué respuestas de los demás entran en cada submuestra (números aleatorios
        comunes), y el jackknife no amplifica el ruido de la submuestra."""
        return np.random.default_rng(seed).random((n_sub, len(self.ci)))

    def equalized_rsas(self, grade_of_kid, rng=None, n_sub=None, grades=(4, 5, 6), keys=None, nmin=None):
        """RSA por curso igualando el nº de respuestas por (lengua, concepto) al mínimo entre cursos.
        Usa `keys` (claves fijas por respuesta) si se dan; si no, claves nuevas de `rng`.
        `nmin` (2 × C) fija los mínimos de igualación en vez de recalcularlos.
        Devuelve un array (n_sub, len(grades))."""
        if keys is None:
            keys = rng.random((n_sub, len(self.ci)))
        n_sub = keys.shape[0]
        g_tok = grade_of_kid[self.kid_i]
        G = len(grades)
        gpos = np.searchsorted(np.array(grades), g_tok)
        cnt = np.zeros((G, 2, self.C), dtype=int)
        np.add.at(cnt, (gpos, self.lang_i, self.ci), 1)
        if nmin is None:                                    # mínimos fijos opcionales (diagnóstico)
            nmin = cnt.min(0)                               # (2, C)
        self._last_nmin = nmin
        out = np.empty((n_sub, G))
        gl = gpos * 2 * self.C + self.lang_i * self.C + self.ci  # grupo (curso, lengua, concepto)
        lim = nmin[self.lang_i, self.ci]
        for s in range(n_sub):
            order = np.lexsort((keys[s], gl))
            gs = gl[order]
            start = np.r_[0, np.flatnonzero(np.diff(gs)) + 1]
            rank = np.arange(len(gs)) - np.repeat(start, np.diff(np.r_[start, len(gs)]))
            keep = np.zeros(len(gl), bool)
            keep[order[rank < lim[order]]] = True
            for j in range(G):
                out[s, j] = self.rsa_mask(keep & (gpos == j))
        return out


def jackknife_se(values):
    v = np.asarray(values, float)
    n = len(v)
    return np.sqrt((n - 1) / n * np.sum((v - v.mean()) ** 2))
