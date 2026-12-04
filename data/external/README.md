# External lexical norms

Only the values for our 95 cues are included, each with its source, retrieval date and checksum (README in each folder, in Spanish). Cite the original sources if you use them.

| Folder | Source | Variables | Coverage |
| --- | --- | --- | --- |
| `espal/` | EsPal (Duchon et al., 2013), subtitle corpus | frequency, length, neighbours; familiarity, imageability, concreteness (ES) | 95; ratings 72 |
| `alonso2015_aoa/` | Alonso, Fernández & Díez (2015) | age of acquisition (ES) | 84 |
| `martinez2025_gpt/` | Martínez, Conde, Reviriego & Brysbaert (QJEP), GPT-4o estimates | familiarity, concreteness (ES) | 95 |
| `normas_en/` | Brysbaert, Warriner & Kuperman (2014); Glasgow Norms (Scott et al., 2019); Kuperman et al. (2012) | concreteness; familiarity, imageability, age of acquisition (EN) | 95; Glasgow 73 |
| `rodriguezcuadrado2022/` | Rodríguez-Cuadrado et al. (2022), CC BY 4.0 | age of acquisition of English words by Spanish L2 learners | 47 |
| `swow/` | Small World of Words (not included; see its README) | adult association networks (EN, Rioplatense ES) | 95 EN, 90 ES |

`rodriguezcuadrado2022/extraer_estimulos.py` extracts our cues from the full norm file (`rodriguezcuadrado2022_aoa_l2.xlsx`, OSF https://osf.io/gr8xd/, not included); the extracted values are in `rc2022_aoa_l2_estimulos.tsv`.

Frequencies (`zipf_es`, `zipf_en`) come from the Python package `wordfreq` 3.1.1 and are computed by `analysis/02_items.py`.
