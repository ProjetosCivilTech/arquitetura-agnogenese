#!/usr/bin/env python3
"""Passo 1 (geração 2): rede de posições x dos 60 meses de cada gráfico.

Os marcadores simétricos (círculo, quadrado e losango) são localizados por cor (abertura morfológica); com o índice do mês
(0 a 59) e o centro horizontal de cada um se ajusta x_i = x0 + i * dx por mínimos quadrados, com rejeição de discrepantes.
Saída: trabalho/geracao2/rede_x.json  ({tópico: {x0, dx}}).

Uso: python digitalizacao/geracao2/passo1_rede_x.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from geo import CH, SER, calib, load  # noqa: E402


def comps_for(a, col, g, size=3):
    """Componentes conexos (após abertura size x size) dos pixels próximos da cor `col`, dentro da área do gráfico."""
    c = np.array(col, float)
    l1 = np.abs(a - c).sum(axis=2)
    m = l1 < 42
    box = np.zeros_like(m)
    box[int(g['ytop'] - 14):int(g['yb'] + 9), g['xl'] - 4:g['xr'] + 8] = True
    m &= box
    op = ndi.binary_opening(m, structure=np.ones((size, size), bool))
    lab, n = ndi.label(op, structure=np.ones((3, 3), bool))
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        out.append(dict(cx=float(xs.mean()), cy=float(ys.mean()), area=int(len(xs)), x0=int(xs.min()), x1=int(xs.max()),
                        y0=int(ys.min()), y1=int(ys.max())))
    return out


def fit_lattice(a, g, ncat_guess=60):
    """Ajusta x_i = x0 + i*dx. Retorna (x0, dx, rms, pontos usados, pontos totais, índices cobertos)."""
    slot = (g['xr'] - g['xl'] + 1) / ncat_guess
    pts = []
    for key in ('F', 'N', 'A'):
        for c in comps_for(a, SER[key], g, 3):
            if c['area'] < 12:
                continue
            bw = c['x1'] - c['x0'] + 1
            if bw > 8:
                continue
            i = int(round((c['cx'] - g['xl'] - slot / 2) / slot))
            if 0 <= i < ncat_guess:
                pts.append((i, (c['x0'] + c['x1']) / 2.0))
    I = np.array([p[0] for p in pts], float)
    X = np.array([p[1] for p in pts], float)
    A = np.vstack([np.ones_like(I), I]).T
    (x0, dx), *_ = np.linalg.lstsq(A, X, rcond=None)
    for _ in range(4):
        r = X - (x0 + dx * I)
        keep = np.abs(r) < 1.2
        (x0, dx), *_ = np.linalg.lstsq(A[keep], X[keep], rcond=None)
    r = X - (x0 + dx * I)
    keep = np.abs(r) < 1.2
    return float(x0), float(dx), float(np.sqrt(np.mean(r[keep] ** 2))), int(keep.sum()), int(len(X)), sorted(set(I[keep].astype(int)))


def main():
    res = {}
    for t, c in CH.items():
        a = load(c['file'])
        g = calib(a, c['vmax'], c['minor'])
        x0, dx, rms, nk, nt, idx = fit_lattice(a, g)
        slot = (g['xr'] - g['xl'] + 1) / 60
        ncat = (g['xr'] - g['xl'] + 1) / dx
        print('%-20s x0=%.2f dx=%.3f (slot teórico %.3f; plot/dx=%.2f) rms=%.2f pontos %d/%d; índices cobertos %d..%d (%d distintos)' % (
            t, x0, dx, slot, ncat, rms, nk, nt, min(idx), max(idx), len(idx)))
        res[t] = dict(x0=x0, dx=dx)
    paths.gravar_json(res, paths.TRAB_G2 / 'rede_x.json')
    print('gravado:', paths.TRAB_G2 / 'rede_x.json')


if __name__ == '__main__':
    main()
