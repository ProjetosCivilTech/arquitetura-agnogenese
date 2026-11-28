#!/usr/bin/env python3
"""Etapa 2 (geração 1): ajuste dos segmentos de reta (RANSAC + mínimos quadrados ponderados) e leitura dos marcadores.

Para cada gráfico e série, ajusta uma reta aos pixels da série em cada trecho entre dois meses consecutivos (excluindo EXCL px
de cada lado do marcador). O vértice de cada mês é estimado duas vezes (pelo segmento à esquerda e pelo da direita) e pelo
marcador (centroide do núcleo aberto). Semente fixa (random.seed(7)) para o RANSAC ser reproduzível.
Saída: trabalho/geracao1/stage2.json.

Uso: python digitalizacao/geracao1/etapa2_segmentos.py
"""
import json
import random
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from nucleo import CHARTS, NCAT, SERIES, alpha_map, calibrate_y, carregar, find_markers, fit_x  # noqa: E402

random.seed(7)
EXCL = 5.0   # px excluídos de cada lado do marcador


def segment_fit(al, res, xa, xb, ytop, ybot):
    """Ajusta reta y = m*x + b aos pixels da série entre as colunas xa..xb. Retorna dict ou None."""
    x_lo = int(np.ceil(xa + EXCL))
    x_hi = int(np.floor(xb - EXCL))
    pts = []
    for x in range(x_lo, x_hi + 1):
        col_al = al[:, x]
        col_res = res[:, x]
        ys = np.nonzero((col_al > 0.30) & (col_res < 20))[0]
        ys = ys[(ys > ytop - 12) & (ys < ybot + 10)]
        for y in ys:
            pts.append((x, y, min(col_al[y], 1.0)))
    if len(pts) < 12:
        return None
    P = np.array(pts, float)
    best = None
    n = len(P)
    for _ in range(600):
        i, j = random.sample(range(n), 2)
        if abs(P[i, 0] - P[j, 0]) < 8:
            continue
        m = (P[j, 1] - P[i, 1]) / (P[j, 0] - P[i, 0])
        b = P[i, 1] - m * P[i, 0]
        tol = 1.0 * np.sqrt(1 + m * m)
        r = np.abs(P[:, 1] - (m * P[:, 0] + b))
        inl = r < tol
        # score = quantidade de colunas distintas cobertas
        score = len(set(P[inl, 0].astype(int)))
        if best is None or score > best[0]:
            best = (score, m, b)
    if best is None:
        return None
    _, m, b = best
    # refinamento: centroide por coluna em torno da reta, depois MQ ponderado com rejeição
    for _ in range(3):
        tolv = 2.0 * np.sqrt(1 + m * m)
        cx = []
        cy = []
        cw = []
        for x in range(x_lo, x_hi + 1):
            yp = m * x + b
            sel = (P[:, 0] == x) & (np.abs(P[:, 1] - yp) < tolv)
            if sel.sum() == 0:
                continue
            w = P[sel, 2]
            cx.append(x)
            cy.append(float((P[sel, 1] * w).sum() / w.sum()))
            cw.append(float(w.sum()))
        if len(cx) < 8:
            return None
        cx = np.array(cx)
        cy = np.array(cy)
        cw = np.array(cw)
        A = np.vstack([cx, np.ones_like(cx)]).T
        W = np.sqrt(cw)
        sol, *_ = np.linalg.lstsq(A * W[:, None], cy * W, rcond=None)
        m, b = sol
        r = cy - (m * cx + b)
        keep = np.abs(r) < 0.9
        if keep.sum() >= 8 and keep.sum() < len(cx):
            sol, *_ = np.linalg.lstsq(A[keep] * W[keep][:, None], cy[keep] * W[keep], rcond=None)
            m, b = sol
    r = cy - (m * cx + b)
    keep = np.abs(r) < 0.9
    return dict(m=float(m), b=float(b), ncols=int(keep.sum()), ncols_tot=int(x_hi - x_lo + 1),
                rms=float(np.sqrt(np.mean(r[keep] ** 2))) if keep.sum() else None)


def run():
    out = {}
    for ch in CHARTS:
        a = carregar(ch)
        geo = calibrate_y(a, ch['vmax'], ch['minor'])
        comps1 = {}
        for key, name, col in SERIES:
            comps1[key], _ = find_markers(a, col, geo)
        x0, dx, xrms, nx = fit_x(comps1, geo)
        xs = [x0 + i * dx for i in range(NCAT)]
        res = {}
        for key, name, col in SERIES:
            al, rr = alpha_map(a, col)
            segs = []
            for i in range(NCAT - 1):
                segs.append(segment_fit(al, rr, xs[i], xs[i + 1], geo['ytop'], geo['yb']))
            yl = [None] * NCAT   # vértice i pelo segmento i-1 -> i
            yr = [None] * NCAT   # vértice i pelo segmento i -> i+1
            for i, s in enumerate(segs):
                if s is None:
                    continue
                yr[i] = s['m'] * xs[i] + s['b']
                yl[i + 1] = s['m'] * xs[i + 1] + s['b']
            # marcadores (triângulo com abertura 2x2; demais 3x3)
            mk, _ = find_markers(a, col, geo, size=2 if key == 'C' else 3)
            ym = [None] * NCAT
            am = [0] * NCAT
            for c_ in mk:
                i = int(round((c_['cx'] - x0) / dx))
                if 0 <= i < NCAT and abs(c_['cx'] - xs[i]) < 3.2:
                    if c_['area'] > am[i]:
                        am[i] = c_['area']
                        ym[i] = c_['cy']
            res[key] = dict(yl=yl, yr=yr, ym=ym, am=am, segs=segs)
        out[ch['topic']] = dict(geo=geo, x0=x0, dx=dx, xs=xs, res=res)
        # relatório
        print('==', ch['topic'])
        for key, name, col in SERIES:
            r = res[key]
            nseg = sum(1 for s in r['segs'] if s is not None)
            dlr = [abs(r['yl'][i] - r['yr'][i]) for i in range(1, NCAT - 1) if r['yl'][i] is not None and r['yr'][i] is not None]
            segrms = [s['rms'] for s in r['segs'] if s is not None and s['rms'] is not None]
            nm = sum(1 for v in r['ym'] if v is not None)
            print(f"  {key}: segmentos ajustados {nseg}/17 | |esq-dir| mediana {np.median(dlr):.2f}px máx {max(dlr):.2f} (n={len(dlr)}) | "
                  f"rms seg. mediana {np.median(segrms):.2f} | marcadores {nm}/18")
    return out


def main():
    out = run()
    destino = paths.pasta(paths.TRAB_G1) / 'stage2.json'
    destino.write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('gravado:', destino)


if __name__ == '__main__':
    main()
