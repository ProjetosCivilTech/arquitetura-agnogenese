#!/usr/bin/env python3
"""Figura "Ciclo esparso -> denso -> esparso" (protestos de 2013), com a sigla MCIS
(Marcadores Computacionais de Inversão de Saliência).

Refaz a figura anterior (MCA) mantendo os mesmos índices, as três fases e o mesmo conteúdo, e corrigindo:
  - o contraste do amarelo-limão (paleta validada; rótulos em tinta escura, nunca na cor da série);
  - rótulos de valor (35, 100, 20) que ficavam sobre as linhas;
  - o eixo y, que mostrava -20 por causa das caixas das fases (agora abaixo do eixo).
Os índices são elaboração própria a partir das estatísticas descritivas e da análise qualitativa de
Spiro e Monroy-Hernández (2016); não são valores extraídos das tabelas originais.

Uso: python fig_ciclo_mcis.py [--fase3 agnogenese|saliencia] [--saida arquivo.png]
  --fase3 agnogenese  mantém o rótulo "Agnogênese cristalizada" (como na figura anterior)   [padrão]
  --fase3 saliencia   troca por "Inversão de saliência cristalizada" (coerente com a sigla MCIS)
"""
import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--fase3', choices=['agnogenese', 'saliencia'], default='agnogenese')
ap.add_argument('--saida', default='Figura_ciclo_esparso_denso_esparso_MCIS.png')
args = ap.parse_args()
ROTULO = 'Agnogênese cristalizada' if args.fase3 == 'agnogenese' else 'Inversão de saliência cristalizada'

# ---------------------------------------------------------------- dados (índices relativos, 0 a 100)
X = np.array([1, 2, 3])
SERIES = [  # nome, valores, cor (slots 1-3 da paleta validada), marcador, traço (identidade também em impressão P&B)
    ('Modularidade da rede (fragmentação)', [20, 30, 80], '#2a78d6', 'o', '-'),
    ('Participantes ativos (índice)', [100, 100, 35], '#eb6834', 's', (0, (5.5, 2.4))),
    ('Presença da pauta MPL (índice)', [90, 20, 5], '#1baf7a', '^', (0, (1.1, 2.0))),
]
FASES = ['Fase 1: Esparso Inicial\n(1–13/jun)\nRede coesa · #passelivre',
         'Fase 2: Denso (Pico)\n(14–19/jun)\nExplosão de participantes',
         f'Fase 3: Esparso Final\n(20/jun+)\nSilos · {ROTULO}']

# ---------------------------------------------------------------- estilo
SURF = '#ffffff'; INK = '#0b0b0b'; INK2 = '#52514e'; MUTED = '#898781'; GRID = '#e1e0d9'; BASEC = '#c3c2b7'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 6.6, 'axes.edgecolor': BASEC, 'axes.labelcolor': INK,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.linewidth': 0.9})

fig = plt.figure(figsize=(5.83, 3.63), dpi=300, facecolor=SURF)       # mesmo tamanho e proporção da figura no TCC (14,82 x 9,23 cm)
ax = fig.add_axes([0.095, 0.245, 0.885, 0.575])
ax.set_xlim(0.45, 3.55); ax.set_ylim(0, 113)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.spines['left'].set_color(BASEC); ax.spines['bottom'].set_color(BASEC)
ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.tick_params(axis='y', length=2.5, labelsize=6.8)
ax.set_xticks(X); ax.set_xticklabels([]); ax.tick_params(axis='x', length=3)
ax.grid(axis='y', color=GRID, lw=0.7); ax.grid(axis='x', color=GRID, lw=0.7, ls=(0, (3, 3)))
ax.set_axisbelow(True)
ax.set_ylabel('Índice relativo (0–100)', fontsize=7, labelpad=4)

