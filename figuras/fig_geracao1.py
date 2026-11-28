#!/usr/bin/env python3
"""Figura da geração 1: % de valência Contrária por tópico, jan/2014–jun/2015 (gráficos do site com 4 tipos de peça).

Versão anterior à figura da pré-janela (fig_prejanela.py), que usa os gráficos da geração 2 (6 tipos de peça, até ago/2015); fica
no repositório para registrar a leitura original. Usa só o CSV da geração 1 (lemep_manchetometro_jan2014_jun2015_largo.csv).

Uso: python figuras/fig_geracao1.py [--largo CSV] [--saida PASTA]
Saída (padrão: resultados/figuras/): Figura_pct_contraria_Manchetometro_jan2014_jun2015.png
"""
import argparse
import csv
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
ap.add_argument('--largo', default=None, help='CSV largo da geração 1 (padrão: resultados/site_manchetometro/geracao1_jan2014_jun2015/ ou tests/referencia/)')
ap.add_argument('--saida', default=str(config.RESULTADOS / 'figuras'))
args = ap.parse_args()
caminho = Path(args.largo) if args.largo else paths.caminho_largo(paths.LARGO_G1, paths.SAIDA_G1)
with open(caminho, newline='', encoding='utf-8-sig') as f:
    W = list(csv.DictReader(f, delimiter=';'))


def ser(t, key):
    return np.array([int(w[key]) for w in W if w['topico'] == t], float)


def pct_c(t):
    return 100 * ser(t, 'contraria') / ser(t, 'total')


def tot_c(t):
    return 100 * ser(t, 'contraria').sum() / ser(t, 'total').sum()


def fmt(x):
    return ('%.1f' % x).replace('.', ',')


SURF = '#fcfcfb'; INK = '#0b0b0b'; INK2 = '#52514e'; MUTED = '#898781'; GRID = '#e1e0d9'; BASE = '#c3c2b7'; ACC = '#2a78d6'  # noqa: E702
months = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez', 'jan', 'fev', 'mar', 'abr', 'mai', 'jun']
xt = [(m + '\n2014' if i == 0 else (m + '\n2015' if i == 12 else m)) for i, m in enumerate(months)]
x = np.arange(18)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8.5, 'axes.edgecolor': BASE, 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2})
fig, ax = plt.subplots(figsize=(7.2, 4.1), dpi=300, facecolor=SURF)
ax.set_facecolor(SURF)
spec = [('Política', 'Política (tópico geral; referência)', '#b5b3ad', ':', 1.4, None, 3),
        ('Governo Federal', 'Governo Federal', '#9a9893', '-', 1.6, '^', 4),
        ('Lula', 'Lula', '#6b6a66', '-', 1.6, 's', 4),
        ('PT', 'PT', '#2b2b29', '-', 1.8, 'o', 4),
        ('Judiciário Federal', 'Judiciário Federal', ACC, '-', 2.4, 'D', 5)]
for t, lab, col, ls, lw, mk, z in spec:
    y = pct_c(t)
    ax.plot(x, y, color=col, ls=ls, lw=lw, marker=mk, ms=4.2 if mk else 0, mfc=col, mec=SURF, mew=0.8, zorder=z,
            label=f'{lab} ({fmt(tot_c(t))}% no período)')
ax.set_ylim(0, 100)
ax.set_xlim(-0.6, 17.6)
ax.set_xticks(x)
ax.set_xticklabels(xt, fontsize=7.5)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'{int(v)}%'))
ax.grid(axis='y', color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ['top', 'right', 'left']:
    ax.spines[s].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.tick_params(axis='x', length=2.5)
ax.set_ylabel('% de valências Contrárias no mês', fontsize=8.5)
# eventos
ev = [(2, 'Mar/14: 1ª fase\nda Lava Jato (17/03)'), (9.5, 'Out–nov/14: eleição (2º turno 26/10)\ne 7ª fase (14/11)'),
      (14, 'Mar/15: lista de Janot (06/03)\ne manifestações (15/03)')]
for xe, txt in ev:
    ax.axvline(xe, ymin=0, ymax=0.89, color=MUTED, lw=0.8, ls=(0, (2, 3)), zorder=1)
    ax.text(xe, 97.5, txt, ha='center', va='top', fontsize=6.6, color=INK2, linespacing=1.15)
h, l = ax.get_legend_handles_labels()
order = [l.index(next(s for s in l if s.startswith(n))) for n in ['PT', 'Lula', 'Governo Federal', 'Política', 'Judiciário']]
ax.legend([h[i] for i in order], [l[i] for i in order], loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False,
          fontsize=7.4, labelcolor=INK2, handlelength=2.6, columnspacing=1.6)
fig.text(0.012, 0.012, 'Fonte: LEMEP/IESP-UERJ, Manchetômetro (página de gráficos do site; leitura gráfica das contagens mensais).\n'
         'Cinco veículos (Estadão, Folha, Jornal Nacional, O Globo, Valor); tipos Artigo de Opinião, Chamada, Coluna e Editorial.',
         fontsize=6.2, color=MUTED, ha='left', va='bottom', linespacing=1.25)
fig.subplots_adjust(left=0.085, right=0.985, top=0.975, bottom=0.315)
pasta = Path(args.saida)
pasta.mkdir(parents=True, exist_ok=True)
destino = pasta / 'Figura_pct_contraria_Manchetometro_jan2014_jun2015.png'
fig.savefig(destino, dpi=300, facecolor=SURF)
print('gravado:', destino)
