# Reproducible pipeline for "Children's L1 and L2 word associations".
# Run from the repository root inside the conda environment (see README.md).
#
#   make all        everything that can be rebuilt from the published data (needs SWOW, see below)
#   make rq1 | rq2 | rq3 | rq4 | paper   one block at a time
#   make test       data integrity tests
#
# Interpreters can be overridden, e.g.  make rq2 R_RQ2="/usr/bin/Rscript --vanilla"  (see Dockerfile.rq2)
PY    ?= python
R     ?= Rscript --vanilla
R_RQ2 ?= $(R)

SWOW := data/external/swow/SWOW-EN18.zip data/external/swow/SWOW-RP22.zip

.PHONY: all data networks rq1 rq2 rq3 rq3-anchor rq4 paper sens-auto test check-swow

all: data networks rq1 rq2 rq3 rq4 paper

# --- 1. Public data (RIUBU deposit) -> responses; item table; unique pairs; Q2 coding ------------
data:
	$(PY) analysis/00_from_riubu.py
	$(PY) analysis/02_items.py
	$(PY) analysis/04_precode.py
	$(PY) analysis/rq2/20_rq2_datos.py

# --- 2. Reference networks (SWOW, downloaded by the user) and translations -------------------
check-swow:
	@for f in $(SWOW); do test -f $$f || { echo "Missing $$f: see data/external/swow/README.md"; exit 1; }; done

networks: check-swow
	$(PY) analysis/redes/06a_traducciones.py
	$(PY) analysis/redes/06b_swow_cobertura.py
	$(PY) analysis/redes/06b_swow_cobertura.py wordnet
	$(PY) analysis/redes/06c_cercania_relativa.py
	$(PY) analysis/redes/13_rq3_datos.py

# --- 3. RQ1: access (R) ----------------------------------------------------------------------
rq1:
	$(R) analysis/rq1/10_rq1_datos.R
	$(R) analysis/rq1/10_rq1_modelos.R a1 a2 a3 sens e diag ph
	$(R) analysis/rq1/10c_rq1_gam.R
	$(R) analysis/rq1/10d_rq1_aoa_en.R
	$(R) analysis/rq1/10e_rq1_aoa_l2.R
	$(R) analysis/rq1/10f_rq1_varianza_items.R
	$(PY) analysis/rq1/11_rq1_paper_tablas.py
	$(PY) analysis/rq1/11b_rq1_paper_figuras.py

# --- 4. RQ2: relation type (Ubuntu 24.04 R 4.3.3 / lme4 1.1-35.1 in the published run) -------
rq2:
	$(R_RQ2) analysis/rq2/21_rq2_modelos.R desc prin sens marg expl sens9
	$(PY) analysis/manuscrito/fig_rq2_tipo.py
	$(PY) analysis/rq2/22_rq2_paper.py

# --- 5. RQ3: L1 mediation with an adult anchor --------------------------------------------
# `preparar` splits SWOW participants (80/20) and writes the adult pairs to translate to
# data/private/ancla*/pares_ancla_a_traducir.csv. Those translations (data/private/ancla*/lotes/)
# are SWOW-derived and are not distributed: see docs/translation-protocol.md.
rq3: check-swow
	$(PY) analysis/redes/14_ancla_redes.py preparar
	$(MAKE) rq3-anchor

# The second split (S11) reuses the translations of the first anchor, so it is prepared after
# `medidas` of the first one; its own new pairs are in data/private/ancla_s11/lotes/.
rq3-anchor:
	@test -d data/private/ancla/lotes || { echo "Missing adult-anchor translations (data/private/ancla/lotes): see docs/translation-protocol.md"; exit 1; }
	$(PY) analysis/redes/14_ancla_redes.py medidas
	$(PY) analysis/redes/14_ancla_redes.py placebo
	RQ3_SEMILLA=S11-20261117 $(PY) analysis/redes/14_ancla_redes.py preparar
	@test -d data/private/ancla_s11/lotes || { echo "Missing translations of the second split (data/private/ancla_s11/lotes)"; exit 1; }
	RQ3_SEMILLA=S11-20261117 $(PY) analysis/redes/14_ancla_redes.py medidas
	$(R) analysis/redes/14_rq3_ancla_modelos.R a1 curso a2 a2comp a3 sens diag
	$(R) analysis/redes/14_rq3_ancla_modelos.R s11
	$(PY) analysis/redes/15_rq3_paper.py

# --- 6. RQ4: conceptual organisation (Python; spaCy vectors) --------------------------------
rq4: check-swow
	$(PY) analysis/redes/07a_rq4_prototipo.py
	$(PY) analysis/redes/07c_rq4_spacy.py md
	$(PY) analysis/redes/07c_rq4_spacy.py lg
	$(PY) analysis/redes/08_rq4.py todo
	$(PY) analysis/redes/08_rq4.py sens
	$(PY) analysis/redes/08d_rq4_revision.py a1
	$(PY) analysis/redes/08d_rq4_revision.py a2_r1
	$(PY) analysis/redes/08d_rq4_revision.py a2_sinpersona
	$(PY) analysis/redes/08d_rq4_revision.py a3
	$(PY) analysis/redes/09_rq4_paper_datos.py
	$(PY) analysis/redes/09b_rq4_paper_figuras.py
	$(PY) analysis/redes/09c_rq4_paper_tablas.py
	$(PY) analysis/redes/09d_rq4_paper_numeros.py

# --- 7. Cross-question material for the article (needs rq1-rq4) ----------------------------
paper:
	$(R) analysis/manuscrito/varianzas_componentes.R rq1
	$(R_RQ2) analysis/manuscrito/varianzas_componentes.R rq2
	$(PY) analysis/manuscrito/ajustes_rq2_rq3.py
	$(PY) analysis/manuscrito/tablas_extra.py
	$(PY) analysis/manuscrito/fig1_diseno_v2.py

# --- Sensitivity: response definition from automatic flags (results/tables/banderas_auto/) ---
sens-auto:
	PY="$(PY)" R="$(R)" bash analysis/sens_auto.sh

test:
	cd tests && $(R) -e 'testthat::test_dir(".", stop_on_failure = TRUE)'
