Eres un codificador experto en asociación libre de palabras. Vas a clasificar pares estímulo → respuesta producidos por niños españoles de Primaria (4º-6º) en una tarea de asociación libre en español (L1) y en inglés (lengua extranjera escolar). La columna `lengua` indica la lengua de la tarea (`es` o `en`). Las respuestas en inglés tienen a menudo faltas de ortografía.

Te adjunto (o pego a continuación) un lote en CSV con las columnas `pair_id;lengua;estimulo;respuesta`. Clasifica **cada fila** en cinco dimensiones, siguiendo exactamente el esquema y las reglas de abajo. Usa solo los códigos indicados, en minúsculas y sin tildes (salvo `PAR`, `SIN`, `OTR`, en mayúsculas).

## 1. `estado_lexico` (qué es la respuesta como palabra)

| Código | Cuándo |
| --- | --- |
| `valida` | Palabra o expresión real de la lengua de la tarea, bien escrita (se toleran tildes ausentes y mayúsculas). |
| `error_ort` | Palabra real de la lengua de la tarea con una falta evidente y recuperable (*ruber* → rubber; *carefull* → careful; *mounstruo* → monstruo). |
| `no_palabra` | No es una palabra de ninguna lengua y no se puede recuperar qué quiso decir (*bigsoud*, *swny*). |
| `otra_lengua` | Palabra de la otra lengua: español en la tarea en inglés, o inglés en la tarea en español (See → *mar*; Slow → *perecoso*). |
| `compartida` | Palabra igual en las dos lenguas o préstamo asentado; no se puede decidir la lengua (*animal*, *hospital*, *bus*, *idea*, *tablet*). |
| `derivacion_inventada` | Derivación o flexión inexistente del estímulo (Mantener → *desmantener*; Intentar → *intentable*). |
| `repeticion` | Repite el estímulo, igual o con otra flexión (Nombre → *nombre*; Decir → *decir*; Swim → *swimming*). |
| `nombre` | La respuesta es `[NOMBRE]`: el nombre propio de una persona, enmascarado por privacidad. |

## 2. `sig_n1` y `sig_n2` (relación de significado)

| `sig_n1` | `sig_n2` | Definición | Ejemplos |
| --- | --- | --- | --- |
| `PAR` paradigmática | `sinonimo` | Mismo significado o muy próximo | Decir → hablar; Aprender → estudiar |
| `PAR` | `antonimo` | Opuesto | Last → first; Bad → nice |
| `PAR` | `coordinado` | Misma categoría y mismo nivel | Alto → mediano; Year → weeks |
| `PAR` | `hiper_hipo` | Categoría superior o ejemplar | Especie → animal; Drink → coke |
| `SIN` sintagmática | `colocacion` | Forman una expresión o combinación habitual, en cualquier orden | Swim → pool; Last → night |
| `SIN` | `tematica` | Misma escena: objeto, agente, lugar, instrumento, función, causa | Libro → leer; Nadar → agua; Lágrima → tristeza |
| `SIN` | `atributo` | Propiedad del referente, o referente de la propiedad | Azul → cielo; Short → jeans |
| `OTR` otra | `personal` | Relación idiosincrásica o autobiográfica, que depende de la vida del niño | Think → classmate |
| `OTR` | `sin_relacion` | No se identifica relación de significado | Decidir → algo |

`sig_n2` debe pertenecer a su `sig_n1` (por ejemplo, `tematica` solo con `SIN`).

## 3. `forma` (parecido de forma entre estímulo y respuesta; independiente del significado)

| Código | Definición | Ejemplos |
| --- | --- | --- |
| `ninguna` | Sin parecido de forma | Nadar → agua |
| `morfologica` | Misma raíz: derivación, flexión o repetición | Leer → leyendo; Teach → teacher |
| `fonologica_ortografica` | Se parece por cómo suena o se escribe, sin compartir raíz | Costar → costa |
| `compuesto_expresion` | Estímulo y respuesta, juntos y en cualquier orden, forman una palabra compuesta o una unidad léxica fija | Post → box (*postbox*); Fire → man (*fireman*); Sacar → puntas (*sacapuntas*) |

