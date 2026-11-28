#!/usr/bin/env python3
"""Tabelas 2 a 7 e números da seção "Resultados da Análise de Cobertura Midiática" do TCC, recalculados a partir do
corpus do LEMEP (subset_lava_jato_2014_2018.csv).

Saídas (padrão: resultados/tabelas/):
  tabela_2_composicao.csv, tabela_3_valencia_por_ator.csv, tabela_4_valencia_por_veiculo.csv,
  tabela_5_recortes_temporais.csv, tabela_6_marcos.csv, tabela_7_pecas_do_quadro1_por_ator.csv  (células como no TCC)
  lemep_nums.json  (todos os números calculados: composição, volume mensal, valência por fase, etc.)

Conferência: cada número citado no texto do TCC (versão de 19/11/2026) é comparado com o recalculado.
Linhas "ok" ou "DIVERGE". O script termina com status 1 se houver divergência (outro corpus ou texto desatualizado).

Uso: python corpus/01_tabelas_tcc.py [--corpus CAMINHO] [--saida PASTA]
"""
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import V, argumentos, carregar_corpus, estatistica, mil, pasta_saida, pct, pt  # noqa: E402
import config  # noqa: E402

args = argumentos(__doc__.split('\n')[0])
df = carregar_corpus(args.corpus)
SAIDA = pasta_saida(args.saida, config.RESULTADOS / 'tabelas')

W0, W1 = pd.Timestamp(config.JANELA[0]), pd.Timestamp(config.JANELA[1]) + pd.Timedelta(days=1)   # janela [set/2015, abr/2018]
inwin = (df.d >= W0) & (df.d < W1)
R = {}
bad = []


def check(nome, obtido, esperado):
    ok = (obtido == esperado)
    if not ok:
        bad.append((nome, obtido, esperado))
    print(('ok   ' if ok else 'DIVERGE ') + nome, obtido, '' if ok else f'(valor no TCC: {esperado})')


stat = lambda col, sub=None: estatistica(df if sub is None else sub, col)   # noqa: E731

# ----------------------------------------------------------------------------------- composição do corpus (Tabela 2)
ORDER = config.VEICULOS
comp = {}
for j in ORDER:
    g = df[df.jornal == j]
    comp[j] = dict(
        n=len(g), janela=int(inwin[g.index].sum()),
        manchete_chamada=int(g.tipo.isin(['Manchete', 'Chamada']).sum()),
        reportagem=int((g.tipo == 'Reportagem').sum()),
        opiniao=int(g.tipo.isin(config.TIPOS_OPINIAO).sum()),
        chamada=int((g.tipo == 'Chamada').sum()),
        ini=g.d.min().strftime('%d/%m/%Y'), fim=g.d.max().strftime('%d/%m/%Y'))
    assert comp[j]['manchete_chamada'] + comp[j]['reportagem'] + comp[j]['opiniao'] == comp[j]['n'], j
R['comp'] = comp
R['N_total'] = len(df)
R['N_janela'] = int(inwin.sum())
R['share_janela'] = round(100 * R['N_janela'] / R['N_total'], 1)
R['antes_17ago2015'] = int((df.d < '2015-08-17').sum())
R['antes_17ago2015_veic'] = df[df.d < '2015-08-17'].jornal.value_counts().to_dict()
R['reportagens'] = {j: comp[j]['reportagem'] for j in ORDER if comp[j]['reportagem']}
R['tail_pos_abr2018'] = df[df.d >= W1].jornal.value_counts().to_dict()
R['jul2018'] = int(((df.d >= '2018-07-01') & (df.d < '2018-08-01')).sum())
check('N total', R['N_total'], 6343)
check('N janela', R['N_janela'], 6156)
check('JN chamadas', comp['Jornal Nacional']['chamada'], 1781)
check('JN peças', comp['Jornal Nacional']['n'], 1785)
check('Folha peças', comp['Folha de São Paulo']['n'], 1774)
check('O Globo peças', comp['O Globo']['n'], 1554)
check('Estadão peças', comp['Estadão']['n'], 986)
check('EM peças', comp['Estado de Minas']['n'], 145)
check('Valor peças', comp['Valor Econômico']['n'], 99)
check('jul/2018 peças', R['jul2018'], 9)

