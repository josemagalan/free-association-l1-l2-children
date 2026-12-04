"""Tablas de configuración y software de RQ2 y RQ3 para el suplementario del artículo (D-053).

Recoge lo que fijan los SAP (docs/analysis-plans/rq2.md con la enmienda D-050; rq3.md con la
enmienda D-041 y D-042) y las versiones de R y de los paquetes de los ficheros sessionInfo guardados
con los resultados. No hace ningún cálculo.
Salidas: results/paper/rq2_tableS4_settings.csv, results/paper/rq3_tableS6_settings.csv
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAB = ROOT / "results/tables"
OUT = ROOT / "results/paper"


def versiones(fichero, paquetes):
    txt = (TAB / fichero).read_text(encoding="utf-8")
    r = re.search(r"R version (\S+)", txt).group(1)
    v = [f"R {r}"]
    for p in paquetes:
        m = re.search(rf"\b{re.escape(p)}_(\S+)", txt)
        if m:
            v.append(f"{p} {m.group(1)}")
    return "; ".join(v)


def guarda(nombre, filas):
    with open(OUT / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Setting", "Value"])
        w.writerows(filas)
    print("→", nombre)


guarda("rq2_tableS4_settings.csv", [
    ("Unit", "Response (first and second responses), excluding uninterpretable responses, invented derivations of the cue and words of the other language"),
    ("Outcomes", "A1 no meaning relation vs. paradigmatic or syntagmatic; A2 paradigmatic vs. syntagmatic (related responses); A3 any form relation vs. none"),
    ("Model", "Binomial GLMM, lme4 glmer (Laplace approximation), bobyqa optimizer (maxfun 2e5)"),
    ("Fixed effects", "Language (Spanish reference) × grade (centred at grade 5) + intended category of the cue (noun reference)"),
    ("Random effects", "(1 + English | concept) + (1 + English | child); fallback rule: separate language variances, then intercepts only; the same structure in sensitivity analyses"),
    ("Tests", "Likelihood-ratio tests (ML): language (additive vs. without language) and language × grade (full vs. additive); Holm across A1–A3"),
    ("Effect sizes", "Conditional OR with Wald 95% CI; observed proportions; model-based marginal probabilities by simulation of new children and concepts (20,000 draws, seed 20261202)"),
    ("Exploratory (post hoc)", "E1 language × English response rate of the concept; E2 language × polysemy of the English cue; E3 form subtypes; E4 grade as a factor (E3–E4 random intercepts only)"),
    ("Software", versiones("rq2_sessioninfo_prin.txt", ["lme4", "Matrix"])),
])

guarda("rq3_tableS6_settings.csv", [
    ("Reference networks", "SWOW-EN18 and SWOW-RP22; participants split 80/20 by a hash of their identifier (seed 20261117); networks rebuilt from the 80% part (R1–R3, all official cues); PPMI vectors"),
    ("Closeness", "Percentile of the cue–word cosine among all network nodes (ties at mid-rank), logit scale clipped at 0.005 and 0.995"),
    ("Anchor responses", "First and second responses of held-out adults to our cues; translated with the same rules as the children's responses (reused when the pair was already translated)"),
    ("A1 model", "Linear mixed model of the cross-network difference: language (EN +0.5 / ES −0.5) × group (children +0.5 / adults −0.5) + (1 | participant) + uncorrelated concept intercept and slopes of language, group and language × group; ML; best of three optimizers. The amended plan also had a random slope of language by child; its variance was estimated at zero (singular fit), so it was dropped (D-043)"),
    ("A2 model", "Logistic GLMM of being a direct associate in long format (own vs. other network): network × language × group + (1 | response token) + (1 | participant) + uncorrelated concept slopes"),
    ("Tests", "Likelihood-ratio tests (ML), checking that the reduced model does not have a higher likelihood; Holm over A1 and A2; Wald 95% CI"),
    ("Grade (children only)", "Language × grade in the A1 model restricted to children"),
    ("A3 (exploratory)", "Per-concept difference in differences of logit closeness to the Spanish orthographic neighbour; t test across concepts; random-word placebo (500 replications, post hoc)"),
    ("Second split (S11)", "Same pipeline with another seed (S11-20261117)"),
    ("Software", versiones("rq3b_sessioninfo.txt", ["lme4", "Matrix"]) + "; Python (pandas, numpy, scipy) for the networks"),
])