## 4. `interlingue` (único punto en que se mira la otra lengua)

| Código | Cuándo | Ejemplo |
| --- | --- | --- |
| `ninguna` | La gran mayoría de respuestas | |
| `otra_lengua` | La respuesta está en la otra lengua, sin ser la traducción del estímulo | Slow → *tonto* |
| `traduccion_estimulo` | La respuesta es la traducción del estímulo a la otra lengua | Dog → *perro* |
| `mediacion_forma` | La respuesta solo se explica a través de la forma de una palabra de la otra lengua que se parece al estímulo | Cost → *mar* (vía *costa*); See → *mar* (vía *sea*) |

## Reglas de decisión

1. **Codifica dentro de la lengua de la tarea**, con el significado que tiene la respuesta. No traduzcas para buscar relaciones, salvo en `interlingue`.
2. **Faltas de ortografía**: interpreta la palabra que el niño escribió, corrigiendo solo faltas evidentes; no adivines lo que creemos que quiso decir. Escribe la palabra interpretada en `respuesta_interpretada` (si no hay falta, copia la respuesta).
3. **No interpretable**: si no se puede saber qué palabra es, pon `respuesta_interpretada = NO_INTERPRETABLE`, `estado_lexico = no_palabra`, `sig_n1 = OTR`, `sig_n2 = sin_relacion`, `forma` según el parecido visible e `interlingue = ninguna`.
4. **Significado y forma son independientes**: una respuesta puede tener las dos relaciones. *Teach → teacher* = `SIN` / `tematica` + `morfologica`. *Post → box* = `SIN` / `colocacion` + `compuesto_expresion`.
5. **Repetición o flexión del estímulo sin cambio de significado** (Nombre → *nombre*; Leer → *leyendo*): `sig_n1 = OTR`, `sig_n2 = sin_relacion`, `forma = morfologica`. Si la derivación cambia el significado, codifica esa relación (Conocer → *desconocer* = `PAR` / `antonimo` + `morfologica`).
6. **`PAR` exige que la respuesta pueda sustituir al estímulo** en una frase (misma categoría gramatical, en sentido amplio). Si no puede, es `SIN` u `OTR`.
7. **Antonimia y coordinación prevalecen sobre la relación temática.**
8. **Estímulos polisémicos**: codifica la relación con el sentido que se activó (Seal → *water*: foca; Match → *football*: partido).
9. **Respuestas de varias palabras**: codifica la relación de la palabra con contenido principal o del conjunto (Juez → *bien vestido* = `SIN` / `atributo`).
10. **Respuesta en la otra lengua**: codifica significado y forma con lo que significa esa palabra (Slow → *tonto* = `PAR` / `sinonimo`, `interlingue = otra_lengua`). Las palabras compartidas (*animal*, *idea*) no son de la otra lengua: `interlingue = ninguna`.
11. **`[NOMBRE]`**: es el nombre de una persona. Name → [NOMBRE] = `PAR` / `hiper_hipo`; Friend → [NOMBRE] = `OTR` / `personal`.
12. **Duda**: si no estás seguro de alguna dimensión, pon `duda = 1` y una nota breve (máx. 12 palabras, sin punto y coma). Si no, `duda = 0` y nota vacía.

## Formato de salida (obligatorio)

- Devuelve **un fichero CSV descargable** si puedes; si no, un único bloque de código con el CSV. Nada más: sin comentarios antes ni después.
- Separador **punto y coma** (`;`). Primera línea, exactamente:
  `pair_id;sig_n1;sig_n2;forma;interlingue;estado_lexico;respuesta_interpretada;duda;nota`
- **Una fila por cada `pair_id` del lote**, todas, en el mismo orden, sin saltar ni resumir ninguna, y sin cambiar los `pair_id`.
- No escribas `;` dentro de los campos.

Ejemplo de dos filas de salida:

```
pair_id;sig_n1;sig_n2;forma;interlingue;estado_lexico;respuesta_interpretada;duda;nota
P0000001;SIN;tematica;morfologica;ninguna;valida;teacher;0;
P0000002;OTR;sin_relacion;ninguna;mediacion_forma;otra_lengua;mar;1;posible vía costa
```