# ----------------------------------------------------------------------------------- volume mensal (Figura 14, painel A)
months = pd.period_range('2015-09', '2018-04', freq='M')
vol = {str(m): int((df.ym == m).sum()) for m in months}
R['vol'] = vol
vs = pd.Series(vol)
check('meses na janela', len(vs), 32)
check('vol min', (vs.idxmin(), int(vs.min())), ('2018-02', 82))
check('vol max', (vs.idxmax(), int(vs.max())), ('2017-05', 485))
check('vol média', round(float(vs.mean())), 192)
check('vol top3', [(k, int(v)) for k, v in vs.sort_values(ascending=False).head(3).items()],
      [('2017-05', 485), ('2016-03', 362), ('2017-04', 349)])
check('vol nov/2015', vol['2015-11'], 136)
check('vol jul/2016', vol['2016-07'], 122)

# ----------------------------------------------------------------------------------- Lula/PT/Governo por mês (Figura 15)
rows = []
for m in months:
    g = df[df.ym == m]
    r = {'mes': str(m), 'pecas': len(g)}
    for col, k in (('Lula', 'lula'), ('PT', 'pt'), ('Governo Federal', 'gf')):
        s = g[col][g[col].isin(V)]
        r[f'{k}_n'] = int(len(s))
        r[f'{k}_C'] = int((s == 'Contrária').sum())
        r[f'{k}_pct'] = round(100 * float((s == 'Contrária').mean()), 1) if len(s) else None
    rows.append(r)
S = pd.DataFrame(rows).set_index('mes')
R['mensal'] = S.reset_index().to_dict('records')
lc = S.lula_C
check('Lula C mar/2016', int(lc['2016-03']), 190)
check('Lula C mai/2017', int(lc['2017-05']), 147)
check('Lula C jul/2017', int(lc['2017-07']), 46)
check('Lula C jun/2017', int(lc['2017-06']), 56)
check('Lula C jan/2018', int(lc['2018-01']), 43)
check('Lula C dez/2017', int(lc['2017-12']), 21)
check('Lula C abr/2018', int(lc['2018-04']), 61)
check('Lula C mar/2018', int(lc['2018-03']), 33)
for k, nome in (('lula', 'Lula'), ('pt', 'PT')):
    ok = S[S[f'{k}_n'] >= 10]
    check(f'{nome}: meses com N>=10', len(ok), 32)
    R[f'{k}_min'] = (ok[f'{k}_pct'].idxmin(), float(ok[f'{k}_pct'].min()), int(ok.loc[ok[f'{k}_pct'].idxmin(), f'{k}_n']))
    R[f'{k}_max'] = (ok[f'{k}_pct'].idxmax(), float(ok[f'{k}_pct'].max()))
check('Lula mín', R['lula_min'][:2], ('2017-11', 61.9))
check('PT mín', R['pt_min'][:2], ('2018-01', 60.9))
pre = S.loc['2015-09':'2016-04', 'gf_pct']
R['gf_pre_range'] = (float(pre.min()), float(pre.max()))
check('GF pré-Temer faixa', R['gf_pre_range'], (74.5, 91.7))
jo = S.loc['2016-07':'2016-10']
R['gf_jul_out'] = dict(pmin=float(jo.gf_pct.min()), pmax=float(jo.gf_pct.max()), nmin=int(jo.gf_n.min()), nmax=int(jo.gf_n.max()))
check('GF jul-out/2016', (R['gf_jul_out']['pmin'], R['gf_jul_out']['pmax'], R['gf_jul_out']['nmin'], R['gf_jul_out']['nmax']), (30.4, 40.0, 23, 38))
R['gf_mai2017'] = (float(S.loc['2017-05', 'gf_pct']), int(S.loc['2017-05', 'gf_n']))
check('GF mai/2017', R['gf_mai2017'][0], 82.8)
check('GF abr/2018 N', int(S.loc['2018-04', 'gf_n']), 14)
check('GF N mínimo na janela', int(S.gf_n.min()), 14)

