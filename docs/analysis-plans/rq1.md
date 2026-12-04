---
title: Plan de análisis (SAP) · RQ1, accesibilidad léxica en L2
estado: propuesta (Claude, 2026-11-06), con las opciones elegidas por Josema; pendiente de aprobación del equipo
etiqueta: exploratorio planificado. Se escribe ANTES de ajustar ningún modelo de RQ1, pero DESPUÉS de ver correlaciones univariadas por ítem (hallazgos-exploratorios.md y gaps.md: frecuencia ρ = 0,25, parecido ortográfico ρ = 0,04, cognados 60 % frente a 53 %, edad de adquisición ES ρ = −0,53). Así se declarará en el artículo.
tier: 2
decisiones: D-014, D-018, D-019, D-023, D-025, D-026, D-032
---
# SAP · RQ1

**Pregunta.** ¿De qué depende que un niño encuentre una asociación para una palabra en inglés (L2)? ¿Qué parte se debe al concepto (concreción, edad de adquisición) y qué parte a la palabra inglesa (frecuencia, cognado)? ¿Cuánto mejora con el curso? ¿Son esos efectos propios del inglés o aparecen también en español (L1)?

**Hipótesis (D-025).** H1: en inglés, la probabilidad de responder aumenta con la frecuencia, la concreción y el estatus de cognado, y disminuye con la edad de adquisición del concepto. H2: aumenta con el curso. H3: los efectos de cognado y de curso son mayores en inglés que en español.

**Qué mide y qué no.** La VD mezcla dos cosas que no podemos separar con estos datos: conocer la palabra inglesa y, si se conoce, encontrar algo que asociarle. Se interpreta como *accesibilidad léxica en L2* en sentido amplio, y así se dirá.

## Datos

- 58 niños (D-019; 4º = 18, 5º = 20, 6º = 20). Cada niño hace una lista en español y la otra en inglés (contrabalanceo ES1/ES2), así que cada concepto se observa en las dos lenguas, pero en niños distintos.
- Unidad: niño × concepto (5510 observaciones; 2752 en inglés y 2758 en español). Los 95 conceptos entran todos, también los de equivalencia dudosa o no equivalente (la equivalencia es un control).
- **Respuesta** (en cada hueco) = celda no vacía y no marcada en rojo (D-018: no-palabras = sin respuesta). `[NOMBRE]` cuenta como respuesta. Las intrusiones del L1 en el hueco del inglés cuentan como respuesta hasta que haya codificación humana (S8).

## Variables dependientes

| Id | Nombre | Definición | Base | Tasas observadas (EN / ES) |
| --- | --- | --- | --- | --- |
| VD1 | **Acceso** (principal) | 1 si dio al menos una respuesta | todas las observaciones | 0,616 / 0,984 |
| VD2 | **Profundidad** (secundaria) | 1 si dio las dos respuestas | observaciones con acceso | 0,692 / 0,966 |

VD1 y VD2 forman un modelo en dos pasos (*hurdle*): primero encontrar algo; después, encontrar más. Solo 12 observaciones en inglés y 5 en español tienen la segunda respuesta sin la primera; cuentan como acceso y como profundidad = 0.

## Predictores fijados a priori (D-026, D-032)

| Bloque | Variable | Fuente | Codificación |
| --- | --- | --- | --- |
| Niño | Curso | datos | lineal centrado: 4º = −1, 5º = 0, 6º = 1 |
| Concepto | Edad de adquisición ES | Alonso et al. (2015) | z; 11/95 faltan → imputación múltiple |
| Concepto | Concreción | Brysbaert et al. (2014), palabra inglesa | z |
| Palabra | Frecuencia | wordfreq 3.1.1, Zipf (D-016, D-023) | z; en el modelo conjunto, frecuencia de la palabra presentada (`zipf_en` o `zipf_es`) |
| Palabra | Cognado | `cue_alignment.csv` | 0 no / 0,5 parcial / 1 cognado (1 gl; 80 / 4 / 11 ítems) |
| Control | Equivalencia | D-014 | factor: buena (ref.) / dudosa / no equivalente |
| Control | Categoría gramatical | `pos_prevista` | factor: sustantivo (ref.) / verbo / adjetivo |

Predictores **focales**: curso, edad de adquisición, concreción, frecuencia y cognado (5). Equivalencia y categoría se informan, pero no se contrastan como hipótesis.

## A1 · Acceso en inglés (principal)

