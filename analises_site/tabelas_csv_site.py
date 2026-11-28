#!/usr/bin/env python3
"""CSV finais dos dados extraídos dos gráficos do site (geração 2) e tabela resumo pré-janela x janela.

Saídas (resultados/site_manchetometro/):
  lemep_manchetometro_2014_2018_largo.csv   1 linha por tópico e mês: contagens do site por valência, percentuais, contagens do corpus
                                            (5 veículos) e o número de pontos lidos de forma indireta (sem marcador forte)
  lemep_manchetometro_2014_2018_longo.csv   1 linha por tópico, mês e valência: valor lido, inteiro, incerteza, método e posição em px
  tabela_final.csv                          PT, Lula, Governo Federal e Judiciário: pré-janela (site) x janela (corpus) x fora do corpus

Entradas: trabalho/geracao2/valores.json e agregados.json; contagens do corpus (trabalho/ ou data/referencia/).

Uso: python analises_site/tabelas_csv_site.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'digitalizacao'))
import paths  # noqa: E402

M = paths.MESES
NAMES = paths.NOMES
METH = {'strong': 'marcador (molde)', 'weak': 'marcador parcial (+ segmento)', 'linha': 'segmento ancorado',
        'linha_fraca': 'segmento ancorado (fraco)', 'oculto': 'oculto (inferido)'}
CLASS = {'PT': 'A', 'Lula': 'A', 'Judiciário Federal': 'A', 'Legislativo Federal': 'A', 'Governo Federal': 'B', 'Economia': 'B',
         'Política': 'C'}
USO_PRE = 'sim (pré-janela)'
USO_POS = 'não (janela do corpus: usar o corpus)'


def dec(x, n=1):
    return ('%.*f' % (n, x)).replace('.', ',')


def main():
    NEW = paths.ler_json(paths.TRAB_G2 / 'valores.json')
    CORP = paths.contagens_corpus()['5veic']
    S = paths.ler_json(paths.TRAB_G2 / 'agregados.json')
    saida = paths.pasta(paths.SAIDA_SITE)
    with open(saida / paths.LARGO_G2, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['topico', 'mes', 'site_contraria', 'site_favoravel', 'site_neutra', 'site_ambivalente', 'site_total', 'pct_contraria',
                    'pct_favoravel', 'pct_neutra', 'pct_ambivalente', 'corpus5_contraria', 'corpus5_favoravel', 'corpus5_neutra',
                    'corpus5_ambivalente', 'corpus5_total', 'pontos_nao_diretos', 'classe_leitura', 'uso_no_tcc'])
        for t in NEW:
            for i, m in enumerate(M):
                c = {s: int(round(NEW[t]['res'][s]['val'][i])) for s in 'CFNA'}
                tot = sum(c.values())
                cc = {s: CORP.get(t, {}).get(m, {}).get(s, 0) for s in 'CFNA'}
                nd = sum(1 for s in 'CFNA' if NEW[t]['res'][s]['how'][i] != 'strong')
                w.writerow([t, m, c['C'], c['F'], c['N'], c['A'], tot] + [dec(100 * c[s] / tot, 1) for s in 'CFNA']
                           + [cc['C'], cc['F'], cc['N'], cc['A'], sum(cc.values())]
                           + [nd, CLASS[t], USO_PRE if i <= M.index('2015-08') else USO_POS])
    with open(saida / paths.LARGO_G2.replace('largo', 'longo'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['topico', 'mes', 'valencia', 'valor_lido', 'valor_inteiro', 'incerteza_1dp_unidades', 'metodo', 'y_px',
                    'classe_leitura', 'uso_no_tcc'])
        for t in NEW:
            for s in 'FCNA':
                r = NEW[t]['res'][s]
                for i, m in enumerate(M):
                    w.writerow([t, m, NAMES[s], dec(r['val'][i], 2), int(round(r['val'][i])), dec(r['sig_units'][i], 2), METH[r['how'][i]],
                                dec(r['y'][i], 2), CLASS[t], USO_PRE if i <= M.index('2015-08') else USO_POS])
    # tabela final
    TOP = ['PT', 'Lula', 'Governo Federal', 'Judiciário Federal']
    fmt_n = lambda n: f'{n:,}'.replace(',', '.')   # noqa: E731
    rows = []
    for t in TOP:
        a = S[t]['PRE']
        b = S[t]['JAN']
        rows.append((t, 'Pré-janela, site (jan/2014–ago/2015)', a['n'], [a['site_pct'][k] for k in 'CFNA']))
        rows.append((t, 'Janela, corpus Lava Jato (set/2015–abr/2018)', b['cn'], [b['corp_pct'][k] for k in 'CFNA']))
        rows.append((t, 'Janela, fora do corpus (site menos corpus)', b['rn'], [b['rest_pct'][k] for k in 'CFNA']))
    with open(saida / 'tabela_final.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['topico', 'recorte', 'valencias', 'contraria', 'favoravel', 'neutra', 'ambivalente'])
        for t, r, n, p in rows:
            w.writerow([t, r, n] + [dec(x, 1) for x in p])
    print('| Tópico | Recorte | Valências | Contrária | Favorável | Neutra | Ambivalente |\n|---|---|---|---|---|---|---|')
    for t, r, n, p in rows:
        print('| %s | %s | %s | %s |' % (t, r, fmt_n(n), ' | '.join(dec(x, 1) for x in p)))
    print()
    for t in TOP:
        a = S[t]['PRE']
        b = S[t]['JAN']
        cf = a['site']['C'] / max(a['site']['F'], 1)
        print(t, 'C:F pré = %.1f:1 (C=%d F=%d)' % (cf, a['site']['C'], a['site']['F']), '| corpus/site janela = %.1f%%' % b['focal'],
              '| corpus - fora: %+.1f pp' % (b['corp_pct']['C'] - b['rest_pct']['C']),
              '| C:F corpus = %.1f:1' % (b['corp']['C'] / max(b['corp']['F'], 1)),
              '| C:F fora = %.1f:1' % ((b['site']['C'] - b['corp']['C']) / max(b['site']['F'] - b['corp']['F'], 1)))
    print('gravado em:', saida)


if __name__ == '__main__':
    main()
