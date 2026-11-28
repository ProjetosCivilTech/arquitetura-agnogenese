#!/usr/bin/env python3
"""Efeito do cargo no corpus LEMEP (subconjunto Lava Jato): valência por ator antes e depois do afastamento
de Dilma Rousseff (corte: até 11/05/2016 x a partir de 12/05/2016), como na Tabela 5 do TCC.

Uso: python corpus/02_efeito_cargo.py [--corpus CAMINHO] [--saida PASTA]
Saídas (padrão: resultados/efeito_cargo/):
  corpus_efeito_cargo_valencia.csv    distribuição das quatro valências por ator, período e variante (8 variantes)
  corpus_efeito_cargo_contrastes.csv  variação em p.p. com IC95% (Newcombe e bootstrap por mês; 5.000 reamostragens, semente 7)
  corpus_efeito_cargo_cortes.csv      cortes mais finos (interino, set–dez/2016, antes e depois da JBS...), exploratório
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import argumentos, carregar_corpus, pasta_saida  # noqa: E402
import config  # noqa: E402

args = argumentos(__doc__.split('\n')[0])
OUT = pasta_saida(args.saida, config.RESULTADOS / 'efeito_cargo')
df = carregar_corpus(args.corpus)
df['jn'] = df['jornal'].eq('Jornal Nacional')
CUT = pd.Timestamp(config.CORTE_AFASTAMENTO)
VAL = ['Contrária', 'Favorável', 'Neutra', 'Ambivalente']

# rotulo no TCC -> coluna do arquivo. Seis primeiros: definidos a priori (atores do Executivo, do campo do PT e referencia).
ATORES = [
    ('Governo Federal', 'Governo Federal'),
    ('Dilma Rousseff', 'Dilma'),
    ('Michel Temer', 'Michel Temer'),
    ('PT', 'PT'),
    ('Lula', 'Lula'),
    ('Judiciário Federal', 'Judiciário Federal'),
    # complementares (nao entram na tabela do TCC)
    ('MDB', 'MDB'),
    ('Sergio Moro', 'Sergio Moro'),
    ('Polícia Federal', 'Polícia Federal'),
    ('MPF', 'Ministério Público Federal (MPF, PGR)'),
    ('Governo Dilma (tópico)', 'Governo Dilma'),
    ('Governo Temer (tópico)', 'Governo Temer'),
]

NOTICIARIO = config.TIPOS_NOTICIARIO
OPINIAO = config.TIPOS_OPINIAO
FIXOS = config.QUATRO_MAIORES

VARIANTES = {
    'principal (6 veículos, corte 12/05/2016)': lambda d: (d, d.d < CUT, d.d >= CUT),
    'só impressos (sem Jornal Nacional)': lambda d: (d[~d.jn], d[~d.jn].d < CUT, d[~d.jn].d >= CUT),
    '4 veículos presentes em toda a janela': lambda d: (d[d.jornal.isin(FIXOS)], d[d.jornal.isin(FIXOS)].d < CUT, d[d.jornal.isin(FIXOS)].d >= CUT),
    'corte alternativo: depois = a partir de 01/09/2016': lambda d: (d[(d.d < CUT) | (d.d >= '2016-09-01')], d[(d.d < CUT) | (d.d >= '2016-09-01')].d < CUT, d[(d.d < CUT) | (d.d >= '2016-09-01')].d >= '2016-09-01'),
    'janela focal (01/09/2015 a 30/04/2018)': lambda d: (d[(d.d >= '2015-09-01') & (d.d <= '2018-04-30')], d[(d.d >= '2015-09-01') & (d.d <= '2018-04-30')].d < CUT, d[(d.d >= '2015-09-01') & (d.d <= '2018-04-30')].d >= CUT),
    'só noticiário (manchete, chamada, reportagem)': lambda d: (d[d.tipo.isin(NOTICIARIO)], d[d.tipo.isin(NOTICIARIO)].d < CUT, d[d.tipo.isin(NOTICIARIO)].d >= CUT),
    'só opinião (coluna, editorial, artigo)': lambda d: (d[d.tipo.isin(OPINIAO)], d[d.tipo.isin(OPINIAO)].d < CUT, d[d.tipo.isin(OPINIAO)].d >= CUT),
}


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def newcombe(k1, n1, k2, n2):
    """IC95% de p2 - p1 (Newcombe, metodo 10)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p2 - p1
    return d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def dist(sub, col):
    g = sub[sub[col].isin(VAL)]
    n = len(g)
    c = {v: int((g[col] == v).sum()) for v in VAL}
    return g, n, c


