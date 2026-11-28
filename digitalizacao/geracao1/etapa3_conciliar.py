#!/usr/bin/env python3
"""Etapa 3 (geração 1): concilia as estimativas (reta à esquerda, reta à direita e marcador) de cada vértice.

Para cada série, mede o deslocamento vertical entre o centro do marcador e a média das retas (mediana e MAD, só nos marcadores
de área completa), lista os marcadores discrepantes (> 1 px) e os vértices sem estimativa de reta. É um relatório de diagnóstico
que sustenta o uso da reta como estimativa principal na etapa 4 (o marcador pode estar parcialmente oculto).

Entrada: trabalho/geracao1/stage2.json. Sem saída em arquivo.

Uso: python digitalizacao/geracao1/etapa3_conciliar.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

KEYS = ['F', 'C', 'N', 'A']


def nz(x):
    return [v for v in x if v is not None]


def main():
    S = paths.ler_json(paths.TRAB_G1 / 'stage2.json')
    for topic, T in S.items():
        g = T['geo']
        k = g['k']
        print('==', topic, 'k=%.4f px/un' % k)
        for key in KEYS:
            r = T['res'][key]
            yl, yr, ym, am = r['yl'], r['yr'], r['ym'], r['am']
            diffs = []
            for i in range(18):
                line = nz([yl[i], yr[i]])
                if line and ym[i] is not None:
                    diffs.append((i, ym[i] - np.mean(line), am[i]))
            if diffs:
                d = np.array([x[1] for x in diffs])
                ar = np.array([x[2] for x in diffs])
                full = ar >= np.median(ar) * 0.9
                med = np.median(d[full]) if full.sum() else np.nan
                mad = np.median(np.abs(d[full] - med)) if full.sum() else np.nan
                print(f'  {key}: marcador-reta mediana {med:+.2f}px (MAD {mad:.2f}; n={full.sum()}/{len(d)}) | discrepantes >1px: ',
                      [(x[0], round(float(x[1]), 2), x[2]) for x in diffs if abs(x[1] - med) > 1.0])
            miss = [i for i in range(18) if not nz([yl[i], yr[i]])]
            if miss:
                print('     sem estimativa de reta nos vértices:', miss, '| marcador:',
                      [None if ym[i] is None else round(ym[i], 1) for i in miss])


if __name__ == '__main__':
    main()
