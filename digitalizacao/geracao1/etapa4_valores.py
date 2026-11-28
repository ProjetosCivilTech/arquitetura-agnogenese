#!/usr/bin/env python3
"""Etapa 4 (geração 1): valores por vértice (reta como estimativa principal; marcador como reserva) e teste da rede de inteiros.

Para cada tópico, série e mês: y = média das retas à esquerda e à direita (método 'reta'); se não houver reta, o centro do
marcador ('marcador'); senão, sem estimativa. O valor é (y0 - y) / k. A incerteza (sigma, em pixels) combina o erro de
calibração (0,19 px), a discordância entre as retas (mín. 0,12 px; 0,25 se só há uma) e o centro do marcador (0,10 px).
Teste da rede de inteiros: se a calibração está certa, os valores lidos ficam perto de inteiros (distribuição uniforme daria
|fração| média de 0,25); o relatório mostra a mediana e a fração de pontos abaixo de 0,15 e de 0,25.

Entrada: trabalho/geracao1/stage2.json. Saída: trabalho/geracao1/stage4_rows.json.

Uso: python digitalizacao/geracao1/etapa4_valores.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from nucleo import MONTHS  # noqa: E402

KEYS = ['F', 'C', 'N', 'A']
NAMES = {'F': 'Favorável', 'C': 'Contrária', 'N': 'Neutra', 'A': 'Ambivalente'}


def nz(x):
    return [v for v in x if v is not None]


def main():
    S = paths.ler_json(paths.TRAB_G1 / 'stage2.json')
    rows = []
    for topic, T in S.items():
        g = T['geo']
        y0 = g['y0']
        k = g['k']
        for key in KEYS:
            r = T['res'][key]
            yl, yr, ym, am = r['yl'], r['yr'], r['ym'], r['am']
            med_area = np.median([a for a in am if a > 0]) if any(a > 0 for a in am) else 0
            for i in range(18):
                line = nz([yl[i], yr[i]])
                if line:
                    y = float(np.mean(line))
                    method = 'reta'
                    spread = abs(line[0] - line[1]) / 2 if len(line) == 2 else None
                elif ym[i] is not None:
                    y = ym[i]
                    method = 'marcador'
                    spread = None
                else:
                    y = None
                    method = 'nenhum'
                    spread = None
                occl = (ym[i] is None) or (am[i] < 0.8 * med_area)
                sig = np.sqrt(0.19 ** 2 + (max(spread, 0.12) if spread is not None else 0.25) ** 2 + 0.10 ** 2)
                v = None if y is None else (y0 - y) / k
                rows.append(dict(topic=topic, month_end=MONTHS[i], series=NAMES[key], k=k, y_px=y, value_raw=v,
                                 sigma_units=None if y is None else sig / k, method=method, marker_px=ym[i], yl=yl[i], yr=yr[i],
                                 occluded=bool(occl)))
    # teste da rede de inteiros
    for topic in S:
        sel = [r for r in rows if r['topic'] == topic and r['value_raw'] is not None and r['method'] == 'reta']
        fr = np.array([abs(r['value_raw'] - round(r['value_raw'])) for r in sel])
        k = S[topic]['geo']['k']
        print(f"{topic:22s} k={k:.3f} px/un | n={len(fr)} | |fração| mediana {np.median(fr):.3f} média {fr.mean():.3f} | "
              f"%<0.15: {100 * np.mean(fr < 0.15):.0f}% | %<0.25: {100 * np.mean(fr < 0.25):.0f}% | máx {fr.max():.2f}")
    # zeros: onde o valor arredondado = 0, qual o erro em px?
    zs = [(r['topic'], r['series'], r['month_end'], round(r['value_raw'], 2)) for r in rows
          if r['value_raw'] is not None and abs(r['value_raw']) < 0.7 and S[r['topic']]['geo']['k'] > 1.9]
    print('candidatos a zero (k>1.9):', zs)
    paths.gravar_json(rows, paths.TRAB_G1 / 'stage4_rows.json')
    print('linhas:', len(rows), ' sem estimativa:', [(r['topic'], r['series'], r['month_end']) for r in rows if r['y_px'] is None])


if __name__ == '__main__':
    main()
