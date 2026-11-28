#!/usr/bin/env python3
"""Etapa 1 (geração 1): calibração do eixo y, marcadores por cor e rede de posições x (18 meses) de cada gráfico.

Saída: trabalho/geracao1/stage1.json (geometria e componentes por série; diagnóstico — a etapa 2 refaz a geometria).

Uso: python digitalizacao/geracao1/etapa1_calibrar_e_marcadores.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from nucleo import CHARTS, SERIES, calibrate_y, carregar, find_markers, fit_x  # noqa: E402


def main():
    allres = {}
    for ch in CHARTS:
        a = carregar(ch)
        geo = calibrate_y(a, ch['vmax'], ch['minor'])
        comps = {}
        for key, name, col in SERIES:
            comps[key], _ = find_markers(a, col, geo)
        x0, dx, xrms, nx = fit_x(comps, geo)
        geo.update(x0=x0, dx=dx, xrms=xrms, nx=nx)
        allres[ch['topic']] = dict(geo=geo, comps=comps)
        print('==', ch['topic'], 'y0=%.2f k=%.4f px/un rms_grade=%.2f | x0=%.2f dx=%.3f xrms=%.2f n=%d' % (
            geo['y0'], geo['k'], geo['rms'], x0, dx, xrms, nx))
        for key, name, col in SERIES:
            ar = [c_['area'] for c_ in comps[key]]
            print('   ', key, 'n comps', len(comps[key]), 'áreas', sorted(ar)[:3], '...', sorted(ar)[-3:], 'mediana', np.median(ar))
    destino = paths.pasta(paths.TRAB_G1) / 'stage1.json'
    destino.write_text(json.dumps(allres, indent=1), encoding='utf-8')
    print('gravado:', destino)


if __name__ == '__main__':
    main()
