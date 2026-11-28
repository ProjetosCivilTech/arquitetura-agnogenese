"""Testes unitários do núcleo da digitalização com imagens sintéticas (não precisam dos prints)."""
import sys

import numpy as np

from conftest import RAIZ

sys.path.insert(0, str(RAIZ / 'digitalizacao' / 'geracao2'))
import geo  # noqa: E402
from tmatch import fit_marker, obs_maps  # noqa: E402


def _imagem_base(h=420, w=760):
    return np.tile(geo.BG, (h, w, 1)).astype(float)


def _cobertura_circulo(cx, cy, r, h, w, ss=8):
    """Cobertura de um círculo por super-amostragem independente (não usa o molde do repositório)."""
    off = (np.arange(ss) + 0.5) / ss - 0.5
    cov = np.zeros((h, w))
    ys0, ys1 = int(cy - r - 2), int(cy + r + 3)
    xs0, xs1 = int(cx - r - 2), int(cx + r + 3)
    for y in range(ys0, ys1):
        for x in range(xs0, xs1):
            yy = y + off[:, None]
            xx = x + off[None, :]
            cov[y, x] = np.mean((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r)
    return cov


def test_calibracao_do_eixo_y_recupera_a_escala():
    """Grade a cada 25 unidades (vmax 300), 28 px por linha de 25: escala k = 28/25 px/un."""
    a = _imagem_base()
    yb, passo_px, minor, vmax = 380.0, 28.0, 25, 300
    a[int(yb), 40:720] = (40, 40, 40)                                    # linha de base (escura, neutra)
    for j in range(1, vmax // minor + 1):                                # linhas de grade (cinza, neutras)
        a[int(yb - j * passo_px), 40:720] = (200, 200, 200)
    g = geo.calib(a, vmax, minor)
    assert g['ok'] and g['n'] == 12
    assert abs(g['k'] - passo_px / minor) < 1e-6
    assert abs(g['y0'] - yb) < 1e-6
    assert g['xl'] == 40 and g['xr'] == 719


def test_molde_do_circulo_recupera_a_posicao_do_marcador():
    """Marcador Favorável (círculo, raio 3,5 px) desenhado com anti-aliasing em y fracionário: erro < 0,3 px."""
    h, w = 420, 760
    a = _imagem_base(h, w)
    cx = 300.0
    cor = np.array(geo.SER['F'], float)
    for cy in (150.3, 200.75, 261.5):
        b = a.copy()
        cov = _cobertura_circulo(cx, cy, 3.5, h, w)
        b = b + cov[..., None] * (cor - geo.BG)[None, None, :]
        O = obs_maps(b)
        g = dict(ytop=100.0, yb=380.0)
        r = fit_marker(O, 'F', cx, g)
        assert r is not None and abs(r['y'] - cy) < 0.3, (cy, r)
        assert r['e'] > 0.8
