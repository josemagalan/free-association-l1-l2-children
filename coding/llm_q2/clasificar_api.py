"""Clasificación Q2 por API (réplica sin Perplexity).

Envía cada lote de coding/llm_q2/lotes/ con el prompt v1 sin cambios, temperatura 0,
guarda la respuesta en bruto y los metadatos, comprueba que vuelven todos los pair_id
(pide de nuevo los que falten) y junta todo en un CSV listo para pegar en el Excel.

Uso (desde la carpeta coding/llm_q2):
    python clasificar_api.py claude  [--modelo claude-opus-5-5]
    python clasificar_api.py chatgpt [--modelo ...]
    python clasificar_api.py gemini  [--modelo ...]
    python clasificar_api.py prueba          # sin API: comprueba que todo funciona
Opciones: --lotes 1 2 3 (solo esos lotes), --pausa 20 (segundos entre lotes),
          --listar (muestra los identificadores de modelo que permite tu clave).

Claves (variables de entorno): ANTHROPIC_API_KEY, OPENAI_API_KEY, GEMINI_API_KEY.
Si se corta, se vuelve a lanzar igual: los lotes ya hechos no se repiten.
"""
import argparse, csv, datetime, io, json, os, random, re, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROMPT = (AQUI / 'prompt_q2_v1.md').read_text(encoding='utf-8')
LOTES = AQUI / 'lotes'
CABECERA = ['pair_id', 'sig_n1', 'sig_n2', 'forma', 'interlingue', 'estado_lexico',
            'respuesta_interpretada', 'duda', 'nota']
CODIGOS = {
    'sig_n1': {'PAR', 'SIN', 'OTR'},
    'sig_n2': {'sinonimo', 'antonimo', 'coordinado', 'hiper_hipo', 'colocacion', 'tematica',
               'atributo', 'personal', 'sin_relacion'},
    'forma': {'ninguna', 'morfologica', 'fonologica_ortografica', 'compuesto_expresion'},
    'interlingue': {'ninguna', 'otra_lengua', 'traduccion_estimulo', 'mediacion_forma'},
    'estado_lexico': {'valida', 'error_ort', 'no_palabra', 'otra_lengua', 'compartida',
                      'derivacion_inventada', 'repeticion', 'nombre'},
}
MODELO_POR_DEFECTO = {'claude': 'claude-opus-5-5', 'chatgpt': None, 'gemini': None, 'prueba': 'falso'}
MAX_TOKENS = 32000
REINTENTOS_FALTANTES = 2


def mensaje(filas):
    """Prompt v1 + lote en CSV, en un solo mensaje (como en la web: prompt + lote)."""
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=';', lineterminator='\n')
    w.writerow(['pair_id', 'lengua', 'estimulo', 'respuesta'])
    w.writerows(filas)
    return PROMPT + '\n\n---\n\nLote:\n\n```csv\n' + buf.getvalue() + '```\n'


# ---------- proveedores: devuelven (texto, metadatos) ----------
def llamar_claude(texto, modelo, temperatura):
    import anthropic
    cli = anthropic.Anthropic(max_retries=6)
    kw = dict(model=modelo, max_tokens=MAX_TOKENS, messages=[{'role': 'user', 'content': texto}])
    if temperatura is not None:
        # Las versiones recientes de la librería ya no aceptan 'temperature' como argumento;
        # se envía igualmente para que sea la API quien diga si el modelo la admite.
        kw['extra_body'] = {'temperature': temperatura}
    with cli.messages.stream(**kw) as s:
        r = s.get_final_message()
    out = ''.join(b.text for b in r.content if getattr(b, 'type', '') == 'text')
    return out, {'modelo_devuelto': r.model, 'stop_reason': r.stop_reason,
                 'tokens_entrada': r.usage.input_tokens, 'tokens_salida': r.usage.output_tokens}


def llamar_chatgpt(texto, modelo, temperatura):
    from openai import OpenAI
    cli = OpenAI(max_retries=6)
    kw = dict(model=modelo, messages=[{'role': 'user', 'content': texto}], max_completion_tokens=MAX_TOKENS)
    if temperatura is not None:
        kw['temperature'] = temperatura
    r = cli.chat.completions.create(**kw)
    return r.choices[0].message.content or '', {
        'modelo_devuelto': r.model, 'stop_reason': r.choices[0].finish_reason,
        'tokens_entrada': r.usage.prompt_tokens, 'tokens_salida': r.usage.completion_tokens}


