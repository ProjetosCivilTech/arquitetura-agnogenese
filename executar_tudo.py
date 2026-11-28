#!/usr/bin/env python3
"""Roda o repositório inteiro, na ordem certa, e mostra o tempo de cada passo. Para no primeiro erro.

Etapas (grupos):
  corpus         corpus/01..05      precisa do corpus do LEMEP (não versionado; ver README, "Dados e autorização")
  digitalizacao  geração 1, geração 2 e validação dos moldes (prints do site -> valores lidos)
  analises       analises_site/*    agregados, CSV finais, estatísticas da pré-janela e conferência com o texto do TCC
  figuras        figuras do site (pré-janela, 60 meses, geração 1), ciclo MCIS e figuras do capítulo de 2013

Sem o corpus, a etapa `corpus` é pulada e o resto roda normalmente com as contagens agregadas congeladas em data/referencia/.

Uso:
  python executar_tudo.py                       # tudo (pula `corpus` se o corpus não estiver disponível)
  python executar_tudo.py --corpus CAMINHO.csv  # indica onde está o corpus
  python executar_tudo.py --etapas digitalizacao analises figuras
  python executar_tudo.py --sem-corpus
Saídas: resultados/ (versionado) e trabalho/ (intermediários; não versionado). Para gravar em outras pastas, defina
LEMEP_RESULTADOS e LEMEP_TRABALHO antes de rodar (ver config.py).
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
import config  # noqa: E402

ETAPAS = {
    'corpus': [
        ['corpus/01_tabelas_tcc.py'],
        ['corpus/02_efeito_cargo.py'],
        ['corpus/03_series_mensais_figuras_14_15.py'],
        ['corpus/04_contagens_mensais_por_topico.py'],
        ['corpus/05_sondagem_titulos.py'],
    ],
    'digitalizacao': [
        ['digitalizacao/geracao1/executar.py'],
        ['digitalizacao/geracao2/executar.py'],
        ['digitalizacao/geracao2/validar_moldes_geracao1.py'],
    ],
    'analises': [
        ['analises_site/agregados_por_periodo.py'],
        ['analises_site/tabelas_csv_site.py'],
        ['analises_site/pre_janela_estatisticas.py'],
        ['analises_site/tabela_pre_janela_tcc.py'],
    ],
    'figuras': [
        ['figuras/fig_prejanela.py'],
        ['figuras/fig_60_meses.py'],
        ['figuras/fig_geracao1.py'],
        ['figuras/fig_ciclo_mcis.py', '--fase3', 'agnogenese', '--saida', str(config.RESULTADOS / 'figuras' / 'Figura_11_ciclo_MCIS_fase3_agnogenese.png')],
        ['figuras/fig_ciclo_mcis.py', '--fase3', 'saliencia', '--saida', str(config.RESULTADOS / 'figuras' / 'Figura_11_ciclo_MCIS_fase3_saliencia.png')],
        ['figuras/figuras_tcc_2013.py'],
    ],
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--corpus', default=None, help='caminho do subset_lava_jato_2014_2018.csv (padrão: config.CORPUS)')
    ap.add_argument('--etapas', nargs='*', choices=list(ETAPAS), help='grupos a rodar (padrão: todos)')
    ap.add_argument('--sem-corpus', action='store_true', help='pula a etapa `corpus`')
    args = ap.parse_args()

    env = dict(os.environ)
    if args.corpus:
        env['LEMEP_CORPUS'] = str(Path(args.corpus).resolve())
    corpus = Path(env.get('LEMEP_CORPUS', config.CORPUS))
    etapas = args.etapas or list(ETAPAS)
    if 'corpus' in etapas:
        if args.sem_corpus:
            etapas.remove('corpus')
        elif not corpus.exists():
            if args.etapas:   # pediu `corpus` explicitamente
                sys.exit(f'Corpus não encontrado: {corpus}\nCopie o arquivo para data/raw/, ou use --corpus, ou a variável LEMEP_CORPUS.')
            print(f'[aviso] corpus não encontrado em {corpus}: etapa `corpus` pulada (usa as contagens congeladas de data/referencia/).\n')
            etapas.remove('corpus')

    (config.RESULTADOS / 'figuras').mkdir(parents=True, exist_ok=True)
    t_total = time.time()
    for etapa in etapas:
        print(f'\n################################## etapa: {etapa}', flush=True)
        for cmd in ETAPAS[etapa]:
            nome = cmd[0]
            print(f'\n=== {nome}', flush=True)
            t0 = time.time()
            r = subprocess.run([sys.executable, str(RAIZ / nome)] + cmd[1:], env=env, cwd=RAIZ)
            print(f'--- {nome}: {time.time() - t0:.1f} s', flush=True)
            if r.returncode != 0:
                sys.exit(f'FALHOU: {nome} (código {r.returncode})')
    print(f'\nConcluído em {time.time() - t_total:.0f} s. Saídas em {config.RESULTADOS}')


if __name__ == '__main__':
    main()
