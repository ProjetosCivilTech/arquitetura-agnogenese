#!/usr/bin/env python3
"""Série mensal do corpus (volume de peças; valência Contrária a Lula, PT e Governo Federal) e redesenho das Figuras 14 e 15
do TCC a partir do corpus do LEMEP.

ATENÇÃO: as Figuras 14 e 15 que estão no TCC foram inseridas como imagens prontas. Este script as redesenha a partir dos dados
(a série confere, mês a mês, com serie_mensal_figuras_14_15.csv), com a mesma paleta e o mesmo conteúdo, mas o código original
das imagens não estava disponível; pequenas diferenças de desenho são esperadas. O painel B da Figura 14 usa as três leituras
do Datafolha citadas no texto do TCC (data/referencia/datafolha_corrupcao.csv), que não vêm do corpus.

Uso: python corpus/03_series_mensais_figuras_14_15.py [--corpus CAMINHO] [--saida PASTA]
Saídas (padrão: resultados/series_e_figuras_14_15/): serie_mensal_figuras_14_15.csv, Figura_14_agenda_setting.png, Figura_15_valencia_mensal.png
"""
import csv
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import argumentos, carregar_corpus, pasta_saida  # noqa: E402
import config  # noqa: E402

args = argumentos(__doc__.split('\n')[0])
OUT = pasta_saida(args.saida, config.RESULTADOS / 'series_e_figuras_14_15')
df = carregar_corpus(args.corpus)
V = config.VALENCIAS
MESES = pd.period_range('2015-09', '2018-04', freq='M')

# ------------------------------------------------------------------------------------------------ série mensal
linhas = []
for m in MESES:
    g = df[df.ym == m]
    r = {'mes': str(m), 'pecas': len(g)}
    for col, k in (('Lula', 'lula'), ('PT', 'pt'), ('Governo Federal', 'gf')):
        s = g[col][g[col].isin(V)]
        r[f'{k}_n'] = int(len(s))
        r[f'{k}_contraria_n'] = int((s == 'Contrária').sum())
        r[f'{k}_contraria_pct'] = round(100 * float((s == 'Contrária').mean()), 1) if len(s) else None
    linhas.append(r)
S = pd.DataFrame(linhas).set_index('mes')
with open(OUT / 'serie_mensal_figuras_14_15.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['mes', 'pecas', 'lula_n', 'lula_contraria_n', 'lula_contraria_pct', 'pt_n', 'pt_contraria_n', 'pt_contraria_pct',
                'gf_n', 'gf_contraria_n', 'gf_contraria_pct'])
    for mes, r in S.iterrows():
        w.writerow([mes, int(r.pecas)] + sum(([int(r[f'{k}_n']), int(r[f'{k}_contraria_n']), f"{r[f'{k}_contraria_pct']:.1f}".replace('.', ',')]
                                               for k in ('lula', 'pt', 'gf')), []))

# ------------------------------------------------------------------------------------------------ estilo comum
SURF = '#ffffff'; INK = '#0b0b0b'; INK2 = '#52514e'; MUTED = '#898781'; GRID = '#e1e0d9'; BASEC = '#c3c2b7'
BAR = '#b9b7ae'; BARDARK = '#3a3935'; BAND = '#f4f3ef'
BLUE = '#2a78d6'; GREEN = '#1baf7a'; ORANGE = '#eb6834'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 6.6, 'axes.edgecolor': BASEC, 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.linewidth': 0.9})
MES_ABREV = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']


def rot_mes(ym):
    a, m = ym.split('-')
    return f'{MES_ABREV[int(m) - 1]}/{a[2:]}'


def limpa(ax, grade=True):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.spines['left'].set_color(BASEC)
    ax.tick_params(axis='y', length=0)
    if grade:
        ax.grid(axis='y', color=GRID, lw=0.8)
        ax.set_axisbelow(True)


def idx(ym, base='2015-01'):
    """Posição de um mês no eixo x, em meses a partir de jan/2015."""
    return (pd.Period(ym, 'M') - pd.Period(base, 'M')).n