def llamar_gemini(texto, modelo, temperatura):
    from google import genai
    from google.genai import types
    cli = genai.Client()
    # En Gemini el razonamiento interno cuenta dentro de max_output_tokens: hace falta mucho margen.
    cfg = types.GenerateContentConfig(max_output_tokens=65536,
                                      **({'temperature': temperatura} if temperatura is not None else {}))
    r = cli.models.generate_content(model=modelo, contents=texto, config=cfg)
    u = r.usage_metadata
    return r.text or '', {'modelo_devuelto': getattr(r, 'model_version', modelo),
                          'stop_reason': str(r.candidates[0].finish_reason) if r.candidates else '',
                          'tokens_entrada': getattr(u, 'prompt_token_count', None),
                          'tokens_salida': (getattr(u, 'candidates_token_count', None) or 0)
                                           + (getattr(u, 'thoughts_token_count', None) or 0)}


def llamar_prueba(texto, modelo, temperatura):
    """Simula un modelo: clasifica al azar y se 'olvida' de algunas filas la primera vez."""
    filas = [l.split(';') for l in texto.split('```csv\n')[1].split('```')[0].splitlines()[1:] if l]
    rnd = random.Random(len(filas))
    out = ['Aquí está:', '```', ';'.join(CABECERA)]
    for i, f in enumerate(filas):
        if len(filas) > 20 and i % 37 == 5:
            continue
        n2 = rnd.choice(sorted(CODIGOS['sig_n2']))
        n1 = 'PAR' if n2 in {'sinonimo', 'antonimo', 'coordinado', 'hiper_hipo'} else \
             'SIN' if n2 in {'colocacion', 'tematica', 'atributo'} else 'OTR'
        out.append(';'.join([f[0], n1, n2, 'ninguna', 'ninguna', 'valida', f[3], '0', '']))
    out.append('```')
    return '\n'.join(out), {'modelo_devuelto': 'falso', 'stop_reason': 'end', 'tokens_entrada': 0, 'tokens_salida': 0}


LLAMAR = {'claude': llamar_claude, 'chatgpt': llamar_chatgpt, 'gemini': llamar_gemini, 'prueba': llamar_prueba}


def llamar(prov, texto, modelo, estado):
    """Primero con temperatura 0; si el modelo no la admite, sin ella (y se anota)."""
    if estado.get('temperatura', 0) is not None:
        try:
            t, m = LLAMAR[prov](texto, modelo, 0)
            m['temperatura'] = 0
            return t, m
        except Exception as e:
            if 'temperature' not in str(e).lower():
                raise
            print(f'  El modelo no admite temperatura 0 ({str(e)[:120]}). Sigo sin fijarla.')
            estado['temperatura'] = None
    t, m = LLAMAR[prov](texto, modelo, None)
    m['temperatura'] = 'por defecto del modelo'
    return t, m


def listar_modelos(prov):
    if prov == 'claude':
        import anthropic
        ids = [m.id for m in anthropic.Anthropic().models.list(limit=100)]
    elif prov == 'chatgpt':
        from openai import OpenAI
        ids = sorted(m.id for m in OpenAI().models.list())
    elif prov == 'gemini':
        from google import genai
        cli = genai.Client()  # hay que guardarlo: si no, se cierra antes de recorrer la lista
        ids = [m.name.replace('models/', '') for m in cli.models.list()
               if 'generateContent' in (getattr(m, 'supported_actions', None) or ['generateContent'])]
    else:
        ids = ['falso']
    print('Modelos disponibles con esta clave:')
    for i in ids:
        print('  ', i)


def fila_valida(v):
    """Una fila es válida si tiene sus campos y los cinco códigos son del esquema
    (las filas cortadas a mitad por falta de tokens no lo son)."""
    if len(v) < 8 or v[7].strip() not in ('0', '1'):
        return False
    return all((v[i].upper() if c == 'sig_n1' else v[i].lower()) in CODIGOS[c]
               for c, i in zip(CODIGOS, range(1, 6)))