def boot_delta(g1, g2, col, B=5000, seed=7):
    """IC95% da variacao em C% por bootstrap de meses (conglomerados); maio/2016 conta como dois conglomerados."""
    rng = np.random.default_rng(seed)
    arrs = []
    for g in (g1, g2):
        ym = g.d.dt.strftime('%Y-%m')
        t = pd.DataFrame({'ym': ym, 'c': (g[col] == 'Contrária').astype(int)})
        a = t.groupby('ym')['c'].agg(['sum', 'count'])
        arrs.append((a['sum'].to_numpy(), a['count'].to_numpy()))
    ps = []
    for (s, n) in arrs:
        k = len(s)
        idx = rng.integers(0, k, (B, k))
        ss, nn = s[idx].sum(1), n[idx].sum(1)
        ps.append(ss / np.maximum(nn, 1))
    d = 100 * (ps[1] - ps[0])
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


rows, contr = [], []
for vname, f in VARIANTES.items():
    sub, m1, m2 = f(df)
    for lab, col in ATORES:
        res = {}
        for per, m in (('antes', m1), ('depois', m2)):
            s = sub[m.values] if hasattr(m, 'values') else sub[m]
            g, n, c = dist(s, col)
            gi = g[~g.jn]
            ni = int(len(gi))
            ci = int((gi[col] == 'Contrária').sum())
            res[per] = (g, n, c, ni, ci)
            rows.append({
                'variante': vname, 'ator': lab, 'periodo': 'até 11/05/2016' if per == 'antes' else ('a partir de 01/09/2016' if 'alternativo' in vname else 'a partir de 12/05/2016'),
                'n': n, 'contraria': c['Contrária'], 'favoravel': c['Favorável'], 'neutra': c['Neutra'], 'ambivalente': c['Ambivalente'],
                'pct_contraria': round(100 * c['Contrária'] / n, 1) if n else None,
                'pct_favoravel': round(100 * c['Favorável'] / n, 1) if n else None,
                'pct_neutra': round(100 * c['Neutra'] / n, 1) if n else None,
                'pct_ambivalente': round(100 * c['Ambivalente'] / n, 1) if n else None,
                'n_jn': n - ni, 'pct_jn_de_n': round(100 * (n - ni) / n, 1) if n else None,
                'n_impressos': ni, 'pct_contraria_impressos': round(100 * ci / ni, 1) if ni else None,
            })
        (g1, n1, c1, ni1, ci1), (g2, n2, c2, ni2, ci2) = res['antes'], res['depois']
        if n1 >= 20 and n2 >= 20:
            lo, hi = newcombe(c1['Contrária'], n1, c2['Contrária'], n2)
            d = 100 * (c2['Contrária'] / n2 - c1['Contrária'] / n1)
            bl, bh = boot_delta(g1, g2, col) if vname.startswith('principal') or vname.startswith('só impressos') else (float('nan'), float('nan'))
            di = 100 * (ci2 / ni2 - ci1 / ni1) if ni1 and ni2 else float('nan')
            contr.append({'variante': vname, 'ator': lab, 'n_antes': n1, 'pct_contraria_antes': round(100 * c1['Contrária'] / n1, 1),
                          'n_depois': n2, 'pct_contraria_depois': round(100 * c2['Contrária'] / n2, 1), 'variacao_pp': round(d, 1),
                          'ic95_newcombe_inf': round(100 * lo, 1), 'ic95_newcombe_sup': round(100 * hi, 1),
                          'ic95_bootstrap_meses_inf': None if math.isnan(bl) else round(bl, 1), 'ic95_bootstrap_meses_sup': None if math.isnan(bh) else round(bh, 1),
                          'variacao_pp_so_impressos': None if math.isnan(di) else round(di, 1)})
        else:
            contr.append({'variante': vname, 'ator': lab, 'n_antes': n1, 'n_depois': n2, 'variacao_pp': None})

