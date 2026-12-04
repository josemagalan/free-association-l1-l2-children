"""RQ2 · Datos: une la codificación Q2 final (por par) a las respuestas (D-048, D-049).

Entrada:
  coding/llm_q2/revision/codificacion_q2_final.csv   (4746 pares; revision_asistida.py final)
  coding/llm_q2/api/<proveedor>/<proveedor>_todos.csv (votos LLM, para la sensibilidad S2)
  data/processed/responses_long.csv, data/processed/items.csv
Salida:
  data/processed/q2_codificacion.csv   copia por par con banderas (unanime, mayoría LLM)
  data/processed/rq2/rq2_obs.csv       una fila por respuesta no vacía (8267)
Uso: python analysis/rq2/20_rq2_datos.py   (desde la raíz del repositorio)
v2 (D-050): `fuente` seudonimizada (revisoras R1 y R2), bandera de las tres correcciones n1/n2 de D-048,
tasa de respuesta del concepto por lengua y bandera de polisemia (análisis exploratorios E1-E2),
y recuento de decisiones finales que no coinciden con ningún voto LLM.
"""
import collections, csv, hashlib, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
Q2 = ROOT / 'coding' / 'llm_q2'
DIMS = ['sig_n1', 'sig_n2', 'forma', 'interlingue', 'estado_lexico']
PRINC = ['sig_n1', 'forma', 'interlingue', 'estado_lexico']
# Seudónimos de las personas que revisaron (D-050): la correspondencia vive en data/private/revisoras.csv
# (privado, fuera de git), con columnas nombre_en_fuente,seudonimo.
# En el repositorio público codificacion_q2_final.csv ya está seudonimizado, así que la correspondencia es opcional.
_priv = ROOT / 'data' / 'private' / 'revisoras.csv'
REVISORAS = {}
if _priv.exists():
    with open(_priv, encoding='utf-8', newline='') as fh:
        REVISORAS = {r['nombre_en_fuente']: r['seudonimo'] for r in csv.DictReader(fh)}
CORREGIDOS = {'P2b176ace', 'P064f200c', 'P4feb03e8'}   # Good → live, Long → card, Ayudar → jugar (D-048)


def seudonimo(fuente):
    partes = fuente.split('+')
    return '+'.join(REVISORAS.get(p, p) for p in partes)


def plain(s):  # igual que analysis/04_precode.py
    return unicodedata.normalize('NFKD', s.strip().lower()).encode('ascii', 'ignore').decode()


def pid(lang, cid, resp_raw):
    return 'P' + hashlib.sha1(f'{lang}|{cid}|{plain(resp_raw)}'.encode()).hexdigest()[:8]


def leer(f, delim=','):
    with open(f, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))


# ---- codificación final por par ----
fin = {r['pair_id']: r for r in leer(Q2 / 'revision' / 'codificacion_q2_final.csv', ';')}
pares = {r['pair_id']: r for r in leer(ROOT / 'data' / 'processed' / 'pairs.csv')}
# D-057: una respuesta (probable apellido) está enmascarada en el depósito de RIUBU; su par desaparece y la respuesta pasa a [NOMBRE]
SIN_PAR = set(fin) - set(pares)
assert SIN_PAR <= {'P4cd7545a'}, SIN_PAR
fin = {p: r for p, r in fin.items() if p in pares}
assert len(fin) == 4745, len(fin)
llm = {}
for prov in ('claude', 'gemini', 'chatgpt'):
    with open(Q2 / 'api' / prov / f'{prov}_todos.csv', encoding='utf-8-sig', newline='') as fh:
        filas = list(csv.reader(fh, delimiter=';'))[1:]
    llm[prov] = {r[0]: dict(zip(DIMS, [v.strip().upper() if k == 'sig_n1' else v.strip().lower()
                                       for k, v in zip(DIMS, r[1:6])])) for r in filas}


def mayoria(p, k):
    v, c = collections.Counter(llm[m][p][k] for m in llm).most_common(1)[0]
    return v if c >= 2 else ''


