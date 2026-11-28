#!/usr/bin/env python3
"""Figuras 1–3 e 5–10 do TCC refeitas (contexto 2003–2018 e meta-síntese de 2013), no estilo comum de `estilo.py`.

Os dados são os das figuras originais do TCC (lidos dos rótulos impressos nas imagens, sem alteração); as únicas correções
de conteúdo estão documentadas em cada função (eixo de datas da Figura 5, posição de 19/jun na Figura 10, ">3 milhões"
na Figura 6). Os índices das Figuras 7 (painel B) e 11 e as curvas/estimativas das Figuras 5 e 10 são elaboração própria
do autor a partir dos estudos citados (não são séries observadas).

Uso:  python figuras/figuras_tcc_2013.py [--saida pasta] [--so 1 2 3 ...]
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib.patches as mp
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent))   # `estilo.py` fica ao lado deste arquivo
import estilo as E  # noqa: E402
from estilo import (AMARELO, AQUA, AZUL, BASEC, GRID, INK, INK2, LARANJA, MUTED, VIOLETA, caixa, limpa, milhar, nova_figura, pt,
                    rotulo, salvar, tinta, titulo_painel)

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import config  # noqa: E402  (pasta de saída configurável: LEMEP_RESULTADOS)


# ======================================================================================================== Figura 1
def fig01(saida):
    """A Dupla Raiz da Exclusão (2003/2005): distribuição da renda e acesso a computador/internet por faixa de renda.
    Dados: rótulos da figura original (computador: dado oficial; internet: projeção analítica ≈ 52% do acesso a computador)."""
    faixas = ['até 1', '1–2', '2–3', '3–5', '5–10', '10–20', '> 20']
    comp = np.array([0.8, 3.2, 9.0, 7.8, 17.4, 51.2, 68.9])
    inet = np.array([0.4, 1.7, 4.7, 4.1, 9.1, 26.8, 36.1])
    fig = nova_figura(8.1)

    # --- painel A: rosca da renda, legenda com valores abaixo
    axa = fig.add_axes([0.04, 0.44, 0.31, 0.41])
    axa.set_aspect('equal'); axa.axis('off')
    grupos = [('10% mais ricos', 50, AZUL), ('40% intermediários', 40, AQUA), ('50% mais pobres', 10, LARANJA)]
    axa.pie([g[1] for g in grupos], colors=[g[2] for g in grupos], startangle=90, counterclock=False,
            wedgeprops=dict(width=0.40, edgecolor='white', linewidth=1.8), radius=1.0)
    axa.text(0, 0, 'Renda\nnacional', ha='center', va='center', fontsize=E.FS['pequeno'], color=INK2, linespacing=1.2)
    fig.text(0.02, 0.945, 'A. Distribuição da renda nacional', fontsize=E.FS['titulo'], fontweight='bold', va='center')
    for k, (nome, renda, cor) in enumerate(grupos):
        yy = 0.335 - 0.075 * k
        fig.patches.append(mp.Rectangle((0.03, yy - 0.020), 0.020, 0.040, transform=fig.transFigure, fc=cor, ec='none'))
        fig.text(0.062, yy, nome, fontsize=E.FS['rotulo'], fontweight='bold', va='center', ha='left')
        fig.text(0.062 + 0.205, yy, f'{renda}% da renda', fontsize=E.FS['rotulo'], color=INK2, va='center', ha='left')

    # --- painel B: barras (computador), parte offline hachurada, marcadores (internet) e tabela de valores
    ax = fig.add_axes([0.545, 0.36, 0.44, 0.50])
    x = np.arange(len(faixas))
    ax.bar(x, comp, width=0.64, color=AZUL, zorder=2)
    ax.bar(x, comp - inet, bottom=inet, width=0.64, facecolor=AZUL, edgecolor='white', hatch='////', linewidth=0, zorder=3)
    ax.plot(x, inet, color=LARANJA, lw=1.7, marker='o', ms=4.8, mfc=LARANJA, mec='white', mew=0.9, zorder=5)
    ax.set_xlim(-0.55, len(faixas) - 0.45); ax.set_ylim(0, 85)
    ax.set_yticks([0, 20, 40, 60, 80]); ax.set_xticks(x); ax.set_xticklabels(faixas, fontsize=E.FS['pequeno'])
    limpa(ax, 'y'); ax.set_ylabel('% dos domicílios', fontsize=E.FS['pequeno'], labelpad=3)
    ax.tick_params(axis='x', length=0, pad=2)
    handles = [mp.Patch(fc=AZUL, label='Acesso a computador (dado oficial)'),
               Line2D([0], [0], color=LARANJA, lw=1.7, marker='o', ms=4.8, mfc=LARANJA, mec='white', mew=0.9,
                      label='Acesso à internet (projeção analítica)'),
               mp.Patch(fc=AZUL, ec='white', hatch='////', lw=0, label='Gap de conectividade (offline)')]
    ax.legend(handles=handles, loc='upper left', frameon=False, fontsize=E.FS['pequeno'], labelcolor=INK, handlelength=1.7,
              borderaxespad=0.1, labelspacing=0.35)
    fig.text(0.545 + 0.22, 0.945, 'B. Exclusão digital: o abismo entre ter a\nmáquina e estar conectado', fontsize=E.FS['titulo'],
             fontweight='bold', va='center', ha='center', linespacing=1.25)
    tr = ax.get_xaxis_transform()
    ax.text(0.5, -0.215, 'Faixa de renda domiciliar (salários mínimos)', transform=ax.transAxes, ha='center', va='top',
            fontsize=E.FS['pequeno'], color=INK2)
    for vals, cor, marc, nome, yy in [(comp, AZUL, 's', 'Computador (%)', -0.40), (inet, LARANJA, 'o', 'Internet (%)', -0.53)]:
        ax.plot([-0.56], [yy], transform=tr, marker=marc, ms=4.2, color=cor, clip_on=False, ls='none')
        ax.text(-0.74, yy, nome, transform=tr, ha='right', va='center', fontsize=E.FS['pequeno'], color=INK2, clip_on=False)
        for xi, v in zip(x, vals):
            ax.text(xi, yy, pt(v), transform=tr, ha='center', va='center', fontsize=E.FS['pequeno'], color=INK, fontweight='bold',
                    clip_on=False)
    salvar(fig, saida)


# ======================================================================================================== Figura 2
def fig02(saida):
    """A Inclusão Acelerada: domicílios urbanos com internet (%), 2005–2024. Valores: rótulos da figura original."""
    anos = np.array([2005, 2008, 2011, 2013, 2015, 2024])
    v = np.array([13, 28, 46.5, 49, 58, 85])
    fig = nova_figura(7.2)
    ax = fig.add_axes([0.085, 0.115, 0.895, 0.855])
    ax.fill_between(anos, 0, v, color=tinta(AZUL, 0.13), lw=0, zorder=1)
    ax.axvline(2013, color=LARANJA, lw=1.3, ls=(0, (4.5, 2.5)), zorder=2)
    ax.plot(anos, v, color=AZUL, lw=2.1, zorder=4, solid_capstyle='round')
    ax.plot(anos, v, ls='none', marker='o', ms=5.8, mfc=AZUL, mec='white', mew=1.0, zorder=5)
    for a, y in zip(anos, v):
        txt = f'{pt(y, 1) if y % 1 else int(y)}%'
        if a == 2005:
            rotulo(ax, a, y, txt, dx=7, dy=-4, ha='left', va='top')
        elif a == 2013:
            rotulo(ax, a, y, txt, dx=-4, dy=7, ha='right')
        else:
            rotulo(ax, a, y, txt, dy=7)
    ax.set_xlim(2004.2, 2024.8); ax.set_ylim(0, 100)
    ax.set_xticks(anos); ax.set_yticks([0, 20, 40, 60, 80, 100])
    limpa(ax, 'y'); ax.set_ylabel('Domicílios urbanos com internet (%)', fontsize=E.FS['base'])
    ax.tick_params(axis='x', labelsize=E.FS['base'])
    # marco zero (2005)
    ax.annotate('MARCO ZERO (2005):\n•  89% nunca acessaram a internet\n•  79% nunca usaram computador\n•  87% escolas sem internet',
                xy=(2005, 13), xytext=(2005.45, 79), ha='left', va='center', fontsize=E.FS['anot'], color=INK, linespacing=1.35, zorder=8,
                bbox=dict(boxstyle='round,pad=0.45', fc='white', ec=AZUL, lw=0.9),
                arrowprops=dict(arrowstyle='-|>', color=INK2, lw=0.9, shrinkA=0, shrinkB=5, mutation_scale=7, relpos=(0.04, 0.0)))
    ax.text(2013.35, 41, 'Junho/2013:', ha='left', va='center', fontsize=E.FS['rotulo'], fontweight='bold', color=INK, zorder=6)
    ax.text(2013.35, 34.5, 'o ponto de inflexão.\nMetade do Brasil conectado.', ha='left', va='center', fontsize=E.FS['anot'], color=INK,
            linespacing=1.3, zorder=6)
    salvar(fig, saida)


# ======================================================================================================== Figura 3
def fig03(saida):
    """Painel da Infraestrutura da Mobilização. (1) % de domicílios com microcomputador e com celular, 2013–2015;
    (2) usuários de internet no Brasil (milhões), 2005–2013. Valores: rótulos da figura original."""
    fig = nova_figura(12.0)
    # --- painel 1
    a = fig.add_axes([0.085, 0.585, 0.895, 0.335])
    anos = ['2013', '2014', '2015']; comp = [88.4, 76.6, 70.1]; cel = [53.6, 80.4, 92.1]
    x = np.arange(3); w = 0.34
    a.bar(x - w / 2, comp, w, color=AZUL, zorder=2, label='Microcomputador')
    a.bar(x + w / 2, cel, w, color=LARANJA, zorder=2, label='Telefone celular')
    for xi, c, t in zip(x, comp, cel):
        rotulo(a, xi - w / 2, c, f'{pt(c)}%', dy=3)
        rotulo(a, xi + w / 2, t, f'{pt(t)}%', dy=3)
    a.set_xticks(x); a.set_xticklabels(anos, fontsize=E.FS['rotulo']); a.set_ylim(0, 128); a.set_yticks([0, 20, 40, 60, 80, 100])
    a.set_xlim(-0.6, 2.6); limpa(a, 'y'); a.tick_params(axis='x', length=0)
    a.set_ylabel('% de domicílios conectados', fontsize=E.FS['base'])
    a.legend(loc='upper left', frameon=False, fontsize=E.FS['base'], labelcolor=INK, handlelength=1.4, ncol=2, borderaxespad=0.1,
             columnspacing=1.6, bbox_to_anchor=(0.0, 1.02))
    caixa(a, '2014: celular supera o computador\npela 1ª vez', xy=(1 + w / 2 + 0.14, 80.4), xytext=(0.9, 113), ha='left', va='center',
          fs=E.FS['anot'], ec=LARANJA, lw=1.0, rad=0.0)
    titulo_painel(a, '1. A virada tecnológica: a internet chega ao bolso da população (2013–2015)', pad=5)
    # --- painel 2
    b = fig.add_axes([0.085, 0.085, 0.895, 0.385])
    ano = np.array([2005, 2007, 2008, 2009, 2010, 2012, 2013]); mi = np.array([32, 50, 56, 64, 73, 80, 85])
    b.fill_between(ano, 0, mi, color=tinta(AZUL, 0.13), lw=0, zorder=1)
    b.axvline(2013, color=LARANJA, lw=1.3, ls=(0, (4.5, 2.5)), zorder=2)
    b.plot(ano, mi, color=AZUL, lw=2.1, zorder=4, solid_capstyle='round')
    b.plot(ano, mi, ls='none', marker='o', ms=5.6, mfc=AZUL, mec='white', mew=1.0, zorder=5)
    off = {2005: (0, 6, 'center', 'bottom'), 2007: (-3, 6, 'right', 'bottom'), 2008: (-3, 6, 'right', 'bottom'),
           2009: (6, -4, 'left', 'top'), 2010: (-3, 6, 'right', 'bottom'), 2012: (-3, 6, 'right', 'bottom'),
           2013: (6, -2, 'left', 'top')}
    for aa, yy in zip(ano, mi):
        dx, dy, ha, va = off[aa]
        rotulo(b, aa, yy, f'{yy}M', dx=dx, dy=dy, ha=ha, va=va)
    b.set_xlim(2004, 2014); b.set_ylim(0, 120); b.set_xticks(range(2004, 2015)); b.set_yticks([0, 20, 40, 60, 80, 100])
    limpa(b, 'y'); b.set_ylabel('Usuários de internet no Brasil (milhões)', fontsize=E.FS['base']); b.set_xlabel('Ano', fontsize=E.FS['base'])
    caixa(b, 'Twitter chega\nao Brasil', xy=(2009, 64), xytext=(2008.7, 94), ha='center', fs=E.FS['anot'], ec=AQUA, lw=1.0)
    caixa(b, 'Eleições SP:\nuso político massivo', xy=(2010, 73), xytext=(2009.5, 40), ha='center', fs=E.FS['anot'], ec=AQUA, lw=1.0)
    caixa(b, 'Brasil: 23% dos\ntweets mundiais', xy=(2012, 80), xytext=(2011.75, 57), ha='center', fs=E.FS['anot'], ec=AQUA, lw=1.0)
    caixa(b, 'Junho de 2013:\nTwitter como central\nde mobilização', xy=(2013, 85), xytext=(2011.45, 107), ha='center', fs=E.FS['anot'],
          ec=LARANJA, lw=1.0)
    titulo_painel(b, '2. A formação da massa crítica e a adoção das redes sociais (2005–2013)', pad=5)
    salvar(fig, saida)


# ======================================================================================================== Figura 5
def fig05(saida):
    """Dinâmica temporal da taxa horária de tweets (Spiro e Monroy-Hernández, 2016). Curva reconstituída (ilustrativa) a partir de
    média (1.801), mediana (138) e máximo horário (243.351 em 17/jun); a forma é a digitalizada da figura original
    (data/referencia/fig5_curva_reconstituida.csv), recentrada em 17/jun.
    CORREÇÃO: na figura original o eixo de datas estava deslocado (a linha de 06/jun aparecia sobre ~13/mai); aqui as datas
    dos marcos são posicionadas em escala linear de dias a partir de 01/mai/2013."""
    from scipy.interpolate import PchipInterpolator
    rel, val = [], []
    with open(RAIZ / 'data' / 'referencia' / 'fig5_curva_reconstituida.csv', encoding='utf-8') as f:
        next(f)
        for ln in f:
            a, b = ln.strip().split(';'); rel.append(float(a)); val.append(float(b))
    d = np.r_[0.0, 47.0 + np.array(rel), 89.0]; v = np.r_[val[0], val, val[-1]]
    f_ = PchipInterpolator(d, v)
    fino = np.linspace(0, 89, 1600); y = f_(fino)
    fig = nova_figura(7.7)
    ax = fig.add_axes([0.138, 0.215, 0.842, 0.755])
    ax.fill_between(fino, 0, y, color=tinta(AZUL, 0.18), lw=0, zorder=2)
    for dia in (36, 43, 47, 49, 51):
        ax.axvline(dia, color=BASEC, lw=0.9, ls=(0, (2.5, 2.5)), zorder=1)
    ax.axhline(1801, color=LARANJA, lw=1.1, ls=(0, (5, 2.5)), zorder=3)
    ax.axhline(138, color=INK2, lw=1.1, ls=(0, (1, 2)), zorder=3)
    ax.plot(fino, y, color=AZUL, lw=1.8, zorder=4, solid_capstyle='round')
    ax.plot([47], [243351], marker='o', ms=5.8, mfc=LARANJA, mec='white', mew=1.0, ls='none', zorder=6)
    ax.set_xlim(-1, 90); ax.set_ylim(0, 300000)
    ax.set_xticks([0, 14, 31, 45, 61, 75, 89]); ax.set_xticklabels(['01/mai', '15/mai', '01/jun', '15/jun', '01/jul', '15/jul', '29/jul'])
    ax.set_yticks(range(0, 300001, 50000)); ax.set_yticklabels([milhar(t) for t in range(0, 300001, 50000)])
    limpa(ax, 'y'); ax.set_ylabel('Tweets por hora', fontsize=E.FS['base'])
    h = [Line2D([0], [0], color=LARANJA, lw=1.1, ls=(0, (5, 2.5)), label='Média: 1.801 tweets/hora'),
         Line2D([0], [0], color=INK2, lw=1.1, ls=(0, (1, 2)), label='Mediana: 138 tweets/hora')]
    ax.legend(handles=h, loc='upper left', frameon=False, fontsize=E.FS['pequeno'], labelcolor=INK, handlelength=2.6,
              borderaxespad=0.2, labelspacing=0.3)
    kw = dict(fs=E.FS['anot'], ec=MUTED, lw=0.8)
    caixa(ax, '06/jun — MPL:\n1ª manifestação', xy=(36, 1800), xytext=(24.5, 52000), ha='center', **kw)
    caixa(ax, '13/jun — Repressão\npolicial', xy=(43, float(f_(43))), xytext=(26, 140000), ha='center', **kw)
    caixa(ax, '19/jun — Tarifa\nrevertida', xy=(49.2, float(f_(49.2))), xytext=(66, 160000), ha='center', **kw)
    caixa(ax, '21/jun — Discurso\nda presidente Dilma', xy=(51.2, float(f_(51.2))), xytext=(68, 70000), ha='center', **kw)
    caixa(ax, '17/jun — PICO:\n243.351 tweets/hora', xy=(47.3, 243351), xytext=(66, 252000), ha='center', fs=E.FS['anot'], ec=LARANJA, lw=1.1)
    fig.text(0.138, 0.035, 'Curva reconstituída (ilustrativa) a partir da média, da mediana e do máximo horário (Spiro e Monroy-Hernández, 2016).\n'
             'Corpus: 3.877.181 tweets de 957.965 usuários. Na escala do gráfico, média e mediana coincidem com a linha de base.',
             fontsize=5.9, color=INK2, va='bottom', ha='left', linespacing=1.3)
    salvar(fig, saida)


# ======================================================================================================== Figura 6
def fig06(saida):
    """Corpus dos quatro estudos: (A) volume de tweets; (B) janelas de coleta (dias desde 01/mai/2013).
    Datas das janelas lidas da figura original; França e Oliveira começa em 23/06 (primeira das cinco janelas semanais).
    Bastos et al.: 'mais de 3 milhões' (o rótulo original, '3.000.000', passa a '> 3.000.000')."""
    estudos = [('Spiro e Monroy-Hernández (2016)', AZUL), ('França e Oliveira (2014)', LARANJA),
               ('França et al. (2017)', AQUA), ('Bastos et al. (2014)', AMARELO)]
    vol = [3877181, 302419, 432975, 3000000]
    rot = ['3.877.181', '302.419', '432.975', '> 3.000.000']
    jan = [(0, 89, '01/05', '29/07'), (53, 92, '23/06', '01/08'), (31, 91, '01/06', '31/07'), (41, 60, '11/06', '30/06')]
    fig = nova_figura(9.6)
    y = np.arange(4)[::-1]
    a = fig.add_axes([0.345, 0.715, 0.60, 0.205])
    for yi, (nome, cor), vv, tx in zip(y, estudos, vol, rot):
        a.barh(yi, vv / 1e6, height=0.58, color=cor, zorder=2)
        a.text(vv / 1e6 + 0.06, yi, tx, ha='left', va='center', fontsize=E.FS['rotulo'], fontweight='bold', color=INK)
    a.set_yticks(y); a.set_yticklabels([e[0] for e in estudos], fontsize=E.FS['base'], color=INK)
    a.set_xlim(0, 5.0); a.set_ylim(-0.6, 3.6); a.set_xticks([0, 1, 2, 3, 4]); a.set_xticklabels(['0', '1', '2', '3', '4'])
    limpa(a, 'x'); a.tick_params(axis='y', length=0); a.set_xlabel('Milhões de tweets', fontsize=E.FS['pequeno'], labelpad=2)
    fig.text(0.02, 0.965, 'A. Volume do corpus por estudo', fontsize=E.FS['titulo'], fontweight='bold', va='center')

    b = fig.add_axes([0.345, 0.205, 0.60, 0.265])
    for yi, (nome, cor), (i0, i1, t0, t1) in zip(y, estudos, jan):
        b.barh(yi, i1 - i0, left=i0, height=0.58, color=cor, zorder=2)
        b.text(i0 - 1.2, yi, t0, ha='right', va='center', fontsize=E.FS['pequeno'], color=INK, zorder=5,
               bbox=dict(boxstyle='square,pad=0.12', fc='white', ec='none'))
        b.text(i1 + 1.2, yi, t1, ha='left', va='center', fontsize=E.FS['pequeno'], color=INK, zorder=5,
               bbox=dict(boxstyle='square,pad=0.12', fc='white', ec='none'))
    marcos = [(43, 1, 0), (47, 2, 1), (49, 3, 0), (81, 4, 0)]
    for dia, n, nivel in marcos:
        b.axvline(dia, color=BASEC, lw=0.9, ls=(0, (2.5, 2.5)), zorder=1, ymax=1.0)
        b.annotate(str(n), (dia, 3.6), xytext=(0, 4.5 + 10.5 * nivel), textcoords='offset points', ha='center', va='center',
                   fontsize=5.8, fontweight='bold', color='white', annotation_clip=False, zorder=7,
                   bbox=dict(boxstyle='circle,pad=0.25', fc=INK, ec=INK, lw=0.5))
    b.set_yticks(y); b.set_yticklabels([e[0] for e in estudos], fontsize=E.FS['base'], color=INK)
    b.set_xlim(-14, 106); b.set_ylim(-0.6, 3.6)
    b.set_xticks([0, 14, 31, 45, 61, 75, 92]); b.set_xticklabels(['01/mai', '15/mai', '01/jun', '15/jun', '01/jul', '15/jul', '01/ago'])
    limpa(b, 'x'); b.tick_params(axis='y', length=0)
    fig.text(0.02, 0.585, 'B. Janelas temporais de coleta (2013)', fontsize=E.FS['titulo'], fontweight='bold', va='center')
    chave = ['13/jun: repressão policial', '17/jun: pico de tweets', '19/jun: reversão da tarifa', '21/jul: arrefecimento']
    for i, txt in enumerate(chave):
        col, row = i // 2, i % 2
        xx = 0.345 + col * 0.31; yy = 0.062 - row * 0.043
        fig.text(xx, yy, str(i + 1), fontsize=5.6, fontweight='bold', color='white', ha='center', va='center',
                 bbox=dict(boxstyle='circle,pad=0.25', fc=INK, ec=INK, lw=0.5))
        fig.text(xx + 0.017, yy, txt, fontsize=E.FS['pequeno'], color=INK2, ha='left', va='center')
    salvar(fig, saida)


# ======================================================================================================== Figura 7
def fig07(saida):
    """Assimetria de atores (Spiro e Monroy-Hernández, 2016): indivíduos x organizações no top 1% de usuários brasileiros.
    Painel A: valores dos rótulos da figura original; a contagem (tweets, média) e os percentuais ficam em eixos separados
    (a figura original misturava as duas escalas num eixo só). Painel B: índice de atividade relativa (elaboração própria)."""
    fig = nova_figura(10.6)
    h = [mp.Patch(fc=AZUL, label='Indivíduos'), mp.Patch(fc=LARANJA, label='Organizações')]
    fig.legend(handles=h, loc='upper left', bbox_to_anchor=(0.02, 0.998), ncol=2, frameon=False, fontsize=E.FS['rotulo'],
              handlelength=1.2, columnspacing=1.8, labelcolor=INK)
    fig.text(0.985, 0.968, 'Top 1% dos usuários (Brasil)', ha='right', va='center', fontsize=E.FS['pequeno'], color=INK2)
    # A1: tweets (média)
    a1 = fig.add_axes([0.105, 0.585, 0.19, 0.285])
    a1.bar([0, 1], [183, 373], width=0.62, color=[AZUL, LARANJA], zorder=2)
    for xi, vv in zip([0, 1], [183, 373]):
        rotulo(a1, xi, vv, str(vv), dy=3)
    a1.set_xlim(-0.6, 1.6); a1.set_ylim(0, 440); a1.set_yticks([0, 100, 200, 300, 400]); a1.set_xticks([])
    limpa(a1, 'y')
    fig.text(0.02, 0.918, 'A1. Tweets (média)', fontsize=E.FS['titulo'], fontweight='bold', va='center')
    # A2: percentuais
    a2 = fig.add_axes([0.435, 0.585, 0.545, 0.285])
    cats = ['Tweets com URL', 'Retweets', 'Replies']; ind = [52, 10, 34]; org = [38, 6, 50]
    x = np.arange(3); w = 0.34
    a2.bar(x - w / 2 - 0.01, ind, w, color=AZUL, zorder=2); a2.bar(x + w / 2 + 0.01, org, w, color=LARANJA, zorder=2)
    for xi, i_, o_ in zip(x, ind, org):
        rotulo(a2, xi - w / 2 - 0.01, i_, str(i_), dy=3); rotulo(a2, xi + w / 2 + 0.01, o_, str(o_), dy=3)
    a2.set_xticks(x); a2.set_xticklabels(cats, fontsize=E.FS['base']); a2.set_ylim(0, 66); a2.set_yticks([0, 20, 40, 60])
    a2.set_xlim(-0.6, 2.6); limpa(a2, 'y'); a2.tick_params(axis='x', length=0)
    fig.text(0.355, 0.918, 'A2. Composição dos tweets (%)', fontsize=E.FS['titulo'], fontweight='bold', va='center')
    # B: transição de controle
    b = fig.add_axes([0.105, 0.150, 0.875, 0.295])
    fases = ['Gênese\n(1–13/jun)', 'Pico\n(14–19/jun)', 'Transição\n(20–30/jun)', 'Dispersão\n(jul+)']
    iv = [80, 100, 40, 20]; og = [20, 60, 75, 85]; xb = np.arange(4)
    b.plot(xb, iv, color=AZUL, lw=2.0, marker='o', ms=6, mfc=AZUL, mec='white', mew=1.0, zorder=4)
    b.plot(xb, og, color=LARANJA, lw=2.0, marker='s', ms=5.6, mfc=LARANJA, mec='white', mew=1.0, zorder=4)
    for xi, a_, o_ in zip(xb, iv, og):
        rotulo(b, xi, a_, str(a_), dy=(6 if a_ >= o_ else -6), va=('bottom' if a_ >= o_ else 'top'))
        rotulo(b, xi, o_, str(o_), dy=(6 if o_ > a_ else -6), va=('bottom' if o_ > a_ else 'top'))
    b.set_xticks(xb); b.set_xticklabels(fases, fontsize=E.FS['base']); b.set_xlim(-0.3, 3.3); b.set_ylim(0, 115)
    b.set_yticks([0, 20, 40, 60, 80, 100]); limpa(b, 'y'); b.tick_params(axis='x', length=0, pad=4)
    b.set_ylabel('Atividade relativa (índice)', fontsize=E.FS['pequeno'])
    fig.text(0.02, 0.50, 'B. Transição de controle: indivíduos → organizações', fontsize=E.FS['titulo'], fontweight='bold', va='center')
    fig.text(0.02, 0.022, 'Top 1% dos usuários: 9.319 contas brasileiras (898 codificadas). Painel B: índice de elaboração própria.',
             fontsize=5.9, color=INK2, va='bottom', ha='left')
    salvar(fig, saida)


# ======================================================================================================== Figura 8
def fig08(saida):
    """Dimensão geográfica (Bastos, Recuero e Zago, 2014): (A) distância média entre tweets e protestos físicos, por fonte de
    localização; (B) proporção de tweets com localização identificável (a pizza original, com fatias invisíveis, vira barras)."""
    fig = nova_figura(7.6)
    a = fig.add_axes([0.135, 0.235, 0.360, 0.585])
    nomes = ['Hashtag\n(localização\ndo evento)', 'Perfil\n(auto-\ndeclarado)', 'Geocode\n(dispositivo\nreal)']
    vals = [767, 912, 930]; cores = [AZUL, LARANJA, AQUA]
    a.axhline(767, color=MUTED, lw=0.9, ls=(0, (1.5, 2.2)), zorder=1)
    a.bar(range(3), vals, width=0.60, color=cores, zorder=2)
    for xi, vv in zip(range(3), vals):
        rotulo(a, xi, vv, f'{vv} km', dy=3)
    a.set_xticks(range(3)); a.set_xticklabels(nomes, fontsize=E.FS['pequeno']); a.set_xlim(-0.6, 2.6)
    a.set_ylim(0, 1100); a.set_yticks(range(0, 1001, 200)); limpa(a, 'y'); a.tick_params(axis='x', length=0, pad=3)
    a.set_ylabel('Distância média ao protesto\nfísico mais próximo (km)', fontsize=E.FS['pequeno'])
    fig.text(0.02, 0.925, 'A. Distância média entre tweets\ne protestos físicos', fontsize=E.FS['titulo'], fontweight='bold', va='center',
             linespacing=1.25)
    b = fig.add_axes([0.735, 0.235, 0.245, 0.585])
    cats = ['Sem localização', 'GPS identificado', 'Internacional', 'Brasil, sem estado']; pc = [97.5, 2.2, 0.2, 0.1]
    cor = [MUTED, AZUL, AZUL, AZUL]; yb = np.arange(4)[::-1]
    b.barh(yb, pc, height=0.58, color=cor, zorder=2)
    for yi, vv in zip(yb, pc):
        b.text(vv + 3, yi, f'{pt(vv)}%', ha='left', va='center', fontsize=E.FS['rotulo'], fontweight='bold', color=INK)
    b.set_yticks(yb); b.set_yticklabels(cats, fontsize=E.FS['base'], color=INK); b.set_xlim(0, 135); b.set_xticks([0, 25, 50, 75, 100])
    b.set_ylim(-0.6, 3.6); limpa(b, 'x'); b.tick_params(axis='y', length=0); b.set_xlabel('% dos tweets', fontsize=E.FS['pequeno'], labelpad=2)
    fig.text(0.515, 0.925, 'B. Tweets com localização\nidentificável', fontsize=E.FS['titulo'], fontweight='bold', va='center',
             linespacing=1.25)
    fig.text(0.02, 0.022, 'N > 3 milhões de tweets; 3.268 cidades georreferenciadas.', fontsize=5.9, color=INK2, va='bottom', ha='left')
    salvar(fig, saida)


# ======================================================================================================== Figura 9
def fig09(saida):
    """Distribuição semântica das 23 hashtags catalogadas (contagens e % da figura original; total corrigido para 23).
    A pizza e as barras do original mostravam o mesmo dado; fica só o gráfico de barras, ordenado, com a pauta do MPL em destaque."""
    cats = [('Mobilização genérica', 7), ('Outros', 6), ('Antigoverno (PT)', 3), ('Pauta legislativa', 3),
            ('Anticorrupção/Copa', 2), ('Pauta MPL (transporte)', 2)]
    n = 23
    fig = nova_figura(6.4)
    ax = fig.add_axes([0.275, 0.205, 0.695, 0.745])
    yb = np.arange(len(cats))[::-1]
    for yi, (nome, c) in zip(yb, cats):
        cor = LARANJA if 'MPL' in nome else (MUTED if nome == 'Outros' else AZUL)
        ax.barh(yi, 100 * c / n, height=0.62, color=cor, zorder=2)
        ax.text(100 * c / n + 0.7, yi, f'{c} hashtags ({pt(100 * c / n)}%)', ha='left', va='center', fontsize=E.FS['rotulo'], color=INK,
                fontweight='bold' if 'MPL' in nome else 'normal')
    ax.axvline(100 * 2 / n, color=LARANJA, lw=1.1, ls=(0, (2, 2)), zorder=1)
    ax.text(100 * 2 / n + 0.5, len(cats) - 0.42, '8,7%: pauta original (MPL)', ha='left', va='bottom', fontsize=E.FS['anot'], color=INK,
            fontweight='bold')
    ax.set_yticks(yb); ax.set_yticklabels([c[0] for c in cats], fontsize=E.FS['rotulo'], color=INK)
    ax.set_xlim(0, 47); ax.set_ylim(-0.6, len(cats) - 0.05); ax.set_xticks([0, 10, 20, 30, 40])
    limpa(ax, 'x'); ax.tick_params(axis='y', length=0)
    ax.set_xlabel('% do total de hashtags catalogadas (n = 23)', fontsize=E.FS['pequeno'], labelpad=3)
    salvar(fig, saida)


# ======================================================================================================== Figura 10
def fig10(saida):
    """Polaridade temporal dos tweets (França e Oliveira, 2014). Valores = rótulos da figura original (estimativas a partir da
    tendência descrita pelos autores). CORREÇÃO: a linha de 19/jun (reversão da tarifa) passa a ser posicionada na data correta,
    4 dias ANTES da primeira coleta (23/jun); na figura original aparecia entre 23/jun e 30/jun."""
    dias = np.array([0, 7, 14, 21, 28]); rot = ['23/jun', '30/jun', '07/jul', '14/jul', '21/jul']
    apoio = np.array([70, 65, 60, 55, 52]); neg = np.array([30, 35, 40, 45, 48])
    fig = nova_figura(8.6)
    ax = fig.add_axes([0.095, 0.245, 0.885, 0.715])
    ax.fill_between(dias, 50, apoio, color=tinta(AZUL, 0.14), lw=0, zorder=1)
    ax.fill_between(dias, neg, 50, color=tinta(LARANJA, 0.14), lw=0, zorder=1)
    ax.axhline(50, color=MUTED, lw=0.9, ls=(0, (1.5, 2.2)), zorder=2)
    ax.axvline(-4, color=LARANJA, lw=1.3, ls=(0, (4.5, 2.5)), zorder=2)
    ax.plot(dias, apoio, color=AZUL, lw=2.1, marker='o', ms=6.2, mfc=AZUL, mec='white', mew=1.0, zorder=4,
            label='Apoio aos protestos (estimativa)')
    ax.plot(dias, neg, color=LARANJA, lw=2.1, marker='s', ms=5.8, mfc=LARANJA, mec='white', mew=1.0, zorder=4,
            label='Repúdio / negativo (estimativa)')
    for d_, a_, n_ in zip(dias, apoio, neg):
        rotulo(ax, d_, a_, f'{a_}%', dy=6); rotulo(ax, d_, n_, f'{n_}%', dy=-6, va='top')
    ax.text(-3.2, 50.9, '50% (equilíbrio)', ha='left', va='bottom', fontsize=E.FS['pequeno'], color=INK2)
    ax.set_xlim(-6, 31); ax.set_ylim(20, 90); ax.set_yticks(range(20, 81, 10)); ax.set_yticklabels([f'{t}%' for t in range(20, 81, 10)])
    ax.set_xticks(dias); ax.set_xticklabels(rot); limpa(ax, 'y'); ax.tick_params(axis='x', length=3)
    ax.set_ylabel('% dos tweets por polaridade', fontsize=E.FS['base']); ax.set_xlabel('Data de coleta (intervalos semanais)', fontsize=E.FS['pequeno'])
    ax.text(-3.5, 88.5, '19/jun: tarifa revertida', ha='left', va='top', fontsize=E.FS['rotulo'], fontweight='bold', color=INK)
    ax.text(-3.5, 83.6, '→ protestos continuam crescendo', ha='left', va='top', fontsize=E.FS['anot'], color=INK)
    ax.legend(loc='upper right', frameon=False, fontsize=E.FS['base'], labelcolor=INK, handlelength=2.0, borderaxespad=0.2, labelspacing=0.35)
    fig.text(0.02, 0.020, 'Base: cerca de 302.419 tweets. Valores por data: estimativas a partir da tendência descrita pelos autores;\n'
             'o artigo não publica percentuais exatos por intervalo de coleta.\n'
             'Método: Naive Bayes (NLTK); acurácia de 72% a 90% (França e Oliveira, 2014, Tabela 1).',
             fontsize=5.9, color=INK2, va='bottom', ha='left', linespacing=1.3)
    salvar(fig, saida)


FIGS = {1: fig01, 2: fig02, 3: fig03, 5: fig05, 6: fig06, 7: fig07, 8: fig08, 9: fig09, 10: fig10}
NOMES = {1: 'Figura_1_dupla_raiz_exclusao', 2: 'Figura_2_inclusao_acelerada', 3: 'Figura_3_infraestrutura_mobilizacao',
         5: 'Figura_5_dinamica_temporal_tweets', 6: 'Figura_6_corpus_quatro_estudos', 7: 'Figura_7_assimetria_atores',
         8: 'Figura_8_dimensao_geografica', 9: 'Figura_9_hashtags_categorias', 10: 'Figura_10_polaridade_temporal'}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--saida', default=str(config.RESULTADOS / 'figuras_tcc_2013'))
    ap.add_argument('--so', type=int, nargs='*', help='números das figuras a gerar (padrão: todas)')
    args = ap.parse_args()
    pasta = Path(args.saida); pasta.mkdir(parents=True, exist_ok=True)
    for n in (args.so or sorted(FIGS)):
        FIGS[n](pasta / f'{NOMES[n]}.png')
