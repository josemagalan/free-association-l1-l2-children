# RQ1 and RQ4 with the earlier response definition (automatic flags)

Sensitivity analysis. Before the final coding of responses (Q2), a response was defined by automatic flags: a non-empty cell not marked in red (in RQ4, also the automatic exclusions in `data/processed/redes/traducciones_auto.csv`). The main analyses use the final coding instead. These tables are RQ1 (including PH6, PH7 and PH7b) and RQ4 under the earlier definition; `analysis/manuscrito/tablas_extra.py` compares both (`results/paper/coding_comparison.csv`).

Rebuilt by `make sens-auto` (`analysis/sens_auto.sh`: `RQ1_CODIFICACION=auto`, `RQ4_CODIFICACION=auto`, in a temporary copy of the repository). In auto mode RQ4 reads `data/processed/redes/pares_swow_wordnet.csv`, the version of the pairs file used for the earlier definition.
