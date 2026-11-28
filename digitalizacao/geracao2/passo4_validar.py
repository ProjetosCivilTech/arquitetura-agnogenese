#!/usr/bin/env python3
"""Passo 4 (geração 2): conferências de coerência dos valores lidos (não usam dado externo além do que o site já mostra).

(1) NOVO >= ANTIGO. A geração 2 lê gráficos que contam 6 tipos de peça; a geração 1 (jan/2014–jun/2015) lia gráficos com 4 tipos.
    Em cada mês, valência e tópico, a contagem nova deve ser maior ou igual à antiga, dentro de uma tolerância de leitura
    (1,5 unidade; 3,0 nos gráficos de escala grande: Governo Federal e Política).
(2) CORPUS <= SITE. O corpus do LEMEP (5 veículos do painel) é um subconjunto do que o site conta; em jun/2015–dez/2018 a
    contagem do corpus não pode superar a do site (mesma tolerância).

Entradas: trabalho/geracao2/valores.json; contagens do corpus (trabalho/ ou data/referencia/); CSV largo da geração 1.
Saída: resultados/site_manchetometro/validacao_geracao2.json (resumo numérico) e relatório no terminal.

Uso: python digitalizacao/geracao2/passo4_validar.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

MONTHS = paths.MESES
TOLERANCIA_GRANDE = ('Governo Federal', 'Política')   # gráficos de escala grande: tolerância de 3,0 em vez de 1,5


def tol(t):
    return 3.0 if t in TOLERANCIA_GRANDE else 1.5


def main():
    NEW = paths.ler_json(paths.TRAB_G2 / 'valores.json')
    CORP = paths.contagens_corpus()['5veic']
    G1 = paths.geracao1_contagens()

    def site(t, s, m):
        return NEW[t]['res'][s]['val'][MONTHS.index(m)]

    resumo = {}
    print('=== (1) NOVO >= ANTIGO (jan/2014-jun/2015; antigo = 4 tipos de peça, novo = 6 tipos) ===')
    tot = dict(n=0, ge=0, gt=0)
    for t in ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal', 'Legislativo Federal', 'Política']:
        line = []
        for s in 'CNFA':
            d = []
            ratio = []
            for m in MONTHS[:18]:
                o = G1[(t, m)][s]
                n = site(t, s, m)
                d.append(n - o)
                ratio.append((n + 1) / (o + 1))
            d = np.array(d)
            ge = np.mean(d >= -tol(t))
            gt = np.mean(d > tol(t))
            line.append(f'{s}: novo>=antigo-tol {100 * ge:3.0f}% | estritamente maior {100 * gt:3.0f}% | razão mediana {np.median(ratio):.2f}')
            tot['n'] += len(d)
            tot['ge'] += int((d >= -tol(t)).sum())
            tot['gt'] += int((d > tol(t)).sum())
        print(t)
        for ln in line:
            print('   ', ln)
    print('TOTAL: %d pontos | novo>=antigo(tol) em %.1f%% | estritamente maior em %.1f%%' % (
        tot['n'], 100 * tot['ge'] / tot['n'], 100 * tot['gt'] / tot['n']))
    resumo['novo_vs_antigo'] = dict(pontos=tot['n'], pct_novo_ge_antigo=round(100 * tot['ge'] / tot['n'], 1),
                                    pct_estritamente_maior=round(100 * tot['gt'] / tot['n'], 1))

    print('\n=== (2) CORPUS (5 veículos) <= SITE, jun/2015-dez/2018 ===')
    viols = {}
    for t in ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal', 'Legislativo Federal', 'Economia', 'Política']:
        viol = []
        n_all = 0
        for m in MONTHS[MONTHS.index('2015-06'):]:
            for s in 'CNFA':
                cc = CORP.get(t, {}).get(m, {}).get(s, 0)
                sv = site(t, s, m)
                n_all += 1
                if cc > sv + tol(t):
                    viol.append((m, s, cc, round(sv, 1)))
        print('%-20s violações (corpus > site+tol): %d de %d%s' % (t, len(viol), n_all, '' if not viol else '  ex.: ' + str(viol[:5])))
        viols[t] = len(viol)
    resumo['corpus_maior_que_site'] = viols

    saida = paths.pasta(paths.SAIDA_SITE) / 'validacao_geracao2.json'
    paths.gravar_json(resumo, saida)
    print('gravado:', saida)


if __name__ == '__main__':
    main()
