# Edad de adquisición L2 de hispanohablantes (D-046)

Rodríguez-Cuadrado, S., Hinojosa, J. A., Guasch, M., Romero-Rivas, C., Sabater, L., Suárez-Coalla, P. y Ferré, P. (2022). Subjective age of acquisition norms for 1604 English words by Spanish L2 speakers of English and their relationship with lexico-semantic, affective, sociolinguistic and proficiency variables. *Behavior Research Methods*. https://doi.org/10.3758/s13428-022-02026-9 (artículo con licencia CC BY 4.0; datos en OSF: https://osf.io/gr8xd/).

- `rodriguezcuadrado2022_aoa_l2.xlsx`: base completa (hoja `Data`: `Id`, `Word`, `Word_Spanish`, `Mean_AoA_Eng`, `SD_AoA_Eng`, `Perc_Knowledge`, `N`; 1604 palabras). SHA-256 `6b9fdc64555c95e220adcb8f25b19e5b96383118e4c4c587423afa524a89763e`. Aportada por Josema el 2026-11-18 (copia del fichero de `inbox/`).
- `extraer_estimulos.py` → `rc2022_aoa_l2_estimulos.tsv` (SHA-256 `179c1c5b010c49134648c6ed0301b914f40624aa0b59532d8d55d59a57a35f06`): los 95 estímulos, con `NA` si la palabra no está en la base.

**Qué mide.** 292 universitarios hispanohablantes (media 20,9 años; aprendieron inglés sobre todo en la escuela) estiman la edad, en años, a la que aprendieron cada palabra **en inglés**. La palabra se presenta sola, sin traducción; `Word_Spanish` es la traducción de los autores para enlazar con normas españolas, no lo que vieron los participantes. Cada lista la puntúan 25-28 personas.

**Cobertura: 47/95.** Las palabras se eligieron a partir de Glasgow y de Sabater et al. (2020): 1258 con edad de adquisición nativa ≤ 7 años y 346 más tardías. Faltan muchos verbos frecuentes (*say*, *see*, *think*, *walk*…) y dos de los tres ítems de aula (*verb*, *class*). Están 8 de los 15 cognados o parciales.
