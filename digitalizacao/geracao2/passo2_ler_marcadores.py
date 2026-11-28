#!/usr/bin/env python3
"""Passo 2 (geração 2): leitura dos marcadores (casamento de molde) em cada mês, série e gráfico.

Para cada tópico (7), valência (4) e mês (60), ajusta o centro vertical do marcador (tmatch.fit_marker) e converte em valor
pela calibração do eixo y. A leitura é 'strong' (marcador bem explicado e visível) ou 'weak' (parcialmente oculto). O relatório
mostra, para os marcadores fortes, quanto os valores lidos se aproximam de inteiros: a contagem real é inteira, então a
proximidade da rede de inteiros é um teste de acerto da calibração.
Entrada: trabalho/geracao2/rede_x.json (passo 1). Saída: trabalho/geracao2/marcadores.json.

Uso: python digitalizacao/geracao2/passo2_ler_marcadores.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from geo import CH, ORDER, calib, load  # noqa: E402
from tmatch import fit_marker, obs_maps  # noqa: E402

NC = 60


def run_topic(t, lat):
    c = CH[t]
    a = load(c['file'])
    g = calib(a, c['vmax'], c['minor'])
    x0, dx = lat[t]['x0'], lat[t]['dx']
    O = obs_maps(a)
    rows = []
    for s in ORDER:
        for i in range(NC):
            xi = x0 + i * dx
            b = fit_marker(O, s, xi, g)
            if b is None:
                rows.append(dict(topic=t, s=s, i=i, y=None, val=None, status='none', e=None, vis=None))
                continue
            strong = not (b['e'] < 0.8 or b['vis'] < 8)
            val = (g['y0'] - b['y']) / g['k']
            rows.append(dict(topic=t, s=s, i=i, y=b['y'], val=val, status='strong' if strong else 'weak', e=b['e'], vis=b['vis'],
                             loss=b['loss']))
    return g, rows


def main():
    lat = paths.ler_json(paths.TRAB_G2 / 'rede_x.json')
    ALL = {}
    for t in CH:
        g, rows = run_topic(t, lat)
        ALL[t] = dict(geo=g, rows=rows)
        print('==', t, 'k=%.3f px/un' % g['k'])
        for s in ORDER:
            rs = [r for r in rows if r['s'] == s]
            ns = sum(r['status'] == 'strong' for r in rs)
            nw = sum(r['status'] == 'weak' for r in rs)
            nn = sum(r['status'] == 'none' for r in rs)
            v = np.array([r['val'] for r in rs if r['status'] == 'strong'])
            fr = np.abs(v - np.round(v))
            print(f"   {s}: fortes {ns:2d} | fracos {nw:2d} | sem ajuste {nn:2d} | rede de inteiros (fortes): "
                  f"|frac|<0.15: {100 * np.mean(fr < 0.15):3.0f}%  <0.25: {100 * np.mean(fr < 0.25):3.0f}%  mediana {np.median(fr):.2f}")
    paths.gravar_json(ALL, paths.TRAB_G2 / 'marcadores.json')
    print('gravado:', paths.TRAB_G2 / 'marcadores.json')


if __name__ == '__main__':
    main()
