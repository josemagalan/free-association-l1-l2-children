---
title: Especificación — traducción en contexto de las respuestas con un LLM (RQ3)
estado: aprobada la vía (Josema, 2026-11-06); protocolo v1 congelado antes de traducir
fecha: 2026-11-06
tier: 2 (variable que entra en la inferencia de RQ3)
decision: D-028
---
# Traducción en contexto con un LLM, validada a mano

## Por qué

RQ3 compara la cercanía de cada respuesta a su estímulo en la red adulta de su lengua y, vía traducción, en la red de la otra lengua. La traducción automática sin contexto (WordNet, `06a`) elige mal el sentido (*llorar → weep*, *arms → armamento*), y eso basta para invalidar el contraste (informe interno del prototipo). Hace falta **una traducción por par, elegida sabiendo el estímulo**.

## Las cuatro preguntas (ASDR)

1. **Qué aprende el lector.** Que la traducción que conecta las respuestas con la red de la otra lengua es fiable y no está sesgada hacia la hipótesis.
2. **Qué resultado obtiene.** Una tabla `pair_id → traducción` para todos los pares válidos y una tabla de validación (porcentaje de traducciones aceptables por lengua, con IC del 95 %).
3. **Qué debe respetar.** D-013 y D-018 (no se traducen palabras de la otra lengua, palabras inventadas ni `[NOMBRE]`); D-024 (la traducción **no** es un código de la clasificación y no sustituye a `forma_corregida` de las codificadoras); ética: solo se envían al LLM estímulo y respuesta, sin ningún dato del niño (ni ID, ni curso, ni sexo). Aprobado por Josema el 2026-11-06.
4. **Cómo se demuestra.** Validación a mano de una muestra aleatoria de 200 pares (100 por lengua), a ciegas respecto al curso. Criterio: **≥ 90 % de traducciones aceptables en cada lengua**. Si no se alcanza, se revisan las instrucciones (v2) y se valida una muestra nueva; máximo 2 rondas.

## Procedimiento

| Paso | Qué | Quién | Salida |
| --- | --- | --- | --- |
| 0 | Lotes de pares válidos y muestra de validación (semilla fija) | `analysis/redes/06d_traduccion_llm_lotes.py` | `data/processed/redes/llm/pares_a_traducir.csv`, `muestra_validacion.csv` |
| 1 | Traducción de la muestra con las instrucciones v1 | LLM | `data/processed/redes/llm/traduccion_llm_v1_muestra.csv` |
| 2 | Validación a mano | Uxue y Paz (trabajan con niños), de forma independiente; los desacuerdos se resuelven por consenso o los decide Josema | `coding/traduccion/validacion_traduccion_v1_<Nombre>.xlsx`, `desacuerdos_v1.csv` |
| 3 | Si se cumple el criterio: traducción del resto con las mismas instrucciones | LLM | `traduccion_llm_v1.csv` |
| 4 | Se sustituye la traducción WordNet en `06b`/`06c` | script | — |

**Unidad**: el par único (lengua, estímulo, respuesta), como en la codificación.
**Modelo**: Claude (Anthropic) dentro de la sesión de trabajo de Cowork; se registran el identificador del modelo que declara el entorno y la fecha. Limitación declarada: no es una llamada a la API con versión fijada, así que la reproducibilidad se garantiza **publicando la tabla de traducciones** (no SWOW, que no se redistribuye) y las instrucciones literales.

## Instrucciones al LLM (v1, congeladas)

