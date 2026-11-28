"""Testes que precisam do corpus do LEMEP (não versionado): rodam corpus/01..05 e comparam com o que está versionado."""
import json

import pytest

from conftest import RAIZ, REF, comparar_csv, ler_csv, rodar

RES = RAIZ / 'resultados'


@pytest.fixture(scope='module')
def saidas(corpus_csv, tmp_path_factory):
    base = tmp_path_factory.mktemp('corpus')
    res, trab = base / 'resultados', base / 'trabalho'
    log = {}
    for nome in ('01_tabelas_tcc', '02_efeito_cargo', '03_series_mensais_figuras_14_15', '04_contagens_mensais_por_topico',
                 '05_sondagem_titulos'):
        p = rodar(f'corpus/{nome}.py', '--corpus', corpus_csv, res=res, trab=trab)
        assert p.returncode == 0, f'{nome}: ' + p.stdout[-2500:] + p.stderr[-2500:]
        log[nome] = p.stdout
    return dict(res=res, trab=trab, log=log)


def test_numeros_do_texto_do_tcc_conferem(saidas):
    assert 'DIVERGE' not in saidas['log']['01_tabelas_tcc']
    assert 'DIVERGÊNCIAS: nenhuma' in saidas['log']['01_tabelas_tcc']


def test_tabelas_2_a_7_iguais_as_versionadas(saidas):
    for nome in ('tabela_2_composicao', 'tabela_3_valencia_por_ator', 'tabela_4_valencia_por_veiculo', 'tabela_5_recortes_temporais',
                 'tabela_6_marcos', 'tabela_7_pecas_do_quadro1_por_ator'):
        comparar_csv(saidas['res'] / 'tabelas' / f'{nome}.csv', RES / 'tabelas' / f'{nome}.csv', max_celulas=0)
    novo = json.loads((saidas['res'] / 'tabelas' / 'lemep_nums.json').read_text(encoding='utf-8'))
    velho = json.loads((RES / 'tabelas' / 'lemep_nums.json').read_text(encoding='utf-8'))
    assert novo == velho


def test_efeito_do_cargo_igual_a_referencia(saidas):
    for nome in ('corpus_efeito_cargo_contrastes', 'corpus_efeito_cargo_valencia'):
        comparar_csv(saidas['res'] / 'efeito_cargo' / f'{nome}.csv', REF / f'{nome}.csv', max_celulas=0)


def test_serie_mensal_figuras_14_15_igual_a_referencia(saidas):
    d = saidas['res'] / 'series_e_figuras_14_15'
    comparar_csv(d / 'serie_mensal_figuras_14_15.csv', REF / 'serie_mensal_figuras_14_15.csv', max_celulas=0)
    assert (d / 'Figura_14_agenda_setting.png').stat().st_size > 50_000
    assert (d / 'Figura_15_valencia_mensal.png').stat().st_size > 50_000


def test_contagens_mensais_iguais_as_congeladas(saidas):
    novo = json.loads((saidas['trab'] / 'corpus_contagens_mensais.json').read_text(encoding='utf-8'))
    cong = json.loads((RAIZ / 'data' / 'referencia' / 'corpus_contagens_mensais.json').read_text(encoding='utf-8'))
    assert novo == cong


def test_sondagem_de_titulos_contagens_iguais_as_de_referencia(saidas):
    obtido = ler_csv(saidas['res'] / 'tabelas' / 'sondagem_contagens_por_grupo.csv')
    assert obtido == ler_csv(REF / 'sondagem_contagens_por_grupo.csv')
    assert (saidas['trab'] / 'sondagem' / 'sondagem_titulos_LEMEP_episodios_juridicos.csv').exists()
    assert sum(int(r[1]) for r in obtido[1:]) == 88
