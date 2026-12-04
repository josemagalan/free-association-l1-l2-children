"""06a_traducciones (PROTOTIPO, capa de redes RQ3-RQ4)

Traduce automáticamente cada respuesta única a la otra lengua para poder buscarla
en la red adulta de esa lengua (SWOW-EN / SWOW-RP).

Método (prototipo, sin codificación humana todavía):
  1. Normalización: minúsculas y espacios; se descartan [NOMBRE], respuestas en rojo y
     respuestas detectadas como palabra de la otra lengua (D-013, D-018).
  2. Lematización con simplemma (diccionarios incluidos en el paquete).
  3. Traducción con Open Multilingual Wordnet 1.4 (wn-data-spa = Multilingual Central
     Repository): unión de los lemas de todos los synsets, ordenados por la frecuencia
     de uso del sentido en inglés (lemma.count()) como aproximación al sentido común.

Cuando llegue la codificación humana se sustituirá la normalización automática por
`forma_corregida` / `estado_lexico` (D-012, D-024).

Entradas : data/processed/pairs.csv
Salidas  : data/processed/redes/traducciones_auto.csv
           results/tables/redes_cobertura_traduccion.csv
Requiere : nltk (+ corpora wordnet y omw-1.4 en ~/nltk_data), simplemma, pandas
"""
import re
# Orden determinista: los empates entre traducciones se resuelven alfabéticamente.
import unicodedata
from collections import defaultdict
from pathlib import Path

import pandas as pd
import simplemma
from nltk.corpus import wordnet as wn

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/processed/redes"
OUT.mkdir(parents=True, exist_ok=True)
(ROOT / "results/tables").mkdir(parents=True, exist_ok=True)
MAX_CAND = 5


def fold(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def norm(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^\w\s'-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


es_index: dict[str, set] = defaultdict(set)
for ss in wn.all_synsets():
    for lem in ss.lemma_names("spa"):
        w = lem.replace("_", " ").lower()
        es_index[w].add(ss)
        es_index[fold(w)].add(ss)


def en_to_es(word: str) -> list[str]:
    key = word.replace(" ", "_")
    cand = defaultdict(int)
    for ss in wn.synsets(key):
        weight = sum(l.count() for l in ss.lemmas() if l.name().lower() == key) + 1
        for lem in ss.lemma_names("spa"):
            cand[lem.replace("_", " ").lower()] += weight
    return [w for w, _ in sorted(cand.items(), key=lambda kv: (-kv[1], kv[0]))][:MAX_CAND]


def es_to_en(word: str) -> list[str]:
    cand = defaultdict(int)
    for ss in sorted(es_index.get(word, set()) | es_index.get(fold(word), set()), key=lambda x: x.name()):
        for l in ss.lemmas():
            cand[l.name().replace("_", " ").lower()] += l.count() + 1
    return [w for w, _ in sorted(cand.items(), key=lambda kv: (-kv[1], kv[0]))][:MAX_CAND]


if __name__ == "__main__":
    pairs = pd.read_csv(ROOT / "data/processed/pairs.csv")
    rows = []
    for p in pairs.itertuples():
        excl = ("nombre" if p.auto_nombre else "rojo" if p.auto_rojo
                else "otra_lengua" if p.auto_en_vocab_otra else "")
        r = norm(str(p.response))
        lemma = " ".join(simplemma.lemmatize(t, lang=p.lang) for t in r.split()).lower()
        trans, via = [], ""
        if not excl:
            f = en_to_es if p.lang == "en" else es_to_en
            for form, lab in ((r, "forma"), (lemma, "lema")):
                trans = f(form)
                if trans:
                    via = lab
                    break
        rows.append(dict(pair_id=p.pair_id, lang=p.lang, concept_id=p.concept_id, cue=p.cue,
                         response=p.response, n_tokens=p.n_tokens, resp_norm=r, resp_lema=lemma,
                         multipalabra=" " in r, excluida=excl, traduccion_via=via,
                         traducciones="|".join(trans)))

    t = pd.DataFrame(rows)
    t.to_csv(OUT / "traducciones_auto.csv", index=False)
    ok = t[t.excluida == ""].assign(tiene=lambda d: d.traducciones != "")
    cov = (ok.groupby(["lang", "multipalabra"])
             .apply(lambda d: pd.Series(dict(
                 pares=len(d), pares_traducidos=int(d.tiene.sum()),
                 prop_pares=round(d.tiene.mean(), 3), tokens=int(d.n_tokens.sum()),
                 prop_tokens=round((d.n_tokens * d.tiene).sum() / d.n_tokens.sum(), 3))))
             .reset_index())
    cov.to_csv(ROOT / "results/tables/redes_cobertura_traduccion.csv", index=False)
    print(cov.to_string(index=False))
    print("\nExcluidas (pares, tokens):")
    print(t[t.excluida != ""].groupby(["lang", "excluida"]).n_tokens.agg(["size", "sum"]).to_string())