def extraer(texto):
    """Filas de la salida: dentro del bloque de código si lo hay; si no, desde la cabecera."""
    bloques = re.findall(r'```[^\n]*\n(.*?)```', texto, flags=re.S)
    cuerpo = next((b for b in bloques if 'pair_id;' in b), texto)
    filas = {}
    for linea in cuerpo.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('pair_id;') or ';' not in linea or not linea.startswith('P'):
            continue
        p = [x.strip() for x in linea.split(';')]
        if len(p) < 8:
            continue  # fila cortada
        p = p[:8] + [' '.join(p[8:])] if len(p) > 9 else p + [''] * (9 - len(p))
        filas.setdefault(p[0], p)
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('proveedor', choices=list(LLAMAR))
    ap.add_argument('--modelo')
    ap.add_argument('--lotes', type=int, nargs='*')
    ap.add_argument('--pausa', type=float, default=5)
    ap.add_argument('--temperatura', choices=['0', 'defecto'], default='0',
                    help="'defecto' = no fijarla (la del modelo)")
    ap.add_argument('--listar', action='store_true', help='muestra los modelos disponibles con tu clave y sale')
    a = ap.parse_args()
    if a.listar:
        listar_modelos(a.proveedor)
        return
    modelo = a.modelo or MODELO_POR_DEFECTO[a.proveedor]
    if not modelo:
        sys.exit('Indica el modelo con --modelo (el identificador exacto de la API).')
    dest = AQUI / 'api' / a.proveedor
    dest.mkdir(parents=True, exist_ok=True)
    estado = {} if a.temperatura == '0' else {'temperatura': None}
    ficheros = sorted(LOTES.glob('lote_*.csv'))
    if a.lotes:
        ficheros = [f for f in ficheros if int(f.stem.split('_')[1]) in a.lotes]

    for f in ficheros:
        k = f.stem
        hecho = dest / f'{k}.csv'
        with open(f, encoding='utf-8') as fh:
            entrada = [r for r in csv.reader(fh, delimiter=';')][1:]
        ids = [r[0] for r in entrada]
        obtenidas, metas = {}, []
        if hecho.exists():
            with open(hecho, encoding='utf-8') as fh:
                previas = [(r + [''] * 9)[:9] for r in csv.reader(fh, delimiter=';')][1:]
            obtenidas = {r[0]: r for r in previas if r and fila_valida(r)}
            metas = json.loads((dest / f'{k}_meta.json').read_text(encoding='utf-8'))
            if all(p in obtenidas for p in ids):
                print(f'{k}: ya hecho, lo salto')
                continue
            print(f'{k}: reparo {len(ids) - len(obtenidas)} filas incompletas o no válidas')
        pendientes = [r for r in entrada if r[0] not in obtenidas]
        previos = len(metas)
        for intento in range(previos, previos + REINTENTOS_FALTANTES + 1):
            t0 = time.time()
            texto, meta = llamar(a.proveedor, mensaje(pendientes), modelo, estado)
            meta.update(lote=k, intento=intento + 1, filas_pedidas=len(pendientes),
                        modelo_pedido=modelo, fecha=datetime.datetime.now().isoformat(timespec='seconds'),
                        segundos=round(time.time() - t0, 1), prompt='v1')
            (dest / f'{k}_bruto_{intento + 1}.txt').write_text(texto, encoding='utf-8')
            nuevas = {p: v for p, v in extraer(texto).items() if p in ids and fila_valida(v)}
            for p, v in nuevas.items():
                obtenidas.setdefault(p, v)
            meta['filas_devueltas'] = len(nuevas)
            metas.append(meta)
            faltan = [r for r in entrada if r[0] not in obtenidas]
            print(f'{k} intento {intento + 1}: {len(nuevas)}/{len(pendientes)} filas '
                  f'({meta["stop_reason"]}, {meta["tokens_salida"]} tokens de salida, {meta["segundos"]} s)')
            if not faltan:
                break
            pendientes = faltan
            time.sleep(a.pausa)
        malos = sum(1 for v in obtenidas.values() if not fila_valida(v))
        (dest / f'{k}_meta.json').write_text(json.dumps(metas, ensure_ascii=False, indent=1), encoding='utf-8')
        with open(hecho, 'w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh, delimiter=';')
            w.writerow(CABECERA)
            w.writerows(obtenidas[p] for p in ids if p in obtenidas)
        print(f'{k}: {len(obtenidas)}/{len(ids)} pares; códigos no válidos: {malos}'
              + (f'; FALTAN {len(ids) - len(obtenidas)}' if len(obtenidas) < len(ids) else ''))
        time.sleep(a.pausa)

    # unir todo y registro
    todos, registro = [], []
    for f in sorted(dest.glob('lote_??.csv')):
        with open(f, encoding='utf-8') as fh:
            todos += list(csv.reader(fh, delimiter=';'))[1:]
        registro += json.loads((dest / f'{f.stem}_meta.json').read_text(encoding='utf-8'))
    with open(dest / f'{a.proveedor}_todos.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(CABECERA)
        w.writerows(todos)
    campos = ['lote', 'intento', 'fecha', 'modelo_pedido', 'modelo_devuelto', 'temperatura', 'prompt',
              'filas_pedidas', 'filas_devueltas', 'stop_reason', 'tokens_entrada', 'tokens_salida', 'segundos']
    with open(dest / f'registro_{a.proveedor}.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter=';', extrasaction='ignore')
        w.writeheader()
        w.writerows(registro)
    te = sum(m.get('tokens_entrada') or 0 for m in registro)
    ts = sum(m.get('tokens_salida') or 0 for m in registro)
    print(f'\nTotal: {len(todos)} pares en api/{a.proveedor}/{a.proveedor}_todos.csv '
          f'(tokens: {te} de entrada, {ts} de salida)')


if __name__ == '__main__':
    main()
