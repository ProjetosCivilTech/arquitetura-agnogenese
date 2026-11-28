#!/usr/bin/env python3
"""Agregados por período e tópico: site (leitura dos gráficos) x corpus do LEMEP (5 veículos do painel) x "fora do corpus".

Para cada tópico (7) e período, soma as contagens do site (valores lidos, arredondados para inteiros) e as do corpus nos mesmos
meses e calcula os percentuais por valência (C, F, N, A). "Fora do corpus" = site menos corpus: peças que o site conta e o corpus
Lava Jato não tem. Períodos: PRE (jan/2014–ago/2015), PRE_A (2014), A2015 (jan–ago/2015), JAN (janela do corpus, set/2015–abr/2018),
POS (mai–dez/2018) e ALL.

Entradas: trabalho/geracao2/valores.json; contagens do corpus (trabalho/ ou data/referencia/).
Saída: trabalho/geracao2/agregados.json (usado por tabelas_csv_site.py) e relatório no terminal.

Uso: python analises_site/agregados_por_periodo.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'digitalizacao'))
import paths  # noqa: E402

MONTHS = paths.MESES
PER = {'PRE': ('2014-01', '2015-08'), 'JAN': ('2015-09', '2018-04'), 'POS': ('2018-05', '2018-12'),
       'PRE_A': ('2014-01', '2014-12'), 'A2015': ('2015-01', '2015-08'), 'ALL': ('2014-01', '2018-12')}
TOP = paths.TOPICOS_G2
KEYS = 'CFNA'


def idx(p):
    a, b = PER[p]
    return MONTHS.index(a), MONTHS.index(b)


def fmt(d):
    return ' / '.join('%5.1f' % d[s] if d[s] is not None else '  -  ' for s in KEYS)


def calcular(NEW, CORP5):
    def site_counts(t):
        # inteiros (arredondados) por mês e valência
        return {s: np.array([round(v) for v in NEW[t]['res'][s]['val']], int) for s in KEYS}

    def corp_counts(t):
        return {s: np.array([CORP5.get(t, {}).get(m, {}).get(s, 0) for m in MONTHS], int) for s in KEYS}

    S = {}
    for t in TOP:
        sc = site_counts(t)
        cc = corp_counts(t)
        S[t] = {}
        for p in PER:
            a, b = idx(p)
            tot = {s: int(sc[s][a:b + 1].sum()) for s in KEYS}
            n = sum(tot.values())
            ctot = {s: int(cc[s][a:b + 1].sum()) for s in KEYS}
            cn = sum(ctot.values())
            rest = {s: tot[s] - ctot[s] for s in KEYS}
            rn = sum(rest.values())
            S[t][p] = dict(n=n, site={s: tot[s] for s in KEYS}, site_pct={s: 100 * tot[s] / n for s in KEYS},
                           cn=cn, corp={s: ctot[s] for s in KEYS}, corp_pct={s: (100 * ctot[s] / cn if cn else None) for s in KEYS},
                           rn=rn, rest_pct={s: (100 * rest[s] / rn if rn > 0 else None) for s in KEYS},
                           focal=(100 * cn / n if n else None))
    return S


def main():
    NEW = paths.ler_json(paths.TRAB_G2 / 'valores.json')
    CORP5 = paths.contagens_corpus()['5veic']
    S = calcular(NEW, CORP5)
    paths.gravar_json(S, paths.TRAB_G2 / 'agregados.json')
    for t in TOP:
        print('==', t, ' (ordem: C / F / N / A, %)')
        for p in ('PRE', 'PRE_A', 'A2015', 'JAN', 'POS'):
            r = S[t][p]
            print('  %-6s site n=%5d  %s | corpus n=%5d  %s | fora do corpus n=%5d  %s | corpus/site=%s' % (
                p, r['n'], fmt(r['site_pct']), r['cn'], fmt(r['corp_pct']), r['rn'], fmt(r['rest_pct']),
                '%.0f%%' % r['focal'] if r['focal'] is not None else '-'))
    print('gravado:', paths.TRAB_G2 / 'agregados.json')


if __name__ == '__main__':
    main()
