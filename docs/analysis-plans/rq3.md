---
title: Plan de análisis (SAP) · RQ3, mediación del L1 en las asociaciones en L2
estado: borrador (Claude, 2026-11-10), a petición de Josema; pendiente de aprobación del equipo y de la revisión humana de las traducciones dudosas
etiqueta: exploratorio planificado. Se escribe DESPUÉS de ver el contraste descriptivo de 06c con la traducción v2 (ver «Lo que ya hemos visto»); así se declarará en el artículo.
tier: 2
decisiones: D-013, D-014, D-018, D-019, D-024, D-025, D-027, D-028, D-035, D-036
---
# SAP · RQ3

**Pregunta.** Cuando un niño responde en inglés, ¿se parecen sus asociaciones más a las de los adultos hispanohablantes que a las de los anglohablantes, como si pasara por el español? ¿Disminuye ese parecido de 4º a 6º? Hay dos rutas posibles (D-025, `redes-prototipo.md` §5):

- **Conceptual**: la respuesta inglesa sale del concepto tal como se organiza en español (*Bad → ladrón* es tan típico en una lengua como en otra; lo informativo son las asociaciones que difieren entre redes).
- **De forma**: la respuesta sale de una palabra española que se parece al estímulo inglés (*Cost → costa → sea*).

**Datos.** 58 niños (D-019). Respuestas no vacías, sin `[NOMBRE]`, rojo ni palabras de la otra lengua (D-013, D-018). Traducción en contexto v2 (D-028, D-035; `data/processed/redes/llm/traduccion_llm_v2.csv`), con las correcciones de la revisión humana de las dudosas cuando lleguen (`coding/traduccion/revision_dudosas_v2.xlsx`). Fuera de RQ3 (`fuera_rq3`): no interpretables, sin traducción y excluidos en la revisión, entre ellos los artículos y posesivos aislados (21 pares; D-037). Redes de referencia: SWOW-EN18 y SWOW-RP22 (D-027); los 5 estímulos españoles que no están en SWOW-RP quedan fuera de las comparaciones que los necesitan.

**Medidas (por respuesta).**
- `pct_propia`: cercanía relativa estímulo-respuesta en la red de la lengua de la tarea = percentil del coseno PPMI entre todos los nodos de esa red (`06c`; 1 = de los nodos más cercanos, 0,5 = como un nodo al azar). Se usa el percentil porque los cosenos de las dos redes no tienen la misma escala.
- `pct_otra`: lo mismo en la red de la otra lengua, entre el estímulo equivalente y la traducción de la respuesta.
- `ventaja_otra` = logit(`pct_otra`) − logit(`pct_propia`), con los percentiles recortados a [0,005; 0,995]. El logit estira los extremos, donde se acumulan las respuestas (efecto techo).
- `arista` / `arista_otra`: la respuesta (o su traducción) es una asociación adulta directa del estímulo en esa red.

## A1 · Ruta conceptual (principal)

- **Lógica del control.** `ventaja_otra` de una respuesta inglesa mezcla dos cosas: la mediación del L1 y las diferencias entre las dos redes (poblaciones adultas distintas, traducción imperfecta). Las respuestas en español a los mismos conceptos tienen las mismas diferencias entre redes, pero no pueden estar mediadas por el L1. Por eso el estimando es la **diferencia entre lenguas**.
- **Modelo.** LMM por respuesta: `ventaja_otra ~ lengua * curso_c + (1 + lengua | niño) + (1 + lengua | concepto)`, con lengua codificada −0,5 (ES) / +0,5 (EN) y curso centrado (4º = −1, 5º = 0, 6º = 1). Solo los conceptos de equivalencia buena o dudosa (85, D-014) con los dos estímulos en SWOW. REML para estimar; ML y LRT para los contrastes.
- **Estimandos.** B1 = efecto de lengua (EN − ES): positivo = las respuestas inglesas se acercan más a la red española de lo que se espera por el control (mediación). B2 = lengua × curso: negativo = la mediación disminuye con el curso.
- **Inferencia.** LRT de B1 y de B2 (Holm sobre 2). IC del 95 % por perfil y, como robustez, bootstrap de niños estratificado por curso (1000 réplicas). Reserva ante problemas de ajuste: quitar la correlación de los efectos aleatorios; después, la pendiente de lengua por concepto.
- **Curso.** Diferencias transversales entre tres grupos-clase (D-033): no se habla de desarrollo.

