#!/usr/bin/env bash
# Sensitivity analysis "automatic flags" (D-052): RQ1 and RQ4 with the response definition used before
# the final coding (non-empty, non-red cell; in RQ4 also the automatic exclusions of traducciones_auto.csv).
# Runs in a temporary copy of the repository so that the main results are never overwritten, and copies
# the tables to results/tables/banderas_auto/. Needs `make data networks` first (and SWOW for RQ4).
# Usage (from the repository root):  bash analysis/sens_auto.sh   or   make sens-auto
set -euo pipefail
PY=${PY:-python}
R=${R:-Rscript --vanilla}
ROOT=$(pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
cp -r "$ROOT"/. "$TMP"/
cd "$TMP"
export RQ1_CODIFICACION=auto RQ4_CODIFICACION=auto
$R analysis/rq1/10_rq1_datos.R
$R analysis/rq1/10_rq1_modelos.R a1 a2 a3 sens e diag ph
$R analysis/rq1/10c_rq1_gam.R
$R analysis/rq1/10d_rq1_aoa_en.R
$R analysis/rq1/10e_rq1_aoa_l2.R
$PY analysis/redes/08_rq4.py todo
$PY analysis/redes/08_rq4.py sens
for m in a1 a2_r1 a2_sinpersona a3; do $PY analysis/redes/08d_rq4_revision.py $m; done
OUT="$ROOT/results/tables/banderas_auto"
mkdir -p "$OUT"
for f in rq1_a1 rq1_a1_optimizadores rq1_a2 rq1_a3 rq1_a3_conjunto rq1_diag rq1_e1 rq1_e2 \
         rq1_ph5_frecuencia_por_curso rq1_ph6_gam rq1_ph7_aoa_en rq1_ph7_aoa_en_comparacion \
         rq1_ph7b_aoa_l2 rq1_ph7b_aoa_l2_comparacion rq1_posthoc rq1_sens \
         rq4_a1 rq4_a2 rq4_a2_cursos rq4_a2_nula rq4_a3 rq4_a3_conceptos rq4_revision_a1 \
         rq4_revision_a2_r1 rq4_revision_a2_sinpersona rq4_revision_a3 rq4_sens; do
  cp "results/tables/$f.csv" "$OUT/"
done
cp results/tables/rq1_sessioninfo.txt "$OUT/"
echo "-> results/tables/banderas_auto/"
