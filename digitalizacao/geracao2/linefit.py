#!/usr/bin/env python3
"""Estimativa de vértices pelos segmentos de reta entre marcadores (fallback e conferência dos marcadores).

Quando o marcador de uma série está oculto (ou só parcialmente visível), o vértice é estimado procurando a altura que melhor
explica os pixels da série nos segmentos que o ligam aos vizinhos já estimados, ignorando colunas encobertas por séries
desenhadas depois.

Biblioteca (importada pelos passos); não tem execução própria.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geo import ORDER  # noqa: E402

ZONE = 4.5   # px: exclui a zona do marcador (raio 3,5 + 1)


def gap_cols(xa, xb):
    """Colunas inteiras entre dois vértices, sem a zona do marcador em cada ponta."""
    return list(range(int(np.ceil(xa + ZONE)), int(np.floor(xb - ZONE)) + 1))


def support(O, s, x, yl):
    """Amostra bilinear (2 linhas) da observação da série s em (x, yl) e se a posição está ocluída por série posterior."""
    obs = O[s]['obs']
    r = int(np.floor(yl))
    f = yl - r
    v = obs[r, x] * (1 - f) + obs[r + 1, x] * f
    occ = False
    for t in ORDER[ORDER.index(s) + 1:]:
        if O[t]['obs'][r, x] > 0.45 or O[t]['obs'][r + 1, x] > 0.45:
            occ = True
    return float(v), occ


def line_est(O, s, i, xs, yv, geo, grid=None):
    """Estimativa do vértice i da série s ancorada nos vizinhos (yv[i-1], yv[i+1] já estimados). Retorna (y, suporte, ncols)."""
    sides = []
    if i - 1 >= 0 and yv[i - 1] is not None:
        sides.append(('L', xs[i - 1], yv[i - 1], xs[i], gap_cols(xs[i - 1], xs[i])))
    if i + 1 < len(xs) and yv[i + 1] is not None:
        sides.append(('R', xs[i], None, xs[i + 1], gap_cols(xs[i], xs[i + 1])))
    if not sides:
        return None
    cand = np.arange(geo['ytop'] - 2, geo['yb'] + 6, 0.25) if grid is None else grid
    S = np.zeros(len(cand))
    N = np.zeros(len(cand))
    for (side, xa, ya, xb, cols) in sides:
        for x in cols:
            if side == 'L':
                yl = ya + (cand - ya) * (x - xa) / (xb - xa)          # entre o vizinho (xa) e o vértice (xb)
            else:
                yb_ = yv[i + 1]
                yl = cand + (yb_ - cand) * (x - xa) / (xb - xa)       # entre o vértice (xa) e o vizinho (xb)
            for j, y in enumerate(yl):
                if y < geo['ytop'] - 6 or y > geo['yb'] + 8:
                    continue
                v, occ = support(O, s, x, float(y))
                if not occ:
                    S[j] += v
                    N[j] += 1
    ok = N >= 3
    if not ok.any():
        return None
    sc = np.where(ok, S / np.maximum(N, 1), -1)
    j = int(np.argmax(sc))
    return float(cand[j]), float(sc[j]), int(N[j])
