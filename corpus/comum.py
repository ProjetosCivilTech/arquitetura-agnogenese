"""Utilitários comuns aos scripts do corpus: leitura do CSV do LEMEP, estatística de valência, formatação em pt-BR."""
import argparse
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

V = config.VALENCIAS


def argumentos(descricao, extra=None):
    """Argumentos padrão: --corpus e --saida. `extra` é uma função opcional que recebe o parser."""
    p = argparse.ArgumentParser(description=descricao)
    p.add_argument('--corpus', default=str(config.CORPUS), help='caminho do subset_lava_jato_2014_2018.csv (padrão: config.CORPUS)')
    p.add_argument('--saida', default=None, help='pasta de saída (padrão: definida em cada script)')
    if extra:
        extra(p)
    return p.parse_args()


def carregar_corpus(caminho=None):
    """Lê o corpus do LEMEP (separador ';', utf-8-sig). Todas as colunas como texto; acrescenta d (data), ym (mês) e y (ano)."""
    caminho = Path(caminho or config.CORPUS)
    if not caminho.exists():
        sys.exit(f'Corpus não encontrado: {caminho}\n'
                 'Copie subset_lava_jato_2014_2018.csv para data/raw/, ou use --corpus, ou a variável LEMEP_CORPUS.')
    df = pd.read_csv(caminho, sep=';', encoding='utf-8-sig', dtype=str, keep_default_na=False, low_memory=False)
    df['d'] = pd.to_datetime(df['dt'])
    df['ym'] = df.d.dt.to_period('M')
    df['y'] = df.d.dt.year
    return df


def pasta_saida(arg, padrao):
    p = Path(arg) if arg else Path(padrao)
    p.mkdir(parents=True, exist_ok=True)
    return p


def distribuicao(serie):
    """Contagem das quatro valências (só linhas com valência codificada). Retorna (N, {valência: contagem})."""
    s = serie[serie.isin(V)]
    return len(s), {v: int((s == v).sum()) for v in V}


def estatistica(df, coluna):
    """N e percentual (1 casa) de cada valência para um ator/tema. Chaves: n, C, F, N, A."""
    s = df[coluna][df[coluna].isin(V)]
    n = len(s)
    out = dict(n=int(n))
    for k, v in (('C', 'Contrária'), ('F', 'Favorável'), ('N', 'Neutra'), ('A', 'Ambivalente')):
        out[k] = round(100 * float((s == v).mean()), 1) if n else None
    return out


# ------------------------------------------------------------------------------------------ formatação pt-BR
def r1(x, casas=1):
    """Arredondamento 'meia para cima' (como nas tabelas do TCC), sem depender do arredondamento bancário do Python."""
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP))


def pt(x, casas=1):
    return f'{r1(x, casas):.{casas}f}'.replace('.', ',')


def mil(n):
    return f'{int(n):,}'.replace(',', '.')


def pct(num, den):
    return 100.0 * num / den
