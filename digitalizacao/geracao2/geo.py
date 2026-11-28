#!/usr/bin/env python3
"""Geometria dos gráficos da geração 2 (60 meses): calibração do eixo y, extensão do plot e parâmetros de cada gráfico.

Cada gráfico do Manchetômetro tem escala própria; `vmax` é o maior valor da grade e `minor` o passo entre linhas.
A calibração ajusta, por mínimos quadrados, a reta pixel = y0 - k * valor às linhas de grade e à linha de base.

Executado como script, imprime a calibração de cada gráfico (diagnóstico).
Uso: python digitalizacao/geracao2/geo.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

BG = np.array([255, 251, 246], float)                                   # cor de fundo dos gráficos do site
SER = {'F': (51, 102, 204), 'C': (220, 57, 18), 'N': (255, 153, 0), 'A': (16, 150, 24)}   # cor de cada valência
ORDER = ['F', 'C', 'N', 'A']          # ordem de desenho do site: a última (Ambivalente) fica por cima
NAMES = paths.NOMES
CH = {
    'PT': dict(file=paths.ARQUIVO_PRINT['PT'], vmax=300, minor=25),
    'Lula': dict(file=paths.ARQUIVO_PRINT['Lula'], vmax=350, minor=25),
    'Governo Federal': dict(file=paths.ARQUIVO_PRINT['Governo Federal'], vmax=500, minor=50),
    'Judiciário Federal': dict(file=paths.ARQUIVO_PRINT['Judiciário Federal'], vmax=350, minor=25),
    'Economia': dict(file=paths.ARQUIVO_PRINT['Economia'], vmax=400, minor=25),
    'Política': dict(file=paths.ARQUIVO_PRINT['Política'], vmax=1200, minor=100),
    'Legislativo Federal': dict(file=paths.ARQUIVO_PRINT['Legislativo Federal'], vmax=250, minor=25),
}


def load(f):
    """Lê o PNG (nome do arquivo em data/prints_manchetometro/geracao2/) como matriz RGB float (altura, largura, 3)."""
    return np.array(Image.open(paths.PRINTS_G2 / f).convert('RGB')).astype(float)


def calibrate_y(a, vmax, minor):
    """Localiza a linha de base (linha escura longa) e as linhas de grade (cinza); devolve (yb, centros das grades, n, máscara cinza)."""
    H, W, _ = a.shape
    lum = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    neutral = sat <= 10
    dark = (lum < 110) & neutral
    drows = dark.sum(axis=1)
    cand = [y for y in range(H) if drows[y] > 300]
    yb = float(cand[0])
    gray = neutral & (lum < 250) & (lum > 100)
    rows = gray.sum(axis=1)
    ys = [y for y in range(int(yb) - 340, int(yb) - 2) if rows[y] > 400]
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
    return yb, cents, n, gray


def calib(a, vmax, minor):
    """Calibração completa: y0 e k (pixel = y0 - k * valor), resíduo (rms), topo e base do plot e extensão horizontal."""
    yb, cents, n, gray = calibrate_y(a, vmax, minor)
    ok = (len(cents) == n)
    if not ok:
        return dict(ok=False, yb=yb, cents=cents, n=n)
    vals = np.array([(n - j) * minor for j in range(n)] + [0.0], float)
    pos = np.array(cents + [yb])
    A = np.vstack([np.ones_like(vals), -vals]).T
    (y0, k), *_ = np.linalg.lstsq(A, pos, rcond=None)
    res = pos - (y0 - k * vals)
    mid = int(round(cents[n // 2]))
    xs2 = np.nonzero(gray[mid])[0]
    return dict(ok=True, y0=float(y0), k=float(k), rms=float(np.sqrt(np.mean(res ** 2))), yb=yb, ytop=float(cents[0]),
                xl=int(xs2.min()), xr=int(xs2.max()), n=n, resid=res.tolist())


if __name__ == '__main__':
    for t, c in CH.items():
        a = load(c['file'])
        g = calib(a, c['vmax'], c['minor'])
        if not g['ok']:
            print(t, 'FALHOU', g['n'], len(g['cents']), [round(x, 1) for x in g['cents']])
            continue
        print('%-20s y0=%.2f k=%.4f px/un (%.3f un/px) rms=%.2f xl=%d xr=%d largura=%d grades=%d' % (
            t, g['y0'], g['k'], 1 / g['k'], g['rms'], g['xl'], g['xr'], g['xr'] - g['xl'] + 1, g['n']))