> Vas a traducir respuestas de una tarea de asociación libre hecha por niños españoles de 9 a 12 años. En la tarea en inglés ven una palabra inglesa (estímulo) y escriben la primera palabra que se les ocurre en inglés; en la tarea en español, lo mismo en español. Para cada fila recibes: lengua de la tarea, estímulo, estímulo equivalente en la otra lengua (solo como referencia) y respuesta del niño.
>
> Para cada fila devuelve:
> 1. `interpretacion`: la palabra o expresión que el niño quiso escribir, en la lengua de la tarea, corregida de ortografía y en forma de diccionario (lema: infinitivo, singular, masculino), salvo que la forma flexionada sea esencial para el sentido. Si no se puede interpretar, déjala vacía.
> 2. `traduccion`: **una** traducción de `interpretacion` a la otra lengua, en forma de diccionario, con tildes en español y ortografía estadounidense en inglés. Elige la traducción **del sentido en que el niño usó la respuesta**. Usa el estímulo solo para saber qué sentido de la respuesta es el pertinente (por ejemplo, *Swim → arms* = *brazos*, no *armas*). **No** elijas una traducción por parecerse al estímulo o por estar asociada con él: traduce la respuesta, no el estímulo.
> 3. `alternativa`: otra traducción solo si hay dos sentidos igual de plausibles; si no, vacía.
> 4. `confianza`: `alta`, `media` o `baja`.
> 5. `nota`: breve, solo si hace falta (p. ej., «nombre propio», «expresión hecha», «palabra igual en las dos lenguas»).
>
> Reglas: nombres propios, marcas y títulos se dejan como están. Las palabras compartidas o préstamos (*tablet*, *animal*, *color*) se traducen por su equivalente normal, aunque coincida en la forma. En las expresiones de varias palabras, traduce la expresión entera con su equivalente natural. Si la respuesta parece una palabra de la otra lengua o una palabra inventada, deja `traduccion` vacía y explícalo en `nota`.

## Validación a mano

Revisoras: Uxue y Paz (Josema, 2026-11-06). Preferible que las dos revisen los 200 pares por separado; si se reparten, cada una una mitad (columna `grupo`, 50 pares por lengua). Un par con dos juicios distintos se resuelve por consenso; sin resolver, cuenta como no aceptable. Se informa el acuerdo entre revisoras (porcentaje y kappa).

Para cada par de la muestra, quien valida ve el estímulo, la respuesta, la interpretación y la traducción, y marca `acepta` = `si` / `no`. Si marca `no`, escribe la traducción correcta en `correccion`. **Aceptable** significa que la traducción expresa el sentido con que el niño usó la respuesta; no exige que sea la única traducción posible. Se informan el porcentaje de pares aceptables por lengua (IC de Wilson) y el porcentaje ponderado por número de respuestas.

## Resultado de la validación v1 (7-nov)

Revisaron **Uxue y Cristina** (en lugar de Paz). Con la regla estricta (aceptable solo si las dos aceptan): 98 % en inglés y 95 % en español; acuerdo bruto 97,5 %. Criterio cumplido. Detalle en el proyecto (`claude/validacion-traduccion-v1-revision.md`) y en `inbox/` (privado).

## Instrucciones v2 (D-035, congeladas el 2026-11-10 antes de traducir el resto)

v2 no corrige v1 (que cumplió el criterio): convierte en reglas generales los problemas que vieron las revisoras. Se aplica a **los 4552 pares** (también a los 200 de la muestra, que se re-traducen para que toda la tabla siga las mismas reglas; la traducción v1 se conserva). Cambios respecto a v1, en negrita:

> Vas a traducir respuestas de una tarea de asociación libre hecha por niños españoles de 9 a 12 años. En la tarea en inglés ven una palabra inglesa (estímulo) y escriben la primera palabra que se les ocurre en inglés; en la tarea en español, lo mismo en español. Para cada fila recibes: lengua de la tarea, estímulo, estímulo equivalente en la otra lengua (solo como referencia) y respuesta del niño.
>
> Para cada fila devuelve:
> 1. `interpretacion`: la palabra o expresión que el niño escribió, en la lengua de la tarea, **corrigiendo solo faltas de ortografía evidentes (no lo que creemos que quiso decir)**, en forma de diccionario (infinitivo, singular, masculino) **de la categoría gramatical más probable dado el estímulo** (p. ej., *Decir → mal* = adverbio → *mal*, que se traduce *badly*), **y sin artículos, determinantes ni posesivos** (*mi abuela → abuela*). Si no se puede interpretar, déjala vacía.
> 2. `traduccion`: **una** traducción de `interpretacion` a la otra lengua, en forma de diccionario, con tildes en español y **ortografía británica** en inglés (*colour*, *football*). Elige la traducción **del sentido más probable dado el estímulo, incluido el sentido escolar o gramatical** (*Modo → tiempo* = *tense*; *Swim → arms* = *brazos*). **Traduce lo que el niño escribió** (*Fit → armchair* = *sillón*, no *brazo*). No elijas una traducción por parecerse al estímulo o por estar asociada con él: traduce la respuesta, no el estímulo.
> 3. `alternativa`: otra traducción solo si hay dos sentidos o dos categorías igual de plausibles; si no, vacía.
> 4. `confianza`: `alta`, `media` o `baja`. **`media` o `baja` = traducción dudosa, que revisará una persona.**
> 5. `nota`: breve, solo si hace falta.
>
> Reglas: nombres propios, marcas y títulos se dejan como están. Las palabras compartidas o préstamos se traducen por su equivalente normal, aunque coincida en la forma. En las expresiones de varias palabras, traduce la expresión entera con su equivalente natural, sin artículos ni posesivos. Si la respuesta parece una palabra de la otra lengua o una palabra inventada, deja `traduccion` vacía y explícalo en `nota`. **Si la respuesta no es interpretable (p. ej., *Vaina → puesta*), deja `interpretacion` y `traduccion` vacías y pon `nota` = «no interpretable».**

