# Estimaciones de GPT-4o para palabras españolas (Martínez et al.)

- **Cita**: Martínez, G., Conde, J., Reviriego, P. y Brysbaert, M. AI-generated estimates of familiarity, concreteness, valence and arousal for over 100,000 Spanish words. *Quarterly Journal of Experimental Psychology*. https://doi.org/10.1177/17470218241306694 (año, volumen y páginas: verificar).
- **Fuente**: OSF https://osf.io/frc6a/ (ficheros `GPT_estimates_valence_arousal_concreteness.xlsx`, SHA-256 `59748e22…c061`, 127 728 palabras; `GPT familiarity estimates Spanish words.xlsx`, SHA-256 `8a91922c…fce5`, 774 575 palabras). Consultado el 2026-11-05 con el navegador integrado. Según los autores, de uso libre para investigación y docencia.
- **Fichero**: `gpt_estimaciones_estimulos_es.tsv` (95/95 estímulos; columnas `*_probs` redondeadas a 3 decimales; SHA-256 `3f2d123e0796e0e13044db937b6ce566d53f94981dc8473fa0ec58770f34a3a4`).
- **Método de los autores**: GPT-4o sin ajuste fino; media ponderada por probabilidad de la valoración (escala 1-7 en familiaridad y concreción; 1-9 en valencia y activación). Validado contra normas humanas españolas.

## Comprobación con nuestros estímulos (`results/tables/desc_normas_acuerdo.csv`)

- Concreción: r = 0,70 con EsPal (72 estímulos comunes). Aceptable, algo por debajo de lo que los autores informan en inglés.
- Familiaridad: **efecto techo**; 68 de 95 estímulos ≥ 6,9 sobre 7, r = 0,55 con EsPal. Para palabras tan comunes como las nuestras discrimina poco.