## A2 · Asociaciones directas (principal, segunda medida)

- GLMM logístico en formato largo (cada respuesta dos veces, una por red): `arista ~ red * lengua * curso_c + (1 + red | niño) + (1 + red | concepto)`. El estimando de mediación es red × lengua (y red × lengua × curso para el curso). Es una medida discreta, sin techo, que complementa a A1.

## A3 · Ruta de forma (exploratorio)

- **Vecino de forma** de cada estímulo inglés: el nodo de SWOW-RP con mayor parecido ortográfico (Levenshtein normalizado, sin tildes) al estímulo, con un umbral de 0,67 (el de la bandera de forma de D-024) y que no sea su equivalente de traducción ni una forma de él (si el cognado es el propio equivalente, como *Simple → simple*, no hay vecino distinto). La lista la genera un script (`06g`), se congela y la revisa una persona de que los pares tienen sentido (p. ej., *Cost → costa*, *Mode → moda*) **antes** de calcular nada con ella.
- **Medida.** `pct_vecino`: cercanía relativa, en SWOW-RP, entre el vecino de forma y la traducción de la respuesta.
- **Contraste.** `pct_vecino` (logit) de las respuestas inglesas al estímulo frente a las respuestas españolas al equivalente del mismo concepto (control: lo cerca que está el vecino de las asociaciones del concepto en español por razones de significado). LMM `~ lengua * curso_c + (1 | niño) + (1 | concepto)`, solo conceptos con vecino. Estimandos: lengua (positivo = ruta de forma) y lengua × curso. Sin corrección conjunta con A1-A2 (es exploratorio); se informa el nº de conceptos.
- **Validación.** Cuando exista la bandera `interlingue` de la codificación humana (propuesta del 7-nov), se comprueba que los pares marcados como «mediación por la forma del L1» tienen `pct_vecino` alto.

## Sensibilidad

| Id | Qué cambia | Análisis |
| --- | --- | --- |
| S1 | Sin los pares cuya traducción coincide con un estímulo de la otra lengua (`coincide_estimulo`) | A1, A2 |
| S2 | Sin las traducciones que el LLM marcó como dudosas; y sin las que el revisor dejó como ambiguas (`ambigua_revisor`, D-037) | A1, A2 |
| S3 | Máximo entre traducción y alternativa (`cerc_otra_max`) | A1 |
| S4 | Solo parejas de equivalencia buena (77) | A1, A2 |
| S5 | Solo la primera respuesta | A1 |
| S6 | Percentil sin logit; y z del coseno dentro de cada estímulo | A1 |
| S7 | Sin respuestas que son otros estímulos de la tarea | A1, A2 |
| S8 | Traducción WordNet del prototipo (`06b`/`06c wordnet`), para mostrar cuánto depende la conclusión de la traducción | A1 descriptivo |
| S9 | Tras la codificación humana (forma corregida, `interlingue`) | A1-A3 |

Las sensibilidades no tienen contraste propio: se informa si cambian la conclusión.

## Lo que ya hemos visto (06b/06c con la traducción v2, 2026-11-10; descriptivo)