- Modelo: GLMM logístico, solo inglés.
  `acceso ~ curso + edad_adq + concrecion + frecuencia + cognado + equivalencia + categoria + (1 + curso | concepto) + (1 | niño)`
- La pendiente aleatoria de curso por concepto permite que unas palabras mejoren con el curso más que otras y protege el contraste de curso. Regla de reserva fijada ahora: si el ajuste es singular o no converge (lme4, optimizador bobyqa), se quita la correlación; si sigue fallando, se quita la pendiente.
- Contrastes: con imputación, prueba de Wald con las estimaciones y EE combinados por las reglas de Rubin (gl de Rubin). En casos completos (S1), además, prueba de razón de verosimilitudes (LRT) de cada predictor focal, quitándolo del modelo. **Holm sobre los 5 focales.**
- Efectos: odds ratio por 1 DE (por un curso en curso; cognado frente a no cognado) con IC del 95 % de Wald combinados. Efecto marginal medio en la escala de probabilidad (puntos porcentuales; cambio de 1 DE centrado en el valor observado, condicionado a los efectos aleatorios, promedio de las imputaciones).
- Imputación: `mice`, emparejamiento por media predictiva, m = 20, 20 iteraciones, semilla 20261106. Modelo de imputación a nivel de ítem con las demás normas (edad de adquisición de Glasgow, concreción, familiaridad GPT, frecuencias ES y EN, cognado, categoría) **y las tasas de acceso del ítem en cada lengua** (incluir la VD en el modelo de imputación evita sesgar su efecto hacia cero). La edad imputada se estandariza con la media y la DE de los 84 ítems observados. La estructura aleatoria se elige con la primera imputación y se mantiene en las 20. S1 (casos completos) acompaña siempre a la estimación imputada.

## A2 · ¿Propio del inglés? (principal, con precisión limitada)

- Modelo conjunto con las dos lenguas, con una pendiente separada por lengua para cada predictor (parametrización anidada):
  `acceso ~ lengua / (curso + edad_adq + concrecion + frecuencia + cognado + equivalencia + categoria) + (1 + lengua | concepto) + (1 + lengua | niño)`
- Contraste: diferencia de pendientes EN − ES para curso y cognado (H3), y descriptivamente para los demás. LRT de la interacción lengua × predictor.
- **Limitación declarada de antemano**: en español solo 45 observaciones no tienen respuesta (1,6 %). Las pendientes del español serán poco precisas, y la separación es probable (en 5º y 6º el acceso en español es del 99,3 %). Regla de reserva: si hay separación (EE > 10 en la escala logit) o el ajuste falla, se usa `blme::bglmer` con una normal(0, 2,5²) débil en las pendientes (normal(0, 10²) en los dos interceptos de lengua; sin previa en las varianzas), y así se informa. El resultado de A2 se lee como «¿se ve el efecto también en L1?», no como prueba fuerte de que no exista.

## A3 · Profundidad (secundario)

- Igual que A1 y A2 con VD2, en las observaciones con acceso. El español tiene aquí 93 casos sin segunda respuesta: el contraste entre lenguas es algo más informativo que en A2.
- Holm sobre los 5 focales dentro de A3.

## Exploratorio

- E1: interacciones curso × predictor del ítem en inglés (¿se reduce con el curso la ventaja de los cognados o de las palabras frecuentes?). Una a una sobre el modelo de A1; Holm sobre 4.
- E2: los 10 conceptos con mayor residuo positivo y negativo en A1 (palabras más y menos accesibles de lo que predicen sus rasgos), para la discusión.

## Sensibilidad

| Id | Qué cambia | Análisis |
| --- | --- | --- |
| S1 | Casos completos de edad de adquisición (84 ítems) | A1, A2, A3 |
| S2 | Cognado binario (parcial = cognado) | A1 |
| S3 | Parecido ortográfico continuo (`orto_sim`) en lugar de cognado | A1 |
| S4 | Se añade familiaridad (GPT, Martínez et al.) | A1 |
| S5 | Curso como factor (3 niveles), sin pendiente aleatoria de curso | A1 |
| S6 | VD por hueco (niño × concepto × orden, orden como predictor y un intercepto aleatorio niño × concepto), como en el documento técnico | A1 |
| S7 | Solo las 77 parejas de equivalencia buena | A1 |
| S8 | Tras la codificación humana: intrusiones del L1 en el hueco inglés = sin respuesta | A1-A3 (tarea T8) |
| S9 | Frecuencia KIDLEX en vez de wordfreq, si llega (D-023) | A1 |

