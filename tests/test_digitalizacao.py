"""Digitalização dos gráficos do site: roda as duas gerações a partir dos prints e compara com os CSV de referência."""
import json
import statistics

import pytest

from conftest import REF, comparar_csv

pytestmark = pytest.mark.lento


def test_geracao1_reproduz_os_csv(saidas_digitalizacao):
    d = saidas_digitalizacao['res'] / 'site_manchetometro' / 'geracao1_jan2014_jun2015'
    for nome in ('lemep_manchetometro_jan2014_jun2015_largo.csv', 'lemep_manchetometro_jan2014_jun2015_longo.csv'):
        comparar_csv(d / nome, REF / nome)


def test_geracao2_reproduz_os_csv(saidas_digitalizacao):
    d = saidas_digitalizacao['res'] / 'site_manchetometro'
    for nome in ('lemep_manchetometro_2014_2018_largo.csv', 'lemep_manchetometro_2014_2018_longo.csv'):
        comparar_csv(d / nome, REF / nome)


def test_validacao_novo_maior_ou_igual_ao_antigo_e_corpus_menor_ou_igual_ao_site(saidas_digitalizacao):
    v = json.loads((saidas_digitalizacao['res'] / 'site_manchetometro' / 'validacao_geracao2.json').read_text(encoding='utf-8'))
    assert v['novo_vs_antigo']['pontos'] == 432
    assert v['novo_vs_antigo']['pct_novo_ge_antigo'] >= 99.0
    assert all(n == 0 for n in v['corpus_maior_que_site'].values()), v['corpus_maior_que_site']


def test_erro_de_leitura_abaixo_de_meio_ponto_percentual(saidas_digitalizacao):
    mc = json.loads((saidas_digitalizacao['res'] / 'site_manchetometro' / 'erro_monte_carlo.json').read_text(encoding='utf-8'))
    assert mc['_resumo']['simulacoes'] == 3000
    assert mc['_resumo']['maior_largura_ic95_pp'] / 2 < 0.5      # IC95% de ±0,5 p.p. no pior caso


def test_moldes_dos_marcadores_contra_a_geracao1(saidas_digitalizacao):
    """Sem oclusão, o molde reproduz a leitura de referência da geração 1 com viés mediano <= 0,1 px e erro < 1 px em >= 99%."""
    linhas = json.loads((saidas_digitalizacao['trab'] / 'geracao2' / 'validacao_moldes_geracao1.json').read_text(encoding='utf-8'))
    for s in 'FCNA':
        err = [o['fit']['y'] - o['truth'] for o in linhas if o['s'] == s and o['fit'] and o['truth'] is not None and not o['occ']]
        assert len(err) > 50
        assert abs(statistics.median(err)) <= 0.1, s
        assert sum(abs(e) < 1.0 for e in err) / len(err) >= 0.99, s


def test_tabela_pre_janela_confere_depois_do_pipeline(saidas_digitalizacao):
    """O pipeline roda tabela_pre_janela_tcc.py sobre o CSV recém-gerado: as 33 conferências do texto do TCC devem passar."""
    assert 'Todos os números citados no texto conferem.' in saidas_digitalizacao['stdout']
    assert 'DIVERGE ' not in saidas_digitalizacao['stdout']
