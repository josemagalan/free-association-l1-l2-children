"""fig1_diseno_v2 · Figura 1 del artículo, versión con iconos: diseño de la tarea (A), ancla adulta de
RQ3 (B) y comparación de estructuras conceptuales de RQ4 (C).

Esquema, sin resultados. Las cifras (niños por curso y grupo, pares por lista, adultos por estímulo,
niños que respondieron al concepto de ejemplo) y las respuestas de ejemplo (las más frecuentes de un
mismo concepto en cada lengua) se leen de data/processed y results/paper. Las matrices del panel C son
ilustrativas (no son datos) y la figura lo dice.
Legible en escala de grises: la lengua siempre va escrita, y los encabezados de lengua usan tonos
oscuros de luminosidad distinta. Texto mínimo 7 pt a tamaño final (180 mm).
Uso (desde la raíz): python analysis/manuscrito/fig1_diseno_v2.py → results/figures/fig1_design_v2.{png,pdf}
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
F = ROOT / "results/figures"
F.mkdir(parents=True, exist_ok=True)

# ---------- cifras del pipeline ----------
r1 = json.load(open(ROOT / "results/paper/rq1_numeros.json", encoding="utf-8"))
r3 = json.load(open(ROOT / "results/paper/rq3_numeros.json", encoding="utf-8"))
r4 = json.load(open(ROOT / "results/paper/rq4_numeros.json", encoding="utf-8"))
items = pd.read_csv(ROOT / "data/processed/items.csv")
resp = pd.read_csv(ROOT / "data/processed/responses_long.csv", keep_default_na=False)
kids = resp.drop_duplicates("child_id")
assert kids.shape[0] == r1["n_children"]
n_grupo = kids.groupby(["grade", "group"]).size()
lg = resp.drop_duplicates(["group", "list", "lang"]).set_index(["group", "list"]).lang.to_dict()
grupos = sorted(kids.group.unique())
assert len(grupos) == 2 and all(lg[(g, 1)] != lg[(g, 2)] for g in grupos)
n_lista = items.groupby("list").size().to_dict()
EJ = "L2_05"                                   # teach / enseñar, el ejemplo del texto
ej = items.set_index("concept_id").loc[EJ]
vacia = resp.is_missing.astype(str).isin(["True", "1"])


def resp_ej(lang, k):
    s = resp[(resp.concept_id == EJ) & (resp.lang == lang) & ~vacia]
    return list(s.response.str.lower().value_counts().index[:k]), s.child_id.nunique()


top_en, nk_en = resp_ej("en", 3)
top_es, nk_es = resp_ej("es", 3)
med_en, med_es = int(r3["part_estimulo_en"]), int(r3["part_estimulo_es"])

# ---------- estilo ----------
fams = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Liberation Sans" if "Liberation Sans" in fams else "DejaVu Sans"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e4df"
EN, ES = "#2a78d6", "#eb6834"                   # inglés / español (como en el resto de figuras)
EN_D, ES_D = "#184f95", "#b5451b"               # tonos oscuros para encabezados (L* 34 y 45: distintos en gris)
EN_T, ES_T, GR_T = "#dbe8f9", "#fbe1d6", "#f2f1ee"
plt.rcParams.update({"font.family": FONT, "font.size": 8.5, "text.color": INK, "savefig.dpi": 300,
                     "pdf.fonttype": 42})
MM = 1 / 25.4
FS, FS_S, FS_XS = 8.5, 7.5, 7
W_FIG, H_FIG = 180, 150
fig = plt.figure(figsize=(W_FIG * MM, H_FIG * MM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG); ax.set_ylim(0, H_FIG); ax.axis("off"); ax.set_aspect("equal")
NOMBRE = {"en": "English", "es": "Spanish"}


def caja(x, y, w, h, fc, ec=MUTED, lw=0.7, r=1.2, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw,
                                zorder=z))


def flecha(x0, y0, x1, y1, color=INK2, lw=0.9, ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=7, color=color, lw=lw,
                                 linestyle=ls, shrinkA=0, shrinkB=0, zorder=3))


def t(x, y, s, size=FS, **kw):
    kw.setdefault("zorder", 4)
    ax.text(x, y, s, fontsize=size, **kw)


def persona(x, y, s, color):
    """Icono de niño: cabeza y hombros (como en fig0_overview)."""
    ax.add_patch(Circle((x, y + 1.55 * s), 0.62 * s, fc=color, ec="none", zorder=3))
    ax.add_patch(Wedge((x, y), 1.05 * s, 0, 180, fc=color, ec="none", zorder=3))


def tarjeta(x, y, w, lang, cue, resps, nota=None):
    """Tarjeta de estímulo: banda con la lengua, estímulo y respuestas (como en fig0_overview)."""
    col, dark, tint = (EN, EN_D, EN_T) if lang == "en" else (ES, ES_D, ES_T)
    h = 25
    caja(x, y, w, h, "white", ec=col, lw=1.0)
    ax.add_patch(FancyBboxPatch((x, y + h - 5), w, 5, boxstyle="round,pad=0,rounding_size=1.2", fc=dark,
                                ec=dark, lw=0.6, zorder=2))
    ax.add_patch(Rectangle((x, y + h - 5), w, 2, fc=dark, ec=dark, lw=0.6, zorder=2))
    t(x + w / 2, y + h - 2.5, f"{NOMBRE[lang]} ({'L2' if lang == 'en' else 'L1'})", FS_S, ha="center",
      va="center", color="white", fontweight="bold")
    t(x + w / 2, y + 15, cue, 10, ha="center", va="center", fontweight="bold", style="italic", color=dark)
    flecha(x + w / 2, y + 12.3, x + w / 2, y + 9.4, color=dark)
    cw = (w - 3 - 2 * (len(resps) - 1)) / len(resps)
    for m, rr in enumerate(resps):
        cx = x + 1.5 + m * (cw + 2)
        caja(cx, y + 2.5, cw, 5.6, tint, ec=tint, r=0.8)
        t(cx + cw / 2, y + 5.3, rr, FS_S, ha="center", va="center", style="italic")
    if nota:
        t(x + w / 2, y - 2.6, nota, FS_XS, ha="center", va="center", color=INK2)


def red(cx, cy, r, color, hl=None, etiquetas=None, seed=3):
    """Glifo de red de asociaciones: nodos y aristas; hl = par de nodos resaltado (índices)."""
    rng = np.random.default_rng(seed)
    n = 9
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False) + rng.uniform(-0.25, 0.25, n)
    rad = r * rng.uniform(0.45, 1.0, n)
    xy = np.c_[cx + rad * np.cos(ang), cy + rad * np.sin(ang) * 0.8]
    xy[0] = (cx - 0.15 * r, cy + 0.05 * r)
    E = [(0, i) for i in (1, 2, 4, 6, 7)] + [(1, 2), (2, 3), (4, 5), (6, 7), (7, 8), (3, 4), (5, 6), (8, 1)]
    for a, b in E:
        on = hl is not None and {a, b} == set(hl)
        ax.plot(*zip(xy[a], xy[b]), color=color if on else MUTED, lw=1.5 if on else 0.5, zorder=2,
                alpha=1 if on else 0.8)
    for i, (x, y) in enumerate(xy):
        on = hl is not None and i in hl
        ax.add_patch(Circle((x, y), 0.95 if on else 0.6, fc=color if on else "white", ec=color if on else MUTED,
                            lw=0.7, zorder=3))
    if etiquetas:
        for i, (lab, dx, dy, ha) in etiquetas.items():
            t(xy[i][0] + dx, xy[i][1] + dy, lab, FS_XS, ha=ha, va="center", style="italic",
              fontweight="bold")
    return xy


# ======================= A. Tarea =======================
YA = 104
t(1, 147, "A", 11, fontweight="bold", va="center")
t(7, 147, "Task design", 9.5, fontweight="bold", va="center")

# Aulas con iconos
t(4, 140.5, "Three classes, one per grade", FS, va="center", color=INK2)
tonos = ["#a9a7a1", "#77756f", "#3d3c39"]
for i, g in enumerate(sorted(kids.grade.unique())):
    x = 10 + i * 18
    for k, dx in enumerate((-3.6, 0, 3.6)):
        persona(x + dx, 129.5 + (0.8 if k == 1 else 0), 1.55 if k == 1 else 1.35, tonos[i])
    t(x, 123.5, f"Grade {g}", FS, ha="center", va="center", fontweight="bold")
    t(x, 119.3, f"n = {int(n_grupo.loc[g].sum())}", FS_S, ha="center", va="center", color=INK2)
t(4, 112.5, f"{r1['n_children']} Spanish-speaking children\nlearning English at school", FS_S, va="center",
  color=INK2, linespacing=1.25)

# Grupos contrabalanceados
X2 = 60
t(X2, 140.5, "Two counterbalanced groups per class", FS, va="center", color=INK2)
for j, gname in enumerate(grupos):
    y = 129 - j * 13
    n = int(sum(n_grupo.loc[(slice(None), gname)]))
    t(X2, y + 2.4, f"Group {j + 1}", FS, va="center", fontweight="bold")
    t(X2, y - 2.0, f"n = {n}", FS_S, va="center", color=INK2)
    for k, lst in enumerate((1, 2)):
        lang = lg[(gname, lst)]
        x = X2 + 15 + k * 22.5
        caja(x, y - 4.2, 21, 10, EN_T if lang == "en" else ES_T, ec=EN if lang == "en" else ES, lw=0.9)
        t(x + 10.5, y + 2.4, f"List {lst}: {NOMBRE[lang]}", FS_S, ha="center", va="center", fontweight="bold")
        t(x + 10.5, y - 1.6, f"{n_lista[lst]} cues", FS_S, ha="center", va="center")
t(X2, 106.5, "Each concept was answered in each\nlanguage by different children.", FS_S, va="center",
  color=INK2, linespacing=1.25)

# Tarjetas del ejemplo (lista 2)
X3 = 124
t(X3, 140.5, "Same concept (list 2), both languages", FS, va="center", color=INK2)
g_en = 1 + grupos.index([g for g in grupos if lg[(g, 2)] == "en"][0])
g_es = 1 + grupos.index([g for g in grupos if lg[(g, 2)] == "es"][0])
tarjeta(X3, 110, 26, "es", ej.cue_es.lower(), top_es[:2], nota=f"Group {g_es}")
tarjeta(X3 + 28.5, 110, 26, "en", ej.cue_en.lower(), top_en[:2], nota=f"Group {g_en}")
t(X3 + 27.25, 102.6, "Up to two written associations per cue;\nthe most frequent ones are shown.", 6.8,
  ha="center", va="center", color=MUTED, linespacing=1.15)

ax.plot([2, 178], [99.3, 99.3], color=GRID, lw=0.8)

# ======================= B. Ancla adulta (RQ3) =======================
XB, WB = 2, 86
t(XB - 1, 96, "B", 11, fontweight="bold", va="center")
t(XB + 5, 96, "RQ3: the held-out adult anchor", 9.5, fontweight="bold", va="center")

# SWOW → redes reconstruidas
caja(XB, 75, 27, 16, GR_T)
for k, dx in enumerate((-5, 0, 5)):
    persona(XB + 13.5 + dx, 85.5, 1.3, MUTED)
t(XB + 13.5, 80.4, "SWOW adults", FS_S, ha="center", va="center", fontweight="bold")
t(XB + 13.5, 77.3, "English, Rioplatense Sp.", 6.8, ha="center", va="center", color=INK2)
flecha(XB + 27.5, 83, XB + 35.5, 83)
t(XB + 31.5, 84.5, "80%", FS_XS, ha="center", va="bottom", color=INK2)
caja(XB + 36, 70.5, WB - 36, 20.5, "white", ec=INK2)
t(XB + 36 + (WB - 36) / 2, 88.2, "Reference networks rebuilt", FS_S, ha="center", va="center", fontweight="bold")
red(XB + 48, 78.5, 6.0, EN, hl=(0, 2), etiquetas={0: ("teach", -2.0, 0, "right"),
                                                   2: ("school", 2.0, 0.4, "left")}, seed=4)
red(XB + 74, 78.5, 6.0, ES, hl=(0, 2), etiquetas={0: ("enseñar", -2.0, 0, "right"),
                                                   2: ("escuela", 2.0, 0.4, "left")}, seed=7)
t(XB + 48, 71.8, "English", FS_XS, ha="center", va="center", color=EN_D, fontweight="bold")
t(XB + 74, 71.8, "Spanish", FS_XS, ha="center", va="center", color=ES_D, fontweight="bold")
t(XB + 13.5, 72.6, "20% held out as anchor", FS_XS, ha="center", va="center", color=INK2)

t(XB, 66, f"Closeness of a response to its cue, in its own network and, translated,\n"
  f"in the other one: {ej.cue_en.lower()} → school vs. {ej.cue_es.lower()} → escuela.", FS_XS, va="center",
  color=INK2, linespacing=1.25)
t(XB, 59.8, "Cross-network difference = logit(other) − logit(own)", FS_S, va="center")

for j, (quien, sub, ecuacion, icono) in enumerate((
        ("Children", f"this study (n = {r1['n_children']})", "M + 2C", tonos[2]),
        ("Held-out adults", f"median {med_en} English and {med_es}\nSpanish adults per cue", "2C + B", MUTED))):
    y = 49 - j * 13.5
    caja(XB, y - 5.5, WB, 11.5, GR_T if j else "white", ec=MUTED)
    for dx in (-2.2, 2.2):
        persona(XB + 6 + dx, y - 1.6, 1.15, icono)
    t(XB + 12, y + 2.3, quien, FS, va="center", fontweight="bold")
    t(XB + 12, y - 2.4, sub, FS_XS, va="center", color=INK2, linespacing=1.1)
    t(XB + 53, y + 2.3, "Language effect (EN − ES)", FS_XS, va="center", color=INK2)
    t(XB + 53, y - 2.3, ecuacion, 10, va="center", fontweight="bold", style="italic")
caja(XB, 13, WB, 10.5, "white", ec=INK, lw=1.1)
t(XB + 3, 20.2, "Children − adults", FS, va="center", fontweight="bold")
t(XB + 3, 15.8, "child–adult difference in cross-network asymmetry", FS_XS, va="center", color=INK2)
t(XB + 70, 18.2, "M − B", 10, va="center", fontweight="bold", style="italic")
t(XB, 3.2, "M: extra closeness of children's English responses to Spanish adult associations.\n"
  "C: calibration difference between networks. B: other child–adult differences.", 6.6, va="bottom",
  color=INK2, linespacing=1.25)

ax.plot([91, 91], [3, 98], color=GRID, lw=0.8)

# ======================= C. Estructura conceptual (RQ4) =======================
XC, WC = 94, 84
t(XC - 1, 96, "C", 11, fontweight="bold", va="center")
t(XC + 5, 96, "RQ4: concept structure in each language", 9.5, fontweight="bold", va="center")

# 1. Respuestas agrupadas → perfil del concepto en un espacio de palabras
t(XC, 89, "1  Pool each concept's responses across children", FS_S, va="center", fontweight="bold")
rng = np.random.default_rng(11)
for j, (lang, cue, top, nk) in enumerate((("es", ej.cue_es.lower(), top_es, nk_es),
                                          ("en", ej.cue_en.lower(), top_en, nk_en))):
    y = 81 - j * 11
    col, dark, tint = (EN, EN_D, EN_T) if lang == "en" else (ES, ES_D, ES_T)
    t(XC, y + 1.6, cue, FS, va="center", style="italic", fontweight="bold", color=dark)
    t(XC, y - 2.0, f"{nk} children", FS_XS, va="center", color=INK2)
    for m, w in enumerate(top):
        cx = XC + 16 + m * 13.5
        caja(cx, y - 2.6, 12.5, 5.2, tint, ec=tint, r=0.8)
        t(cx + 6.25, y - 0.05, w, FS_XS, ha="center", va="center", style="italic")
    flecha(XC + 57, y, XC + 63, y)
    # glifo de espacio de palabras: puntos de las respuestas y su media
    ox, oy = XC + 72, y
    ax.add_patch(Rectangle((ox - 7, oy - 4.3), 14, 8.6, fc="white", ec=GRID, lw=0.6, zorder=2))
    pts = rng.normal(0, 1, (7, 2)) * [2.2, 1.2] + [0.5, 0.2]
    ax.scatter(ox + pts[:, 0], oy + pts[:, 1], s=9, color=col, alpha=0.65, lw=0, zorder=3)
    ax.scatter(ox + pts[:, 0].mean(), oy + pts[:, 1].mean(), s=30, marker="*", color=dark, lw=0, zorder=4)
t(XC + 72, 61.6, "mean response vector\n(word-embedding space)", FS_XS, ha="center", va="center", color=INK2,
  linespacing=1.1)

# 2. Matrices concepto × concepto (ilustrativas)
t(XC, 56.5, "2  Concept × concept similarity, separately per language", FS_S, va="center", fontweight="bold")
conc = ["teach", "hate", "shy", "steel", "clay"]
base = np.array([[1, .3, .35, .2, .25], [.3, 1, .75, .15, .2], [.35, .75, 1, .1, .15],
                 [.2, .15, .1, 1, .8], [.25, .2, .15, .8, 1]])
pert = np.array([[0, .1, -.1, .05, 0], [.1, 0, -.1, .1, 0], [-.1, -.1, 0, .05, .1],
                 [.05, .1, .05, 0, -.15], [0, 0, .1, -.15, 0]])
cell = 4.2
for k, (lang, M) in enumerate((("es", base), ("en", np.clip(base + pert, 0, 1)))):
    col, dark = (EN, EN_D) if lang == "en" else (ES, ES_D)
    x0, y0 = XC + 14 + k * 36, 25
    for i in range(5):
        for j2 in range(5):
            v = M[i, j2]
            fc = matplotlib.colors.to_rgba(col, 0.12 + 0.85 * v) if i != j2 else "white"  # D-055: blank diagonal, as in Fig. 5
            ax.add_patch(Rectangle((x0 + j2 * cell, y0 + (4 - i) * cell), cell, cell, fc=fc, ec="white",
                                   lw=0.6, zorder=2))
    t(x0 + 2.5 * cell, y0 + 5 * cell + 2.2, NOMBRE[lang], FS_S, ha="center", va="center", fontweight="bold",
      color=dark)
    if k == 0:
        for i, c in enumerate(conc):
            t(x0 - 1.2, y0 + (4 - i) * cell + cell / 2, c, 6.8, ha="right", va="center", style="italic")
    # fila resaltada (alineación de un concepto)
    ax.add_patch(Rectangle((x0, y0 + 3 * cell), 5 * cell, cell, fc="none", ec=INK, lw=1.0, zorder=3))
t(XC + 14 + 18 + 5 * cell / 2 + 2.0, 25 + 2.5 * cell, "ρ", 12, ha="center", va="center", style="italic")
t(XC + 42, 20.5, "illustrative matrices, not data", FS_XS, ha="center", va="center", color=MUTED,
  style="italic")

# 3. RSA y alineación
t(XC, 14.2, "3  Compare the two structures", FS_S, va="center", fontweight="bold")
t(XC, 9.4, f"RSA: correlation between the two matrices ({r4['n_concepts']} concepts).", FS_XS, va="center")
t(XC, 5.4, "Alignment of a concept: correlation between its two rows (box).", FS_XS, va="center")

for ext in ("png", "pdf"):
    fig.savefig(F / f"fig1_design_v2.{ext}")
print("→ results/figures/fig1_design_v2.{png,pdf}")
print("ejemplo:", top_es, nk_es, top_en, nk_en)