# ------------------------------------------------------------------------------------------------ Figura 14
def figura_14():
    dfk = pd.read_csv(config.REFERENCIA / 'datafolha_corrupcao.csv', sep=';', encoding='utf-8-sig')
    fig = plt.figure(figsize=(5.83, 3.75), dpi=300, facecolor=SURF)
    gs = fig.add_gridspec(2, 1, height_ratios=[2.6045, 1.0], hspace=0.3036, left=0.0949, right=0.9863, top=0.9253, bottom=0.0951)
    a = fig.add_subplot(gs[0]); b = fig.add_subplot(gs[1])
    x0, x1 = -1.47, 39.55
    vol = {m: int(S.loc[m, 'pecas']) for m in S.index}
    xs = np.array([idx(m) for m in vol]); ys = np.array(list(vol.values()))
    datas = set(dfk.mes)
    cor = [BARDARK if m in datas else BAR for m in vol]
    for ax in (a, b):
        ax.axvspan(x0, 7.53, color=BAND, lw=0, zorder=0)
        ax.set_xlim(x0, x1)
    a.bar(xs, ys, width=0.79, color=cor, zorder=2)
    a.set_ylim(0, 540); a.set_yticks(range(0, 501, 100))
    limpa(a)
    a.set_ylabel('Peças por mês', fontsize=7)
    a.set_xticks(range(-1, 40), minor=False); a.set_xticklabels([]); a.tick_params(axis='x', length=2.2, color=BASEC)
    a.text(3.0, 365, 'sem peças no\narquivo\n(jornais a partir\nde 17/08/2015)', ha='center', va='center', fontsize=6.4, color=MUTED, linespacing=1.25)
    for m, v in vol.items():
        if m in datas:
            a.text(idx(m), v + 9, str(v), ha='center', va='bottom', fontsize=7, fontweight='bold', color=INK, zorder=4)
    for m in ('2016-03', '2017-05'):
        a.text(idx(m), vol[m] + 9, str(vol[m]), ha='center', va='bottom', fontsize=7, color=INK, zorder=4)
    a.add_patch(plt.Rectangle((31.58, 487), 0.63, 26, color=BARDARK, zorder=3, clip_on=False))
    a.text(32.55, 500, 'meses das leituras\ndo Datafolha', ha='left', va='center', fontsize=6.6, color=INK2, linespacing=1.2)
    a.set_title('A. Peças do subconjunto "Operação Lava Jato" do LEMEP, por mês (seis veículos)', loc='left', fontsize=7.2, fontweight='bold', color=INK, pad=11.5)

    xk = np.array([idx(m) for m in dfk.mes]); yk = dfk.pct_corrupcao_maior_problema.values.astype(float)
    b.plot(xk, yk, color=INK2, lw=1.25, zorder=3, solid_capstyle='round')
    b.scatter(xk, yk, s=22, color=INK, edgecolor='white', linewidth=0.8, zorder=4)
    for i, (xx, yy) in enumerate(zip(xk, yk)):
        if i == 0:       # primeira leitura (dez/2014): rótulo à direita do ponto, para não encostar no eixo
            b.text(xx + 0.3, yy + 4.6, f'{int(yy)}%', ha='left', va='bottom', fontsize=7, fontweight='bold', color=INK)
        else:
            b.text(xx, yy + 4.8, f'{int(yy)}%', ha='center', va='bottom', fontsize=7, fontweight='bold', color=INK)
    b.text(xk[0] + 0.9, yk[0] + 1.0, 'dez/2014', ha='left', va='center', fontsize=6.4, color=MUTED)
    b.set_ylim(0, 46); b.set_yticks([0, 10, 20, 30, 40])
    limpa(b)
    b.set_ylabel('% das respostas', fontsize=7)
    ticks = [idx(f'{a_}-{m:02d}') for a_ in (2015, 2016, 2017, 2018) for m in (1, 7) if idx(f'{a_}-{m:02d}') <= 39]
    b.set_xticks(ticks); b.set_xticklabels([rot_mes(str(pd.Period('2015-01', 'M') + t)) for t in ticks], fontsize=6.5)
    b.set_xticks(range(-1, 40), minor=True); b.tick_params(axis='x', length=2.8); b.tick_params(axis='x', which='minor', length=1.6, color=BASEC)
    b.set_title('B. Datafolha: corrupção como o maior problema do país (% das respostas)', loc='left', fontsize=7.2, fontweight='bold', color=INK, pad=6.5)
    fig.savefig(OUT / 'Figura_14_agenda_setting.png', dpi=300, facecolor=SURF)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ Figura 15
MARCOS = [('2016-03', 'mar/2016: condução de Lula (4/3) e áudios (16/3)'), ('2016-05', 'mai/2016: afastamento de Dilma Rousseff (12/5)'),
          ('2017-05', 'mai/2017: depoimento a Moro (10/5) e JBS (17–18/5)'), ('2017-07', 'jul/2017: sentença do triplex (12/7)'),
          ('2018-01', 'jan/2018: TRF-4 confirma e amplia a condenação (24/1)'), ('2018-04', 'abr/2018: prisão de Lula (7/4)')]


