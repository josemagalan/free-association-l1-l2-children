# Public dataset (RIUBU deposit)

These files are the dataset submitted on 3 December 2026 to RIUBU, the institutional repository of the University of Burgos, byte for byte (`checksums.sha256`). RIUBU will be the permanent home of the data; until the deposit is published (handle/DOI pending), this is its public copy. Everything in this repository is computed from these files.

| File | Contents |
| --- | --- |
| `free_association.csv` | One row per participant × cue (5 510 trials); the two response slots in the order written; non-word marks |
| `cues.csv` | The 95 Spanish–English cue pairs and their lists |
| `codebook.csv` | Definition and allowed values of every variable |
| `readme.txt` | Dataset description (participants, task, ethics, licence) as deposited |
| `checksums.sha256` | SHA-256 of the four files above |

`analysis/00_from_riubu.py` checks the checksums and stacks the two response slots into `data/processed/responses_long.csv`, the file the pipeline starts from.

**How the deposit was made (authors only).** From the original spreadsheets, the authors excluded a duplicated answer sheet and its original, masked names of private persons as `[NAME]`, and assigned the neutral identifiers P01–P58 at random within grade. Neither the original codes nor the key are public. The analyses in the article were rerun from this deposit, so the published numbers come from exactly these files.

**Licence and citation.** CC BY 4.0. Cite the dataset as: Suárez-Coalla, M. P., Pérez-Litago, U., García Castro, L., Esteban Saster, C., & Galán, J. M. (2026). *Free word association responses in Spanish (L1) and English (L2) from Spanish primary-school children* [Data set]. RIUBU, Universidad de Burgos (handle to be assigned).