# Refinamento: tres periodos (troca de governo em 12/05/2016 e gravacoes da JBS em 17/05/2017, o mesmo marco da Tabela 5 para Aecio)
TRES = [('até 11/05/2016', df.d < CUT), ('12/05/2016 a 16/05/2017', (df.d >= CUT) & (df.d < '2017-05-17')), ('a partir de 17/05/2017', df.d >= '2017-05-17')]
for lab, col in ATORES:
    for per, m in TRES:
        g, n, c = dist(df[m], col)
        gi = g[~g.jn]
        ni = int(len(gi))
        ci = int((gi[col] == 'Contrária').sum())
        rows.append({
            'variante': '3 períodos (cortes em 12/05/2016 e 17/05/2017)', 'ator': lab, 'periodo': per,
            'n': n, 'contraria': c['Contrária'], 'favoravel': c['Favorável'], 'neutra': c['Neutra'], 'ambivalente': c['Ambivalente'],
            'pct_contraria': round(100 * c['Contrária'] / n, 1) if n else None,
            'pct_favoravel': round(100 * c['Favorável'] / n, 1) if n else None,
            'pct_neutra': round(100 * c['Neutra'] / n, 1) if n else None,
            'pct_ambivalente': round(100 * c['Ambivalente'] / n, 1) if n else None,
            'n_jn': n - ni, 'pct_jn_de_n': round(100 * (n - ni) / n, 1) if n else None,
            'n_impressos': ni, 'pct_contraria_impressos': round(100 * ci / ni, 1) if ni else None,
        })

A = pd.DataFrame(rows)
C = pd.DataFrame(contr)
A.to_csv(OUT / 'corpus_efeito_cargo_valencia.csv', sep=';', decimal=',', index=False, encoding='utf-8-sig')
C.to_csv(OUT / 'corpus_efeito_cargo_contrastes.csv', sep=';', decimal=',', index=False, encoding='utf-8-sig')
pd.set_option('display.width', 250, 'display.max_columns', 40, 'display.max_rows', 400)
print(C[C.variante.str.startswith('principal')].to_string(index=False))


# Cortes mais finos (exploratório): onde a variação se concentra (troca de governo, interino, JBS, 2018)
CORTES = [('2015-06-01', '2016-05-11', 'até 11/05/16'), ('2016-05-12', '2016-08-31', '12/05–31/08/16 (interino)'),
          ('2016-09-01', '2016-12-31', 'set–dez/16'), ('2017-01-01', '2017-05-16', 'jan–16/mai/17'),
          ('2017-05-17', '2017-12-31', '17/mai–dez/17 (JBS em diante)'), ('2018-01-01', '2018-12-31', '2018')]
linhas = []
for lab, col in [('Governo Federal', 'Governo Federal'), ('Michel Temer', 'Michel Temer'), ('Dilma Rousseff', 'Dilma'), ('PT', 'PT'),
                 ('Lula', 'Lula'), ('MDB', 'MDB'), ('Judiciário Federal', 'Judiciário Federal')]:
    for a, b, rot in CORTES:
        s = df[(df.d >= a) & (df.d <= b)][col]
        g = s[s.isin(VAL)]
        n = len(g)
        linhas.append({'ator': lab, 'recorte': rot, 'n': n, 'pct_contraria': round(100 * (g == 'Contrária').sum() / max(n, 1), 1),
                       'pct_favoravel': round(100 * (g == 'Favorável').sum() / max(n, 1), 1)})
pd.DataFrame(linhas).to_csv(OUT / 'corpus_efeito_cargo_cortes.csv', sep=';', decimal=',', index=False, encoding='utf-8-sig')
print('gravado em', OUT)
