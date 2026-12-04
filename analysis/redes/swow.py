"""Utilidades para leer SWOW (PROTOTIPO, capa de redes).

Los ficheros de SWOW (CC BY-NC-ND 3.0) no se redistribuyen: se leen directamente de los
zip oficiales en data/external/swow/ (ver README de esa carpeta) y nunca se copian al
repositorio. Solo se guardan estadísticos derivados para nuestros pares.
"""
import csv
import re
import unicodedata
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[2]
SWOW_DIR = ROOT / "data/external/swow"
FILES = {
    "en": ("SWOW-EN18.zip", "strength.SWOW-EN.R123.20180827.csv"),
    "es": ("SWOW-RP22.zip", "strength.SWOWRP.R123.20220426.csv"),
}
SHA256 = {
    "SWOW-EN18.zip": "69ee1f4f19c657bb2f6e1bc27abd2becbcd01d83d1fdade94a0455b4e66eb093",
    "SWOW-RP22.zip": "f78e18a46253f73eaf7b144a5c5d20f15fab798c62fded06ff759132d2e6211f",
}


def fold(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


@lru_cache(maxsize=None)
def check_zip(zf: str) -> None:
    """Comprueba el SHA-256 del zip oficial antes de usarlo (revisión tier 2 de RQ4)."""
    import hashlib
    h = hashlib.sha256()
    with open(SWOW_DIR / zf, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != SHA256[zf]:
        raise RuntimeError(f"{zf}: SHA-256 distinto del registrado; ¿otra versión de SWOW?")


@lru_cache(maxsize=None)
def strength(lang: str) -> pd.DataFrame:
    """Tabla cue-response con frecuencias R123 (red adulta de la lengua)."""
    zf, member = FILES[lang]
    check_zip(zf)
    with zipfile.ZipFile(SWOW_DIR / zf).open(member) as f:
        d = pd.read_csv(f, sep="\t", keep_default_na=False, quoting=csv.QUOTE_NONE,
                        dtype={"cue": str, "response": str})
    d = d[(d.cue != "") & (d.response != "")]
    d["cue"] = d.cue.str.lower()
    d["response"] = d.response.str.lower()
    return d.groupby(["cue", "response"], as_index=False).R123.sum()


@lru_cache(maxsize=None)
def lexicon(lang: str) -> dict[str, str]:
    """Forma 'plegada' (sin tildes) -> forma SWOW más frecuente (cues y respuestas)."""
    d = strength(lang)
    freq = pd.concat([d.groupby("cue").R123.sum(), d.groupby("response").R123.sum()]).groupby(level=0).sum()
    out = {}
    for w, n in freq.sort_values(ascending=False).items():
        out.setdefault(fold(w), w)
        out.setdefault(w, w)
    return out


def us_variants(w: str) -> list[str]:
    """Variantes americanas de una forma británica (SWOW-EN está americanizado)."""
    v = [w, re.sub(r"our\b", "or", w), re.sub(r"ise\b", "ize", w), re.sub(r"tre\b", "ter", w),
         re.sub(r"yse\b", "yze", w), w.replace("ll", "l") if w.endswith(("lled", "lling")) else w]
    return list(dict.fromkeys(v))


def to_swow(word: str, lang: str) -> str | None:
    lex = lexicon(lang)
    cands = us_variants(word) if lang == "en" else [word]
    for c in cands:
        for k in (c, fold(c)):
            if k in lex:
                return lex[k]
    return None


@lru_cache(maxsize=None)
def ppmi_space(lang: str):
    """Matriz cue x cue de frecuencias R123 -> PPMI -> vectores fila normalizados.

    Solo respuestas que también son cues (como en De Deyne et al., 2019), para que
    estímulo y respuesta tengan un vector. Devuelve (índice, matriz dispersa normalizada).
    """
    d = strength(lang)
    cues = pd.Index(sorted(d.cue.unique()))
    d = d[d.response.isin(cues)]
    i, j = cues.get_indexer(d.cue), cues.get_indexer(d.response)
    m = sp.csr_matrix((d.R123.astype(float).values, (i, j)), shape=(len(cues), len(cues)))
    p = sp.diags(1 / np.maximum(m.sum(1).A1, 1)) @ m          # P(r | c)
    col = p.sum(0).A1 / p.shape[0]                              # P(r) promedio
    p = p.tocoo()
    pmi = np.log2(p.data / col[p.col])
    keep = pmi > 0
    x = sp.csr_matrix((pmi[keep], (p.row[keep], p.col[keep])), shape=p.shape)
    norms = np.sqrt(x.multiply(x).sum(1).A1)
    x = sp.diags(1 / np.maximum(norms, 1e-12)) @ x
    return cues, x.tocsr()


def cosine(lang: str, a: str, b: str) -> float:
    cues, x = ppmi_space(lang)
    ia, ib = cues.get_indexer([a, b])
    if ia < 0 or ib < 0:
        return np.nan
    return float(x[ia].multiply(x[ib]).sum())
