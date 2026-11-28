#!/usr/bin/env python3
"""Passo 5 (geração 2): sobreposições para conferência visual. Desenha uma cruz em cada ponto lido sobre o próprio print.

Cor da cruz: preta = marcador forte (leitura direta); magenta = marcador parcial; ciano = vértice estimado por segmento ou oculto.
Saída: trabalho/geracao2/sobreposicoes/overlay_<tópico>.png (7 gráficos, 2x) e três ampliações (5x) de trechos difíceis
(PT, Governo Federal e Judiciário Federal) para inspeção.

Uso: python digitalizacao/geracao2/passo5_sobreposicoes.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from geo import CH, ORDER  # noqa: E402


def make(NEW, t, Z=3, crop=None, out=None):
    """Sobreposição do tópico t com zoom Z; `crop` = (x1, x2) em px do print original; `out` = arquivo PNG de saída."""
    c = CH[t]
    im = Image.open(paths.PRINTS_G2 / c['file']).convert('RGB')
    g = NEW[t]['geo']
    x0, dx = NEW[t]['x0'], NEW[t]['dx']
    x1, x2 = int(g['xl'] - 6), int(g['xr'] + 8)
    y1, y2 = int(g['ytop'] - 14), int(g['yb'] + 12)
    if crop:
        x1, x2 = crop
    im = im.crop((x1, y1, x2, y2)).resize(((x2 - x1) * Z, (y2 - y1) * Z), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for s in ORDER:
        r = NEW[t]['res'][s]
        for i in range(60):
            y = r['y'][i]
            if y is None:
                continue
            x = x0 + i * dx
            if x < x1 + 2 or x > x2 - 2:
                continue
            px, py = (x - x1 + 0.5) * Z, (y - y1 + 0.5) * Z
            h = r['how'][i]
            colr = (0, 0, 0) if h == 'strong' else ((255, 0, 255) if h == 'weak' else (0, 200, 255))
            L = 5
            d.line([(px - L, py), (px + L, py)], fill=colr, width=1)
            d.line([(px, py - L), (px, py + L)], fill=colr, width=1)
    if out:
        im.save(out)
    return im


def main():
    NEW = paths.ler_json(paths.TRAB_G2 / 'valores.json')
    pasta = paths.pasta(paths.TRAB_G2 / 'sobreposicoes')
    for t in CH:
        make(NEW, t, Z=2, out=pasta / f'overlay_{t.replace(" ", "_")}.png')
    # ampliações para inspeção: trechos de PT, Governo Federal e Judiciário Federal
    make(NEW, 'PT', Z=5, crop=(60, 330), out=pasta / 'zoom_PT_a.png')
    make(NEW, 'Governo Federal', Z=5, crop=(140, 410), out=pasta / 'zoom_Governo_Federal_a.png')
    make(NEW, 'Judiciário Federal', Z=5, crop=(500, 770), out=pasta / 'zoom_Judiciario_Federal_c.png')
    print('gravado em:', pasta)


if __name__ == '__main__':
    main()
