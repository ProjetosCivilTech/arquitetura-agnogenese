#!/usr/bin/env python3
"""Figura da pré-janela: % de valência Contrária por tópico, jan/2014–ago/2015 (site do Manchetômetro; 5 veículos; 6 tipos de peça).

Usa só o CSV publicado dos dados extraídos (lemep_manchetometro_2014_2018_largo.csv); não precisa do corpus nem dos prints.
Faixa cinza: campanha eleitoral (jul–out/2014). Linhas verticais: 1 = 17/03/2014 (1ª fase da Lava Jato); 2 = 06/03/2015 (lista de Janot).

Uso: python figuras/fig_prejanela.py [--largo CSV] [--saida PASTA]
Saída (padrão: resultados/figuras/): Figura_pct_contraria_Manchetometro_prejanela.png
"""
import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'digitalizacao'))
import paths  # noqa: E402
import config  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('--largo', default=None, help='CSV largo dos dados extraídos (padrão: resultados/site_manchetometro/ ou tests/referencia/)')
ap.add_argument('--saida', default=str(config.RESULTADOS / 'figuras'))
args = ap.parse_args()
G2 = paths.geracao2_contagens(args.largo)
M = paths.MESES
NM = 20   # jan/2014 .. ago/2015


def cnt(t):
    return {s: np.array([G2[(t, m)][s] for m in M[:NM]], float) for s in 'CFNA'}


def pct(t, s='C'):
    c = cnt(t)
    tot = sum(c[k] for k in 'CFNA')
    return 100 * c[s] / tot


SURF = '#fcfcfb'; INK = '#0b0b0b'; INK2 = '#52514e'; MUTED = '#898781'; GRID = '#e1e0d9'; BASEC = '#c3c2b7'; ACC = '#2a78d6'; BAND = '#eceae4'  # noqa: E702
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': BASEC, 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2})
fig, ax = plt.subplots(figsize=(6.8, 4.5), dpi=300, facecolor=SURF)
ax.set_facecolor(SURF)
x = np.arange(NM)
ax.axvspan(5.5, 9.5, color=BAND, lw=0, zorder=0)
spec = [('Governo Federal', '#8f8d87', (0, (6, 2, 1.5, 2)), 1.7, 3, 's'),
        ('Lula', '#5d5c58', (0, (5, 2.2)), 1.7, 4, 'D'),
        ('PT', '#1f1f1d', '-', 1.9, 5, 'o'),
        ('Judiciário Federal', ACC, '-', 2.3, 6, '^')]
vals = {}
for t, col, ls, lw, z, mk in spec:
    y = pct(t)
    vals[t] = y
    ax.plot(x, y, color=col, ls=ls, lw=lw, zorder=z, solid_capstyle='round', label=t, marker=mk, ms=3.2, mfc=col, mec=SURF, mew=0.4)
ax.set_ylim(0, 100)
ax.set_xlim(-0.7, NM - 0.3)
ticks = [0, 3, 6, 9, 12, 15, 18]
labs = ['jan\n2014', 'abr', 'jul', 'out', 'jan\n2015', 'abr', 'jul']
ax.set_xticks(ticks)
ax.set_xticklabels(labs, fontsize=8)
ax.set_xticks(range(NM), minor=True)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'{int(v)}%'))
ax.set_yticks(range(0, 101, 20))
ax.grid(axis='y', color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ['top', 'right', 'left']:
    ax.spines[s].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.tick_params(axis='x', length=2.8)
ax.tick_params(axis='x', which='minor', length=1.6, color=BASEC)
ax.set_ylabel('% de valências Contrárias no mês', fontsize=9)
ax.text(7.5, 98.4, 'campanha eleitoral\n(jul–out/2014)', ha='center', va='top', fontsize=7.8, color=INK2, linespacing=1.15)
ev = [(2 + 16 / 31, '1'), (14 + 5 / 31, '2')]
for xe, n in ev:
    ax.axvline(xe, ymin=0.045, ymax=0.90, color=MUTED, lw=0.7, ls=(0, (2, 2.5)), zorder=1)
    ax.text(xe, 3.3, n, ha='center', va='center', fontsize=6.8, color=INK, zorder=7,
            bbox=dict(boxstyle='circle,pad=0.18', fc=SURF, ec=MUTED, lw=0.6))
# rótulos diretos no fim das séries, com pequeno conector e desvio vertical mínimo
names = {'PT': 'PT', 'Lula': 'Lula', 'Governo Federal': 'Governo', 'Judiciário Federal': 'Judiciário'}
ends = {t: float(vals[t][-1]) for t in names}
ordr = sorted(ends, key=lambda t: ends[t])
pos = [ends[t] for t in ordr]
SEP = 6.8
for _ in range(60):
    for k in range(len(pos) - 1):
        gap = pos[k + 1] - pos[k]
        if gap < SEP:
            d = (SEP - gap) / 2
            pos[k] -= d
            pos[k + 1] += d
for t, p in zip(ordr, pos):
    ax.annotate(names[t], xy=(NM - 1 + 0.15, ends[t]), xytext=(NM - 0.1, p), textcoords='data', fontsize=7.8, color=INK2, va='center',
                ha='left', annotation_clip=False,
                arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.6, shrinkA=0, shrinkB=1.5, relpos=(0, 0.5)))
h, l = ax.get_legend_handles_labels()
rank = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']
ax.legend([h[l.index(n)] for n in rank], rank, loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=4, frameon=False, fontsize=8,
          labelcolor=INK2, handlelength=3.0, columnspacing=1.6)
fig.text(0.012, 0.012, 'Linhas verticais (referências cronológicas, não causas): 1 – 17/03/2014, 1ª fase da Lava Jato;\n'
         '2 – 06/03/2015, lista de Janot (pedidos de inquérito ao STF). O corpus Lava Jato só tem peças\n'
         'dos veículos do painel a partir de 17/08/2015 (Valor, de 06/2016); sua janela de análise começa em set/2015.',
         fontsize=6.6, color=MUTED, ha='left', va='bottom', linespacing=1.3)
fig.subplots_adjust(left=0.095, right=0.875, top=0.975, bottom=0.29)
pasta = Path(args.saida)
pasta.mkdir(parents=True, exist_ok=True)
destino = pasta / 'Figura_pct_contraria_Manchetometro_prejanela.png'
fig.savefig(destino, dpi=300, facecolor=SURF)
print('gravado:', destino)
for t in ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']:
    print(t, 'mín %.0f máx %.0f último %.1f' % (vals[t].min(), vals[t].max(), vals[t][-1]))