def figura_15():
    fig = plt.figure(figsize=(5.83, 5.15), dpi=300, facecolor=SURF)
    gs = fig.add_gridspec(2, 1, height_ratios=[0.2745, 0.3320], hspace=0.2367, left=0.0949, right=0.9863, top=0.8751, bottom=0.1968)
    a = fig.add_subplot(gs[0]); b = fig.add_subplot(gs[1])
    n = len(S); x = np.arange(n)
    mpos = {m: list(S.index).index(m) for m, _ in MARCOS}
    a.bar(x, S.lula_contraria_n.values, width=0.78, color=BLUE, zorder=2)
    a.set_ylim(0, 215); a.set_yticks(range(0, 201, 50)); a.set_xlim(-0.8, n - 0.2)
    limpa(a); a.set_ylabel('Peças por mês', fontsize=7)
    a.set_xticks(x); a.set_xticklabels([]); a.tick_params(axis='x', length=2.2, color=BASEC)
    a.set_title('A. Peças com valência Contrária a Lula, por mês', loc='left', fontsize=7.2, fontweight='bold', color=INK, pad=31)
    for m, v in (('2016-03', 190), ('2017-05', 147)):
        a.text(mpos[m] + 0.55, v + 3, str(v), ha='left', va='bottom', fontsize=7, fontweight='bold', color=INK, zorder=5)
    for m in ('2017-07', '2018-01', '2018-04'):
        a.text(mpos[m], int(S.loc[m, 'lula_contraria_n']) + 3, str(int(S.loc[m, 'lula_contraria_n'])), ha='center', va='bottom', fontsize=6.8, color=INK2)

    cores = {'lula': BLUE, 'pt': ORANGE, 'gf': GREEN}; nomes = {'lula': 'Lula', 'pt': 'PT', 'gf': 'Governo Federal'}
    for k in ('lula', 'pt', 'gf'):
        y = S[f'{k}_contraria_pct'].values.astype(float)
        b.plot(x, y, color=cores[k], lw=1.6, label=nomes[k], zorder=3, solid_capstyle='round')
        b.scatter([x[-1]], [y[-1]], s=14, color=cores[k], edgecolor='white', linewidth=0.9, zorder=4)   # abr/2018: mês incompleto (arquivo até 26/04–06/05)
    b.set_ylim(0, 105); b.set_yticks([0, 25, 50, 75, 100]); b.set_xlim(-0.8, n - 0.2)
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'{int(v)}%' if v == 100 else f'{int(v)}'))
    limpa(b)
    b.set_ylabel('% das peças codificadas', fontsize=7)
    ticks = [list(S.index).index(m) for m in ('2015-09', '2016-01', '2016-07', '2017-01', '2017-07', '2018-01')]
    b.set_xticks(ticks); b.set_xticklabels([rot_mes(S.index[t]) for t in ticks], fontsize=6.5)
    b.set_xticks(x, minor=True); b.tick_params(axis='x', length=2.8); b.tick_params(axis='x', which='minor', length=1.6, color=BASEC)
    b.set_title('B. Proporção de valência Contrária entre as peças com valência codificada para o ator', loc='left', fontsize=7.2,
                fontweight='bold', color=INK, pad=11)
    # destaques do Governo Federal
    gf = S.gf_contraria_pct.values.astype(float)
    jo = [list(S.index).index(m) for m in ('2016-07', '2016-08', '2016-09', '2016-10')]
    imin = jo[int(np.argmin(gf[jo]))]
    b.annotate('Governo Federal sob Temer:\n30,4% a 40,0% (jul–out/2016)', xy=(imin, gf[imin]), xytext=(imin + 3.3, 7), fontsize=6.2, color=INK,
               ha='left', va='bottom', arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.7, shrinkA=1, shrinkB=1), zorder=6)
    imai = list(S.index).index('2017-05')
    b.annotate('Governo Federal: 82,8%\n(mai/2017)', xy=(imai, gf[imai]), xytext=(imai + 0.3, 30), fontsize=6.2, color=INK,
               ha='left', va='bottom', arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.7, shrinkA=1, shrinkB=1), zorder=6)
    b.legend(loc='lower left', frameon=False, ncol=3, fontsize=6.6, labelcolor=INK, handlelength=1.9, columnspacing=1.5, borderaxespad=0.2)
    # marcos: linhas verticais nos dois painéis e círculos numerados sobre o painel A
    for i, (m, _) in enumerate(MARCOS, start=1):
        for ax in (a, b):
            ax.axvline(mpos[m], color=BASEC, lw=1.1, zorder=1)
        a.text(mpos[m], 229, str(i), ha='center', va='center', fontsize=6.4, fontweight='bold', color='white', clip_on=False, zorder=7,
               bbox=dict(boxstyle='circle,pad=0.25', fc=INK, ec=INK, lw=0.5))
    # legenda dos marcos
    fig.text(0.0949, 0.1178, 'Marcos do processo (linhas verticais)', fontsize=6.6, fontweight='bold', color=INK, ha='left', va='center')
    for i, (m, txt) in enumerate(MARCOS):
        col, row = i // 3, i % 3
        xx = 0.1035 + col * 0.4637; yy = 0.0874 - row * 0.0337
        fig.text(xx, yy, str(i + 1), fontsize=5.8, fontweight='bold', color='white', ha='center', va='center',
                 bbox=dict(boxstyle='circle,pad=0.25', fc=INK, ec=INK, lw=0.5))
        fig.text(xx + 0.0183, yy, txt, fontsize=6.0, color=INK2, ha='left', va='center')
    fig.savefig(OUT / 'Figura_15_valencia_mensal.png', dpi=300, facecolor=SURF)
    plt.close(fig)


figura_14()
figura_15()
print('gravado em', OUT)
