#!/usr/bin/env python3
"""Passo 3 (geração 2): valores finais dos 60 meses.

Combina (1) o marcador lido por casamento de molde (passo 2), (2) os segmentos de reta ancorados nos vizinhos, usados como
estimativa quando o marcador está parcial ou ausente, e (3) um ajuste fino da calibração pela rede de inteiros, aplicado só
aos quatro tópicos em que ele melhora a concordância (REFINE). Cada ponto recebe o método de leitura ('strong', 'weak',
'linha', 'linha_fraca' ou 'oculto') e uma incerteza (sigma) em pixels, convertida em unidades de contagem.
Entradas: trabalho/geracao2/rede_x.json e marcadores.json. Saída: trabalho/geracao2/valores.json.

Uso: python digitalizacao/geracao2/passo3_montar_valores.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from geo import CH, ORDER, load  # noqa: E402
from linefit import line_est  # noqa: E402
from tmatch import obs_maps  # noqa: E402

NC = 60
REFINE = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']   # onde a rede de inteiros melhora a calibração (dR >= 0,1)
SIG = dict(strong=0.13, weak=0.5, linha=0.4, linha_fraca=0.8, oculto=2.0)   # incerteza (px) por método de leitura


def Rc(x):
    """Concordância com a rede de inteiros: média de cos(2*pi*x); 1 = todos os valores são inteiros exatos."""
    return float(np.mean(np.cos(2 * np.pi * x)))


def refine_cal(rows, y0, k):
    """Busca o deslocamento (dy0, px) e a escala (db) da calibração que maximizam a concordância com a rede de inteiros."""
    st = [r for r in rows if r['status'] == 'strong' and r['s'] in 'CNA']
    y = np.array([r['y'] for r in st])
    v0 = (y0 - y) / k
    best = (Rc(v0), 0.0, 0.0)
    for da in np.arange(-0.5, 0.501, 0.01):
        for db in np.arange(-0.004, 0.00401, 0.0001):
            r_ = Rc((y0 + da - y) / (k * (1 + db)))
            if r_ > best[0]:
                best = (r_, da, db)
    return dict(R0=Rc(v0), R1=best[0], dy0=best[1], db=best[2], n=len(st))


def main():
    D = paths.ler_json(paths.TRAB_G2 / 'marcadores.json')
    LAT = paths.ler_json(paths.TRAB_G2 / 'rede_x.json')
    OUT = {}
    for t in CH:
        c = CH[t]
        a = load(c['file'])
        g = D[t]['geo']
        O = obs_maps(a)
        x0, dx = LAT[t]['x0'], LAT[t]['dx']
        xs = [x0 + i * dx for i in range(NC)]
        y0, k = g['y0'], g['k']
        cal = dict(R0=None, R1=None, dy0=0.0, db=0.0, n=0)
        if t in REFINE:
            cal = refine_cal(D[t]['rows'], y0, k)
        y0r = y0 + cal['dy0']
        kr = k * (1 + cal['db'])
        res = {}
        for s in ORDER:
            rs = {r['i']: r for r in D[t]['rows'] if r['s'] == s}
            yv = [rs[i]['y'] if rs[i]['status'] in ('strong', 'weak') else None for i in range(NC)]
            ymark = list(yv)
            yfin = [None] * NC
            how = [None] * NC
            sig = [None] * NC
            # 1ª passada: marcador forte
            for i in range(NC):
                if rs[i]['status'] == 'strong':
                    yfin[i], how[i], sig[i] = rs[i]['y'], 'strong', SIG['strong']
            # 2ª: fracos e ausentes -> linha ancorada (itera 3 vezes para vizinhos ocultos)
            for it in range(3):
                cur = [yfin[i] if yfin[i] is not None else (ymark[i] if ymark[i] is not None else None) for i in range(NC)]
                for i in range(NC):
                    if how[i] == 'strong':
                        continue
                    le = line_est(O, s, i, xs, cur, g)
                    m = ymark[i]
                    if m is not None:     # fraco
                        if le is not None and le[1] >= 0.30 and abs(le[0] - m) <= 1.5:
                            yfin[i], how[i], sig[i] = 0.5 * (le[0] + m), 'weak', SIG['weak']
                        else:
                            yfin[i], how[i], sig[i] = m, 'weak', SIG['weak']
                    else:                  # ausente
                        if le is not None and le[1] >= 0.30:
                            yfin[i], how[i], sig[i] = le[0], 'linha', SIG['linha']
                        elif le is not None:
                            yfin[i], how[i], sig[i] = le[0], 'linha_fraca', SIG['linha_fraca']
            # ainda sem valor: fallback = centro do marcador posterior que mais se sobrepõe (oculto)
            for i in range(NC):
                if yfin[i] is None:
                    cands = []
                    for tt in ORDER[ORDER.index(s) + 1:]:
                        for r2 in D[t]['rows']:
                            if r2['s'] == tt and r2['i'] == i and r2['y'] is not None:
                                cands.append(r2['y'])
                    if cands:
                        # escolhe o mais próximo da média dos vizinhos conhecidos
                        nb = [yfin[j] for j in (i - 1, i + 1) if 0 <= j < NC and yfin[j] is not None]
                        ref = np.mean(nb) if nb else np.mean(cands)
                        yfin[i] = float(min(cands, key=lambda z: abs(z - ref)))
                        how[i] = 'oculto'
                        sig[i] = SIG['oculto']
            vals = [None if y is None else max(0.0, (y0r - y) / kr) for y in yfin]
            res[s] = dict(y=yfin, how=how, val=vals, sig_units=[None if z is None else z / kr for z in sig])
        OUT[t] = dict(geo=dict(y0=y0, k=k, y0r=y0r, kr=kr, cal=cal, ytop=g['ytop'], yb=g['yb'], xl=g['xl'], xr=g['xr']), x0=x0, dx=dx,
                      res=res)
        cnt = {h: sum(1 for s in ORDER for h2 in res[s]['how'] if h2 == h) for h in ('strong', 'weak', 'linha', 'linha_fraca', 'oculto')}
        print('%-20s cal: dy0=%+.2f px db=%+.2f%% (R %.2f->%.2f) | %s' % (t, cal['dy0'], 100 * cal['db'], cal['R0'] or 0, cal['R1'] or 0, cnt))
    paths.gravar_json(OUT, paths.TRAB_G2 / 'valores.json')
    print('gravado:', paths.TRAB_G2 / 'valores.json')


if __name__ == '__main__':
    main()
