"""04_precode: pares únicos (lengua, estímulo, respuesta) con banderas automáticas
y muestra estratificada para el piloto de fiabilidad de la codificación.

Entradas: data/processed/responses_long.csv, data/processed/items.csv
Salidas : data/processed/pairs.csv
          coding/pilot/muestra_piloto_clave.csv     (con banderas: NO abrir antes de codificar)
          coding/pilot/plantilla_<codificador>.csv  (ciegas: solo lengua, estímulo, respuesta)

Las banderas automáticas son AYUDAS, no códigos: se contrastan después con la codificación humana.
"""
import csv
import hashlib
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261104
N_PER_LANG = 100
CODERS = ["A", "B", "LLM"]
FIELDS = ["forma", "forma_corregida", "multipalabra", "relacion_n1", "relacion_n2",
          "sentido", "doble", "duda", "nota"]


def plain(s: str) -> str:
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


items = {r["concept_id"]: r for r in csv.DictReader(open(ROOT / "data/processed/items.csv", encoding="utf-8"))}
rows = [r for r in csv.DictReader(open(ROOT / "data/processed/responses_long.csv", encoding="utf-8"))
        if r["is_missing"] == "FALSE"]

# vocabularios por lengua (para detectar respuestas de la otra lengua)
vocab = defaultdict(Counter)
for r in rows:
    vocab[r["lang"]][plain(r["response_raw"])] += 1

pairs: dict[tuple, dict] = {}
for r in rows:
    key = (r["lang"], r["concept_id"], plain(r["response_raw"]))
    p = pairs.setdefault(key, dict(lang=r["lang"], concept_id=r["concept_id"], cue=r["cue"].strip(),
                                   forms=Counter(), n_tokens=0, n_red=0,
                                   grades=set(), masked=r["is_name_masked"] == "TRUE"))
    p["forms"][r["response_raw"].strip()] += 1
    p["n_tokens"] += 1
    p["n_red"] += r["is_red"] == "TRUE"
    p["grades"].add(r["grade"])


def representative(forms: Counter) -> str:
    """D-058: most frequent written form; ties -> the one with more accented letters; then alphabetical.
    (Before: the form of the first child in the file, which depended on the row order.)"""
    return min(forms, key=lambda f: (-forms[f], -sum(c != plain(c) for c in f.lower()), f))


for p in pairs.values():
    p["response"] = representative(p["forms"])

out = []
for (lang, cid, resp), p in sorted(pairs.items()):
    it = items[cid]
    cue, other_cue = plain(p["cue"]), plain(it["cue_en"] if lang == "es" else it["cue_es"])
    other = "en" if lang == "es" else "es"
    out.append(dict(
        pair_id="P" + hashlib.sha1(f"{lang}|{cid}|{resp}".encode()).hexdigest()[:8], lang=lang, concept_id=cid, cue=p["cue"], response=p["response"],
        n_tokens=p["n_tokens"], grades="".join(sorted(p["grades"])), pos_prevista=it["pos_prevista"],
        problema=it["problema"],
        auto_repeticion=resp == cue,
        auto_misma_raiz=resp != cue and len(cue) >= 4 and resp[:4] == cue[:4],
        auto_traduccion=resp == other_cue,
        auto_multipalabra=" " in resp,
        auto_rojo=p["n_red"] > 0,
        auto_en_vocab_otra=resp in vocab[other] and resp not in {"[nombre]"},
        auto_nombre=p["masked"]))

def as_csv(r: dict) -> dict:
    """Lógicos como TRUE/FALSE (legibles igual en R y en pandas)."""
    return {k: (str(v).upper() if isinstance(v, bool) else v) for k, v in r.items()}


with open(ROOT / "data/processed/pairs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(map(as_csv, out))

# --- muestra piloto: por lengua, estratificada por categoría prevista; ~30 % con alguna bandera ---
rng = random.Random(SEED)


def stable_take(rows, n):
    """Muestra estable: ordena por un hash de (semilla, pair_id) y toma los n primeros.
    Si cambian los datos (p. ej. se excluye un niño), solo cambian los pares que desaparecen
    o los que entran en su lugar; con rng.sample cambiaba media muestra."""
    key = lambda r: hashlib.sha1(f"{SEED}|{r['pair_id']}".encode()).hexdigest()
    return sorted(rows, key=key)[:n]


flag = lambda r: any(r[k] for k in ("auto_repeticion", "auto_misma_raiz", "auto_traduccion",
                                     "auto_multipalabra", "auto_rojo", "auto_en_vocab_otra"))
sample = []
for lang in ("es", "en"):
    pool = [r for r in out if r["lang"] == lang and not r["auto_nombre"]]
    flagged = [r for r in pool if flag(r)]
    plain_ = [r for r in pool if not flag(r)]
    n_flag = round(N_PER_LANG * 0.3)
    take = stable_take(flagged, n_flag)
    by_pos = defaultdict(list)
    for r in plain_:
        by_pos[r["pos_prevista"]].append(r)
    rest = N_PER_LANG - n_flag
    for k, pos in enumerate(sorted(by_pos)):
        n = rest // 3 + (1 if k < rest % 3 else 0)
        take += stable_take(by_pos[pos], n)
    sample += take
rng.shuffle(sample)

pilot = ROOT / "coding" / "pilot"
pilot.mkdir(parents=True, exist_ok=True)
with open(pilot / "muestra_piloto_clave.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(sample[0])); w.writeheader(); w.writerows(map(as_csv, sample))
for c in CODERS:
    dest = pilot / f"plantilla_{c}.csv"
    if dest.exists():
        with open(dest, encoding="utf-8") as f:
            prev = list(csv.DictReader(f))
        if [r["pair_id"] for r in prev] == [r["pair_id"] for r in sample]:
            continue
        if any((r.get(k) or "").strip() for r in prev for k in FIELDS):
            # nunca sobrescribir una plantilla que ya se está codificando
            sys.exit(f"ALTO: {dest.relative_to(ROOT)} ya tiene códigos y no coincide con la nueva muestra. "
                     "Decide en el equipo cómo proceder antes de regenerar el piloto.")
        print(f"  {dest.name}: vacía y desfasada respecto a la muestra -> se regenera")
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pair_id", "lang", "cue", "response"] + FIELDS)
        for r in sample:
            w.writerow([r["pair_id"], r["lang"], r["cue"], r["response"]] + [""] * len(FIELDS))

print(f"{len(out)} pares únicos -> data/processed/pairs.csv · piloto: {len(sample)} pares "
      f"({sum(flag(r) for r in sample)} con bandera) -> coding/pilot/")
