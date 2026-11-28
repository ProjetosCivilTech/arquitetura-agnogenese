#!/usr/bin/env python3
"""Validação dos moldes de marcador (tmatch.py) contra a leitura "de referência" da geração 1.

Os moldes (círculo, triângulo, quadrado, losango) foram calibrados nos gráficos da geração 1, em que cada ponto foi conferido
um a um (rows_final.json). Este script refaz a leitura por molde nesses mesmos gráficos e mede o desvio vertical (px) em relação
à referência: viés mediano, MAD, fração com erro < 0,5 px e < 1,0 px, separando marcadores sem e com oclusão.

Entradas: trabalho/geracao1/stage2.json e rows_final.json (rode antes digitalizacao/geracao1/executar.py) e os prints da geração 1.
Saída: trabalho/geracao2/validacao_moldes_geracao1.json e relatório no terminal.

Uso: python digitalizacao/geracao2/validar_moldes_geracao1.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
import tmatch  # noqa: E402
from geo import NAMES, ORDER  # noqa: E402
from tmatch import fit_marker, obs_maps  # noqa: E402

TOPICOS_G1 = ['Lula', 'Judiciário Federal', 'Legislativo Federal', 'Política', 'PT', 'Governo Federal']
MONTHS = ['2014-01-31', '2014-02-28', '2014-03-31', '2014-04-30', '2014-05-31', '2014-06-30', '2014-07-31', '2014-08-31',
          '2014-09-30', '2014-10-31', '2014-11-30', '2014-12-31', '2015-01-31', '2015-02-28', '2015-03-31', '2015-04-30',
          '2015-05-31', '2015-06-30']


def run(S2, truth, par=None, topics=None):
    if par:
        for k, v in par.items():
            tmatch.PAR[k].update(v)
    out = []
    for topic in TOPICOS_G1:
        if topics and topic not in topics:
            continue
        a = np.array(Image.open(paths.PRINTS_G1 / paths.ARQUIVO_PRINT[topic]).convert('RGB')).astype(float)
        geo = S2[topic]['geo']
        x0 = S2[topic]['x0']
        dx = S2[topic]['dx']
        O = obs_maps(a)
        for s in ORDER:
            for i in range(18):
                xi = x0 + i * dx
                t = truth[(topic, NAMES[s], MONTHS[i])]
                b = fit_marker(O, s, xi, geo, hint=None)
                out.append(dict(topic=topic, s=s, i=i, fit=b, truth=t['y_px'], k=t['k'], occ=t['occluded'], q=t['quality'],
                                vint=t['value_int']))
    return out


def summarize(out):
    for s in ORDER:
        sel = [o for o in out if o['s'] == s and o['fit'] is not None and o['truth'] is not None and not o['occ']]
        err = np.array([o['fit']['y'] - o['truth'] for o in sel])
        allsel = [o for o in out if o['s'] == s]
        none = sum(1 for o in allsel if o['fit'] is None)
        print(f"{s}: n={len(sel)} (sem oclusão) | viés mediano {np.median(err):+.2f} px | MAD {np.median(np.abs(err - np.median(err))):.2f} | "
              f"|e|<0.5: {100 * np.mean(np.abs(err) < 0.5):.0f}% | <1.0: {100 * np.mean(np.abs(err) < 1.0):.0f}% | máx {np.max(np.abs(err)):.2f} | sem ajuste {none}")
        sel2 = [o for o in out if o['s'] == s and o['fit'] is not None and o['truth'] is not None and o['occ']]
        if sel2:
            err2 = np.array([o['fit']['y'] - o['truth'] for o in sel2])
            print(f"    ocluídos: n={len(sel2)} | viés {np.median(err2):+.2f} | |e|<0.5: {100 * np.mean(np.abs(err2) < 0.5):.0f}% | "
                  f"<1.0: {100 * np.mean(np.abs(err2) < 1.0):.0f}% | <2.0: {100 * np.mean(np.abs(err2) < 2.0):.0f}%")


def main():
    S2 = paths.ler_json(paths.TRAB_G1 / 'stage2.json')
    rows = paths.ler_json(paths.TRAB_G1 / 'rows_final.json')
    truth = {(r['topic'], r['series'], r['month_end']): r for r in rows}
    out = run(S2, truth)
    summarize(out)
    paths.gravar_json(out, paths.TRAB_G2 / 'validacao_moldes_geracao1.json')
    print('gravado:', paths.TRAB_G2 / 'validacao_moldes_geracao1.json')


if __name__ == '__main__':
    main()
