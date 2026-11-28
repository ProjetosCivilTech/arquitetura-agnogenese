"""Testes que NÃO precisam do corpus nem dos prints: coerência interna dos dados publicados e conferência com o texto do TCC."""
import json
import subprocess
from pathlib import Path

import pytest

from conftest import RAIZ, REF, ler_csv, num, rodar

RES = RAIZ / 'resultados'
MESES = [f'{a}-{m:02d}' for a in range(2014, 2019) for m in range(1, 13)]


def test_serie_mensal_figuras_14_15():
    """32 meses (set/2015–abr/2018); 6.156 peças na janela; percentuais coerentes com as contagens."""
    L = ler_csv(REF / 'serie_mensal_figuras_14_15.csv')
    cab, linhas = L[0], L[1:]
    assert len(linhas) == 32
    assert [r[0] for r in linhas][0] == '2015-09' and [r[0] for r in linhas][-1] == '2018-04'
    assert sum(int(r[1]) for r in linhas) == 6156
    for r in linhas:
        d = dict(zip(cab, r))
        for ator in ('lula', 'pt', 'gf'):
            n, c = int(d[f'{ator}_n']), int(d[f'{ator}_contraria_n'])
            assert c <= n
            assert abs(num(d[f'{ator}_contraria_pct']) - 100 * c / n) <= 0.051
    # o arquivo versionado em resultados/ é o mesmo que a referência
    assert ler_csv(RES / 'series_e_figuras_14_15' / 'serie_mensal_figuras_14_15.csv') == L


def test_dados_extraidos_geracao2_consistentes():
    L = ler_csv(REF / 'lemep_manchetometro_2014_2018_largo.csv')
    cab = L[0]
    linhas = [dict(zip(cab, r)) for r in L[1:]]
    assert len(linhas) == 60 * 7
    assert {r['topico'] for r in linhas} == {'PT', 'Lula', 'Governo Federal', 'Judiciário Federal', 'Economia', 'Política', 'Legislativo Federal'}
    assert [r['mes'] for r in linhas if r['topico'] == 'PT'] == MESES
    for r in linhas:
        c, f, n, a = (int(r[f'site_{k}']) for k in ('contraria', 'favoravel', 'neutra', 'ambivalente'))
        assert c + f + n + a == int(r['site_total']) > 0
        assert abs(num(r['pct_contraria']) - 100 * c / (c + f + n + a)) <= 0.051
    longo = ler_csv(REF / 'lemep_manchetometro_2014_2018_longo.csv')
    assert len(longo) - 1 == 60 * 7 * 4


def test_dados_extraidos_geracao1_consistentes():
    L = ler_csv(REF / 'lemep_manchetometro_jan2014_jun2015_largo.csv')
    cab = L[0]
    linhas = [dict(zip(cab, r)) for r in L[1:]]
    assert len(linhas) == 18 * 6
    for r in linhas:
        v = [int(r[k]) for k in ('favoravel', 'contraria', 'neutra', 'ambivalente')]
        assert sum(v) == int(r['total']) > 0
    assert len(ler_csv(REF / 'lemep_manchetometro_jan2014_jun2015_longo.csv')) - 1 == 18 * 6 * 4


def test_corpus_no_csv_largo_igual_as_contagens_congeladas():
    """As colunas corpus5_* do CSV largo devem ser exatamente as contagens agregadas congeladas em data/referencia/."""
    cong = json.loads((RAIZ / 'data' / 'referencia' / 'corpus_contagens_mensais.json').read_text(encoding='utf-8'))['5veic']
    L = ler_csv(REF / 'lemep_manchetometro_2014_2018_largo.csv')
    for r in (dict(zip(L[0], x)) for x in L[1:]):
        c = cong.get(r['topico'], {}).get(r['mes'], {})
        for k, col in (('C', 'contraria'), ('F', 'favoravel'), ('N', 'neutra'), ('A', 'ambivalente')):
            assert int(r[f'corpus5_{col}']) == c.get(k, 0), (r['topico'], r['mes'], col)


