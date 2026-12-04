# Data

## Design in brief

58 children from grades 4, 5 and 6 (18, 20 and 20 children) of Spanish primary schools. Each child saw 95 cue concepts, organised in two lists (`L1_*`, 46 concepts; `L2_*`, 49 concepts). Each child did one list in Spanish and the other in English (`group` ES1 / ES2 says which list was done in Spanish), and wrote up to two associations per cue. Hence every concept was answered in both languages, but by different children.

Column names and category labels are in Spanish; the meaning of each is given below.

## Origin

All participant data come from the public deposit in `riubu/` (see its README). `analysis/00_from_riubu.py` turns it into `processed/responses_long.csv`; everything else in `processed/` is computed from that file and from the material in `metadata/`, `external/` and `../coding/`.

## `processed/responses_long.csv`: one row per child × cue × response position (11 020 rows)

| Column | Meaning |
| --- | --- |
| `child_id` | Neutral identifier of the RIUBU deposit (P01–P58, random within grade) |
| `grade` | 4, 5, 6 |
| `sex` | F, M |
| `group` | ES1 / ES2: list done in Spanish (counterbalancing) |
| `lang` | `es` (L1 Spanish) / `en` (L2 English) |
| `list` | 1, 2 |
| `concept_id` | Concept (`L1_01` … `L2_49`), see `metadata/cue_alignment.csv` |
| `cue` | Cue as presented |
| `resp_order` | 1 = first response, 2 = second |
| `response_raw` | Response as written (trimmed); names of private persons masked as `[NOMBRE]` (`[NAME]` in the deposit) |
| `response` | `response_raw` in lower case |
| `is_missing` | Empty cell (no response) |
| `is_red` | Marked by the transcribers as a non-existent word (`response_k_nonword` in the deposit; red text in the original sheets) |
| `is_name_masked` | The response was the name of a private person and was replaced by `[NOMBRE]` |

## `metadata/cue_alignment.csv` and `processed/items.csv`: one row per concept (95)

`cue_alignment.csv` is the hand-curated Spanish–English pairing: `cue_es`, `cue_en`, `pos_prevista` (intended category: `verbo`, `sustantivo`, `adjetivo`), `problema` (equivalence problems, `;`-separated), `nota`, `cognado` (`si`/`no`), `equivalencia` (`buena` good, `dudosa` doubtful, `no_equivalente` not equivalent).

`items.csv` (from `analysis/02_items.py`) adds item predictors:

| Columns | Meaning | Source |
| --- | --- | --- |
| `orto_sim` | 1 − normalised Levenshtein distance between the cues without accents (cognate status, continuous) | computed |
| `n_problemas` | Number of equivalence problems | computed |
| `zipf_es`, `zipf_en` | Zipf frequency of the cue | wordfreq 3.1.1 |
| `espal_*` | Frequency, length, syllables, neighbours, familiarity, imageability, concreteness (Spanish) | EsPal |
| `es_edad_adquisicion` | Age of acquisition (Spanish) | Alonso et al. (2015) |
| `gpt_familiaridad`, `gpt_concrecion` | Familiarity and concreteness estimates by GPT-4o (Spanish) | Martínez et al. (QJEP) |
| `en_brys_concrecion` | Concreteness (English) | Brysbaert et al. (2014) |
| `en_glasgow_*` | Familiarity, imageability, age of acquisition (English) | Glasgow Norms (Scott et al., 2019) |

## `processed/pairs.csv`: unique (language, cue, response) pairs (4 745)

`pair_id` is a stable hash of language, concept and normalised response. `n_tokens` = number of children who gave it; `grades` = grades in which it occurs; `auto_*` = automatic flags (repetition of the cue, same root, translation of the cue, multiword, red, word of the other language, masked name) used before the final coding.

## `processed/q2_codificacion.csv`: final classification of each pair (Q2 coding)

| Column | Meaning |
| --- | --- |
| `sig_n1` | Meaning relation, level 1: `PAR` paradigmatic, `SIN` syntagmatic, `OTR` no meaning relation |
| `sig_n2` | Meaning relation, level 2 (descriptive): `sinonimo`, `antonimo`, `coordinado`, `hiper_hipo`, `tematica`, `colocacion`, `atributo`, `personal`, `sin_relacion` |
| `forma` | Form relation with the cue: `ninguna`, `morfologica`, `fonologica_ortografica`, `compuesto_expresion` |
| `interlingue` | Cross-language relation: `ninguna`, `otra_lengua`, `mediacion_forma`, `traduccion_estimulo` |
| `estado_lexico` | Lexical status: `valida`, `error_ort` misspelling, `no_palabra` non-word, `derivacion_inventada` invented derivation, `otra_lengua` word of the other language, `repeticion` repetition, `compartida` shared form, `nombre` name |
| `fuente` | Where the final code comes from: `llm_unanime` (three LLMs agree), `patron_validacion` (human standard of the validation sample), `revision_R1` / `revision_R2` (assisted human review by reviewer 1 or 2), `revision_acuerdo` (both reviewers agreed on the overlap), `tercero` (third author resolved a disagreement), `+regla_genericas` (rule for generic responses), `+n2_gemini` (level-2 tie broken with one model) |
| `unanime_llm`, `may_*` | Whether the three LLMs agreed; majority code of the LLMs per dimension |
| `genericas`, `correccion_n1n2`, `fuera_de_votos`, `cambia_unanime` | Flags used in sensitivity analyses |

Built from `coding/llm_q2/revision/codificacion_q2_final.csv` and the three LLM outputs by `analysis/rq2/20_rq2_datos.py`. The coding scheme is in `coding/llm_q2/prompt_q2_v1.md`.

## Analysis files (rebuilt by the pipeline)

- `processed/rq1/rq1_obs.csv`: one row per child × cue; `acceso` = at least one response; `prof` = second response given access; `curso_c` = grade centred at 5. `rq1_items.csv`: item predictors standardised (`*_z`) and observed response rates. `rq1_aoa_imp.csv`: 20 imputations of the Spanish age of acquisition.
- `processed/rq2/rq2_obs.csv`: one row per non-empty response with its Q2 codes.
- `processed/redes/traducciones_auto.csv`: dictionary translations (WordNet / OMW) of each pair and automatic exclusions.
- `processed/redes/llm/traduccion_llm_v2.csv`: in-context translation of each children's response into the other language (language model, frozen instructions v2, human review of doubtful cases; `docs/translation-protocol.md`). `traduccion_llm_v1_muestra.csv`: validation sample of instructions v1 (200 pairs; results in `results/tables/redes_validacion_traduccion_v1.csv`).
- `processed/redes/vecinos_forma.csv`: hand-checked Spanish orthographic neighbours of the English cues (RQ3, A3).

Files derived from SWOW (`pares_swow*.csv`, `rq3_respuestas.csv`, adult anchor) are not distributed; `make networks` and `make rq3` rebuild them.

## Exclusions applied before these files

- Of 60 answer sheets, two shared an original code and could not be attributed to a single child; both were excluded (n = 58). This was done before the deposit.
- What counts as a response (e.g. non-words, invented derivations, words of the other language) is defined in the article; the codes above allow every alternative definition.
