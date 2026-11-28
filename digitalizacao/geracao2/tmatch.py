#!/usr/bin/env python3
"""Leitura de marcadores por casamento de molde, com tratamento de sobreposição (ordem de desenho F < C < N < A).

Cada valência tem um marcador de forma própria no gráfico: círculo (Favorável), triângulo (Contrária), quadrado (Neutra) e
losango (Ambivalente). Para cada mês e valência, o molde da forma é deslocado verticalmente (passo de 0,25 px) sobre o mapa de
pixels da cor da série; vale a posição de menor erro quadrático, descontando a área encoberta por séries desenhadas depois.

Biblioteca (importada pelos passos); não tem execução própria.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geo import BG, ORDER, SER  # noqa: E402

THR = 28.0     # resíduo máximo (distância à reta fundo–cor) para considerar um pixel como da série
SS = 5         # super-amostragem do molde
# parâmetros dos moldes (px); calibrados na geração 1 (ver validar_moldes_geracao1.py)
PAR = dict(F=dict(R=3.5), C=dict(b=6.6, h=5.8, dy=-0.97), N=dict(hs=2.55), A=dict(D=3.6))


def alpha_res(a, col):
    """Desmistura de cor: alfa = projeção de (pixel - fundo) em (cor da série - fundo); resíduo = distância fora desse eixo."""
    c = np.array(col, float)
    d = c - BG
    p = a - BG
    al = (p @ d) / (d @ d)
    res = np.linalg.norm(p - al[..., None] * d, axis=2)
    return al, res


def obs_maps(a):
    """Mapas de observação por série: 'obs' (alfa em [0,1] onde o pixel é da série) e 'solid' (pixel sólido da série)."""
    out = {}
    for s in ORDER:
        al, res = alpha_res(a, SER[s])
        ok = (res < THR) & (al > 0.2)
        out[s] = dict(obs=np.where(ok, np.clip(al, 0, 1), 0.0), solid=(res < THR) & (al > 0.55))
    return out


def inside(shape, u, v, par):
    """Indica se o ponto (u, v), relativo ao centro do marcador, está dentro do molde da forma `shape`."""
    if shape == 'F':
        return u * u + v * v <= par['R'] ** 2
    if shape == 'N':
        return (np.abs(u) <= par['hs']) & (np.abs(v) <= par['hs'])
    if shape == 'A':
        return np.abs(u) + np.abs(v) <= par['D']
    if shape == 'C':
        vv = v - par['dy']
        H, b = par['h'], par['b']
        return (vv >= -H / 2) & (vv <= H / 2) & (np.abs(u) <= (b / 2) * (vv + H / 2) / H)


_off = (np.arange(SS) + 0.5) / SS - 0.5


def cover(shape, cx, cys, r0, c0, nr, nc, par=None):
    """Cobertura (0..1) do molde centrado em (cx, cy) sobre a grade de pixels [r0:r0+nr, c0:c0+nc] (índice = centro do pixel).
    cys: vetor de candidatos de cy -> retorna (len(cys), nr, nc)."""
    par = par or PAR[shape]
    rows = (np.arange(nr)[:, None] + r0 + _off[None, :]).reshape(-1)       # nr*SS
    cols = (np.arange(nc)[:, None] + c0 + _off[None, :]).reshape(-1)       # nc*SS
    cys = np.asarray(cys, float)
    V = rows[None, :, None] - cys[:, None, None]
    U = cols[None, None, :] - cx
    m = inside(shape, U + 0 * V, V + 0 * U, par).astype(np.float32)        # (n, nr*SS, nc*SS)
    m = m.reshape(len(cys), nr, SS, nc, SS).mean(axis=(2, 4))
    return m


def fit_marker(O, s, xi, geo, hint=None, half=6):
    """Ajusta o centro y do marcador da série s na coluna xi.
    Retorna dict com y (px), e (fração explicada), vis (área visível do molde) e loss; None se não houver candidato."""
    obs = O[s]['obs']
    H, W = obs.shape
    later = [t for t in ORDER[ORDER.index(s) + 1:]]
    x_c = int(round(xi))
    c0 = x_c - half
    nc = 2 * half + 1
    ytop, yb = int(geo['ytop']) - 4, int(geo['yb']) + 6
    # perfil vertical na faixa +-3 px
    strip = obs[:, max(0, x_c - 3):x_c + 4].sum(axis=1)
    sm = np.convolve(strip, np.ones(5) / 5, mode='same')
    sm3 = np.convolve(strip, np.ones(3) / 3, mode='same')
    cands = []
    for y in range(ytop + 2, yb - 1):
        if sm[y] >= 3.0 and sm[y] >= sm[y - 1] and sm[y] >= sm[y + 1]:
            cands.append((sm[y], y))
    cands = sorted(cands, reverse=True)[:3]
    if not cands:   # evidência fraca (marcador quase todo coberto): usa máximos locais do perfil fino
        for y in range(ytop + 2, yb - 1):
            if sm3[y] >= 1.2 and sm3[y] >= sm3[y - 1] and sm3[y] >= sm3[y + 1]:
                cands.append((sm3[y], y))
        cands = sorted(cands, reverse=True)[:4]
    if hint is not None:
        cands.append((0, int(round(hint))))
    best = None
    for _, y_c in cands:
        ys = y_c + np.arange(-2.5, 2.51, 0.25)
        r0 = y_c - half
        rr = slice(max(r0, 0), min(r0 + 2 * half + 1, H))
        pr0 = max(r0, 0)
        nr = rr.stop - rr.start
        if nr <= 0:
            continue
        cc = slice(c0, c0 + nc)
        ob = obs[rr, cc]
        occ = np.zeros_like(ob, bool)
        for t in later:
            occ |= O[t]['solid'][rr, cc] | (O[t]['obs'][rr, cc] > 0.45)
        w = (~occ).astype(np.float32)
        cov = cover(s, xi, ys, pr0, c0, nr, nc)
        err = ((ob[None] - cov) ** 2 * w[None]).sum(axis=(1, 2))
        vis = (cov * w[None]).sum(axis=(1, 2))
        k = int(np.argmin(err))
        # explicada: fração da área visível prevista que de fato é observada
        expl = (np.minimum(ob[None], cov) * w[None]).sum(axis=(1, 2)) / np.maximum(vis, 1e-6)
        cand = dict(y=float(ys[k]), loss=float(err[k]), e=float(expl[k]), vis=float(vis[k]))
        if best is None or cand['loss'] < best['loss']:
            best = cand
    return best
