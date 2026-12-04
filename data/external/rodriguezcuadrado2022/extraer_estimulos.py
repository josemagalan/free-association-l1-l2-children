"""Extrae la edad de adquisición L2 (Rodríguez-Cuadrado et al., 2022) de los 95 estímulos ingleses (D-046).
Uso (desde la raíz del repositorio): python3 data/external/rodriguezcuadrado2022/extraer_estimulos.py
Salida: data/external/rodriguezcuadrado2022/rc2022_aoa_l2_estimulos.tsv (los 95 estímulos; NA si la palabra no está en la base)."""
import csv
import openpyxl

BASE = "data/external/rodriguezcuadrado2022/"
wb = openpyxl.load_workbook(BASE + "rodriguezcuadrado2022_aoa_l2.xlsx", read_only=True, data_only=True)
filas = list(wb["Data"].iter_rows(values_only=True))
assert filas[0] == ("Id", "Word", "Word_Spanish", "Mean_AoA_Eng", "SD_AoA_Eng", "Perc_Knowledge", "N"), filas[0]
norma = {}
for r in filas[1:]:
    clave = str(r[1]).strip().lower()
    assert clave not in norma, clave
    norma[clave] = r
assert len(norma) == 1604
items = list(csv.DictReader(open("data/processed/rq1/rq1_items.csv", encoding="utf-8")))
assert len(items) == 95
with open(BASE + "rc2022_aoa_l2_estimulos.tsv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["concept_id", "cue_en", "cue_es", "rc_word_spanish", "rc_aoa_l2", "rc_sd", "rc_perc_knowledge", "rc_n"])
    for x in items:
        r = norma.get(x["cue_en"].strip().lower())
        if r is None:
            w.writerow([x["concept_id"], x["cue_en"], x["cue_es"], "NA", "NA", "NA", "NA", "NA"])
        else:
            w.writerow([x["concept_id"], x["cue_en"], x["cue_es"], r[2], f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.2f}", r[6]])
print("cubiertos:", sum(x["cue_en"].strip().lower() in norma for x in items), "de", len(items))
