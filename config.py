"""Configuração central do projeto LEMEP / Lava Jato.

Caminhos padrão do repositório + constantes de domínio usadas pelos scripts
(corpus/, figuras/, digitalizacao/, analises_site/, executar_tudo.py, tests/).

Variáveis de ambiente reconhecidas:
    LEMEP_CORPUS      -> pasta OU arquivo do corpus bruto
                         (default: data/raw/subset_lava_jato_2014_2018.csv)
    LEMEP_RESULTADOS  -> pasta de saída (default: resultados/)
    LEMEP_TRABALHO    -> pasta de trabalho/scratch (default: trabalho/)
"""
import os
from pathlib import Path

# ================================================================ raiz e pastas físicas
RAIZ       = Path(__file__).resolve().parent
DATA       = RAIZ / "data"
RAW        = DATA / "raw"
PRINTS     = DATA / "prints_manchetometro"
REFERENCIA = DATA / "referencia"

# aliases usados por alguns scripts
PRINTS_DIR     = PRINTS
REFERENCIA_DIR = REFERENCIA


# ================================================================ pastas operacionais
def _resolver_corpus():
    """LEMEP_CORPUS pode ser pasta (default) ou arquivo explícito."""
    env = os.environ.get("LEMEP_CORPUS")
    if env:
        p = Path(env)
        return (p / "subset_lava_jato_2014_2018.csv") if p.is_dir() else p
    return RAW / "subset_lava_jato_2014_2018.csv"


CORPUS     = _resolver_corpus()
RESULTADOS = Path(os.environ.get("LEMEP_RESULTADOS", str(RAIZ / "resultados")))
TRABALHO   = Path(os.environ.get("LEMEP_TRABALHO",   str(RAIZ / "trabalho")))


# ================================================================ domínio: valências
VALENCIAS = ["Contrária", "Favorável", "Neutra", "Ambivalente"]


# ================================================================ domínio: veículos e tipos
VEICULOS = [
    "Folha de S.Paulo",
    "O Estado de S. Paulo",
    "O Globo",
    "Valor Econômico",
    "Correio Braziliense",
]
VEICULOS_TABELA = {v: v for v in VEICULOS}

TIPOS_NOTICIARIO = ["Notícia", "Reportagem", "Entrevista", "Nota"]
TIPOS_OPINIAO    = ["Artigo", "Editorial", "Coluna", "Opinião"]


# ================================================================ domínio: janela e cortes
JANELA = ("2014-01", "2018-12")

CORTE_AFASTAMENTO = "2016-05-12"
CORTE_JBS         = "2017-05-17"

QUATRO_MAIORES = ["PT", "Lula", "Governo Federal", "Judiciário Federal"]


# ================================================================ utilidades
def garantir_pastas(*extras):
    """Cria RESULTADOS, TRABALHO e eventuais pastas extras."""
    for p in (RESULTADOS, TRABALHO, *extras):
        Path(p).mkdir(parents=True, exist_ok=True)