# ----------------------------------------------------------------------------------- valência por fase (Tabela 5)
cut1, cut2 = pd.Timestamp(config.CORTE_AFASTAMENTO), pd.Timestamp(config.CORTE_JBS)
R['gf_all'] = stat('Governo Federal')
R['gf_pre'] = stat('Governo Federal', df[df.d < cut1]); R['gf_post'] = stat('Governo Federal', df[df.d >= cut1])
R['ae_pre'] = stat('Aécio', df[df.d < cut2]); R['ae_post'] = stat('Aécio', df[df.d >= cut2])
R['moro_ano'] = {str(y): stat('Sergio Moro', df[df.y == y]) for y in (2015, 2016, 2017, 2018)}
check('GF pré N/C/F', (R['gf_pre']['n'], R['gf_pre']['C'], R['gf_pre']['F']), (682, 85.0, 1.2))
check('GF pós N/C/F', (R['gf_post']['n'], R['gf_post']['C'], R['gf_post']['F']), (1451, 66.1, 7.0))
check('Aécio pré N/C', (R['ae_pre']['n'], R['ae_pre']['C']), (167, 68.9))
check('Aécio pós N/C', (R['ae_post']['n'], R['ae_post']['C']), (212, 86.8))
check('Moro 2015 N', R['moro_ano']['2015']['n'], 0)
check('Moro 2016 N/F/C', (R['moro_ano']['2016']['n'], R['moro_ano']['2016']['F'], R['moro_ano']['2016']['C']), (381, 21.0, 6.8))
check('Moro 2017 F', R['moro_ano']['2017']['F'], 13.6)
check('Moro 2018 F/C', (R['moro_ano']['2018']['F'], R['moro_ano']['2018']['C']), (11.0, 11.8))
prints = df[df.jornal != 'Jornal Nacional']
jn = df[df.jornal == 'Jornal Nacional']
R['moro_comp'] = {}
for y in (2016, 2017, 2018):
    sy = df[df.y == y]
    cod = sy['Sergio Moro'].isin(V)
    R['moro_comp'][str(y)] = dict(
        jn_share=round(100 * float((cod & (sy.jornal == 'Jornal Nacional')).sum() / cod.sum())),
        print_F=stat('Sergio Moro', prints[prints.y == y])['F'], print_n=stat('Sergio Moro', prints[prints.y == y])['n'])
R['jn_F_moro'] = stat('Sergio Moro', jn)['F']
check('JN share Moro 2016/17/18', tuple(R['moro_comp'][y]['jn_share'] for y in ('2016', '2017', '2018')), (34, 41, 43))
check('impressos F Moro 2016/17/18', tuple(R['moro_comp'][y]['print_F'] for y in ('2016', '2017', '2018')), (25.4, 21.7, 15.3))
check('impressos N Moro 2018', R['moro_comp']['2018']['print_n'], 72)
check('JN F Moro', R['jn_F_moro'], 6.4)

# ----------------------------------------------------------------------------------- atores (Tabela 3) e veículos (Tabela 4)
# (coluna no arquivo, rótulo na tabela), nos grupos e na ordem da Tabela 3 do TCC
GRUPOS_T3 = [
    ('Governo, PT e atores diretamente atingidos pela investigação',
     [('Governo Federal', 'Governo Federal'), ('PT', 'PT'), ('Lula', 'Lula'), ('Dilma', 'Dilma Rousseff'), ('Michel Temer', 'Michel Temer'),
      ('MDB', 'MDB'), ('Eduardo Cunha', 'Eduardo Cunha'), ('Renan Calheiros', 'Renan Calheiros'), ('Sérgio Cabral', 'Sérgio Cabral'),
      ('Aécio', 'Aécio Neves')]),
    ('PSDB, seu entorno e a oposição legislativa',
     [('PSDB', 'PSDB'), ('José Serra', 'José Serra'), ('Geraldo Alckmin', 'Geraldo Alckmin'), ('Rodrigo Maia', 'Rodrigo Maia'),
      ('FHC', 'Fernando Henrique Cardoso'), ('Oposição Legislativo Federal', 'Oposição no Legislativo Federal')]),
    ('Aparato de persecução e Judiciário',
     [('Ministério Público Federal (MPF, PGR)', 'Ministério Público Federal (MPF, PGR)'), ('Judiciário Federal', 'Judiciário Federal'),
      ('Sergio Moro', 'Sergio Moro'), ('Polícia Federal', 'Polícia Federal')]),
]
ATORES = {col: lab for _, atores in GRUPOS_T3 for col, lab in atores}
R['atores'] = {a: stat(a) for a in ATORES}
check('Serra C/N', (R['atores']['José Serra']['C'], R['atores']['José Serra']['n']), (66.7, 117))
check('PSDB C', R['atores']['PSDB']['C'], 59.9)
check('FHC F', R['atores']['FHC']['F'], 17.1)
R['por_veiculo'] = {}
for j in ORDER:
    sub = df[df.jornal == j]
    R['por_veiculo'][j] = {c: stat(c, sub) for c in ('Lula', 'PT', 'Judiciário Federal', 'Sergio Moro', 'Impeachment Dilma')}
