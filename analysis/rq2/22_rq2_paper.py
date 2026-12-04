"""RQ2 · Material del borrador: números (JSON), tablas en inglés y figura 2 (D-049, D-050).

Lee las tablas de results/tables/rq2_*.csv (21_rq2_modelos.R), data/processed/rq2/rq2_obs.csv,
data/processed/responses_long.csv y los ficheros de validación de coding/llm_q2/. No ajusta modelos.
Salidas: results/paper/rq2_numeros.json, results/paper/rq2_table*.csv, results/figures/fig2_rq2_language.png
Uso (desde la raíz): python analysis/rq2/22_rq2_paper.py
"""
import collections, csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / 'results' / 'tables'
OUT = ROOT / 'results' / 'paper'
OUT.mkdir(parents=True, exist_ok=True)
Q2 = ROOT / 'coding' / 'llm_q2'
EXCL = {'no_palabra', 'otra_lengua', 'derivacion_inventada'}   # D-013, D-018


def leer(f, delim=','):
    with open(f, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def escribe(nombre, cab, filas):
    with open(OUT / nombre, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(cab)
        w.writerows(filas)


f2 = lambda x: f'{float(x):.2f}'
pct = lambda x: f'{100 * float(x):.1f}%'
ci = lambda a, b: f'[{float(a):.2f}, {float(b):.2f}]'


def pfmt(p):
    p = float(p)
    return 'p < .001' if p < 0.001 else f'p = {p:.3f}'.replace('0.', '.', 1)


N = {}

# ---------- datos y muestra ----------
obs = leer(ROOT / 'data' / 'processed' / 'rq2' / 'rq2_obs.csv')
N['n_respuestas'] = len(obs)
N['n_ninos'] = len({o['child_id'] for o in obs})
grado = {}
for o in obs:
    grado[o['child_id']] = o['grade']
for g in '456':
    N[f'n_ninos_{g}'] = sum(v == g for v in grado.values())
for l in ('es', 'en'):
    N[f'n_respuestas_{l}'] = sum(o['lang'] == l for o in obs)
for k in EXCL:
    N[f'excl_{k}'] = sum(o['estado_lexico'] == k for o in obs)
ana = [o for o in obs if o['estado_lexico'] not in EXCL]
N['n_analisis'] = len(ana)
for l in ('es', 'en'):
    N[f'n_analisis_{l}'] = sum(o['lang'] == l for o in ana)
N['pct_unanime_resp_en'] = sum(o['unanime_llm'] == '1' for o in ana if o['lang'] == 'en') / N['n_analisis_en']
N['pct_unanime_resp_es'] = sum(o['unanime_llm'] == '1' for o in ana if o['lang'] == 'es') / N['n_analisis_es']
N['n_conceptos'] = len({o['concept_id'] for o in obs})

# no respuesta en inglés por curso (huecos incluidos)
rl = leer(ROOT / 'data' / 'processed' / 'responses_long.csv')
for g in '456':
    en = [r for r in rl if r['lang'] == 'en' and r['grade'] == g]
    N[f'vacias_en_{g}'] = sum(r['is_missing'] == 'TRUE' for r in en) / len(en)

# ---------- codificación ----------
cod = leer(ROOT / 'data' / 'processed' / 'q2_codificacion.csv')
N['n_pares'] = len(cod)
N['n_pares_unanimes'] = sum(c['unanime_llm'] == '1' for c in cod)
N['n_pares_genericos'] = sum(c['genericas'] == '1' for c in cod)
fuentes = collections.Counter(c['fuente'].split('+')[0] for c in cod)
N['n_pares_revision'] = sum(v for k, v in fuentes.items() if k.startswith('revision_') or k == 'tercero')
DIMS = ['sig_n1', 'sig_n2', 'forma', 'interlingue', 'estado_lexico']
llm = {}
for prov in ('claude', 'gemini', 'chatgpt'):
    with open(Q2 / 'api' / prov / f'{prov}_todos.csv', encoding='utf-8-sig', newline='') as fh:
        filas = list(csv.reader(fh, delimiter=';'))[1:]
    llm[prov] = {r[0]: r[1].strip().upper() for r in filas}
pat = {r['pair_id']: r for r in leer(Q2 / 'validacion_humana' / 'patron.csv')}
acierto = {'3/3': [0, 0], '2/3': [0, 0]}
for p, r in pat.items():
    votos = collections.Counter(llm[m][p] for m in llm)
    v, c = votos.most_common(1)[0]
    if c == 3:
        e = '3/3'
    elif c == 2:
        e = '2/3'
    else:
        continue
    acierto[e][0] += v == r['sig_n1']; acierto[e][1] += 1
for e, (k, n) in acierto.items():
    N[f'acierto_{e[0]}de3'] = k / n; N[f'n_val_{e[0]}de3'] = n
N['n_validacion'] = len(pat)
kap = {r['dimension']: r for r in leer(Q2 / 'validacion_humana' / 'kappa_codificadoras.csv')}
N['kappa_ciego_n1'] = float(kap['sig_n1']['kappa']); N['acuerdo_ciego_n1'] = float(kap['sig_n1']['acuerdo'])
N['kappa_ciego_forma'] = float(kap['forma']['kappa']); N['acuerdo_ciego_forma'] = float(kap['forma']['acuerdo'])
sol = {r['dimension']: r for r in leer(Q2 / 'revision' / 'acuerdo_solapamiento.csv')}
N['kappa_solape_n1'] = float(sol['sig_n1']['kappa']); N['n_solape_n1'] = int(sol['sig_n1']['n'])
N['acuerdo_solape_n1'] = float(sol['sig_n1']['acuerdo'])

# ---------- modelos ----------
est = {(r['resultado'], r['termino']): r for r in leer(T / 'rq2_estimandos.csv')}
lrt = {(r['resultado'], r['contraste']): r for r in leer(T / 'rq2_lrt.csv')}
mar = leer(T / 'rq2_marginales.csv')
sens = leer(T / 'rq2_sensibilidades.csv')
if (T / 'rq2_sens_buenas.csv').exists():   # S9 post hoc (D-054): solo pares de equivalencia buena
    sens += leer(T / 'rq2_sens_buenas.csv')
exp_ = leer(T / 'rq2_exploratorios.csv')
estr = {r['resultado']: r for r in leer(T / 'rq2_estructura.csv')}
for a in ('A1', 'A2', 'A3'):
    for t, k in (('lengua_EN_vs_ES', 'lengua'), ('curso_ES', 'curso_es'), ('curso_EN', 'curso_en'),
                 ('lengua_x_curso', 'inter'), ('cat_verbo', 'verbo'), ('cat_adjetivo', 'adjetivo')):
        r = est[(a, t)]
        N[f'{a}_{k}'] = float(r['or']); N[f'{a}_{k}_inf'] = float(r['ic_inf']); N[f'{a}_{k}_sup'] = float(r['ic_sup'])
        N[f'{a}_{k}_p'] = float(r['p_wald'])
    for c, k in (('lengua', 'lrt_lengua'), ('lengua_x_curso', 'lrt_inter')):
        r = lrt[(a, c)]
        N[f'{a}_{k}_chisq'] = float(r['chisq']); N[f'{a}_{k}_p'] = float(r['p']); N[f'{a}_{k}_holm'] = float(r['p_holm'])
    N[f'{a}_n'] = int(estr[a]['n'])
    for r in mar:
        if r['resultado'] != a:
            continue
        key = f"{a}_{r['tipo']}_{r['lengua'].replace('/', '')}_{r['curso']}"
        N[key] = float(r['p'])
for r in sens:
    if r['termino'] == 'lengua_EN_vs_ES':
        N[f"{r['sensibilidad']}_{r['resultado']}_lengua"] = float(r['or'])
        N[f"{r['sensibilidad']}_{r['resultado']}_lengua_inf"] = float(r['ic_inf'])
        N[f"{r['sensibilidad']}_{r['resultado']}_lengua_sup"] = float(r['ic_sup'])
for a in ('A1', 'A2', 'A3'):
    v = [N[k] for k in N if k.endswith(f'_{a}_lengua') and k[0] == 'S']
    N[f'{a}_sens_min'] = min(v); N[f'{a}_sens_max'] = max(v)
etiq = {'E1': 'e1', 'E2': 'e2', 'E3': 'e3', 'E4': 'e4'}
for r in exp_:
    e = r['analisis'][:2]
    sub = r['resultado'] if e != 'E4' else ('es' if r['analisis'].endswith('es') else 'en')
    k = f"{etiq[e]}_{sub}_{r['termino'].replace(':', 'x')}"
    N[k] = float(r['or']); N[k + '_inf'] = float(r['ic_inf']); N[k + '_sup'] = float(r['ic_sup']); N[k + '_p'] = float(r['p_wald'])

# descriptivos (respuestas analizadas)
desc = leer(T / 'rq2_descriptivos.csv')
for r in desc:
    if r['dimension'] in ('sig_n1', 'forma'):
        N[f"d_{r['dimension']}_{r['lengua']}_{r['curso']}_{r['valor']}"] = float(r['prop'])
for l in ('es', 'en'):
    s = [o for o in ana if o['lang'] == l]
    N[f'fono_{l}'] = sum(o['forma'] == 'fonologica_ortografica' for o in s) / len(s)
    N[f'morfo_{l}'] = sum(o['forma'] == 'morfologica' for o in s) / len(s)

(OUT / 'rq2_numeros.json').write_text(json.dumps(N, indent=1, ensure_ascii=False, sort_keys=True), encoding='utf-8')

# ---------- tablas ----------
cnt = collections.defaultdict(collections.Counter)
for o in ana:
    cnt[(o['lang'], o['grade'])][o['sig_n1']] += 1
    cnt[(o['lang'], o['grade'])]['forma'] += o['forma'] != 'ninguna'
filas = []
for l, nom in (('es', 'Spanish (L1)'), ('en', 'English (L2)')):
    for g in '456':
        c = cnt[(l, g)]; n = c['PAR'] + c['SIN'] + c['OTR']
        filas.append([nom, f'{g}th', N[f'n_ninos_{g}'], n, pct(c['PAR'] / n), pct(c['SIN'] / n), pct(c['OTR'] / n),
                      pct(c['PAR'] / (c['PAR'] + c['SIN'])), pct(c['forma'] / n)])
escribe('rq2_table1_descriptives.csv',
        ['Language', 'Grade', 'Children', 'Responses', 'Paradigmatic', 'Syntagmatic', 'No meaning relation',
         'Paradigmatic among related', 'Any form relation'], filas)

nom = {'A1': 'A1 No meaning relation', 'A2': 'A2 Paradigmatic (among related)', 'A3': 'A3 Any form relation'}
obsv = {}
for r in mar:
    if r['tipo'] == 'observada' and r['curso'] == 'todos':
        obsv[(r['resultado'], r['lengua'])] = float(r['p'])
filas = []
for a in ('A1', 'A2', 'A3'):
    filas.append([nom[a], N[f'{a}_n'], f"{pct(obsv[(a, 'en')])} / {pct(obsv[(a, 'es')])}",
                  f"{f2(N[a + '_lengua'])} {ci(N[a + '_lengua_inf'], N[a + '_lengua_sup'])}",
                  f"{pfmt(N[a + '_lrt_lengua_p'])} (Holm {pfmt(N[a + '_lrt_lengua_holm']).replace('p ', '')})",
                  f"{f2(N[a + '_curso_es'])} {ci(N[a + '_curso_es_inf'], N[a + '_curso_es_sup'])}",
                  f"{f2(N[a + '_curso_en'])} {ci(N[a + '_curso_en_inf'], N[a + '_curso_en_sup'])}",
                  f"{f2(N[a + '_inter'])} {ci(N[a + '_inter_inf'], N[a + '_inter_sup'])}; {pfmt(N[a + '_lrt_inter_p'])}",
                  f"{pct(N[a + '_marginal_modelo_en_todos'])} / {pct(N[a + '_marginal_modelo_es_todos'])}"])
escribe('rq2_table2_models.csv',
        ['Outcome', 'n', 'Observed EN / ES', 'Language OR (EN vs ES, grade 5)', 'LRT language',
         'Grade OR, Spanish', 'Grade OR, English', 'Language × grade OR; LRT', 'Model marginal EN / ES'], filas)

SN = {'S1': 'S1 Only pairs on which the three LLMs agreed', 'S2': 'S2 LLM majority instead of human decision',
      'S3': 'S3 First responses only', 'S4': 'S4 Without repetitions and [NAME]',
      'S5': 'S5 Excluded responses included', 'S6': 'S6 Random effect of trial (child × cue)',
      'S7': 'S7 Without the generic-response rule',
      'S9': 'S9 Good-equivalence pairs only (77 of 95; post hoc)'}
filas = [['Main analysis', *[f"{f2(N[a + '_lengua'])} {ci(N[a + '_lengua_inf'], N[a + '_lengua_sup'])}" for a in ('A1', 'A2', 'A3')]]]
for s, txt in SN.items():
    fila = [txt]
    for a in ('A1', 'A2', 'A3'):
        k = f'{s}_{a}_lengua'
        fila.append(f"{f2(N[k])} {ci(N[k + '_inf'], N[k + '_sup'])}" if k in N else '—')
    filas.append(fila)
escribe('rq2_tableS1_sensitivity.csv', ['Specification', 'A1 No meaning relation', 'A2 Paradigmatic', 'A3 Form'], filas)

EN = {'E1': 'E1 Language × English response rate of the concept (z)', 'E2': 'E2 Language × polysemous English cue',
      'E3': 'E3 Form subtypes', 'E4': 'E4 Grade as a factor (4th = reference), no meaning relation'}
TN = {'lenguaen': 'Language (EN vs ES)', 'tasa_en_z': 'Response rate (z)', 'lenguaen:tasa_en_z': 'Language × response rate',
      'polisemia_en': 'Polysemous', 'lenguaen:polisemia_en': 'Language × polysemous', 'curso_c': 'Grade',
      'lenguaen:curso_c': 'Language × grade', 'curso_f5': '5th vs 4th', 'curso_f6': '6th vs 4th'}
filas = []
for r in exp_:
    e = r['analisis'][:2]
    sub = {'A1': 'No meaning relation', 'A2': 'Paradigmatic', 'A3b': 'Phonological-orthographic form',
           'A3c': 'Morphological form'}.get(r['resultado'], r['resultado'])
    if e == 'E4':
        sub = 'Spanish' if r['analisis'].endswith('es') else 'English'
    filas.append([EN[e], sub, TN.get(r['termino'], r['termino']), f"{f2(r['or'])} {ci(r['ic_inf'], r['ic_sup'])}", pfmt(r['p_wald'])])
escribe('rq2_tableS2_exploratory.csv', ['Analysis', 'Outcome / subset', 'Term', 'OR [95% CI]', 'p (Wald)'], filas)

# Fuente de la etiqueta final de cada par (columna `fuente`; D-053)
q2 = leer(ROOT / 'data' / 'processed' / 'q2_codificacion.csv')
fu = lambda r: r['fuente'].split('+')[0]
N['n_unan_patron'] = sum(r['unanime_llm'] == '1' and fu(r) == 'patron_validacion' for r in q2)
N['n_nounan_patron'] = sum(r['unanime_llm'] == '0' and fu(r) == 'patron_validacion' for r in q2)
N['n_nounan_solo_regla'] = sum(r['unanime_llm'] == '0' and r['fuente'] == 'regla_genericas' for r in q2)
assert N['n_pares_unanimes'] == sum(r['unanime_llm'] == '1' for r in q2)
filas = [['Unique cue–response pairs', N['n_pares'], ''],
         ['Unanimous on all main dimensions (three LLMs)', N['n_pares_unanimes'], pct(N['n_pares_unanimes'] / N['n_pares'])],
         ['Unanimous pairs in the validation sample (final label = human standard)', N['n_unan_patron'], ''],
         ['Non-unanimous pairs', N['n_pares'] - N['n_pares_unanimes'], ''],
         ['Non-unanimous pairs in the validation sample (final label = human standard)', N['n_nounan_patron'], ''],
         ['Non-unanimous pairs reviewed by two coders (choice among anonymised LLM labels or own code)', N['n_pares_revision'], ''],
         ['Non-unanimous pairs decided by the generic-response rule alone', N['n_nounan_solo_regla'], ''],
         ['Agreement between reviewers on shared disagreements, meaning level 1', N['n_solape_n1'], f"{pct(N['acuerdo_solape_n1'])}; κ = {N['kappa_solape_n1']:.2f}"],
         [f"Blind human validation sample: agreement between coders, meaning level 1", N['n_validacion'], f"{pct(N['acuerdo_ciego_n1'])}; κ = {N['kappa_ciego_n1']:.2f}"],
         ['Blind human validation sample: agreement between coders, form', N['n_validacion'], f"{pct(N['acuerdo_ciego_forma'])}; κ = {N['kappa_ciego_forma']:.2f}"],
         ['Accuracy of the LLM meaning label (level 1) against the human standard, three LLMs agree on it', N['n_val_3de3'], pct(N['acierto_3de3'])],
         ['Accuracy of the LLM meaning label (level 1) against the human standard, two of three agree', N['n_val_2de3'], pct(N['acierto_2de3'])],
         ['Generic responses coded by rule (e.g., *decide → something*)', N['n_pares_genericos'], '']]
escribe('rq2_tableS3_coding.csv', ['Step', 'Pairs', 'Result'], filas)

# ---------- figura 2: OR de lengua en el análisis principal y las sensibilidades ----------
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
fig, axs = plt.subplots(1, 3, figsize=(10, 3.8), sharey=True)
specs = ['Main'] + list(SN)
for ax, a, tit in zip(axs, ('A1', 'A2', 'A3'), ('A1 No meaning relation', 'A2 Paradigmatic (among related)', 'A3 Any form relation')):
    for i, s in enumerate(specs):
        k = f'{a}_lengua' if s == 'Main' else f'{s}_{a}_lengua'
        if k not in N:
            continue
        col = '#1C5CAB' if s == 'Main' else '#7F7F7F'
        ax.plot([N[k + '_inf'], N[k + '_sup']], [i, i], color=col, lw=1.6)
        ax.plot(N[k], i, 'o', color=col, ms=5 if s == 'Main' else 4)
    ax.axvline(1, color='black', lw=0.8, ls='--')
    ax.set_xscale('log'); ax.set_title(tit, fontsize=10)
    tk = [t for t in (0.25, 0.5, 1, 2, 4, 8) if ax.get_xlim()[0] <= t <= ax.get_xlim()[1]]
    ax.xaxis.set_major_locator(matplotlib.ticker.FixedLocator(tk))
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:g}'))
    ax.tick_params(axis='x', labelsize=8)
    ax.set_xlabel('OR, English vs Spanish (log scale)', fontsize=9)
    ax.grid(axis='x', color='#DDDDDD', lw=0.5)
axs[0].set_yticks(range(len(specs))); axs[0].set_yticklabels(specs, fontsize=9); axs[0].invert_yaxis()
fig.tight_layout()
fig.savefig(ROOT / 'results' / 'figures' / 'fig2_rq2_language.png', dpi=300)
print('rq2_numeros.json:', len(N), 'claves; tablas y figura escritas')
