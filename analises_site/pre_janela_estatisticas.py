#!/usr/bin/env python3
"""Estatísticas da pré-janela (jan/2014–ago/2015) lidas dos gráficos do site: relatório de apoio à Tabela 1 e à nota metodológica.

Blocos do relatório:
  (a) geração 2 x geração 1 (jan/2014–jun/2015): diferença de contagem por tópico e série (a geração 2 conta 6 tipos de peça;
      a geração 1, 4)
  (b) pré-janela por subperíodo (1º semestre de 2014, campanha jul–out/2014, nov/2014–ago/2015): n e % Contrária/Favorável/Neutra
  (c) corpus (5 veículos) nos meses finais da pré-janela (jun–ago/2015): o corpus quase não cobre esse trecho
  (d) sensibilidade ao fim da pré-janela e a jan/2014: % Contrária / % Favorável
  (e) corpus inteiro (6 veículos), % Contrária e n: valores da Tabela 3 do TCC

Entradas: trabalho/geracao2/valores.json; contagens do corpus (trabalho/ ou data/referencia/); CSV largo da geração 1.
Sem saída em arquivo (para a tabela em CSV e a conferência com o texto do TCC, ver tabela_pre_janela_tcc.py).

Uso: python analises_site/pre_janela_estatisticas.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'digitalizacao'))
import paths  # noqa: E402

M = paths.MESES
TOP4 = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']


def main():
    NEW = paths.ler_json(paths.TRAB_G2 / 'valores.json')
    CORP = paths.contagens_corpus()
    CORP5 = CORP['5veic']
    CORP6 = CORP['6veic']
    G1 = paths.geracao1_contagens()

    def I(m):
        return M.index(m)

    def cnt(t):
        return {s: np.array([round(v) for v in NEW[t]['res'][s]['val']], int) for s in 'CFNA'}

    print('=== (a) novo x antigo (jan/2014-jun/2015): diferença novo-antigo, por tópico/série ===')
    for t in ['PT', 'Lula', 'Judiciário Federal', 'Legislativo Federal', 'Governo Federal', 'Política']:
        c = cnt(t)
        line = []
        for s in 'CNFA':
            d = np.array([c[s][I(m)] - G1[(t, m)][s] for m in M[:18]])
            line.append('%s: =0 %2d | +-1 %2d | >+1 %2d | <-1 %2d' % (s, (d == 0).sum(), (np.abs(d) == 1).sum(), (d > 1).sum(), (d < -1).sum()))
        print('%-20s' % t, ' || '.join(line))
    print()
    print('=== (b) pré-janela por subperíodo: n e % Contrária ===')
    subs = {'jan-jun/2014': ('2014-01', '2014-06'), 'jul-out/2014 (campanha)': ('2014-07', '2014-10'),
            'nov/2014-ago/2015': ('2014-11', '2015-08'), 'PRE jan/2014-ago/2015': ('2014-01', '2015-08')}
    for t in TOP4:
        c = cnt(t)
        out = []
        for k, (a, b) in subs.items():
            n = sum(c[s][I(a):I(b) + 1].sum() for s in 'CFNA')
            out.append('%s: n=%d C=%.1f F=%.1f N=%.1f' % (k, n, 100 * c['C'][I(a):I(b) + 1].sum() / n, 100 * c['F'][I(a):I(b) + 1].sum() / n,
                                                          100 * c['N'][I(a):I(b) + 1].sum() / n))
        print(t)
        for o in out:
            print('    ', o)
    print()
    print('=== (c) corpus (5 veículos) nos meses finais da pré-janela: valências por tópico (todas as 4 valências) ===')
    for t in TOP4:
        c = cnt(t)
        n_pre = sum(c[s][:I('2015-08') + 1].sum() for s in 'CFNA')
        row = []
        for m in ('2015-06', '2015-07', '2015-08'):
            cc = sum(CORP5.get(t, {}).get(m, {}).get(s, 0) for s in 'CFNA')
            st = sum(c[s][I(m)] for s in 'CFNA')
            row.append('%s corpus=%d site=%d' % (m, cc, st))
        tot = sum(sum(CORP5.get(t, {}).get(m, {}).get(s, 0) for s in 'CFNA') for m in ('2015-06', '2015-07', '2015-08'))
        print('%-20s %s | corpus em jun-ago/2015 = %d (%.2f%% do n da pré-janela no site)' % (t, ' ; '.join(row), tot, 100 * tot / n_pre))
    print()
    print('=== (d) sensibilidade ao fim da pré-janela e a jan/2014: % Contrária / % Favorável ===')
    for t in TOP4:
        c = cnt(t)
        out = []
        for k, (a, b) in {'jan14-mai15 (antes de 1/6/2015)': ('2014-01', '2015-05'), 'jan14-jul15': ('2014-01', '2015-07'),
                          'jan14-ago15 (adotado)': ('2014-01', '2015-08'), 'fev14-ago15 (sem jan/14)': ('2014-02', '2015-08')}.items():
            n = sum(c[s][I(a):I(b) + 1].sum() for s in 'CFNA')
            out.append('%s %.1f/%.1f' % (k, 100 * c['C'][I(a):I(b) + 1].sum() / n, 100 * c['F'][I(a):I(b) + 1].sum() / n))
        print('%-20s' % t, ' | '.join(out))
    print()
    print('=== (e) Tabela 3 (corpus inteiro, 6 veículos): % Contrária e n ===')
    for t in TOP4:
        tot = {s: sum(CORP6[t][m][s] for m in CORP6[t]) for s in 'CFNA'}
        n = sum(tot.values())
        print('%-20s n=%d C=%.1f F=%.1f N=%.1f A=%.1f' % (t, n, *(100 * tot[s] / n for s in 'CFNA')))


if __name__ == '__main__':
    main()
