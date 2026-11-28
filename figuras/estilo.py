"""Estilo comum das figuras do TCC (capítulos de contexto e de 2013).

Paleta categórica validada (referência do método de visualização: ordem fixa, nunca reciclada):
azul, laranja, aqua, amarelo, magenta, verde, violeta, vermelho. Texto sempre em tons de tinta (nunca na cor da série);
a identidade da série é dada pela cor + marcador/traço + rótulo direto. Largura = 14,82 cm (largura útil do TCC);
altura definida em cada figura. 300 dpi, fundo branco, DejaVu Sans.
"""
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402

LARG_CM = 14.82
LARG_IN = LARG_CM / 2.54

SURF = '#ffffff'
INK, INK2, MUTED, GRID, BASEC = '#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7'
AZUL, LARANJA, AQUA, AMARELO = '#2a78d6', '#eb6834', '#1baf7a', '#eda100'
MAGENTA, VERDE, VIOLETA, VERMELHO = '#e87ba4', '#008300', '#6250d6', '#e34948'
AZUL_CLARO = '#9ec5f4'          # degrau 200 da rampa azul (preenchimentos)

FS = dict(base=7.0, pequeno=6.4, anot=6.6, titulo=7.8, rotulo=7.2)


def tinta(hex_cor, alfa):
    """Mistura a cor com o branco (preenchimento claro sem transparência)."""
    r, g, b = to_rgb(hex_cor)
    return (1 - alfa + alfa * r, 1 - alfa + alfa * g, 1 - alfa + alfa * b)


def pt(x, casas=1):
    """Número em pt-BR (vírgula decimal)."""
    return f'{x:.{casas}f}'.replace('.', ',')


def milhar(n):
    return f'{int(n):,}'.replace(',', '.')


def aplicar():
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': FS['base'], 'axes.edgecolor': BASEC,
                         'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2, 'text.color': INK,
                         'axes.linewidth': 0.9, 'axes.unicode_minus': False})


def nova_figura(altura_cm):
    aplicar()
    return plt.figure(figsize=(LARG_IN, altura_cm / 2.54), dpi=300, facecolor=SURF)


def limpa(ax, grade='y', esq=True):
    """Remove bordas superior/direita, grade discreta, eixos recessivos."""
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.spines['left'].set_color(BASEC)
    ax.spines['left'].set_visible(esq)
    ax.spines['bottom'].set_color(BASEC)
    ax.set_axisbelow(True)
    if grade in ('y', 'xy'):
        ax.grid(axis='y', color=GRID, lw=0.7)
    if grade in ('x', 'xy'):
        ax.grid(axis='x', color=GRID, lw=0.7)
    ax.tick_params(axis='both', length=2.6, width=0.7, color=BASEC, labelsize=FS['base'])


def titulo_painel(ax, txt, pad=6, loc='left'):
    ax.set_title(txt, loc=loc, fontsize=FS['titulo'], fontweight='bold', color=INK, pad=pad)


def caixa(ax, txt, xy, xytext, ha='left', va='center', fs=None, ec=MUTED, rad=0.0, textcoords='data', xycoords='data', seta=True,
          lw=0.7, pad=0.32, z=8, **kw):
    """Chamada de texto em caixa branca com seta fina para o ponto `xy` (texto em tinta)."""
    props = dict(arrowstyle='-|>', color=INK2, lw=0.8, shrinkA=1, shrinkB=3, mutation_scale=6,
                 connectionstyle=f'arc3,rad={rad}') if seta else None
    return ax.annotate(txt, xy=xy, xycoords=xycoords, xytext=xytext, textcoords=textcoords, ha=ha, va=va,
                       fontsize=fs or FS['anot'], color=INK, linespacing=1.25, zorder=z,
                       bbox=dict(boxstyle=f'round,pad={pad}', fc='white', ec=ec, lw=lw), arrowprops=props, **kw)


def rotulo(ax, x, y, txt, dx=0, dy=6, ha='center', va='bottom', fs=None, bold=True, cor=INK, z=9, **kw):
    """Rótulo de valor deslocado em pontos a partir do ponto de dados (x, y)."""
    return ax.annotate(txt, (x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va=va, fontsize=fs or FS['rotulo'],
                       fontweight='bold' if bold else 'normal', color=cor, zorder=z, **kw)


def salvar(fig, caminho):
    fig.savefig(caminho, dpi=300, facecolor=SURF)
    plt.close(fig)
    print('gravado:', caminho)