check('Folha Impeachment F/C', (R['por_veiculo']['Folha de São Paulo']['Impeachment Dilma']['F'], R['por_veiculo']['Folha de São Paulo']['Impeachment Dilma']['C']), (19.5, 17.9))
R['impeachment'] = stat('Impeachment Dilma')
check('Impeachment N/F/N/C', (R['impeachment']['n'], R['impeachment']['F'], R['impeachment']['N'], R['impeachment']['C']), (606, 34.3, 48.5, 10.9))

# ----------------------------------------------------------------------------------- Quadro 1 (34 peças) e Tabela 7
OUTLET = {'O Globo': 'O Globo', 'Jornal Nacional': 'Jornal Nacional', 'Folha de S.Paulo': 'Folha de São Paulo',
          'O Estado de S. Paulo': 'Estadão', 'Estado de Minas': 'Estado de Minas'}
ABREV = {'Lula': 'Lula', 'PT': 'PT', 'Gov. Federal': 'Governo Federal', 'Dilma': 'Dilma', 'Temer': 'Michel Temer', 'Aécio': 'Aécio',
         'Moro': 'Sergio Moro', 'Judiciário': 'Judiciário Federal', 'PF': 'Polícia Federal', 'MPF': 'Ministério Público Federal (MPF, PGR)'}
LET = {'Contrária': 'C', 'Favorável': 'F', 'Neutra': 'N', 'Ambivalente': 'A'}


def norm(x):
    for k, v in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('\x91', "'"), ('\x92', "'"), ('\x93', '"'), ('\x94', '"')):
        x = x.replace(k, v)
    return re.sub(r'\s+', ' ', x).strip()


ids = []
with open(config.REFERENCIA / 'quadro1_pecas.csv', encoding='utf-8-sig', newline='') as f:
    for linha in csv.DictReader(f, delimiter=';'):
        iso = '-'.join(reversed(linha['data'].split('/')))
        jornal, tipo, tit = OUTLET[linha['veiculo']], linha['tipo'], norm(linha['titulo'])
        hit = df[(df.dt == iso) & (df.jornal == jornal) & (df.tipo == tipo) & (df.titulo.map(lambda x: norm(x.strip())) == tit)]
        assert len(hit) == 1, (linha['data'], linha['veiculo'], tit, len(hit))
        rec = hit.iloc[0]
        esperado = {}
        for token in linha['valencias_registradas'].split(';'):
            a, l = token.strip().rsplit(' ', 1)
            esperado[ABREV[a]] = l
        obtido = {col: LET[rec[col]] for col in ABREV.values() if rec[col] in LET}
        assert esperado == obtido, (linha['data'], linha['veiculo'], esperado, obtido)
        ids.append(rec['id'])
assert len(ids) == len(set(ids)) == 34
q = df[df['id'].isin(ids)]
check('peças no Quadro 1', len(q), 34)
QA = [('Lula', 'Lula'), ('PT', 'PT'), ('Governo Federal', 'Governo Federal'), ('Dilma', 'Dilma Rousseff'), ('Michel Temer', 'Michel Temer'), ('Aécio', 'Aécio Neves'),
      ('Sergio Moro', 'Sergio Moro'), ('Judiciário Federal', 'Judiciário Federal'), ('Polícia Federal', 'Polícia Federal'),
      ('Ministério Público Federal (MPF, PGR)', 'MPF')]
R['quadro_val'] = {}
for col, lab in QA:
    s = q[col][q[col].isin(V)]
    R['quadro_val'][lab] = dict(n=int(len(s)), **{k: int((s == v).sum()) for k, v in (('C', 'Contrária'), ('F', 'Favorável'), ('N', 'Neutra'), ('A', 'Ambivalente'))})
