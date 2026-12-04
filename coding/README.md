# Classification of responses (Q2)

Each of the 4 746 unique (language, cue, response) pairs of the original transcription was classified on five dimensions: lexical status, meaning relation (level 1: paradigmatic / syntagmatic / other; level 2: subtype), form relation and cross-language relation. The scheme and its rules are the prompt given to the models, `llm_q2/prompt_q2_v1.md`; `llm_q2/aclaraciones_v1_1.md` records how the boundary cases were applied in the human review. The procedure and its reliability are reported in the article (and in `results/paper/rq2_tableS3_coding.csv`).

## Procedure

1. **Three language models** (Claude, ChatGPT, Gemini; API, 2026-11-23) coded every pair with the same frozen prompt, in 19 batches of 250 pairs shuffled with seed 20261117 (`llm_q2/lotes/`; only `pair_id;lengua;estimulo;respuesta`, nothing about the child). Script: `llm_q2/clasificar_api.py` (needs API keys; outputs are not deterministic). Outputs: `llm_q2/api/<model>/<model>_todos.csv`; model identifiers, dates and settings in `registro_<model>.csv`.
2. **Human validation.** Two authors coded blind a sample of 300 pairs (200 random pairs and 100 pairs with a 2/3 majority of the models); a third author resolved their disagreements. The resulting standard is `llm_q2/validacion_humana/patron.csv`; agreement between coders in `kappa_codificadoras.csv` and model accuracy against the standard in `llm_vs_patron.csv`.
3. **Final codes.** Pairs on which the three models agreed on all main dimensions kept the shared code. The remaining pairs outside the validation sample were reviewed by one of two authors, who saw the three (anonymous) model votes. Eighty pairs were reviewed by both (`llm_q2/revision/acuerdo_solapamiento.csv`), with disagreements resolved by a third author. A rule for generic responses (*algo*, *something*, *thing*…) was applied to 49 pairs (`llm_q2/revision/genericas.csv`). Result: `llm_q2/revision/codificacion_q2_final.csv`. Its `fuente` column says where each code comes from; reviewers appear as `revision_R1`, `revision_R2` and `tercero`.

One of those pairs was a probable surname that is masked in the RIUBU deposit: its text is replaced by `[NOMBRE]` in the model outputs and the batches, its row is dropped from `codificacion_q2_final.csv`, and in the analyses the response belongs to the masked-name pair of the same cue (4 745 pairs). `analysis/rq2/20_rq2_datos.py` joins these codes to the responses (`data/processed/q2_codificacion.csv`, `data/processed/rq2/rq2_obs.csv`).

The individual coding sheets of the human coders are not distributed.
