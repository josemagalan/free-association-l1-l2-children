---
title: Plan de análisis (SAP) · RQ2, tipo de asociación por lengua y curso
estado: v2 (enmienda 1, D-050, tras la revisión tier 2 del 2-dic); pendiente de la 2.ª ronda y de aprobación del equipo
etiqueta: exploratorio planificado. Se escribe DESPUÉS de ver las proporciones descriptivas de sig_n1 y de forma por lengua y curso (2-dic, al comprobar la unión); así se declarará en el artículo.
tier: 2
decisiones: D-013, D-018, D-019, D-024, D-025, D-048, D-049, D-050
---
# SAP · RQ2

**Pregunta (D-025).** ¿Cambia el tipo de relación estímulo-respuesta con la lengua de la tarea (español L1, inglés lengua extranjera) y con el curso (4º-6º)? Hipótesis de partida (`literatura-sintesis-v0.md`, anteriores a la codificación): en inglés, más respuestas sin relación de significado y más respuestas basadas en la forma; con el curso, más respuestas paradigmáticas, con un cambio más claro en L1.

**Datos.** 58 niños (D-019), 95 conceptos. Respuestas no vacías (8267: 5350 ES, 2917 EN), con la codificación Q2 final propagada desde el par (`data/processed/rq2/rq2_obs.csv`; D-048). Para las dimensiones de significado se excluyen las no interpretables (`estado_lexico = no_palabra`, 30 respuestas): su OTR es un código por defecto (regla 3 del manual), no una relación observada. Se conservan `[NOMBRE]` y las repeticiones. **v2 (enmienda 1): se excluyen también, por D-013 y D-018, las palabras de la otra lengua (19) y las derivaciones inventadas (11); quedan 8207 respuestas.**

**Variables.** `lengua` (ES referencia); `curso_c` = curso − 5 (4º = −1, 6º = 1); `cat`, categoría gramatical prevista del estímulo (sustantivo referencia, verbo, adjetivo), covariable porque condiciona el tipo de respuesta (Nissen y Henriksen 2006; `q2-esquema-codificacion.md`).

## Resultados (respuesta = unidad; GLMM binomial)

| Id | Resultado | Subconjunto |
| --- | --- | --- |
| A1 | Sin relación de significado: OTR (1) frente a PAR o SIN (0) | interpretables (8237 en v1; 8207 en v2) |
| A2 | Paradigmática: PAR (1) frente a SIN (0) | interpretables con PAR o SIN |
| A3 | Relación de forma: `forma` ≠ ninguna | interpretables |

A4 (descriptivo, sin inferencia): reparto de `sig_n2`, `estado_lexico` e `interlingue` por lengua y curso (interlingüe ≠ ninguna y las palabras de la otra lengua son demasiado raras para modelarlas).

**Modelo.** `y ~ lengua * curso_c + cat + (1 + en | concept_id) + (1 + en | child_id)`, `glmer` (Laplace), bobyqa. Si no converge o es singular: pendientes sin correlación (`||`); si sigue, solo interceptos. La misma estructura en el análisis principal y en sus sensibilidades; se informa la usada.

**Estimandos** (OR e IC 95 % de Wald):
1. `lengua`: EN frente a ES en 5º.
2. Pendiente del curso dentro de cada lengua (OR por curso), por combinación lineal de coeficientes.
3. `lengua × curso`: diferencia entre lenguas en la pendiente del curso.

**Contrastes.** LRT (ML): `lengua × curso` (modelo completo frente al aditivo) y `lengua` (aditivo frente a sin lengua). Holm dentro de cada familia de tres resultados (A1-A3), además del p sin ajustar.

## Sensibilidades (sin contraste propio: se informa si cambia la conclusión)

