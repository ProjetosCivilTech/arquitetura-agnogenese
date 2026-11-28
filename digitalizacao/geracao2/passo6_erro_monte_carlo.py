#!/usr/bin/env python3
"""Passo 6 (geração 2): erro de leitura nos percentuais da tabela, por Monte Carlo.

Cada ponto lido recebe um ruído normal com o sigma do seu método de leitura (marcador forte/parcial/segmento/oculto), mais um
erro sistemático de calibração comum a todo o gráfico (deslocamento de y0 com dp de 0,10 px e escala com dp de 0,1%); os valores
são arredondados para inteiros (a contagem real é inteira) e os percentuais por período são recalculados. N = 3.000 simulações,
semente fixa. O resultado é a largura total do intervalo de 95% (2,5%–97,5%) de cada percentual da tabela.

Entradas: trabalho/geracao2/valores.json e contagens do corpus. Saída: resultados/site_manchetometro/erro_monte_carlo.json
(inclui o resumo `_resumo.maior_largura_ic95_pp`: largura total máxima do IC95%, em pontos percentuais).

Uso: python digitalizacao/geracao2/passo6_erro_monte_carlo.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

SEMENTE = 20261122
N = 3000
M = paths.MESES
PER = {'PRE': ('2014-01', '2015-08'), 'JAN': ('2015-09', '2018-04'), 'POS': ('2018-05', '2018-12')}
TOP = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']
KEYS = 'CFNA'


def idx(p):
    a, b = PER[p]
    return M.index(a), M.index(b)


def main():
    rng = np.random.default_rng(SEMENTE)
    NEW = paths.ler_json(paths.TRAB_G2 / 'valores.json')
    CORP = paths.contagens_corpus()['5veic']
    out = {}
    for t in TOP:
        T = NEW[t]
        g = T['geo']
        val = np.array([[T['res'][s]['val'][i] for i in range(60)] for s in KEYS], float)       # 4x60
        sig = np.array([[T['res'][s]['sig_units'][i] for i in range(60)] for s in KEYS], float)
        kr = g['kr']
        corp = np.array([[CORP.get(t, {}).get(m, {}).get(s, 0) for m in M] for s in KEYS], float)
        res = {p: {'pre': [], 'corp': [], 'rest': []} for p in PER}
        for _ in range(N):
            e = rng.normal(0, 1, val.shape) * sig
            # erro sistemático: deslocamento de y0 (0,10 px) e escala (0,1%)
            dy = rng.normal(0, 0.10)
            db = rng.normal(0, 0.001)
            v = (val * kr + dy) / (kr * (1 + db)) + e
            v = np.maximum(v, 0)
            v = np.round(v)
            for p, (a, b) in ((p, idx(p)) for p in PER):
                site = v[:, a:b + 1].sum(axis=1)
                n = site.sum()
                c = corp[:, a:b + 1].sum(axis=1)
                rest = site - c
                res[p]['pre'].append(100 * site / n)
                if c.sum() > 0:
                    res[p]['corp'].append(100 * c / c.sum())
                if rest.sum() > 0:
                    res[p]['rest'].append(100 * rest / rest.sum())
                res[p].setdefault('n', []).append(n)
                res[p].setdefault('nrest', []).append(rest.sum())
        out[t] = {}
        for p in PER:
            pre = np.array(res[p]['pre'])
            rest = np.array(res[p]['rest']) if res[p]['rest'] else None
            out[t][p] = dict(site_sd=pre.std(axis=0).tolist(),
                             site_ci=(np.percentile(pre, 97.5, axis=0) - np.percentile(pre, 2.5, axis=0)).tolist(),
                             rest_sd=None if rest is None else rest.std(axis=0).tolist(),
                             rest_ci=None if rest is None else (np.percentile(rest, 97.5, axis=0) - np.percentile(rest, 2.5, axis=0)).tolist(),
                             n_sd=float(np.std(res[p]['n'])), n_rel=float(np.std(res[p]['n']) / np.mean(res[p]['n'])),
                             nrest_rel=float(np.std(res[p]['nrest']) / max(np.mean(res[p]['nrest']), 1)))
        print(t)
        for p in ('PRE', 'JAN'):
            o = out[t][p]
            print('   %-3s site: IC95%% (largura total) por valência C/F/N/A = %s pp | n: dp %.1f (%.2f%%) | fora do corpus: %s' % (
                p, ' / '.join('%.2f' % w for w in o['site_ci']), o['n_sd'], 100 * o['n_rel'],
                'n/d' if o['rest_ci'] is None else ' / '.join('%.2f' % w for w in o['rest_ci'])))
    allw = ([w for t in out for p in ('PRE', 'JAN') for w in out[t][p]['site_ci']]
            + [w for t in out for p in ('JAN',) if out[t][p]['rest_ci'] for w in out[t][p]['rest_ci']])
    print('\nmaior largura total do IC95%% em qualquer célula da tabela: %.2f pp (=> +-%.2f pp)' % (max(allw), max(allw) / 2))
    out['_resumo'] = dict(maior_largura_ic95_pp=max(allw), semente=SEMENTE, simulacoes=N)
    saida = paths.pasta(paths.SAIDA_SITE) / 'erro_monte_carlo.json'
    paths.gravar_json(out, saida)
    print('gravado:', saida)


if __name__ == '__main__':
    main()
