#!/usr/bin/env python3
"""Etapa 5 (geração 1): tabelas finais (CSV longo e largo) e sobreposições para conferência visual.

Aplica o único ajuste manual documentado (AJUSTE_MANUAL abaixo), arredonda os valores para inteiros (a contagem real é inteira),
atribui a classe de confiança de cada tópico (A: escala pequena, leitura mais precisa; B; C: escala grande) e grava:
  resultados/site_manchetometro/geracao1_jan2014_jun2015/lemep_manchetometro_jan2014_jun2015_longo.csv  (1 linha por tópico, mês e valência)
  resultados/site_manchetometro/geracao1_jan2014_jun2015/lemep_manchetometro_jan2014_jun2015_largo.csv  (1 linha por tópico e mês; percentuais)
  trabalho/geracao1/wide.json, rows_final.json e sobreposicoes/overlay_<tópico>.png (cruz preta em cada ponto lido; rótulo no gráfico de Lula)

Entradas: trabalho/geracao1/stage2.json e stage4_rows.json.

Uso: python digitalizacao/geracao1/etapa5_tabelas_sobreposicoes.py
"""
import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
from nucleo import CHARTS, MONTHS  # noqa: E402

ORDER = ['Favorável', 'Contrária', 'Neutra', 'Ambivalente']
MES = {'01': 'jan', '02': 'fev', '03': 'mar', '04': 'abr', '05': 'mai', '06': 'jun', '07': 'jul', '08': 'ago', '09': 'set',
       '10': 'out', '11': 'nov', '12': 'dez'}
FILES = {ch['topic']: ch['file'] for ch in CHARTS}
QUAL = {'Lula': 'A', 'Judiciário Federal': 'A', 'Legislativo Federal': 'A', 'PT': 'B', 'Governo Federal': 'C', 'Política': 'C'}
# Ajuste manual documentado: PT / Favorável / jan-2014. O círculo azul está oculto pelo losango verde (Ambivalente); as retas dos
# segmentos seguintes são planas em y = 660,0 px, então o vértice é fixado aí, com incerteza de 1 unidade.
AJUSTE_MANUAL = dict(topic='PT', series='Favorável', month_end='2014-01-31', y_px=660.0, method='estimado (oculto)', sigma_units=1.0)


def main():
    S2 = paths.ler_json(paths.TRAB_G1 / 'stage2.json')
    rows = paths.ler_json(paths.TRAB_G1 / 'stage4_rows.json')
    for r in rows:
        if (r['topic'], r['series'], r['month_end']) == (AJUSTE_MANUAL['topic'], AJUSTE_MANUAL['series'], AJUSTE_MANUAL['month_end']):
            g = S2[r['topic']]['geo']
            r['y_px'] = AJUSTE_MANUAL['y_px']
            r['value_raw'] = (g['y0'] - AJUSTE_MANUAL['y_px']) / g['k']
            r['method'] = AJUSTE_MANUAL['method']
            r['sigma_units'] = AJUSTE_MANUAL['sigma_units']
    for r in rows:
        r['value_est'] = round(r['value_raw'], 2)
        r['value_int'] = max(int(round(r['value_raw'])), 0)
        r['quality'] = QUAL[r['topic']]
        r['lbl'] = MES[r['month_end'][5:7]] + '/' + r['month_end'][:4]
    saida = paths.pasta(paths.SAIDA_G1)
    # CSV longo
    with open(saida / paths.LARGO_G1.replace('largo', 'longo'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['topico', 'mes_fim', 'valencia', 'valor_inteiro', 'valor_estimado', 'incerteza_1sigma_un', 'classe_de_confianca',
                    'metodo_do_vertice'])
        for r in rows:
            w.writerow([r['topic'], r['month_end'], r['series'], r['value_int'], str(r['value_est']).replace('.', ','),
                        str(round(r['sigma_units'], 2)).replace('.', ','), r['quality'], r['method']])
    # largo
    wide = []
    for t in FILES:
        for m in sorted({r['month_end'] for r in rows}):
            d = {r['series']: r for r in rows if r['topic'] == t and r['month_end'] == m}
            v = {s: d[s]['value_int'] for s in ORDER}
            tot = sum(v.values())
            wide.append(dict(topic=t, month_end=m, lbl=d['Favorável']['lbl'], **v, total=tot, C_pct=100 * v['Contrária'] / tot,
                             F_pct=100 * v['Favorável'] / tot, N_pct=100 * v['Neutra'] / tot, A_pct=100 * v['Ambivalente'] / tot,
                             saldo=100 * (v['Favorável'] - v['Contrária']) / tot, quality=QUAL[t]))
    with open(saida / paths.LARGO_G1, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['topico', 'mes_fim', 'favoravel', 'contraria', 'neutra', 'ambivalente', 'total', 'pct_contraria', 'pct_favoravel',
                    'pct_neutra', 'pct_ambivalente', 'saldo_F_menos_C_pct', 'classe_de_confianca'])
        for x in wide:
            f2 = lambda z: str(round(z, 1)).replace('.', ',')   # noqa: E731
            w.writerow([x['topic'], x['month_end'], x['Favorável'], x['Contrária'], x['Neutra'], x['Ambivalente'], x['total'],
                        f2(x['C_pct']), f2(x['F_pct']), f2(x['N_pct']), f2(x['A_pct']), f2(x['saldo']), x['quality']])
    paths.gravar_json(wide, paths.TRAB_G1 / 'wide.json')
    paths.gravar_json(rows, paths.TRAB_G1 / 'rows_final.json')
    # sobreposições
    SC = 2
    pasta_ov = paths.pasta(paths.TRAB_G1 / 'sobreposicoes')
    for t, fn in FILES.items():
        im = Image.open(paths.PRINTS_G1 / fn).convert('RGB')
        g = S2[t]['geo']
        x1 = max(int(g['xl'] - 45), 0)
        x2 = int(g['xr'] + 25)
        y1 = int(g['ytop'] - 25)
        y2 = int(g['yb'] + 40)
        crop = im.crop((x1, y1, x2, y2)).resize(((x2 - x1) * SC, (y2 - y1) * SC), Image.LANCZOS)
        dr = ImageDraw.Draw(crop)
        xs = S2[t]['xs']
        for r in rows:
            if r['topic'] != t:
                continue
            i = MONTHS.index(r['month_end'])
            cx = (xs[i] - x1) * SC + SC / 2
            cy = (r['y_px'] - y1) * SC + SC / 2
            dr.line([(cx - 7, cy), (cx + 7, cy)], fill=(0, 0, 0), width=1)
            dr.line([(cx, cy - 7), (cx, cy + 7)], fill=(0, 0, 0), width=1)
            if t == 'Lula':
                dr.text((cx + 5, cy - 14), str(r['value_int']), fill=(0, 0, 0))
        crop.save(pasta_ov / f'overlay_{t.replace(" ", "_")}.png')
    print('ok', len(rows), len(wide), '| gravado em', saida)


if __name__ == '__main__':
    main()
