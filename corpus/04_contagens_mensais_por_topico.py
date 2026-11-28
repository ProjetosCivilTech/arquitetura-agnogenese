#!/usr/bin/env python3
"""Contagens mensais do corpus do LEMEP por tópico e valência (e peças por mês e veículo).

Para cada ator/tema usado nas comparações com o site (PT, Lula, Governo Federal, Judiciário Federal, Legislativo Federal, Economia,
Política, Oposição Legislativo Federal, Sergio Moro, Polícia Federal), conta as peças de cada valência (Favorável F, Contrária C,
Neutra N, Ambivalente A) em cada mês, em dois recortes: '5veic' (os cinco veículos do painel do site, sem Estado de Minas) e
'6veic' (corpus inteiro).

Saídas:
  trabalho/corpus_contagens_mensais.json   {'5veic'|'6veic': {tópico: {'AAAA-MM': {F, C, N, A}}}}; os scripts de digitalizacao/ e
                                           analises_site/ o usam no lugar da cópia congelada data/referencia/corpus_contagens_mensais.json
  resultados/tabelas/pecas_por_mes_e_veiculo.csv   nº de peças por mês e veículo (agregado; mostra desde quando cada veículo está no corpus)
São contagens agregadas: não contêm títulos, URLs nem texto de peças.

Uso: python corpus/04_contagens_mensais_por_topico.py [--corpus CAMINHO] [--saida PASTA_DO_JSON]
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import argumentos, carregar_corpus, pasta_saida  # noqa: E402
import config  # noqa: E402

args = argumentos(__doc__.split('\n')[0])
df = carregar_corpus(args.corpus)
df['mes'] = df['ym'].astype(str)

V = {'Favorável': 'F', 'Contrária': 'C', 'Neutra': 'N', 'Ambivalente': 'A'}
TOPICOS = ('PT', 'Lula', 'Governo Federal', 'Judiciário Federal', 'Legislativo Federal', 'Economia', 'Política',
           'Oposição Legislativo Federal', 'Sergio Moro', 'Polícia Federal')
cols = [c for c in df.columns if c in TOPICOS]
print('colunas de tópico encontradas:', cols)

out = {}
for scope, sub in (('5veic', df[df.jornal != 'Estado de Minas']), ('6veic', df)):
    for c in cols:
        g = sub[sub[c].isin(V.keys())]
        tab = g.groupby(['mes', c]).size().unstack(fill_value=0)
        for m in tab.index:
            for v, k in V.items():
                out.setdefault(scope, {}).setdefault(c, {}).setdefault(m, {})[k] = int(tab.loc[m].get(v, 0))

pasta_json = pasta_saida(args.saida, config.TRABALHO)
destino = pasta_json / 'corpus_contagens_mensais.json'
destino.write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print('gravado:', destino)

# peças por mês e veículo (agregado)
pm = df.groupby(['mes', 'jornal']).size()
tab_dir = pasta_saida(None, config.RESULTADOS / 'tabelas')
with open(tab_dir / 'pecas_por_mes_e_veiculo.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['mes', 'veiculo', 'pecas'])
    for (m, j), n in pm.items():
        w.writerow([m, j, int(n)])
print('gravado:', tab_dir / 'pecas_por_mes_e_veiculo.csv')

print('\nperíodo do corpus: %s a %s (%d peças)' % (df.d.min().date(), df.d.max().date(), len(df)))
print('primeira peça de cada veículo:')
for j, d in df.groupby('jornal').d.min().sort_values().items():
    print('   %-20s %s' % (j, d.date()))
print('\npeças anteriores a 01/09/2015 (início da janela), por mês e veículo:')
print(df[df.d < '2015-09-01'].groupby(['mes', 'jornal']).size().to_string())