- Cobertura: el 95 % de las respuestas inglesas y el 94 % de las españolas son nodos de su red; sus traducciones son nodos de la otra red en el 94,5 % y el 94 %.
- Asociaciones directas: respuestas inglesas, 55 % en SWOW-EN y 41 % de sus traducciones en SWOW-RP; respuestas españolas, 53 % en SWOW-RP y 56 % de sus traducciones en SWOW-EN.
- Contraste ingenuo de A1 (percentil sin logit, sin modelo): `ventaja_otra` −0,030 en inglés y +0,003 en español; diferencia −0,032 [−0,041; −0,023], parecida en los tres cursos y en S1 y S2. Con WordNet era −0,024.
- Lectura provisional: las respuestas en español se parecen tanto a las de los adultos anglohablantes como a las de los hispanohablantes, pero las respuestas en inglés se parecen **menos** a las de los adultos hispanohablantes que a las de los anglohablantes. Es lo contrario de lo que predice la mediación conceptual. Una explicación posible es que parte de las respuestas inglesas son asociaciones propias del inglés (colocaciones, rimas, vocabulario de aula: *Cool → Olaf*, *See → see you*) que no sobreviven a la traducción. A1 tiene que decir si se mantiene con el modelo, y A3 si hay rastro de la ruta de forma.
- Como este resultado se ha visto antes de escribir el plan, A1 se declara exploratorio planificado y el signo de B1 no se usa para elegir el modelo.

## Qué no se hace

- No se trata a los adultos de SWOW como meta: son dos comunidades adultas monolingües, y SWOW-RP es rioplatense (D-027).
- No se interpreta la diferencia entre redes de una sola lengua sin el control de la otra.
- No se publican las traducciones de SWOW ni vectores derivados (licencia CC BY-NC-ND).
- No se atribuye a «desarrollo» la diferencia entre cursos (D-033).

## Tareas

| id | tarea | criterio | tier | comprobación literal de hecho | depende de |
| --- | --- | --- | --- | --- | --- |
| T1 | Revisión humana de las dudosas (485 pares) e incorporación en `06f` | D-035, D-037 | 2 | **hecho (2026-11-17)**: 485/485 revisados; 37 corregidas, 17 excluidas, 120 ambiguas (`results/tables/redes_traduccion_v2_revision.csv`) | — |
| T2 | `13_rq3_datos.py`: tabla por respuesta con medidas, logit y covariables | medidas | 1 | n de respuestas por lengua igual a `06c`; sin pares fuera de RQ3 | T1 |
| T3 | `13_rq3_modelos.R a1 a2` (contenedor en la nube, como RQ1) | A1, A2 | 2 | `results/tables/rq3_a1.csv`, `rq3_a2.csv`; diagnósticos (DHARMa en A2) | T2 |
| T4 | `06g_vecinos_forma.py` y revisión humana de la lista | A3 | 1 | lista congelada con fecha antes de T5 | — |
| T5 | `13_rq3_modelos.R a3` | A3 | 2 | `rq3_a3.csv`; nº de conceptos con vecino | T2, T4 |
| T6 | Sensibilidades S1-S8 | — | 1 | `rq3_sens.csv` | T3, T5 |
| T7 | Reproducibilidad | — | 1 | md5 idéntico en dos ejecuciones | T3-T6 |
| T8 | Revisión tier 2 y aprobación humana | — | 2 | `sdd/verifications/rq3-AAAA-MM-DD.md` | T7 |
| T9 | Repetir con la codificación humana | S9 | 2 | — | codificación completa |

## Enmienda 1 · Ancla adulta (D-041, 2026-11-17; escrita antes de calcular ningún resultado con ella)

**Por qué.** La revisión tier 2 de la v1 (`sdd/verifications/rq3-2026-11-17.md`) mostró que el contraste de A1/A2 no identifica la mediación: con `ventaja = otra − propia`, la diferencia EN − ES es (celdas de SWOW-RP) − (celdas de SWOW-EN), así que cualquier diferencia de calibración entre las redes entra dos veces (B1 = μ + 2δ). Hace falta un grupo que no pueda estar mediado y al que se le aplique exactamente el mismo procedimiento: adultos monolingües de SWOW.