qv = R['quadro_val']
check('Quadro: Lula n/C', (qv['Lula']['n'], qv['Lula']['C']), (25, 22))
check('Quadro: Moro n/N/F', (qv['Sergio Moro']['n'], qv['Sergio Moro']['N'], qv['Sergio Moro']['F']), (15, 14, 1))
check('Quadro: Judiciário n/N/A', (qv['Judiciário Federal']['n'], qv['Judiciário Federal']['N'], qv['Judiciário Federal']['A']), (15, 13, 2))
check('Quadro: PF n/N', (qv['Polícia Federal']['n'], qv['Polícia Federal']['N']), (9, 9))
check('Quadro: GF n/C/F', (qv['Governo Federal']['n'], qv['Governo Federal']['C'], qv['Governo Federal']['F']), (15, 11, 2))

# ----------------------------------------------------------------------------------- fases, tipo de peça, fora da janela
df['gen'] = np.where(df.tipo.isin(config.TIPOS_NOTICIARIO), 'noticia', 'opiniao')
prints = df[df.jornal != 'Jornal Nacional']
jn = df[df.jornal == 'Jornal Nacional']


def fase(col, sub):
    a = stat(col, sub)
    s = sub[sub[col].isin(V)]
    p = stat(col, sub[sub.jornal != 'Jornal Nacional'])
    return dict(n=a['n'], C=a['C'], F=a['F'], jn_share=round(100 * float((s.jornal == 'Jornal Nacional').mean()), 1),
                print_F=p['F'], print_n=p['n'])


R['fases'] = {
    'GF_pre': fase('Governo Federal', df[df.d < cut1]), 'GF_pos': fase('Governo Federal', df[df.d >= cut1]),
    'AE_pre': fase('Aécio', df[df.d < cut2]), 'AE_pos': fase('Aécio', df[df.d >= cut2]),
    'Moro_2016': fase('Sergio Moro', df[df.y == 2016]), 'Moro_2017': fase('Sergio Moro', df[df.y == 2017]),
    'Moro_2018': fase('Sergio Moro', df[df.y == 2018]),
}
fs = R['fases']
check('fases GF pré n/C/F', (fs['GF_pre']['n'], fs['GF_pre']['C'], fs['GF_pre']['F']), (682, 85.0, 1.2))
check('fases GF pós n/C/F', (fs['GF_pos']['n'], fs['GF_pos']['C'], fs['GF_pos']['F']), (1451, 66.1, 7.0))
check('fases Aécio pré n/C', (fs['AE_pre']['n'], fs['AE_pre']['C']), (167, 68.9))
check('fases Aécio pós n/C', (fs['AE_pos']['n'], fs['AE_pos']['C']), (212, 86.8))
check('fases Moro JN% (arredondado) 2016/17/18', tuple(round(fs[f'Moro_{y}']['jn_share']) for y in (2016, 2017, 2018)), (34, 41, 43))
check('fases Moro impressos F 2016/17/18', tuple(fs[f'Moro_{y}']['print_F'] for y in (2016, 2017, 2018)), (25.4, 21.7, 15.3))
check('fases Moro impressos N 2018', fs['Moro_2018']['print_n'], 72)

R['jud_genero'] = {'JN': stat('Judiciário Federal', jn),
                   'imp_noticia': stat('Judiciário Federal', prints[prints.gen == 'noticia']),
                   'imp_opiniao': stat('Judiciário Federal', prints[prints.gen == 'opiniao'])}
jg = R['jud_genero']
check('Judiciário: JN C/N', (jg['JN']['C'], jg['JN']['n']), (2.8, 1045))
check('Judiciário impressos notícia C/N', (jg['imp_noticia']['C'], jg['imp_noticia']['n']), (11.1, 574))
check('Judiciário impressos opinião C/N', (jg['imp_opiniao']['C'], jg['imp_opiniao']['n']), (24.6, 1132))

R['tipo_veiculo'] = {}
for j in ORDER:
    g = df[df.jornal == j]
    n = len(g)
    mc = int(g.tipo.isin(['Manchete', 'Chamada']).sum())
    op = int(g.tipo.isin(config.TIPOS_OPINIAO).sum())
    R['tipo_veiculo'][j] = dict(n=n, mc=mc, mc_pct=round(100 * mc / n, 1), op=op, op_pct=round(100 * op / n, 1), rep=int((g.tipo == 'Reportagem').sum()))
