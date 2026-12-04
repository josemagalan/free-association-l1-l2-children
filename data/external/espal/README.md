# EsPal: propiedades léxicas de los 95 estímulos en español (D-020)

- **Fuente**: EsPal, Spanish Lexical Database (BCBL), https://www.bcbl.eu/databases/espal/
- **Cita**: Duchon, A., Perea, M., Sebastián-Gallés, N., Martí, A. y Carreiras, M. (2013). EsPal: One-stop shopping for Spanish word properties. *Behavior Research Methods, 45*(4), 1246-1258. https://doi.org/10.3758/s13428-013-0326-1 (verificar en el PDF antes de citar)
- **Consulta**: 2026-11-05, herramienta «Words to Properties». Base: *Subtitle Tokens (2012-10-05)*, 462 611 693 tokens. Fonología: castellana (`es`).
- **Fichero**: `espal_subtitulos_estimulos_es.tsv`, exportación tal cual de EsPal (UTF-8, tabuladores; SHA-256 `58c98b0a903a16bb158ea43f58f705bb061f3c6de7a7187faf138f5d882f957a`). Entrada: los 95 `cue_es` en minúscula; «Lagrima» se consultó como «lágrima».
- **Uso**: `analysis/02_items.py` añade las columnas `espal_*` a `data/processed/items.csv`.
- **Condiciones de uso**: comprobar antes de publicar. Solo se redistribuyen los índices de nuestros 95 estímulos, citando la fuente.

## Columnas

| Columna EsPal | En `items.csv` | Qué es |
| --- | --- | --- |
| `frq` | `espal_frq_pm` | Frecuencia por millón de palabras (forma exacta) |
| `zipf` | `espal_zipf` | Frecuencia en escala Zipf (log10 por mil millones) |
| `max_lem_cat`, `max_lem_lemma` | `espal_cat_lema` | Categoría gramatical más frecuente de la forma |
| `num_letters`, `es_num_syll` | `espal_letras`, `espal_silabas` | Longitud |
| `N` | `espal_vecinos_N` | Vecinos ortográficos (Coltheart) |
| `familiarity`, `imageability`, `concreteness` | `espal_familiaridad`, `espal_imaginabilidad`, `espal_concrecion` | Valoraciones subjetivas (escala 1-7) |

## Avisos

- **Valoraciones subjetivas incompletas**: faltan en 23 estímulos (concreción y familiaridad: 72 de 95; imaginabilidad: 67). Casi todos son **adjetivos** (*grande*, *azul*, *feliz*…), además de *decir*, *sellado* y *bucear*. Los huecos no son al azar: no se imputan, y para los adjetivos hace falta otra fuente (p. ej. normas de concreción con adjetivos).
- **Formas con varias categorías**: la frecuencia es de la forma escrita, sin distinguir categoría. *Hecho* (estímulo sustantivo, *fact*) cuenta sobre todo como participio de *hacer*; *divertido* como participio de *divertir*; *sellado* como participio de *sellar*. Para estos estímulos la frecuencia sobreestima la del sentido presentado.
