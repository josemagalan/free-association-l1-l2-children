"""02_items: tabla de ítems (conceptos) con características derivadas.

Entrada : data/metadata/cue_alignment.csv (curada a mano)
Salida  : data/processed/items.csv

orto_sim = 1 - Levenshtein(es, en) / max(len), sobre formas en minúscula y sin tildes.
zipf_es / zipf_en = frecuencia Zipf del estímulo en su lengua según wordfreq 3.1.1 (Speer, 2022;
datos CC BY-SA 4.0: subtítulos, Wikipedia, web, etc.; corpus de adultos). Medida provisional
hasta incorporar normas específicas (SUBTLEX-ESP/US, EsPal, frecuencia infantil).
Es una medida provisional de solapamiento ortográfico (proxy de cognado); se sustituirá o
complementará con una medida fonológica y con el juicio de cognado del equipo.
espal_* = propiedades del estímulo en español según EsPal (Duchon et al., 2013), base de
subtítulos, fonología castellana (D-020). Fichero: data/external/espal/ (ver su README). Las
valoraciones subjetivas (familiaridad, imaginabilidad, concreción) faltan en 23 estímulos, casi
todos adjetivos: quedan vacías, no se imputan.
gpt_* = estimaciones de GPT-4o de Martínez, Conde, Reviriego y Brysbaert (QJEP) para el estímulo
español (95/95); en_* = normas humanas del estímulo inglés: concreción de Brysbaert, Warriner y
Kuperman (2014; 95/95, escala 1-5) y Glasgow Norms (Scott et al., 2019; 73/95, entrada general).
es_edad_adquisicion = edad de adquisición subjetiva de Alonso, Fernández y Díez (2015); 84/95.
Candidatas: su uso en los modelos está pendiente de decisión del equipo (ver gaps.md).
"""
import csv
import unicodedata
from pathlib import Path

from wordfreq import zipf_frequency

ROOT = Path(__file__).resolve().parents[1]


def plain(s: str) -> str:
    return unicodedata.normalize("NFKD", s.strip().lower()).encode("ascii", "ignore").decode()


def lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


rows = list(csv.DictReader(open(ROOT / "data/metadata/cue_alignment.csv", encoding="utf-8")))

# D-020: EsPal (subtítulos). Se empareja por la forma sin tildes (p. ej. «Lagrima» -> «lágrima»).
ESPAL = ROOT / "data/external/espal/espal_subtitulos_estimulos_es.tsv"
ESPAL_COLS = {"zipf": "espal_zipf", "frq": "espal_frq_pm", "max_lem_cat": "espal_cat_lema",
              "num_letters": "espal_letras", "es_num_syll": "espal_silabas", "N": "espal_vecinos_N",
              "familiarity": "espal_familiaridad", "imageability": "espal_imaginabilidad",
              "concreteness": "espal_concrecion"}
with open(ESPAL, encoding="utf-8") as f:
    espal = {plain(r["word"]): r for r in csv.DictReader(f, delimiter="\t")}
def read_tsv(path, key):
    with open(path, encoding="utf-8") as f:
        return {plain(r[key]): r for r in csv.DictReader(f, delimiter="\t")}


GPT = read_tsv(ROOT / "data/external/martinez2025_gpt/gpt_estimaciones_estimulos_es.tsv", "word")
EN = read_tsv(ROOT / "data/external/normas_en/brysbaert2014_glasgow2019_estimulos_en.tsv", "word")
AOA = read_tsv(ROOT / "data/external/alonso2015_aoa/alonso2015_aoa_estimulos_es.tsv", "word")

for r in rows:
    a, b = plain(r["cue_es"]), plain(r["cue_en"])
    r["orto_sim"] = round(1 - lev(a, b) / max(len(a), len(b)), 3)
    r["n_problemas"] = len([t for t in r["problema"].split(";") if t])
    r["zipf_es"] = zipf_frequency(r["cue_es"].strip().lower(), "es")
    r["zipf_en"] = zipf_frequency(r["cue_en"].strip().lower(), "en")
    e = espal.get(plain(r["cue_es"]))
    if e is None:
        raise SystemExit(f"EsPal: falta el estímulo {r['cue_es']!r} en {ESPAL.name}")
    for src, dst in ESPAL_COLS.items():
        r[dst] = (e.get(src) or "").strip()
    g, n = GPT.get(plain(r["cue_es"])), EN.get(plain(r["cue_en"]))
    if g is None or n is None:
        raise SystemExit(f"Normas: falta {r['cue_es']!r} o {r['cue_en']!r}")
    r["es_edad_adquisicion"] = AOA[plain(r["cue_es"])]["aoa_media"]  # Alonso et al. (2015); 84/95
    for k in ("gpt_familiaridad", "gpt_concrecion"):
        r[k] = g[k]
    for k in ("brys_concrecion", "glasgow_familiaridad", "glasgow_imaginabilidad", "glasgow_edad_adquisicion"):
        r["en_" + k] = n[k]
dest = ROOT / "data/processed/items.csv"
with open(dest, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} ítems -> {dest.relative_to(ROOT)}")
