#!/usr/bin/env python3
"""Etapa 0 (geração 1): exploração das linhas de grade e da linha de base de cada gráfico (diagnóstico, sem saída em arquivo).

Para cada print, lista os grupos de linhas de pixels cinza que atravessam o gráfico (linhas de grade), a luminosidade média e a
extensão horizontal, e as linhas escuras (eixo). Foi o ponto de partida para escolher os limiares de `nucleo.calibrate_y`.

Uso: python digitalizacao/geracao1/etapa0_explorar_grade.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

for nome, topico in [('Lula', 'Lula'), ('Judiciario', 'Judiciário Federal'), ('Legislativo', 'Legislativo Federal'),
                     ('Politica', 'Política'), ('PT', 'PT'), ('Governo', 'Governo Federal')]:
    a = np.array(Image.open(paths.PRINTS_G1 / paths.ARQUIVO_PRINT[topico]).convert('RGB')).astype(int)
    H, W, _ = a.shape
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    lum = a.mean(axis=2)
    neutral = (mx - mn) <= 10
    gray = neutral & (lum < 250) & (lum > 100)
    rows = gray.sum(axis=1)
    print('==', nome, a.shape)
    cand = [(y, int(rows[y])) for y in range(H) if rows[y] > 350]
    groups = []
    for y, c in cand:
        if groups and y - groups[-1][-1][0] <= 1:
            groups[-1].append((y, c))
        else:
            groups.append([(y, c)])
    for g in groups:
        ys = [y for y, _ in g]
        cs = [c for _, c in g]
        ml = np.mean([lum[y][gray[y]].mean() for y in ys])
        xs = np.nonzero(gray[ys[len(ys) // 2]])[0]
        print(f'  linhas {ys[0]}-{ys[-1]} contagens {cs} lum. média {ml:.0f} x[{xs.min()},{xs.max()}]')
    dark = (lum < 110) & neutral
    drows = dark.sum(axis=1)
    dc = [(y, int(drows[y])) for y in range(H) if drows[y] > 300]
    print('  linhas escuras', dc[:10])