**Diseño.**
1. **Partición de los participantes de SWOW** (ficheros por participante: `SWOW-EN.R100`, `SWOWRP.R70`). Cada participante va, por un hash con semilla fija (20261117), a la parte de **red** (80 %) o a la de **ancla** (20 %). Las redes de referencia se reconstruyen solo con la parte de red (R1-R3, todos los estímulos de SWOW, mismo PPMI que `swow.py`). Así, ni los adultos del ancla ni los niños han contribuido a las redes con las que se les mide: se evita la circularidad de medir a los adultos con una red construida con sus propias respuestas.
2. **Respuestas del ancla.** R1 y R2 de los participantes del ancla para nuestros estímulos (95 en SWOW-EN; los 90 presentes en SWOW-RP), como las dos respuestas de los niños. Se excluyen vacíos y «No more responses» / «Unknown word».
3. **Traducción** con las mismas instrucciones (v2, D-035, con el matiz de la regla 3 de D-037), por el mismo LLM. Si el par (lengua, estímulo, respuesta) ya está en la tabla de los niños, se reutiliza su traducción final. Las traducciones del ancla no tienen revisión humana; las dudosas (confianza media o baja) se marcan y entran en la sensibilidad S2 en los dos grupos.
4. **Medidas** iguales que en la v1 (percentil con rango medio, D-040), recalculadas para niños y adultos sobre las redes de la parte de red.

**Estimandos (sustituyen a los de A1-A3 de la v1).**
- **A1-ancla (principal):** LMM por respuesta con niños y adultos, `ventaja_logit ~ lengua * grupo + (1 | participante) + (0 + lengua | niño) + (1 + lengua * grupo || concepto)`, con lengua −0,5/+0,5 y grupo −0,5 (adultos)/+0,5 (niños). Estimando de mediación: **lengua × grupo** = B1(niños) − B1(adultos). Positivo = mediación. Se informan también B1 en cada grupo; B1 en adultos estima el sesgo de las redes (2δ).
- **A2-ancla:** GLMM de asociación directa en formato largo con efecto aleatorio de respuesta, `arista ~ red * lengua * grupo + (1 | respuesta) + (1 | participante) + (1 + red * lengua || concepto)`; estimando: red × lengua × grupo.
- **Curso (solo niños):** lengua × curso en el modelo de A1 restringido a niños, como en la v1 (no hay curso en adultos).
- **A3-ancla (exploratorio):** `logit_vecino ~ lengua * grupo + (1 | participante) + (1 + lengua * grupo || concepto)`, con los 10 vecinos de D-039. El estimando es lengua × grupo: el ancla elimina las coincidencias de significado (p. ej., *seal* → *sea*, que también dan los anglohablantes y que está cerca de *sal*), incluidas las de las parejas no equivalentes.
- Inferencia: LRT (ML) con comprobación de que el modelo reducido no tiene mayor verosimilitud que el completo y reajuste con varios optimizadores si la tiene; IC de Wald (principal) y por perfil; sin bootstrap solo por niños. La misma estructura de efectos aleatorios en el análisis principal y en sus sensibilidades; si no converge, se simplifica igual en todas y se informa.

**Sensibilidades.** S1 sin coincidencias con estímulos; S2 sin traducciones dudosas (en los dos grupos); S4 solo equivalencia buena; S7 sin respuestas que son estímulos; S9 sin pares con coseno 0 en alguna de las dos redes (análisis en dos partes: proporción de ceros por grupo × lengua × red, y el modelo sin ellos); S10 sin las 42 palabras peninsulares identificadas en la revisión de validez (si se puede reconstruir la lista); S11 partición distinta (otra semilla).

**Limitación que el ancla no resuelve.** Los adultos de SWOW-RP son rioplatenses y los niños, peninsulares: la red española representa mejor a sus propios adultos que a los niños (variedad). Ese desajuste puede seguir entrando en lengua × grupo. Se declara y se acota con S10.