for nome, y, cor, mk, ls in SERIES:
    ax.plot(X, y, color=cor, lw=1.9, ls=ls, zorder=3, dash_capstyle='butt' if ls != '-' and ls[1][0] > 2 else 'round',
            solid_capstyle='round')
    ax.plot(X, y, ls='none', marker=mk, ms=6.2 if mk != '^' else 6.8, mfc=cor, mec='white', mew=1.0, zorder=4)

# rótulos de valor em tinta escura, deslocados para fora das linhas (deslocamento em pontos: dx, dy; alinhamento)
ROT = {
    (0, 0): (-8, 0, 'right', 'center'),     # 20  (fase 1, modularidade): à esquerda
    (0, 1): (0, 6, 'center', 'bottom'),     # 30  (fase 2): acima
    (0, 2): (8, 0, 'left', 'center'),       # 80
    (1, 0): (-8, 0, 'right', 'center'),     # 100
    (1, 1): (0, 7, 'center', 'bottom'),     # 100 (fase 2): acima
    (1, 2): (8, 0, 'left', 'center'),       # 35  (fase 3): à direita, fora da linha
    (2, 0): (-8, 0, 'right', 'center'),     # 90
    (2, 1): (0, -8, 'center', 'top'),       # 20  (fase 2): logo abaixo do marcador
    (2, 2): (8, 0, 'left', 'center'),       # 5
}
for i, (nome, y, cor, mk, ls) in enumerate(SERIES):
    for j in range(3):
        dx, dy, ha, va = ROT[(i, j)]
        ax.annotate(str(y[j]), (X[j], y[j]), xytext=(dx, dy), textcoords='offset points', ha=ha, va=va, fontsize=7.4,
                    fontweight='bold', color=INK, zorder=6)

# destaque da fase 3: caixa de texto com seta para o ponto da modularidade
ax.annotate(f'{ROTULO}:\ncada silo opera com\nsua versão dos eventos', xy=(3, 80), xytext=(2.52, 99), fontsize=6.4, color=INK,
            ha='left', va='center', linespacing=1.25, zorder=7,
            bbox=dict(boxstyle='round,pad=0.35', fc='white', ec=MUTED, lw=0.7),
            arrowprops=dict(arrowstyle='-|>', color=INK2, lw=0.8, shrinkA=2, shrinkB=5, mutation_scale=6,
                            connectionstyle='arc3,rad=0.0'))

# fases, abaixo do eixo, alinhadas às posições do eixo x
for x, txt in zip(X, FASES):
    ax.annotate(txt, xy=(x, 0), xycoords=('data', 'axes fraction'), xytext=(0, -9), textcoords='offset points',
                ha='center', va='top', fontsize=6.1, color=INK, linespacing=1.3, annotation_clip=False,
                bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=BASEC, lw=0.8))

# título, legenda e fonte
fig.text(0.5, 0.965, 'Ciclo Esparso → Denso → Esparso', ha='center', va='top', fontsize=8.2, fontweight='bold', color=INK)
fig.text(0.5, 0.920, 'Modelo dos Marcadores Computacionais de Inversão de Saliência (MCIS)', ha='center', va='top', fontsize=8.2,
         fontweight='bold', color=INK)
handles = [Line2D([0], [0], color=cor, lw=1.9, ls=ls, marker=mk, ms=6, mfc=cor, mec='white', mew=0.8, label=nome)
           for nome, _, cor, mk, ls in SERIES]
fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, 0.870), ncol=3, frameon=False, fontsize=6.4,
           labelcolor=INK, handlelength=2.6, columnspacing=1.3, handletextpad=0.5)
fig.text(0.095, 0.020, 'Fonte: Spiro & Monroy-Hernández (2016). Modelo MCIS: elaboração própria a partir das estatísticas e análise qualitativa do estudo.',
         ha='left', va='bottom', fontsize=5.4, style='italic', color=INK2)
Path(args.saida).parent.mkdir(parents=True, exist_ok=True)
fig.savefig(args.saida, dpi=300, facecolor=SURF)
print('gravado:', args.saida)
