"""Figuras do site: o pipeline gera os PNG com o tamanho esperado (300 dpi) e com conteúdo (não em branco)."""
import numpy as np
import pytest
from PIL import Image

pytestmark = pytest.mark.lento

ESPERADAS = {                                    # arquivo: (largura, altura) em pixels = figsize * 300 dpi
    'Figura_pct_contraria_Manchetometro_prejanela.png': (2040, 1350),
    'Figura_pct_contraria_Manchetometro_2014_2018.png': (2100, 1380),
    'Figura_pct_contraria_Manchetometro_jan2014_jun2015.png': (2160, 1230),
}


@pytest.mark.parametrize('nome', list(ESPERADAS))
def test_figuras_do_site(saidas_digitalizacao, nome):
    im = Image.open(saidas_digitalizacao['res'] / 'figuras' / nome).convert('RGB')
    assert im.size == ESPERADAS[nome]
    assert np.asarray(im).std() > 20                # não está em branco


def test_demais_figuras_geradas(saidas_digitalizacao):
    d = saidas_digitalizacao['res'] / 'figuras'
    assert (d / 'Figura_11_ciclo_MCIS_fase3_agnogenese.png').stat().st_size > 50_000
    assert (d / 'Figura_11_ciclo_MCIS_fase3_saliencia.png').stat().st_size > 50_000
    assert len(list((saidas_digitalizacao['res'] / 'figuras_tcc_2013').glob('*.png'))) == 9