tt = R['tipo_veiculo']
tot_mc = sum(v['mc'] for v in tt.values()); tot_op = sum(v['op'] for v in tt.values()); tot_rep = sum(v['rep'] for v in tt.values())
R['tipo_total'] = dict(n=len(df), mc=tot_mc, mc_pct=round(100 * tot_mc / len(df), 1), op=tot_op, op_pct=round(100 * tot_op / len(df), 1), rep=tot_rep)
check('tipos somam o total', tot_mc + tot_op + tot_rep, 6343)
check('Reportagens', R['reportagens'], {'Jornal Nacional': 1, 'O Globo': 1, 'Estado de Minas': 2})
check('% opinião Folha/O Globo/Estadão',
      (tt['Folha de São Paulo']['op_pct'], tt['O Globo']['op_pct'], tt['Estadão']['op_pct']), (60.9, 57.7, 49.7))
check('JN: chamadas / opinião', (comp['Jornal Nacional']['chamada'], tt['Jornal Nacional']['op']), (1781, 2))

# janelas de entrada e saída dos veículos; fora da janela; continuidade mensal
big4 = config.QUATRO_MAIORES
ini4 = sorted(pd.to_datetime(comp[j]['ini'], format='%d/%m/%Y') for j in big4)
check('entrada dos quatro maiores', (ini4[0].strftime('%d/%m/%Y'), ini4[-1].strftime('%d/%m/%Y')), ('17/08/2015', '22/08/2015'))
fim3 = sorted(pd.to_datetime(comp[j]['fim'], format='%d/%m/%Y') for j in ('Folha de São Paulo', 'O Globo', 'Estadão'))
check('saída dos três jornais', (fim3[0].strftime('%d/%m/%Y'), fim3[-1].strftime('%d/%m/%Y')), ('26/04/2018', '06/05/2018'))
check('JN até', comp['Jornal Nacional']['fim'], '31/12/2018')
wdf = df[inwin].copy()
cont = {}
for j in ORDER:
    s = wdf[wdf.jornal == j].groupby('ym').size().reindex(months, fill_value=0)
    cont[j] = int((s == 0).sum())
R['meses_sem_peca'] = cont
check('quatro maiores com peças em todos os meses da janela', tuple(cont[j] for j in big4), (0, 0, 0, 0))
check('EM e Valor com meses sem peça na janela', (cont['Estado de Minas'] > 0, cont['Valor Econômico'] > 0), (True, True))
R['fora_janela'] = dict(antes_set2015=int((df.d < W0).sum()), depois_abr2018=int((df.d >= W1).sum()),
                        gf_F_count=int((df['Governo Federal'] == 'Favorável').sum()), gf_cod=int(df['Governo Federal'].isin(V).sum()))
fj = R['fora_janela']
check('fora da janela: antes + depois', fj['antes_set2015'] + fj['depois_abr2018'], 6343 - 6156)
check('fora da janela: antes de set/2015', fj['antes_set2015'], 63)
check('fora da janela: depois de abr/2018', fj['depois_abr2018'], 124)
check('após abr/2018: JN, Valor, Folha', (R['tail_pos_abr2018'].get('Jornal Nacional'), R['tail_pos_abr2018'].get('Valor Econômico'), R['tail_pos_abr2018'].get('Folha de São Paulo')), (101, 22, 1))
check('antes de 17/08/2015: só Estado de Minas', (R['antes_17ago2015'], R['antes_17ago2015_veic']), (13, {'Estado de Minas': 13}))
check('GF Favorável: contagem', (fj['gf_F_count'], fj['gf_cod']), (109, 2133))
mj = S.loc['2016-05':'2016-06', 'gf_pct'].tolist() + [float(S.loc['2016-11', 'gf_pct'])]
R['gf_maio_jun_nov_2016'] = mj
check('GF mensal mai/jun/nov 2016', mj, [57.9, 60.0, 61.5])
KEYS = ('2016-02', '2016-03', '2016-04', '2016-05', '2017-04', '2017-05', '2017-06', '2017-07', '2017-12', '2018-01', '2018-03', '2018-04')
mar = {m: (int(S.loc[m, 'pecas']), int(S.loc[m, 'lula_C'])) for m in KEYS}
R['marcos_lula'] = mar
check('Lula C nos meses dos marcos e anteriores', [mar[m][1] for m in KEYS], [62, 190, 49, 51, 89, 147, 56, 46, 21, 43, 33, 61])

