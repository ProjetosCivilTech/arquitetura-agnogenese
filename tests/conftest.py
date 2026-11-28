"""Fixtures compartilhadas pelos testes.

Os testes que rodam os scripts usam pastas temporárias (LEMEP_RESULTADOS / LEMEP_TRABALHO) e nunca tocam em resultados/ nem em
trabalho/. Testes que dependem de arquivos não versionados são PULADOS (não falham) quando o arquivo não existe:
  - corpus do LEMEP (data/raw/ ou LEMEP_CORPUS)  -> tests/test_corpus.py
  - prints do site (data/prints_manchetometro/)    -> tests/test_digitalizacao.py, tests/test_figuras.py
"""
import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
REF = RAIZ / 'tests' / 'referencia'
sys.path.insert(0, str(RAIZ))
import config  # noqa: E402


def pytest_configure(config):
    config.addinivalue_line('markers', 'lento: roda os pipelines completos (digitalização, figuras); dezenas de segundos')


def rodar(script, *args, res=None, trab=None, extra_env=None):
    """Roda um script do repositório em outro processo, com saídas em pastas temporárias. Retorna o CompletedProcess."""
    env = dict(os.environ)
    if res is not None:
        env['LEMEP_RESULTADOS'] = str(res)
    if trab is not None:
        env['LEMEP_TRABALHO'] = str(trab)
    env.update(extra_env or {})
    return subprocess.run([sys.executable, str(RAIZ / script), *map(str, args)], env=env, cwd=RAIZ, capture_output=True, text=True)


def ler_csv(caminho):
    """CSV do repositório (separador ';', utf-8-sig) como lista de listas de texto."""
    with open(caminho, newline='', encoding='utf-8-sig') as f:
        return list(csv.reader(f, delimiter=';'))


def num(txt):
    """Número com vírgula decimal -> float; None se não for número."""
    try:
        return float(txt.replace('.', '').replace(',', '.')) if (',' in txt and '.' in txt) else float(txt.replace(',', '.'))
    except ValueError:
        return None


def comparar_csv(obtido, esperado, max_celulas=25, tol_decimal=0.011):
    """Compara dois CSV célula a célula. Texto e tamanho devem ser idênticos. Células numéricas podem diferir pouco, para tolerar
    arredondamento em outra plataforma (BLAS/versões): no máximo `max_celulas` células, cada uma com diferença <= 1 unidade
    (colunas inteiras) ou <= tol_decimal (colunas com casas decimais). Nesta máquina a igualdade é exata (0 células diferentes)."""
    a, b = ler_csv(obtido), ler_csv(esperado)
    assert a[0] == b[0], f'cabeçalhos diferentes: {a[0]} x {b[0]}'
    assert len(a) == len(b), f'nº de linhas diferente: {len(a)} x {len(b)}'
    difs = []
    for i, (x, y) in enumerate(zip(a, b)):
        assert len(x) == len(y), f'linha {i}: nº de colunas diferente'
        for j, (u, v) in enumerate(zip(x, y)):
            if u == v:
                continue
            fu, fv = num(u), num(v)
            assert fu is not None and fv is not None, f'linha {i}, coluna {a[0][j]}: texto difere ({u!r} x {v!r})'
            inteiro = ('.' not in u and ',' not in u and '.' not in v and ',' not in v)
            limite = 1.0 if inteiro else tol_decimal
            assert abs(fu - fv) <= limite + 1e-9, f'linha {i}, coluna {a[0][j]}: {u} x {v} (limite {limite})'
            difs.append((i, a[0][j], u, v))
    assert len(difs) <= max_celulas, f'{len(difs)} células diferentes (máx. {max_celulas}): {difs[:5]}'
    return difs


@pytest.fixture(scope='session')
def corpus_csv():
    caminho = Path(config.CORPUS)
    if not caminho.exists():
        pytest.skip('corpus do LEMEP não disponível (data/raw/ ou LEMEP_CORPUS): teste pulado')
    return caminho


@pytest.fixture(scope='session')
def prints_ok():
    if not (config.PRINTS / 'geracao2' / 'PT.png').exists() or not (config.PRINTS / 'geracao1' / 'PT.png').exists():
        pytest.skip('prints do site não disponíveis (data/prints_manchetometro/): teste pulado')


@pytest.fixture(scope='session')
def saidas_digitalizacao(prints_ok, tmp_path_factory):
    """Roda executar_tudo.py (digitalização, análises do site e figuras) uma vez, em pastas temporárias."""
    base = tmp_path_factory.mktemp('digitalizacao')
    res, trab = base / 'resultados', base / 'trabalho'
    p = rodar('executar_tudo.py', '--etapas', 'digitalizacao', 'analises', 'figuras', res=res, trab=trab)
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-3000:]
    return dict(res=res, trab=trab, stdout=p.stdout)