| Id | Qué cambia | Por qué |
| --- | --- | --- |
| S1 | Solo pares en que los tres LLM coinciden (83 % de las respuestas) | La fiabilidad de los pares no unánimes es baja (κ n1 0,22 entre revisoras en los 48 pares del solapamiento con desacuerdo LLM en n1) |
| S2 | En los no unánimes, la mayoría LLM en lugar de la decisión humana (si es 1/1/1, la humana) | Cuánto depende el resultado de la revisión humana |
| S3 | Solo la primera respuesta | La segunda puede encadenarse a la primera |
| S4 | Sin repeticiones ni `[NOMBRE]` | Estrategias no semánticas |
| S5 | A1 con las no interpretables como OTR | Su exclusión |

**Diagnóstico.** Convergencia y singularidad de cada ajuste. Sin DHARMa (respuesta binaria; no aporta frente a la comprobación de convergencia).

**Salidas.** `analysis/rq2/20_rq2_datos.py` → `data/processed/rq2/rq2_obs.csv`; `analysis/rq2/21_rq2_modelos.R` → `results/tables/rq2_*.csv`, `results/figures/rq2_*.png`.

**Fuera de alcance.** RQ5 (perfiles individuales), R1 frente a R2 y el nivel 2 en inferencia (κ entre humanas 0,62; solo descriptivo).

## Enmienda 1 (v2, 2026-12-02; D-050), tras la revisión tier 2

Escrita después de ver los resultados de v1 y los informes de revisión (`verifications/rq2_revisiones/`).

1. **D-013 y D-018** (que la v1 no aplicó por error): fuera de RQ2 también las palabras de la otra lengua (19) y las derivaciones inventadas (11), además de las no interpretables (30). S5 las vuelve a incluir (no interpretables como OTR; las demás con su código).
2. **Sensibilidades nuevas**: S6, efecto aleatorio de ensayo (niño × concepto), por la dependencia entre la primera y la segunda respuesta; S7, sin la regla de genéricos (en esos 49 pares, sig_n1 de la mayoría LLM), solo A1 y A2. **S8 (con C19, D-019): no se ejecuta**: sus respuestas no están en `responses_long.csv` y sus pares nuevos no están codificados; se declara como limitación.
3. **Magnitudes**: se informan las proporciones observadas y las **probabilidades marginales del modelo** (simulación de niños y conceptos nuevos, 20 000 extracciones, semilla 20261202; `rq2_marginales.csv`), con la razón y el OR marginales. Las probabilidades condicionales (efectos aleatorios en 0) pasan a `rq2_predichos_condicionales.csv` con su etiqueta.
4. **Estructura de reserva** alineada con D-033 (varianzas separadas por lengua en lugar de `||`).
5. **Exploratorios post hoc** (`rq2_exploratorios.csv`; sin contraste confirmatorio, interceptos aleatorios en E3-E4): E1 lengua × tasa de respuesta en inglés del concepto; E2 lengua × polisemia del estímulo inglés; E3 forma fonológico-ortográfica y morfológica por separado; E4 curso como factor en A1, por lengua.
6. **Declaraciones de la 2.ª ronda**: en E1 la tasa de respuesta del concepto sale de los mismos niños (circularidad parcial) y es un indicador indirecto del conocimiento de la palabra (correlacionado con frecuencia y edad de adquisición); E2 se informa en A1 (nulo) y en A2; E3 usa solo interceptos y con la estructura principal su IC es muy ancho (fonológico-ortográfica OR 19,7 [1,7; 233]): solo la dirección es interpretable; ocho contrastes exploratorios sin ajuste por multiplicidad. Dependencia de la revisión humana: los pares no unánimes son el 21-22 % de las respuestas inglesas y el 15 % de las españolas (iguales por curso); la revisión asistida veía la lengua; A2 pasa de 0,42 a 0,49 con la mayoría LLM (S2); en forma, las revisoras difieren mucho y con una codificación adversa de los no unánimes A3 se invierte; con una revisora al azar se mantienen los tres efectos (revisión de validez, 1.ª ronda).
7. **Lectura**: magnitudes observadas emparejadas con su medida (las marginales del modelo, «a igualdad de conceptos», con su definición); el curso en A1 se lee por lengua; un nulo no se lee como ausencia de cambio (potencia limitada); A3 como indicios.