# ----------------------------------------------------------------------------------- tabelas do TCC em CSV (células como no texto)


def grava(nome, linhas):
    """CSV ';' utf-8-sig. Linhas de grupo (uma célula) ficam com as demais células vazias."""
    largura = max(len(l) for l in linhas)
    with open(SAIDA / nome, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';', lineterminator='\n')
        for l in linhas:
            w.writerow(list(l) + [''] * (largura - len(l)))


# Tabela 2
t2 = [['Veículo', 'Peças', 'Na janela', 'Manchetes e chamadas', 'Opinião', 'Período no arquivo']]
tot = [0, 0, 0, 0]
for j in ORDER:
    c = comp[j]
    t2.append([config.VEICULOS_TABELA[j], mil(c['n']), mil(c['janela']), f"{mil(c['manchete_chamada'])} ({pt(pct(c['manchete_chamada'], c['n']))}%)",
               f"{mil(c['opiniao'])} ({pt(pct(c['opiniao'], c['n']))}%)", f"{c['ini']} a {c['fim']}"])
    for k, v in enumerate((c['n'], c['janela'], c['manchete_chamada'], c['opiniao'])):
        tot[k] += v
N = len(df)
t2.append(['Total', mil(N), mil(tot[1]), f'{mil(tot[2])} ({pt(pct(tot[2], N))}%)', f'{mil(tot[3])} ({pt(pct(tot[3], N))}%)',
           f"{df.d.min().strftime('%d/%m/%Y')} a {df.d.max().strftime('%d/%m/%Y')}"])
grava('tabela_2_composicao.csv', t2)

# Tabela 3
t3 = [['Ator', 'N', 'Contrária (%)', 'Favorável (%)', 'Neutra (%)', 'Ambivalente (%)']]
for grupo, atores in GRUPOS_T3:
    t3.append([grupo])
    for col, lab in atores:
        n, c = (lambda s: (len(s), {v: int((s == v).sum()) for v in V}))(df[col][df[col].isin(V)])
        t3.append([lab, mil(n)] + [pt(pct(c[v], n)) for v in V])
grava('tabela_3_valencia_por_ator.csv', t3)

# Tabela 4
t4 = [['Veículo', 'Peças', 'Lula: Contrária (%)', 'PT: Contrária (%)', 'Judiciário Federal: Contrária (%)', 'Sergio Moro: Contrária (%)', 'Impeachment Dilma: Favorável (%)']]
for j in ORDER:
    g = df[df.jornal == j]
    rot = config.VEICULOS_TABELA[j] + (' (a)' if j in ('Estado de Minas', 'Valor Econômico') else '')
    linha = [rot, mil(len(g))]
    for col, val in (('Lula', 'Contrária'), ('PT', 'Contrária'), ('Judiciário Federal', 'Contrária'), ('Sergio Moro', 'Contrária'), ('Impeachment Dilma', 'Favorável')):
        s = g[col][g[col].isin(V)]
        linha.append(f'{pt(pct((s == val).sum(), len(s)))} ({len(s)})')
    t4.append(linha)
grava('tabela_4_valencia_por_veiculo.csv', t4)


# Tabela 5
def linha_fase(rotulo, col, sub):
    s = sub[col][sub[col].isin(V)]
    n = len(s)
    impr = s[sub.loc[s.index, 'jornal'] != 'Jornal Nacional']
    return [rotulo, mil(n), pt(pct((s == 'Contrária').sum(), n)), pt(pct((s == 'Favorável').sum(), n)),
            pt(pct((sub.loc[s.index, 'jornal'] == 'Jornal Nacional').sum(), n)), f"{pt(pct((impr == 'Favorável').sum(), len(impr)))} ({mil(len(impr))})"]


