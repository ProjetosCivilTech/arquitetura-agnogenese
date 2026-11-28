#!/usr/bin/env python3
"""Núcleo da geração 1 (6 gráficos do site, jan/2014–jun/2015, 18 meses): constantes e funções compartilhadas pelas etapas.

Método: (1) calibração do eixo y pelas linhas de grade; (2) marcadores por cor (abertura morfológica); (3) ajuste independente dos
segmentos de reta entre marcadores; (4) conciliação e testes (rede de inteiros).

Biblioteca (importada pelas etapas); não tem execução própria.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

BG = np.array([255, 251, 246], float)                                  # cor de fundo dos gráficos do site
SERIES = [('F', 'Favorável', (51, 102, 204)), ('C', 'Contrária', (220, 57, 18)),
          ('N', 'Neutra', (255, 153, 0)), ('A', 'Ambivalente', (16, 150, 24))]
CHARTS = [dict(topic='Lula', file=paths.ARQUIVO_PRINT['Lula'], vmax=100, minor=10),
          dict(topic='Judiciário Federal', file=paths.ARQUIVO_PRINT['Judiciário Federal'], vmax=100, minor=10),
          dict(topic='Legislativo Federal', file=paths.ARQUIVO_PRINT['Legislativo Federal'], vmax=140, minor=10),
          dict(topic='Política', file=paths.ARQUIVO_PRINT['Política'], vmax=800, minor=50),
          dict(topic='PT', file=paths.ARQUIVO_PRINT['PT'], vmax=250, minor=25),
          dict(topic='Governo Federal', file=paths.ARQUIVO_PRINT['Governo Federal'], vmax=500, minor=50)]
MONTHS = ['2014-01-31', '2014-02-28', '2014-03-31', '2014-04-30', '2014-05-31', '2014-06-30', '2014-07-31',
          '2014-08-31', '2014-09-30', '2014-10-31', '2014-11-30', '2014-12-31', '2015-01-31', '2015-02-28',
          '2015-03-31', '2015-04-30', '2015-05-31', '2015-06-30']
NCAT = 18


def carregar(ch):
    """Lê o print do gráfico `ch` (item de CHARTS) como matriz RGB float."""
    return np.array(Image.open(paths.PRINTS_G1 / ch['file']).convert('RGB')).astype(float)


def calibrate_y(a, vmax, minor):
    """Calibração do eixo y: pixel = y0 - k * valor, ajustada às linhas de grade e à linha de base; também extensão x do plot."""
    H, W, _ = a.shape
    lum = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    neutral = sat <= 10
    # linha de base: linha escura neutra com mais de 300 px
    dark = (lum < 110) & neutral
    drows = dark.sum(axis=1)
    cand = [y for y in range(H) if drows[y] > 300]
    yb = float(np.mean(cand[:1]))
    # linhas de grade acima da linha de base
    gray = neutral & (lum < 250) & (lum > 100)
    rows = gray.sum(axis=1)
    ys = [y for y in range(int(yb) - 300, int(yb) - 2) if rows[y] > 450]
    groups = []
    for y in ys:
        if groups and y - groups[-1][-1] <= 1:
            groups[-1].append(y)
        else:
            groups.append([y])
    cents = []
    for g in groups:
        w = np.array([(BG.mean() - lum[y][gray[y]].mean()) * rows[y] for y in g])
        cents.append(float(np.sum(np.array(g) * w) / np.sum(w)))
    n = int(round(vmax / minor))
    assert len(cents) == n, (len(cents), n, cents)
    # cents vem de cima para baixo: valores n*minor ... 1*minor
    vals = np.array([(n - j) * minor for j in range(n)], float)
    pos = np.array(cents)
    vals = np.append(vals, 0.0)
    pos = np.append(pos, yb)
    A = np.vstack([np.ones_like(vals), -vals]).T
    (y0, k), *_ = np.linalg.lstsq(A, pos, rcond=None)
    res = pos - (y0 - k * vals)
    # extensão x do plot (restringe pela linha de grade do meio, para ignorar pixels cinza fora do plot)
    mid = int(round(cents[n // 2]))
    xs2 = np.nonzero(gray[mid])[0]
    xl, xr = int(xs2.min()), int(xs2.max())
    return dict(y0=float(y0), k=float(k), resid=res.tolist(), rms=float(np.sqrt(np.mean(res ** 2))),
                yb=yb, ytop=float(cents[0]), xl=xl, xr=xr, grid=cents)


def alpha_map(a, col):
    """Desmistura de cor: alfa = projeção de (p - fundo) em (cor - fundo); resíduo = distância fora do eixo."""
    c = np.array(col, float)
    d = c - BG
    p = a - BG
    al = (p @ d) / (d @ d)
    res = np.linalg.norm(p - al[..., None] * d, axis=2)
    return al, res


def find_markers(a, col, geo, size=3):
    """Componentes da máscara 'núcleo' (cor próxima da série), aberta (size x size), dentro da área do gráfico."""
    c = np.array(col, float)
    l1 = np.abs(a - c).sum(axis=2)
    m = l1 < 42
    box = np.zeros_like(m)
    y1 = int(geo['ytop'] - 14)
    y2 = int(geo['yb'] + 9)
    x1 = geo['xl'] - 4
    x2 = geo['xr'] + 8
    box[y1:y2, x1:x2] = True
    m &= box
    op = ndi.binary_opening(m, structure=np.ones((size, size), bool))
    lab, n = ndi.label(op, structure=np.ones((3, 3), bool))
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        comps.append(dict(cx=float(xs.mean()), cy=float(ys.mean()), area=int(len(xs)),
                          x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max())))
    return comps, op


def fit_x(all_comps, geo):
    """x_i = x0 + i*dx a partir dos marcadores simétricos (F, N, A). Retorna (x0, dx, rms, nº de pontos)."""
    slot = (geo['xr'] - geo['xl'] + 1) / NCAT
    pts = []
    for key in ('F', 'N', 'A'):
        for cmp_ in all_comps[key]:
            if cmp_['area'] < 15:
                continue
            i = int(round((cmp_['cx'] - geo['xl'] - slot / 2) / slot))
            if 0 <= i < NCAT:
                bw = cmp_['x1'] - cmp_['x0'] + 1
                if bw <= 9:  # largura de marcador limpo (não fundido a outro)
                    pts.append((i, (cmp_['x0'] + cmp_['x1']) / 2.0))
    I = np.array([p[0] for p in pts], float)
    X = np.array([p[1] for p in pts], float)
    A = np.vstack([np.ones_like(I), I]).T
    (x0, dx), *_ = np.linalg.lstsq(A, X, rcond=None)
    # reajuste robusto
    for _ in range(3):
        r = X - (x0 + dx * I)
        keep = np.abs(r) < 1.5
        (x0, dx), *_ = np.linalg.lstsq(A[keep], X[keep], rcond=None)
    r = X - (x0 + dx * I)
    return float(x0), float(dx), float(np.sqrt(np.mean(r[np.abs(r) < 1.5] ** 2))), int(len(X))