out_p = []
for p, r in fin.items():
    un = all(len({llm[m][p][k] for m in llm}) == 1 for k in PRINC)
    fila = {'pair_id': p, 'lang': pares[p]['lang'], 'concept_id': pares[p]['concept_id'],
            'cue': pares[p]['cue'], 'response': pares[p]['response'],
            **{k: r[k] for k in DIMS}, 'fuente': seudonimo(r['fuente']), 'unanime_llm': int(un),
            'genericas': int('regla_genericas' in r['fuente']), 'correccion_n1n2': int(p in CORREGIDOS),
            'fuera_de_votos': int(any(r[k] not in {llm[m][p][k] for m in llm} for k in PRINC)),
            'cambia_unanime': int(any(len({llm[m][p][k] for m in llm}) == 1 and r[k] != llm['claude'][p][k]
                                      for k in PRINC))}
    for k in DIMS:
        fila[f'may_{k}'] = mayoria(p, k)
    out_p.append(fila)
(ROOT / 'data' / 'processed').mkdir(exist_ok=True)
with open(ROOT / 'data' / 'processed' / 'q2_codificacion.csv', 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out_p[0]))
    w.writeheader(); w.writerows(out_p)
cod = {r['pair_id']: r for r in out_p}

# ---- respuestas ----
items = {r['concept_id']: r for r in leer(ROOT / 'data' / 'processed' / 'items.csv')}
todas = leer(ROOT / 'data' / 'processed' / 'responses_long.csv')
# tasa de respuesta del concepto en cada lengua (huecos incluidos; las dos posiciones de respuesta)
tasa = collections.defaultdict(lambda: [0, 0])
for r in todas:
    t = tasa[(r['concept_id'], r['lang'])]; t[0] += r['is_missing'] == 'FALSE'; t[1] += 1
tasa = {k: v[0] / v[1] for k, v in tasa.items()}
resp = [r for r in todas if r['is_missing'] == 'FALSE']
obs, falta = [], []
for r in resp:
    p = pid(r['lang'], r['concept_id'], r['response_raw'])
    if p not in cod:
        falta.append(p); continue
    c = cod[p]
    obs.append({'child_id': r['child_id'], 'grade': r['grade'], 'sex': r['sex'], 'group': r['group'],
                'list': r['list'], 'lang': r['lang'], 'concept_id': r['concept_id'], 'cue': r['cue'],
                'resp_order': r['resp_order'], 'pair_id': p,
                'pos_prevista': items[r['concept_id']]['pos_prevista'],
                'polisemia_en': int('en_polisemia' in items[r['concept_id']]['problema']),
                'tasa_en': round(tasa[(r['concept_id'], 'en')], 6), 'tasa_es': round(tasa[(r['concept_id'], 'es')], 6),
                **{k: c[k] for k in DIMS}, 'fuente': c['fuente'], 'unanime_llm': c['unanime_llm'],
                'genericas': c['genericas'], 'correccion_n1n2': c['correccion_n1n2'], 'may_sig_n1': c['may_sig_n1'], 'may_forma': c['may_forma'],
                'may_estado_lexico': c['may_estado_lexico']})
if falta:
    sys.exit(f'{len(falta)} respuestas sin código: {falta[:5]}')
assert len(obs) == 8267, len(obs)
(ROOT / 'data' / 'processed' / 'rq2').mkdir(exist_ok=True)
with open(ROOT / 'data' / 'processed' / 'rq2' / 'rq2_obs.csv', 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(obs[0]))
    w.writeheader(); w.writerows(obs)
n_ch = len({o['child_id'] for o in obs})
print(f'q2_codificacion.csv: {len(out_p)} pares; rq2_obs.csv: {len(obs)} respuestas de {n_ch} niños')
print('por lengua:', dict(collections.Counter(o['lang'] for o in obs)))
print('pares cuya decisión final no coincide con ningún voto LLM en alguna dimensión principal:',
      sum(x['fuera_de_votos'] for x in out_p), '| pares en que se cambió una dimensión unánime:',
      sum(x['cambia_unanime'] for x in out_p))
print('fuentes:', dict(collections.Counter(x['fuente'] for x in out_p)))
print('estado léxico:', dict(collections.Counter((o['lang'], o['estado_lexico']) for o in obs)))
