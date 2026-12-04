---
title: Plan de análisis (SAP) · RQ4, convergencia conceptual L1-L2
estado: propuesta (Claude, 2026-11-06), a petición de Josema; pendiente de aprobación del equipo
etiqueta: exploratorio planificado. El plan se escribe DESPUÉS de explorar estos mismos datos (07a-07c); no es confirmatorio en sentido estricto, y así se declarará en el artículo.
tier: 2
decisiones: D-014, D-019, D-025, D-027, D-029, D-030, D-031
---
# SAP · RQ4

**Pregunta.** ¿Organizan los niños los conceptos de forma parecida en español (L1) y en inglés (L2)? ¿Aumenta ese parecido de 4º a 6º? ¿Qué conceptos se alinean más entre lenguas?

**Datos.** 58 niños (D-019); 85 conceptos con equivalencia buena o dudosa (D-014). Respuestas no vacías, excluidos `[NOMBRE]`, rojo y palabras de la otra lengua (D-013, D-018). Mientras no haya codificación humana se usan las banderas automáticas; el análisis se repite cuando lleguen `forma_corregida` y `estado_lexico` (tarea T7).

**Medidas.**
- Vector de una respuesta: spaCy 3.8 `lg` de su lengua (D-029). Si la forma normalizada no tiene vector, se usa el lema y, si tampoco, la forma SWOW (solo para recuperar tildes). En las respuestas de varias palabras, la media de las palabras con vector.
- Perfil del concepto en una lengua = centroide (media de los vectores normalizados de sus respuestas). Matriz concepto × concepto = coseno entre centroides.
- **RSA** = Spearman entre los triángulos superiores de dos matrices (3570 pares).

## A1 · Organización compartida (principal)

- Estimación: RSA(niños ES, niños EN), con todos los cursos.
- IC del 95 %: jackknife de niño (se quita un niño cada vez, ±1,96 EE).
- Contraste: H0 RSA = 0, con una prueba de Mantel **restringida** (se permutan las etiquetas de concepto solo dentro de lista × categoría gramatical, 5000 permutaciones; p unilateral). Así se respetan el diseño de listas y la categoría.
- Contexto (descriptivo): RSA corregida por fiabilidad (fiabilidad por mitades de niños, Spearman-Brown, 200 particiones) y referencias del mismo espacio y de SWOW (adultos).

## A2 · Cambio con el curso (principal)

- Estadístico T = RSA(6º) − RSA(4º), un contraste lineal con pesos −1, 0, +1. Cada RSA por curso se calcula **igualando el número de respuestas** por (lengua, concepto) al mínimo de los tres cursos y promediando 10 submuestras. En 4º hay muchas menos respuestas en inglés, y sin igualar la RSA sube por pura cantidad de datos.
- Estimación puntual: la misma con 100 submuestras.
- Contraste: H0 «el curso no importa». Se permuta el curso entre niños dentro de cada grupo de listas (ES1/ES2), manteniendo cuántos niños hay de cada curso en cada grupo. En cada permutación se recalculan los mínimos de igualación. 1000 permutaciones; p **bilateral**.
- IC del 95 % de T: jackknife de niño (10 submuestras por réplica, con las mismas semillas).
- Descriptivo: RSA por curso (bruta, igualada y corregida por fiabilidad).

## A3 · Alineación por concepto (exploratorio)

- Variable dependiente: alineación del concepto *i* = Spearman entre su fila de la matriz ES y su fila de la matriz EN (excluido *i*). Mide si el concepto tiene los mismos «vecinos» en las dos lenguas.
- Predictores fijados a priori:
  - similitud ortográfica ES-EN (`orto_sim`, como medida continua de cognado);
  - concreción (Brysbaert et al., 2014);
  - equivalencia (dudosa frente a buena);
  - categoría gramatical (verbo / sustantivo / adjetivo).
- Covariables de precisión: log del nº de respuestas en inglés y en español del concepto. La alineación es más ruidosa con pocas respuestas, y el nº de respuestas en inglés es la variable de RQ1.
- Modelo: MCO con predictores continuos estandarizados y EE HC3. Como las filas de una matriz no son independientes, el valor p de cada predictor se obtiene además por permutación de ese predictor entre conceptos (5000), y **ese es el que se informa**. Corrección de Holm sobre los 4 predictores.
- Descriptivo: los 10 conceptos más y menos alineados, con sus vecinos en cada lengua.

## Sensibilidad

| Id | Qué cambia | Análisis |
| --- | --- | --- |
| S1 | Espacio SWOW (D-027) en vez de spaCy lg | A1, A2, A3 |
| S2 | spaCy `md` (recortado) | A1 y A2 descriptivo (ya hecho en 07c; no se repite) |
| S3 | Solo las 77 parejas de equivalencia buena | A1, A2 |
| S4 | Tras la codificación humana (forma corregida; no-palabras y otra lengua según los códigos) | A1-A3 (T7) |

Las sensibilidades no tienen contraste propio: se informa si cambian la conclusión.

## Qué no se hace

- No se calculan métricas de red (mundo pequeño, modularidad) por curso (D-025).
- No se compara a los niños con la referencia adulta como si fuera una meta: la referencia compara dos comunidades de adultos monolingües.
- La «versión estructural de RQ3» (¿a qué adultos se parece?) se queda en RQ3, con su control en español.

## Tareas

| id | tarea | criterio | tier | comprobación literal de hecho | depende de |
| --- | --- | --- | --- | --- | --- |
| T1 | `08_rq4.py a1` | A1 | 2 | escribe `results/tables/rq4_a1.csv`; RSA idéntica a 07c lg (0,556) | — |
| T2 | `08_rq4.py a2` (por trozos) + resumen | A2 | 2 | 1000 permutaciones guardadas; `rq4_a2.csv` | — |
| T3 | `08_rq4.py a3` | A3 | 2 | `rq4_a3.csv` y `rq4_a3_conceptos.csv`; n = 85 | — |
| T4 | Sensibilidades S1 y S3 | S1, S3 | 1 | `rq4_sens.csv` | T1-T3 |
| T5 | Reproducibilidad | — | 1 | md5 idéntico en dos ejecuciones de a1, a3 y del resumen de a2 | T1-T4 |
| T6 | Revisión tier 2 (estadística, validez, reproducibilidad) y aprobación humana | — | 2 | `sdd/verifications/rq4-AAAA-MM-DD.md` | T1-T5 |
| T7 | Repetir A1-A3 con la codificación humana | S4 | 2 | — | codificación completa |

## Cambios tras la revisión tier 2 (D-031, 2026-11-06)

- A2: el estadístico observado se calcula con las 100 submuestras de la estimación, en lugar de 10 con una sola semilla (la p dependía de la semilla). La nula sigue con 10 submuestras por permutación, lo que es algo conservador. Se guarda la nula (`rq4_a2_nula.csv`).
- A2: se añade un IC por bootstrap de niños estratificado por curso × grupo (500 réplicas). El jackknife se mantiene, pero se presenta como conservador.
- A2: se informa el nº de conceptos que entran en la igualación.
- Comprobaciones post hoc (`08d`), no confirmatorias: A1 parcial y sin respuestas-estímulo; A2 solo con la primera respuesta y sin respuestas genéricas; A3 con la nula de respuestas barajadas y con control de valencia y activación.
- D-029 (espacio principal) se declara como bifurcación elegida a posteriori.