Las sensibilidades no tienen contraste propio: se informa si cambian la conclusión (signo, o cruce del umbral de Holm).

## Diagnósticos

Convergencia y singularidad; VIF de los efectos fijos (aviso si > 3); residuos simulados con DHARMa (uniformidad y dispersión); comprobación de que las tasas brutas del script coinciden con las de esta ficha.

## Qué no se hace

- No se usa la proporción de vacías del ítem como predictor (es la VD; D-026).
- No se usan aprendizaje automático predictivo ni selección automática de variables (D-025).
- La edad de adquisición en inglés (Glasgow) no se usa como predictor (D-026); solo ayuda a imputar la española.

## Tareas

| id | tarea | criterio | tier | comprobación literal de hecho | depende de |
| --- | --- | --- | --- | --- | --- |
| T1 | `analysis/rq1/10_rq1_datos.R` | datos | 1 | `data/processed/rq1/rq1_obs.csv`; tasas = 0,616 / 0,984 (VD1) y 0,692 / 0,966 (VD2) | — |
| T2 | Imputación | A1 | 1 | 20 conjuntos; semilla fija | T1 |
| T3 | `10_rq1_modelos.R a1 a2 a3` | A1-A3 | 2 | `results/tables/rq1_a{1,2,3}.csv` | T2 |
| T4 | Sensibilidades S1-S7, exploratorio E1-E2 | S, E | 1 | `rq1_sens.csv`, `rq1_e1.csv`, `rq1_e2.csv` | T3 |
| T5 | Diagnósticos y reproducibilidad | — | 1 | md5 idéntico en dos ejecuciones | T3-T4 |
| T6 | Revisión tier 2 (estadística, validez, reproducibilidad) | — | 2 | `sdd/verifications/rq1-AAAA-MM-DD.md` | T1-T5 |
| T7 | Aprobación humana del SAP y de los resultados | — | 2 | entrada en `decisions.md` | T6 |
| T8 | Repetir con la codificación humana | S8 | 2 | — | codificación completa |

## Cambios durante la implementación (2026-11-06)

Hechos al programar, después de una primera ejecución de A1; ninguno cambia la VD, los predictores ni los contrastes de hipótesis.

- Con imputación, el contraste es de Wald combinado por Rubin; la LRT se calcula solo en casos completos (S1). Ajustar 6 modelos por imputación para combinar LRT no aportaba frente a Wald con 95 ítems.
- El IC de perfil previsto en S1 no se pudo calcular: el perfil encuentra una desviación 0,04 menor (verosimilitud plana en las varianzas aleatorias). Se sustituye por una comprobación de estabilidad con los cinco optimizadores de lme4 (`allFit`; `rq1_a1_optimizadores.csv`).
- Reserva bayesiana de A2: previa normal(0, 10²) en los dos interceptos de lengua (una normal(0, 2,5²) en el intercepto del español, ≈ 4 en logit, lo encogería) y sin previa en las varianzas. No llegó a usarse.
- S5 sin pendiente aleatoria de curso (el curso como factor no admite la pendiente lineal); S6 con intercepto aleatorio niño × concepto (los dos huecos del mismo niño y concepto no son independientes).

## Cambios tras la revisión tier 2 (D-033, 2026-11-06)

- E1 con la estructura aleatoria de A1 explícita (antes se perdía el término del concepto: error de código).
- Nivel 2 de la reserva en los modelos conjuntos: interceptos por lengua sin correlación (`(0 + es | ·) + (0 + en | ·)`). S1 usa la misma estructura que el análisis imputado, para que sea comparable.
- Holm: en A2 y A3 se aplica sobre los 2 contrastes de H3 (curso y cognado); en S4, sobre 6 (con familiaridad); en S5, sobre 4, más un contraste conjunto D1 de 2 gl para el curso. No se calcula la LRT de las interacciones lengua × predictor (se usa Wald combinado). E2 usa el intercepto aleatorio del concepto (en 5º), no residuos por observación. La reserva bayesiana solo se activa por separación.
- Comprobaciones post hoc PH1-PH5 (no confirmatorias): cognado sin ajustar; sin los tres cognados de metalenguaje; con la edad de adquisición de Glasgow; `[NOMBRE]` = sin respuesta; frecuencia por curso con el modelo de E1.

