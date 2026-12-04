# Children's word associations in L1 Spanish and L2 English

Data, code and analysis outputs for the article

> Suárez-Coalla, P., Esteban Saster, C., Pérez-Litago, U., & Galán, J. M. *Finding something to say: Access, relation type, L1 mediation and conceptual organization in primary-school children's word associations in L1 Spanish and L2 English* (manuscript in preparation).

The data are the public dataset deposited in RIUBU, the repository of the University of Burgos (`data/riubu/`; handle pending). Fifty-eight Spanish primary-school children (grades 4–6) gave up to two free associations to 95 cue concepts, about half in Spanish (L1) and half in English (L2), with the two lists counterbalanced across children. The repository rebuilds every table, figure and number reported in the article from the pseudonymised data:

| | Question | Main scripts |
| --- | --- | --- |
| RQ1 | Access: which children and cues get a response in English? | `analysis/rq1/` (R, `lme4`, `mice`) |
| RQ2 | Relation type: paradigmatic, syntagmatic and form-based responses by language and grade | `analysis/rq2/` (R) |
| RQ3 | L1 mediation: are English responses closer to the Spanish adult network than adults' are? | `analysis/redes/13-15_*` (Python + R) |
| RQ4 | Conceptual organisation: do concepts relate to each other alike in both languages? | `analysis/redes/07-09_*` (Python, spaCy) |

All analyses are exploratory. Each one follows a written analysis plan (`docs/analysis-plans/`, in Spanish), written before the models were fitted but not preregistered; later additions are labelled *post hoc* in the article.

## Repository layout

| Folder | Contents |
| --- | --- |
| `data/riubu/` | **The public dataset** as submitted to RIUBU (University of Burgos repository): every analysis starts here |
| `data/processed/` | Responses in long format and derived tables, all computed from `data/riubu/`. Codebook: `data/README.md` |
| `data/metadata/` | Spanish–English cue alignment (95 concepts) |
| `data/external/` | Values of published lexical norms for our 95 cues only, with their sources |
| `coding/` | Classification of responses (Q2): LLM outputs, human validation and final codes |
| `analysis/` | Pipeline scripts, numbered in running order |
| `results/` | All generated tables (`tables/`), article tables and numbers (`paper/`) and figures (`figures/`) |
| `docs/` | Analysis plans and the translation protocol |
| `tests/` | Data integrity tests (`testthat`) |

Code comments and intermediate table names are in Spanish; article tables (`results/paper/`) and figures are in English. Labels such as `D-048` in comments refer to the team's internal decision log; the decisions that matter for the results are described in the article and in the analysis plans.

## Reproducing the results

### 1. Environment

```bash
micromamba create -f environment.yml        # or: conda env create -f environment.yml
micromamba activate libreasoc
```

`environment.yml` pins the versions used for the published run of RQ1, RQ3 and RQ4 (R 4.5.3, lme4 2.0-6, mice 3.19.0; Python 3.12, numpy 2.2.6, scipy 1.15.3, pandas 2.3.3, spaCy 3.8.18 with the `es_core_news_lg/md` and `en_core_web_lg/md` 3.8.0 models). RQ2 was fitted with the Ubuntu 24.04 packages of R 4.3.3 and lme4 1.1-35.1; `Dockerfile.rq2` recreates that setup (instructions inside). On Ubuntu 24.04, `sudo apt install r-base-core r-cran-lme4 r-cran-ggplot2` and `make rq2 R_RQ2="/usr/bin/Rscript --vanilla"` do the same. The exact versions behind each table are in `results/tables/*sessioninfo*.txt`.

`make networks` needs the NLTK WordNet corpora (`wordnet`, `omw-1.4`, `omw-2.0`): `python -m nltk.downloader wordnet omw-1.4 omw-2.0`.

### 2. External data you have to download

The *Small World of Words* norms (SWOW-EN18 and SWOW-RP22) are licensed CC BY-NC-ND and cannot be redistributed. Download the two zip files and place them in `data/external/swow/` (instructions and checksums in `data/external/swow/README.md`). They are needed for RQ3 and RQ4 and for the response-level network measures.

### 3. Run

```bash
make data        # RIUBU deposit -> responses; item table, unique pairs, Q2 coding
make networks    # translations and SWOW-based measures (needs SWOW)
make rq1 rq2 rq4
make rq3         # see the note below
make paper       # cross-question tables and the design figure
make test
```

`make all` runs everything in order. RQ1 takes the longest (20 imputations × several mixed models).

**RQ3 note.** RQ3 compares children with held-out SWOW adults. The adults' responses were translated with a language model following the protocol in `docs/translation-protocol.md`. Because those translations are derived from SWOW data, they are not distributed. `make rq3` rebuilds the anchor split and writes the adult pairs to translate (`data/private/ancla/pares_ancla_a_traducir.csv`). With their translations in `data/private/ancla/lotes/` (and, for the second split S11, in `data/private/ancla_s11/lotes/`), `make rq3-anchor` runs the measures and models. The translations of the **children's** responses (with their human review) are distributed in `data/processed/redes/llm/traduccion_llm_v2.csv`.

**Sensitivity with automatic flags.** `make sens-auto` reruns RQ1 and RQ4 with the earlier response definition (automatic flags instead of the final coding) in a temporary copy and writes `results/tables/banderas_auto/`, which `make paper` uses for the comparison of the two definitions.

### What is and is not reproducible from this repository

- From the published data: RQ1, RQ2 and the Q2 coding summaries.
- With SWOW (free download for research): the network measures, RQ4 and the first stages of RQ3.
- RQ3 models: need the adult-anchor translations (see above).
- The classification of responses (Q2) by three language models via API (`coding/llm_q2/clasificar_api.py`) and the human reviews are not deterministic; their outputs are distributed in `coding/`.

### How the published results were produced

All files in `results/` and the article's numbers were generated on 4 December 2026 by running this pipeline from `data/riubu/` (Ubuntu 24.04; environment as in `environment.yml`, RQ2 with Ubuntu's R 4.3.3). The earlier drafts of the article had been computed from the same responses under other participant codes; switching to the deposit changed only results that resample children (bootstrap, permutations, simulations) and, slightly, RQ3 and RQ4, where one response is now masked; no conclusion changed.

A rerun in the same environment reproduces the tables byte for byte, with two known exceptions:

- RQ3: the percentiles of `14_ancla_redes.py` rank cosines with ties, and the last floating-point digit of those cosines depends on the machine; p values can differ in the third decimal.
- Figures: same content; fonts and image size may differ slightly with other versions of matplotlib or ggplot2, or other fonts installed.

## Data protection

All analyses use the data as deposited in RIUBU (`data/riubu/`). Children are identified only by the deposit's neutral identifiers (P01–P58, assigned at random within grade); the original codes and their key stay with the authors. Names of private persons are masked as `[NAME]` in the deposit; `analysis/00_from_riubu.py` relabels them `[NOMBRE]`, the label used in the coding files, so that every response keeps its codes. Names of public figures and fictional characters are kept. The language models that coded and translated the responses received only cue–response pairs, never information about the child.

## Licences

- Code: MIT (`LICENSE`).
- Data in `data/riubu/` (as deposited), `data/processed/`, `data/metadata/` and `coding/`, and generated results: CC BY 4.0 (`data/LICENSE.md`).
- Third-party norms in `data/external/`: the terms of each source (see the README in each folder). SWOW is not included.

## Citation

Cite the article and the dataset (`data/riubu/README.md`); code: `CITATION.cff`.
