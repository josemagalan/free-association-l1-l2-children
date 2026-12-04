"""00_from_riubu: public data (RIUBU deposit) -> data/processed/responses_long.csv

Input : data/riubu/free_association.csv (one row per participant x cue; as deposited in RIUBU,
        checked against data/riubu/checksums.sha256)
Output: data/processed/responses_long.csv (one row per participant x cue x response slot), the file the
        whole pipeline starts from.

Conversions:
  participant_id -> child_id (P01-P58, unchanged); sex girl/boy -> F/M; language -> es/en;
  group = list the child did in Spanish (ES1/ES2, counterbalancing);
  response_k -> response_raw (as transcribed) and response (lower case);
  is_missing = empty slot; is_red = response_k_nonword (marked as a non-word by the transcribers);
  [NAME] (names of private persons, masked) -> [NOMBRE], the label used by the coding files, so that
  every response keeps the pair identifier (hash of language, concept and response) of the coding.
Rows are ordered by child, language (English file first, as in the original spreadsheets), concept and
response slot.
Usage (from the repository root): python analysis/00_from_riubu.py
"""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "riubu"
OUT = ROOT / "data" / "processed" / "responses_long.csv"

# integrity of the deposit
for line in (SRC / "checksums.sha256").read_text(encoding="utf-8").splitlines():
    digest, name = line.split()
    if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{name}: checksum does not match the RIUBU deposit")

with open(SRC / "free_association.csv", encoding="utf-8", newline="") as fh:
    trials = list(csv.DictReader(fh))

LANG = {"Spanish": "es", "English": "en"}
SEX = {"girl": "F", "boy": "M"}
group = {t["participant_id"]: f"ES{t['list']}" for t in trials if t["language"] == "Spanish"}

rows = []
for t in trials:
    for k in ("1", "2"):
        raw = t[f"response_{k}"]
        if raw == "[NAME]":
            raw = "[NOMBRE]"
        rows.append({
            "child_id": t["participant_id"], "grade": t["grade"], "sex": SEX[t["sex"]],
            "group": group[t["participant_id"]], "lang": LANG[t["language"]], "list": t["list"],
            "concept_id": t["concept_id"], "cue": t["cue"], "resp_order": k,
            "response_raw": raw, "response": raw.lower(),
            "is_missing": "TRUE" if raw == "" else "FALSE",
            "is_red": "TRUE" if t[f"response_{k}_nonword"] == "TRUE" else "FALSE",
            "is_name_masked": "TRUE" if raw == "[NOMBRE]" else "FALSE",
        })
rows.sort(key=lambda r: (r["child_id"], r["lang"] != "en", r["concept_id"], r["resp_order"]))

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
kids = {r["child_id"] for r in rows}
print(f"{len(rows)} rows, {len(kids)} children -> {OUT.relative_to(ROOT)}")
