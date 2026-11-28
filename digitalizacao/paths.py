"""Caminhos e leitores compartilhados pelos scripts de digitalização (gerações 1 e 2) e pelas análises do site.

Entradas : data/prints_manchetometro/geracao1|geracao2/*.png   (capturas dos gráficos públicos do Manchetômetro)
Intermed.: trabalho/geracao1|geracao2/*.json                    (regeneráveis; não versionados)
Saídas   : resultados/site_manchetometro/                       (CSV finais, erro de leitura, figuras)

As pastas de saída seguem config.py (variáveis LEMEP_RESULTADOS e LEMEP_TRABALHO).
"""
import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
import config  # noqa: E402

# ------------------------------------------------------------------------------------------------ entradas
PRINTS_G1 = config.PRINTS / 'geracao1'          # 6 gráficos, jan/2014–jun/2015 (18 meses)
PRINTS_G2 = config.PRINTS / 'geracao2'          # 7 gráficos, jan/2014–dez/2018 (60 meses)

# nome do tópico -> nome do arquivo PNG (o mesmo nome nas duas gerações)
ARQUIVO_PRINT = {
    'PT': 'PT.png',
    'Lula': 'Lula.png',
    'Governo Federal': 'Governo_Federal.png',
    'Judiciário Federal': 'Judiciario_Federal.png',
    'Economia': 'Economia.png',
    'Política': 'Politica.png',
    'Legislativo Federal': 'Legislativo_Federal.png',
}

# ------------------------------------------------------------------------------------------------ intermediários
TRAB_G1 = config.TRABALHO / 'geracao1'
TRAB_G2 = config.TRABALHO / 'geracao2'
CONTAGENS_CORPUS_TRAB = config.TRABALHO / 'corpus_contagens_mensais.json'      # gerado por corpus/04 (precisa do corpus)
CONTAGENS_CORPUS_REF = config.REFERENCIA / 'corpus_contagens_mensais.json'     # cópia congelada, só contagens agregadas

# ------------------------------------------------------------------------------------------------ saídas
SAIDA_SITE = config.RESULTADOS / 'site_manchetometro'
SAIDA_G1 = SAIDA_SITE / 'geracao1_jan2014_jun2015'
REF = config.RAIZ / 'tests' / 'referencia'

LARGO_G1 = 'lemep_manchetometro_jan2014_jun2015_largo.csv'
LARGO_G2 = 'lemep_manchetometro_2014_2018_largo.csv'

MESES = [f'{a}-{m:02d}' for a in range(2014, 2019) for m in range(1, 13)]     # jan/2014 a dez/2018 (60 pontos)
TOPICOS_G2 = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal', 'Economia', 'Política', 'Legislativo Federal']
NOMES = {'F': 'Favorável', 'C': 'Contrária', 'N': 'Neutra', 'A': 'Ambivalente'}


def pasta(caminho):
    """Cria a pasta (e as superiores) e a devolve."""
    caminho = Path(caminho)
    caminho.mkdir(parents=True, exist_ok=True)
    return caminho


def ler_json(caminho):
    caminho = Path(caminho)
    if not caminho.exists():
        sys.exit(f'Arquivo não encontrado: {caminho}\nRode antes o passo anterior da digitalização (ver README, "Como rodar").')
    return json.loads(caminho.read_text(encoding='utf-8'))


def gravar_json(obj, caminho):
    caminho = Path(caminho)
    pasta(caminho.parent)
    caminho.write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')


def contagens_corpus():
    """Contagens mensais do corpus por tópico e valência: {'5veic': {...}, '6veic': {...}}.

    Usa a versão gerada por corpus/04 (trabalho/) se existir; caso contrário, a cópia congelada em data/referencia/
    (só contagens agregadas; permite rodar tudo sem o corpus bruto).
    """
    for caminho in (CONTAGENS_CORPUS_TRAB, CONTAGENS_CORPUS_REF):
        if caminho.exists():
            return json.loads(caminho.read_text(encoding='utf-8'))
    sys.exit('Contagens do corpus não encontradas (nem em trabalho/ nem em data/referencia/).')


def _csv_pt(caminho):
    with open(caminho, newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter=';'))


def caminho_largo(nome, saida_padrao):
    """CSV largo publicado: usa o regenerado em resultados/ se existir; senão, a cópia de referência em tests/referencia/."""
    for p in (Path(saida_padrao) / nome, REF / nome):
        if p.exists():
            return p
    sys.exit(f'CSV não encontrado: {nome}')


def geracao1_contagens():
    """Geração 1 (jan/2014–jun/2015), lida do CSV largo: {(tópico, 'AAAA-MM'): {'F': n, 'C': n, 'N': n, 'A': n}}."""
    out = {}
    for r in _csv_pt(caminho_largo(LARGO_G1, SAIDA_G1)):
        out[(r['topico'], r['mes_fim'][:7])] = dict(F=int(r['favoravel']), C=int(r['contraria']), N=int(r['neutra']),
                                                    A=int(r['ambivalente']))
    return out


def geracao2_contagens(caminho=None):
    """Geração 2 (60 meses), lida do CSV largo: {(tópico, 'AAAA-MM'): {'F': n, 'C': n, 'N': n, 'A': n}} (contagens do site)."""
    caminho = caminho or caminho_largo(LARGO_G2, SAIDA_SITE)
    out = {}
    for r in _csv_pt(caminho):
        out[(r['topico'], r['mes'])] = dict(F=int(r['site_favoravel']), C=int(r['site_contraria']), N=int(r['site_neutra']),
                                            A=int(r['site_ambivalente']))
    return out