def test_corpus_nao_supera_o_site():
    """O corpus (5 veículos) é subconjunto do que o site conta: de jun/2015 em diante, corpus <= site (tolerância de leitura)."""
    L = ler_csv(REF / 'lemep_manchetometro_2014_2018_largo.csv')
    for r in (dict(zip(L[0], x)) for x in L[1:]):
        if r['mes'] < '2015-06':
            continue
        tol = 3 if r['topico'] in ('Governo Federal', 'Política') else 2
        for col in ('contraria', 'favoravel', 'neutra', 'ambivalente'):
            assert int(r[f'corpus5_{col}']) <= int(r[f'site_{col}']) + tol, (r['topico'], r['mes'], col)


def test_tabelas_versionadas_batem_com_as_do_tcc():
    """resultados/tabelas/tabela_N_*.csv (versionados) = células das Tabelas 2 a 7 do TCC (tests/referencia/tcc_tabelas_T2_T7.json)."""
    ref = json.loads((REF / 'tcc_tabelas_T2_T7.json').read_text(encoding='utf-8'))
    arquivos = {'T2': 'tabela_2_composicao.csv', 'T3': 'tabela_3_valencia_por_ator.csv', 'T4': 'tabela_4_valencia_por_veiculo.csv',
                'T5': 'tabela_5_recortes_temporais.csv', 'T6': 'tabela_6_marcos.csv', 'T7': 'tabela_7_pecas_do_quadro1_por_ator.csv'}

    def limpa(linha):
        linha = list(linha)
        while linha and linha[-1] == '':
            linha.pop()
        return linha
    for chave, nome in arquivos.items():
        obtido = [limpa(r) for r in ler_csv(RES / 'tabelas' / nome)]
        assert obtido == [limpa(r) for r in ref[chave]], f'{nome} difere de {chave} do TCC'


def test_tabela_pre_janela_confere_com_o_texto_do_tcc(tmp_path):
    """Roda analises_site/tabela_pre_janela_tcc.py (33 conferências: Tabela 1 e números do texto) a partir do CSV publicado."""
    p = rodar('analises_site/tabela_pre_janela_tcc.py', '--largo', REF / 'lemep_manchetometro_2014_2018_largo.csv', '--saida', tmp_path)
    assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
    assert 'DIVERGE' not in p.stdout
    assert sum(1 for linha in p.stdout.splitlines() if linha.startswith('ok ')) == 33


def test_nenhum_arquivo_do_corpus_versionado():
    """Guarda: o corpus bruto e listas de títulos linha a linha não podem entrar no repositório."""
    try:
        saida = subprocess.run(['git', 'ls-files'], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.split('\n')
        arquivos = [RAIZ / f for f in saida if f]
    except (OSError, subprocess.CalledProcessError):      # fora de um repositório git: varre a pasta (menos data/raw e trabalho/)
        arquivos = [p for p in RAIZ.rglob('*') if p.is_file() and 'data/raw' not in p.as_posix() and '/trabalho/' not in p.as_posix()
                    and '/.git/' not in p.as_posix() and '__pycache__' not in p.as_posix()]
    permitidos = {'data/referencia/quadro1_pecas.csv'}      # Quadro 1 do próprio TCC (≈ 30 peças citadas)
    for p in arquivos:
        rel = p.relative_to(RAIZ).as_posix()
        assert not Path(rel).name.startswith('subset_lava_jato'), f'corpus no repositório: {rel}'
        assert not Path(rel).name.startswith('sondagem_titulos_'), f'lista de títulos no repositório: {rel}'
        if p.suffix == '.csv' and rel not in permitidos and p.stat().st_size > 0:
            cab = ler_csv(p)[0]
            assert not ({'titulo', 'url'} & {c.strip().lower() for c in cab}), f'CSV com colunas de peça (título/URL): {rel}'