**Marcas que añade el script (`06f`), no el LLM:**
- `coincide_estimulo`: la traducción coincide (sin tildes ni mayúsculas) con uno de los 95 estímulos de la otra lengua (*director → principal*). Estos pares se controlan en RQ3 (sensibilidad sin ellos).
- `no_interpretable`: `interpretacion` vacía → fuera de RQ3; se informa cuántos.
- `revisar`: confianza media o baja → una persona revisa solo esos pares (Excel `coding/traduccion/revision_dudosas_v2.xlsx`); se informa cuántos se corrigen o excluyen.

**Formato de trabajo.** El LLM devuelve lotes (`data/processed/redes/llm/v2_lotes/lote_NN.txt`, una línea por par: `pair_id|interpretacion|traduccion|alternativa|confianza|nota`, con `=` cuando la interpretación es la respuesta tal cual en minúsculas y `a`/`m`/`b` para la confianza); `06f` los une, comprueba que están todos los pares y una sola vez, y escribe `traduccion_llm_v2.csv`.

**Comprobación con la validación v1.** En la muestra de 200, `06f` compara v2 con las correcciones de las revisoras (se espera que v2 resuelva sus rechazos sin estropear los aceptados) y lo informa.

## Revisión humana de las dudosas (D-037, 2026-11-17)

Revisó Josema los 485 pares de `coding/traduccion/revision_dudosas_v2.xlsx`: 448 «si» y 37 «no». `06f` aplica la revisión (correcciones, exclusiones y la marca `ambigua_revisor` para los 120 comentarios «Revisar») y conserva la traducción del LLM en `traduccion_llm`. Resultado: 37 traducciones corregidas, 17 pares excluidos (artículos y posesivos aislados, y dos «no» sin corrección), 120 ambiguas aceptadas. En total quedan fuera de RQ3 21 pares (`fuera_rq3`). La regla 3 queda matizada: la forma de llegada es la que pide la construcción más probable en la otra lengua (*sentirse mal* = *feel bad*).

## Ancla adulta de RQ3 (D-041, D-042)

Las respuestas R1-R2 de los adultos del ancla (20 % de los participantes de SWOW-EN18 y SWOW-RP22) se tradujeron con **las mismas instrucciones v2** (`14_ancla_redes.py`): 3356 pares nuevos en 10 lotes (`data/private/ancla/lotes/`, privados por la licencia de SWOW) y 687 pares que coinciden con pares de los niños y reutilizan su traducción revisada. Cada traducción lleva `modelo`, `fecha` e `instrucciones` («v2 (sin revisión humana)» o «v2 (niños, con revisión humana)»). **No hubo revisión humana** de las traducciones de adultos: las marcadas para revisar son el 11,7 % en inglés y el 8,2 % en español (niños: ≈ 6 %); la sensibilidad S2 las excluye en los dos grupos y no cambia nada.

**S11 (D-044).** La segunda partición del ancla trajo 3901 pares de adultos: 647 reutilizan la traducción de los niños, 1240 la del primer ancla (mismo `pair_id`) y 2014 se tradujeron de nuevo con las mismas instrucciones v2, sin revisión humana (8 lotes en `data/private/ancla_s11/lotes/`, privados).
