#!/usr/bin/env python3
"""Tabela da pré-janela do TCC (jan/2014–ago/2015, lida dos gráficos do site) e conferência dos números citados no texto.

Calcula, a partir do CSV largo publicado dos dados extraídos (lemep_manchetometro_2014_2018_largo.csv), as proporções de cada
valência nos quatro tópicos usados no TCC (PT, Lula, Governo Federal, Judiciário Federal), a razão Contrária:Favorável e, para
comparação, o % Contrária do corpus inteiro (6 veículos; valores da Tabela 3 do TCC, vindos das contagens agregadas do corpus).
Em seguida compara cada número citado no texto do TCC (versão de 27/11/2026) com o recalculado ("ok" ou "DIVERGE"); o script
termina com status 1 se houver divergência.

Não precisa do corpus bruto nem dos prints: só do CSV publicado e das contagens agregadas (data/referencia/).

Saída (resultados/site_manchetometro/): tabela_pre_janela.csv
Uso: python analises_site/tabela_pre_janela_tcc.py [--largo CSV] [--saida PASTA]
"""
import argparse
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'digitalizacao'))
import paths  # noqa: E402

TOP4 = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']
M = paths.MESES
PRE = (M.index('2014-01'), M.index('2015-08'))

# números citados no texto do TCC (tabela da pré-janela e parágrafos que a comentam)
ESPERADO = {
    'PT': dict(n=4216, C=72.9, F=1.5, N=23.1, A=2.5, razao=50, corpus_C=83.7),
    'Lula': dict(n=2104, C=62.9, F=4.3, N=29.4, A=3.4, razao=15, corpus_C=81.4),
    'Governo Federal': dict(n=9963, C=65.7, F=3.7, N=25.0, A=5.6, razao=18, corpus_C=72.2),
    'Judiciário Federal': dict(n=1639, C=14.7, F=15.0, N=65.9, A=4.4, razao=1, corpus_C=13.5),
}
ESPERADO_PT_SUBPERIODOS = {'jan–fev/2014': (('2014-01', '2014-02'), 82.0, 300), '1º semestre de 2014': (('2014-01', '2014-06'), 79.6, None),
                           'jul–out/2014': (('2014-07', '2014-10'), 55.5, None), 'nov/2014–ago/2015': (('2014-11', '2015-08'), 76.7, None)}


def r1(x):
    """Arredondamento 'meia para cima' com 1 casa (como nas tabelas do TCC)."""
    return float(Decimal(repr(float(x))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def pt(x):
    return f'{r1(x):.1f}'.replace('.', ',')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--largo', default=None, help='CSV largo dos dados extraídos (padrão: resultados/site_manchetometro/ ou tests/referencia/)')
    ap.add_argument('--saida', default=None, help='pasta de saída (padrão: resultados/site_manchetometro/)')
    args = ap.parse_args()
    G2 = paths.geracao2_contagens(args.largo)
    CORP6 = paths.contagens_corpus()['6veic']
    saida = paths.pasta(args.saida or paths.SAIDA_SITE)

    def soma(t, a, b):
        meses = M[M.index(a):M.index(b) + 1]
        tot = {s: sum(G2[(t, m)][s] for m in meses) for s in 'CFNA'}
        return sum(tot.values()), tot

    bad = []

    def check(nome, obtido, esperado):
        ok = obtido == esperado
        print(f"{'ok     ' if ok else 'DIVERGE'}  {nome}: obtido {obtido} | texto do TCC {esperado}")
        if not ok:
            bad.append(nome)

    linhas = []
    for t in TOP4:
        n, tot = soma(t, M[PRE[0]], M[PRE[1]])
        p = {s: r1(100 * tot[s] / n) for s in 'CFNA'}
        razao = tot['C'] / tot['F']
        c6 = {s: sum(CORP6[t][m][s] for m in CORP6[t]) for s in 'CFNA'}
        corpus_C = r1(100 * c6['C'] / sum(c6.values()))
        e = ESPERADO[t]
        check(f'{t}: n (valências, pré-janela)', n, e['n'])
        for s in 'CFNA':
            check(f'{t}: % {s}', p[s], e[s])
        check(f'{t}: razão C:F (aprox.)', round(razao), e['razao'])
        check(f'{t}: % Contrária no corpus inteiro (Tabela 3)', corpus_C, e['corpus_C'])
        linhas.append([t, n] + [pt(100 * tot[s] / n) for s in 'CFNA'] + [f'{razao:.1f}'.replace('.', ','), pt(corpus_C)])
    print()
    for nome, ((a, b), pct_esp, n_esp) in ESPERADO_PT_SUBPERIODOS.items():
        n, tot = soma('PT', a, b)
        check(f'PT, {nome}: % Contrária', r1(100 * tot['C'] / n), pct_esp)
        if n_esp is not None:
            check(f'PT, {nome}: n', n, n_esp)

    with open(saida / 'tabela_pre_janela.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['topico', 'valencias_pre_janela', 'contraria', 'favoravel', 'neutra', 'ambivalente', 'razao_contraria_para_favoravel',
                    'contraria_corpus_inteiro_tabela3'])
        w.writerows(linhas)
    print('\ngravado:', saida / 'tabela_pre_janela.csv')
    if bad:
        print(f'\n{len(bad)} DIVERGÊNCIA(S): {bad}')
        sys.exit(1)
    print('\nTodos os números citados no texto conferem.')


if __name__ == '__main__':
    main()