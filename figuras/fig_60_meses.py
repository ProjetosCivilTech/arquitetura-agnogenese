#!/usr/bin/env python3
"""Figura dos 60 meses: % de valência Contrária por tópico, jan/2014–dez/2018 (site do Manchetômetro; 5 veículos; 6 tipos de peça).

Usa só o CSV publicado dos dados extraídos (lemep_manchetometro_2014_2018_largo.csv). A faixa cinza marca a janela do corpus
Lava Jato (set/2015–abr/2018); as linhas verticais são referências cronológicas (não causas): 1 – 17/03/2014 (1ª fase da Lava Jato),
2 – 26/10/2014 (2º turno), 3 – 12/05/2016 (afastamento de Dilma), 4 – 12/07/2017 (sentença de Moro), 5 – 07/04/2018 (prisão de Lula).

Uso: python figuras/fig_60_meses.py [--largo CSV] [--saida PASTA]
Saída (padrão: resultados/figuras/): Figura_pct_contraria_Manchetometro_2014_2018.png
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


def cnt(t):
    return {s: np.array([G2[(t, m)][s] for m in M], float) for s in 'CFNA'}


def pct(t, s='C'):
    c = cnt(t)
    tot = sum(c[k] for k in 'CFNA')
    return 100 * c[s] / tot


SURF = '#fcfcfb'; INK = '#0b0b0b'; INK2 = '#52514e'; MUTED = '#898781'; GRID = '#e1e0d9'; BASEC = '#c3c2b7'; ACC = '#2a78d6'  # noqa: E702
BAND = '#eceae4'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': BASEC, 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2})
fig, ax = plt.subplots(figsize=(7.0, 4.6), dpi=300, facecolor=SURF)
ax.set_facecolor(SURF)
x = np.arange(60)
i0, i1 = M.index('2015-09'), M.index('2018-04')
ax.axvspan(i0 - 0.5, i1 + 0.5, color=BAND, lw=0, zorder=0)
spec = [('Governo Federal', '#8f8d87', (0, (6, 2, 1.5, 2)), 1.7, 3),
        ('Lula', '#5d5c58', (0, (5, 2.2)), 1.7, 4),
        ('PT', '#1f1f1d', '-', 1.9, 5),
        ('Judiciário Federal', ACC, '-', 2.3, 6)]
vals = {}
for t, col, ls, lw, z in spec:
    y = pct(t)
    vals[t] = y
    ax.plot(x, y, color=col, ls=ls, lw=lw, zorder=z, solid_capstyle='round', label=t)
ax.set_ylim(0, 100)
ax.set_xlim(-0.8, 59.8)
ticks = [M.index(f'{y}-{m:02d}') for y in range(2014, 2019) for m in (1, 7)]
lab = []
for k in ticks:
    yy, mm = M[k].split('-')
    lab.append(('jan' if mm == '01' else 'jul') + ('\n' + yy if mm == '01' else ''))
ax.set_xticks(ticks)
ax.set_xticklabels(lab, fontsize=8)
ax.set_xticks([i for i in range(60) if i % 3 == 0], minor=True)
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
# rótulos das faixas
ax.text((i0 + i1) / 2, 98.2, 'janela do corpus Lava Jato (set/2015–abr/2018)', ha='center', va='top', fontsize=7.8, color=INK2)
ax.text(i0 / 2 - 0.5, 98.2, 'pré-janela\n(só o site)', ha='center', va='top', fontsize=7.8, color=INK2, linespacing=1.15)
ax.text((i1 + 60) / 2 + 0.3, 98.2, 'pós-\njanela', ha='center', va='top', fontsize=7.8, color=INK2, linespacing=1.1)
# eventos (referências cronológicas)
ev = [(M.index('2014-03') + 16 / 31, '1'), (M.index('2014-10') + 25 / 31, '2'), (M.index('2016-05') + 11 / 31, '3'),
      (M.index('2017-07') + 11 / 31, '4'), (M.index('2018-04') + 6 / 30, '5')]
for xe, n in ev:
    ax.axvline(xe, ymin=0.045, ymax=0.88, color=MUTED, lw=0.7, ls=(0, (2, 2.5)), zorder=1)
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
    ax.annotate(names[t], xy=(59.3, ends[t]), xytext=(61.3, p), textcoords='data', fontsize=7.8, color=INK2, va='center', ha='left',
                annotation_clip=False,
                arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.6, shrinkA=0, shrinkB=1.5, relpos=(0, 0.5)))
h, l = ax.get_legend_handles_labels()
rank = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']
ax.legend([h[l.index(n)] for n in rank], rank, loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=4, frameon=False, fontsize=8,
          labelcolor=INK2, handlelength=3.0, columnspacing=1.8)
fig.text(0.012, 0.012, 'Linhas verticais (referências cronológicas, não causas): 1 – 17/03/2014, 1ª fase da Lava Jato; 2 – 26/10/2014, 2º turno;\n'
         '3 – 12/05/2016, afastamento de Dilma; 4 – 12/07/2017, sentença de Moro; 5 – 07/04/2018, prisão de Lula.\n'
         'Faixa cinza: período coberto pelo corpus Lava Jato.',
         fontsize=6.6, color=MUTED, ha='left', va='bottom', linespacing=1.3)
fig.subplots_adjust(left=0.087, right=0.895, top=0.975, bottom=0.285)
pasta = Path(args.saida)
pasta.mkdir(parents=True, exist_ok=True)
destino = pasta / 'Figura_pct_contraria_Manchetometro_2014_2018.png'
fig.savefig(destino, dpi=300, facecolor=SURF)
print('gravado:', destino)
for t in ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']:
    print(t, 'mín %.0f máx %.0f último %.1f' % (vals[t].min(), vals[t].max(), vals[t][-1]))