t5 = [['Recorte', 'N', 'Contrária (%)', 'Favorável (%)', 'Jornal Nacional (% de N)', 'Favorável nos impressos (%)'],
      ['Governo Federal'],
      linha_fase('Até 11/05/2016 (véspera do afastamento de Dilma Rousseff)', 'Governo Federal', df[df.d < cut1]),
      linha_fase('A partir de 12/05/2016', 'Governo Federal', df[df.d >= cut1]),
      ['Aécio Neves'],
      linha_fase('Até 16/05/2017', 'Aécio', df[df.d < cut2]),
      linha_fase('A partir de 17/05/2017 (gravações da JBS)', 'Aécio', df[df.d >= cut2]),
      ['Sergio Moro'],
      linha_fase('2016', 'Sergio Moro', df[df.y == 2016]),
      linha_fase('2017', 'Sergio Moro', df[df.y == 2017]),
      linha_fase('2018', 'Sergio Moro', df[df.y == 2018])]
grava('tabela_5_recortes_temporais.csv', t5)

# Tabela 6
MARCOS = [('mar/2016', '2016-03', '2016-02', 'Condução coercitiva de Lula (4/3); divulgação das gravações Lula–Dilma (16/3)'),
          ('mai/2016', '2016-05', '2016-04', 'Afastamento de Dilma Rousseff (12/5)'),
          ('mai/2017', '2017-05', '2017-04', 'Depoimento de Lula a Sergio Moro (10/5); gravações da JBS (17–18/5)'),
          ('jul/2017', '2017-07', '2017-06', 'Sentença de Sergio Moro no caso do triplex (12/7)'),
          ('jan/2018', '2018-01', '2017-12', 'TRF-4 confirma e amplia a condenação de Lula (24/1)'),
          ('abr/2018', '2018-04', '2018-03', 'Prisão de Lula (7/4)')]
t6 = [['Mês do marco', 'Acontecimentos do mês', 'Peças no mês', 'Contrárias a Lula no mês', 'Contrárias a Lula no mês anterior']]
for rot, m, mp, desc in MARCOS:
    t6.append([rot, desc, mil(mar[m][0]) if m in mar else mil(S.loc[m, 'pecas']), mil(S.loc[m, 'lula_C']), mil(S.loc[mp, 'lula_C'])])
grava('tabela_6_marcos.csv', t6)
check('T6: cinco de seis meses acima do mês anterior; julho/2017 abaixo; maio/2016 +2',
      (int(sum(S.loc[m, 'lula_C'] > S.loc[mp, 'lula_C'] for _, m, mp, _ in MARCOS)), bool(S.loc['2017-07', 'lula_C'] < S.loc['2017-06', 'lula_C']),
       int(S.loc['2016-05', 'lula_C'] - S.loc['2016-04', 'lula_C'])), (5, True, 2))

# Tabela 7
t7 = [['Ator', 'Peças', 'Contrária', 'Favorável', 'Neutra', 'Ambivalente', 'Contrária no corpus (%)']]
T7_ATORES = [('Governo Federal', 'Governo Federal', 'Governo Federal'), ('Lula', 'Lula', 'Lula'),
             ('Ministério Público Federal (MPF, PGR)', 'Ministério Público Federal (MPF, PGR)', 'MPF'),
             ('Judiciário Federal', 'Judiciário Federal', 'Judiciário Federal'), ('Sergio Moro', 'Sergio Moro', 'Sergio Moro'),
             ('Polícia Federal', 'Polícia Federal', 'Polícia Federal')]
for col, rotulo, chave in T7_ATORES:
    qq = qv[chave]
    n_c, c_c = (lambda s: (len(s), int((s == 'Contrária').sum())))(df[col][df[col].isin(V)])
    t7.append([rotulo, str(qq['n']), str(qq['C']), str(qq['F']), str(qq['N']), str(qq['A']), pt(pct(c_c, n_c))])
grava('tabela_7_pecas_do_quadro1_por_ator.csv', t7)

json.dump(R, open(SAIDA / 'lemep_nums.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1,
          default=lambda o: float(o) if isinstance(o, np.floating) else (int(o) if isinstance(o, np.integer) else str(o)))
print('\nTabelas e lemep_nums.json gravados em', SAIDA)
print('DIVERGÊNCIAS:', bad if bad else 'nenhuma')
sys.exit(1 if bad else 0)
