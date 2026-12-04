# Normas de los 95 estímulos en inglés (D-021, D-045)

Fichero: `brysbaert2014_glasgow2019_estimulos_en.tsv` (SHA-256 `dc52824afe12b2ce606725b067712115d6b9cbddf8ed6052159b638821af3fe7`). Material suplementario de las revistas, consultado el 2026-11-05 con el navegador integrado.

| Columna | Fuente | Cobertura |
| --- | --- | --- |
| `brys_concrecion` (1-5) | Brysbaert, M., Warriner, A. B. y Kuperman, V. (2014). Concreteness ratings for 40 thousand generally known English word lemmas. *Behavior Research Methods, 46*, 904-911. https://doi.org/10.3758/s13428-013-0403-5 (ESM 1, SHA-256 `1673ead7…4545`) | 95/95 |
| `glasgow_*` (concreción, imaginabilidad, familiaridad 1-7; edad de adquisición 1-7 en tramos de dos años) | Scott, G. G., Keitel, A., Becirspahic, M., Yao, B. y Sereno, S. C. (2019). The Glasgow Norms: Ratings of 5,500 words on nine scales. *Behavior Research Methods, 51*, 1258-1270. https://doi.org/10.3758/s13428-018-1099-3 (ESM 2, SHA-256 `30d7776e…bc39`) | 73/95 |

- Glasgow da valores por sentido en las palabras ambiguas (*seal (animal)*, *plot (land)*…); aquí se usa la **entrada general** (sin sentido). Faltan 22 estímulos, sobre todo verbos muy frecuentes (*drink*, *walk*, *think*, *say*…).

## Kuperman et al. (2012) — `kuperman2012_aoa_estimulos_en.tsv`

SHA-256 `1e139ad2d360ffcfa572531cec46986b3ee2f6990dc4155124ae89cd34dd5d36`. Cobertura **95/95** (forma de la palabra; ninguna entrada por sentido).

Kuperman, V., Stadthagen-Gonzalez, H. y Brysbaert, M. (2012). Age-of-acquisition ratings for 30,000 English words. *Behavior Research Methods, 44*, 978-990. https://doi.org/10.3758/s13428-012-0210-4

| Columna | Contenido |
| --- | --- |
| `kup_aoa` | `AoA_Kup`: edad de adquisición media en años (la que se usa en PH7) |
| `kup_aoa_lem` | `AoA_Kup_lem`: la del lema (idéntica en los 95 estímulos) |
| `kup_perc_known` | proporción de evaluadores que conocían la palabra (1,00 en los 95) |
| `freq_pm_subtlex` | frecuencia por millón de SUBTLEX-US incluida en el fichero (no se usa) |

**Procedencia.** La web del CRR (crr.ugent.be) no es accesible desde el entorno, así que el fichero se obtuvo de copias redistribuidas del original y se cotejó con tres fuentes independientes (2026-11-17):

1. `AoA_51715_words.csv` (la versión ampliada del CRR), dentro del paquete PyPI `lingfeat` 1.0.0b19 (`lingfeat/_LexicoSemantic/resources/AoAKuperman.csv`; SHA-256 del CSV `d83a7361…1bdf`). **Fuente de las columnas.**
2. `AoA_ratings_Kuperman_et_al_BRM` (el fichero original de 30 121 palabras), dentro del paquete PyPI `lftk` 1.0.9 (`lftk/resources/AoA_ratings_kup.csv`; SHA-256 `eb4a6b4a…f633`): `Rating.Mean` idéntico en los 95 estímulos.
3. NoRaRe (Tjuka et al.), `concepticon/norare-data`, `datasets/Kuperman-2012-AoA/Kuperman-2012-AoA.tsv` (SHA-256 `285dddcb…375b`): cubre 79 de los 95 y coincide en todos (diferencias < 0,01 por redondeo).
