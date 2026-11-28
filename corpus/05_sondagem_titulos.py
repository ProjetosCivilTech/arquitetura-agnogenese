#!/usr/bin/env python3
"""Sondagem de títulos do corpus por palavra-chave (episódios jurídicos), para o debate do contraditório jurídico.

Quatro buscas em títulos (sem acentos, minúsculas):
  A. gravações Lula–Dilma, STF e Moro (16 a 31/03/2016)    B. menções a ONU (todo o corpus; revisar manualmente)
  C. acordo Odebrecht/Braskem com EUA e Suíça (19 a 24/12/2016)    D. termos de contestação jurídica (todo o corpus; revisão manual)
Não é codificação: é busca por palavra-chave nos títulos; cada grupo exige leitura das peças para qualquer uso analítico.

Saídas:
  resultados/tabelas/sondagem_contagens_por_grupo.csv   nº de títulos por grupo (agregado; versionado)
  <saida>/sondagem_titulos_LEMEP_episodios_juridicos.csv   data, veículo, tipo e TÍTULO de cada peça (linha a linha: NÃO versionar;
                                                          padrão <saida> = trabalho/sondagem/; o .gitignore já exclui o arquivo)

Opção --explorar: imprime também as buscas exploratórias que originaram a sondagem (contagens e primeiros títulos), sem gravar arquivo.
Usa csv.reader (e não pandas) para ler o corpus linha a linha: linhas com menos de 7 campos são descartadas.

Uso: python corpus/05_sondagem_titulos.py [--corpus CAMINHO] [--saida PASTA] [--explorar]
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import argumentos, pasta_saida  # noqa: E402
import config  # noqa: E402

csv.field_size_limit(10 ** 7)

GRUPOS = [
    ('A. Gravações Lula-Dilma, STF e Moro (16 a 31/03/2016)', r'(zavascki|\bstf\b|supremo|moro|sigilo|gravac|grampo|desculp)',
     '2016-03-16', '2016-03-31'),
    ('B. Menções a ONU (todo o corpus; revisar: nem todas são a petição de Lula)', r'\bonu\b', '0000', '9999'),
    ('C. Acordo Odebrecht/Braskem com EUA e Suíça (19 a 24/12/2016)',
     r'(odebrecht|braskem|eua|estados unidos|suica|americano|departamento de justica)', '2016-12-19', '2016-12-24'),
    ('D. Termos de contestação jurídica (todo o corpus; revisão manual necessária)',
     r'\b(ilegal|ilegalidade|ilegais|abuso|abusos|garantias|devido processo|suspeicao|parcialidade|direitos humanos)\b', '0000', '9999'),
]
# buscas exploratórias (piloto) que originaram os grupos acima: (rótulo, padrão, início, fim, máx. de títulos mostrados)
EXPLORATORIAS = [
    ('contestação jurídica (ilegal|abuso|garantia|devido processo|suspeição|parcial|direitos humanos|ONU)',
     r'\b(ilegal|ilegalidade|ilegais|abuso|abusos|garantias|devido processo|suspeicao|parcialidade|direitos humanos|onu)\b', '0000', '9999', 8),
    ('STF/Zavascki', r'(zavascki|teori)', '0000', '9999', 8),
    ('grampo|gravação|sigilo', r'\b(grampo|grampos|gravacao|gravacoes|sigilo)\b', '0000', '9999', 8),
    ('desculpa(s)', r'desculp', '0000', '9999', 8),
    ('cooperação internacional (FBI|Departamento de Justiça|EUA|americano|Suíça|cooperação)',
     r'\b(fbi|departamento de justica|eua|americano|americanos|americana|suica|cooperacao)\b', '0000', '9999', 8),
    ('Lula + (condenado|preso|prisão|denúncia|delação)', r'lula.*\b(condenad|preso|prisao|denunci|delac)', '0000', '9999', 8),
    ('16-31/03/2016: STF/Zavascki/Moro/sigilo/gravação', r'(zavascki|\bstf\b|supremo|moro|sigilo|gravac|grampo|desculp)', '2016-03-16', '2016-03-31', 40),
    ('ONU / direitos humanos / suspeição (todo o corpus)', r'\b(onu|direitos humanos|suspeicao|suspeito)\b', '0000', '9999', 14),
    ('dez/2016: acordo Odebrecht com EUA/Suíça (19-24/12/2016)',
     r'(odebrecht|braskem|eua|estados unidos|suica|americano|departamento de justica)', '2016-12-19', '2016-12-24', 20),
    ('TRF-4 + regras/excepcional/Moro (set–out/2016)', r'(regras proprias|excepcional|corte especial|trf)', '2016-09-01', '2016-10-15', 12),
    ('Dallagnol/PowerPoint (set/2016) e críticas ao MPF', r'(powerpoint|dallagnol)', '2016-09-12', '2016-09-20', 12),
]


def norm(s):
    """Minúsculas e sem acentos."""
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def ler_titulos(caminho):
    rows = []
    with open(caminho, encoding='utf-8-sig', newline='') as f:
        r = csv.reader(f, delimiter=';', quotechar='"')
        h = next(r)
        ix = {k: i for i, k in enumerate(h)}
        for row in r:
            if len(row) >= 7:
                rows.append(dict(dt=row[ix['dt']], j=row[ix['jornal']], tipo=row[ix['tipo']], t=row[ix['titulo']]))
    rows.sort(key=lambda r: (r['dt'], r['j']))
    return rows


def explorar(rows):
    for rotulo, pat, lo, hi, maxn in EXPLORATORIAS:
        p = re.compile(pat)
        hs = [r for r in rows if lo <= r['dt'] <= hi and p.search(norm(r['t']))]
        print('\n##', rotulo, '->', len(hs), 'títulos (%.1f%% do corpus)' % (100 * len(hs) / len(rows)))
        for r in hs[:maxn]:
            print('   ', r['dt'], r['j'][:12], '|', r['tipo'][:9], '|', r['t'][:115])


def main():
    args = argumentos(__doc__.split('\n')[0], extra=lambda p: p.add_argument('--explorar', action='store_true',
                                                                              help='imprime também as buscas exploratórias'))
    caminho = Path(args.corpus)
    if not caminho.exists():
        sys.exit(f'Corpus não encontrado: {caminho}\nCopie subset_lava_jato_2014_2018.csv para data/raw/, ou use --corpus, ou LEMEP_CORPUS.')
    rows = ler_titulos(caminho)
    print('peças lidas:', len(rows))
    if args.explorar:
        explorar(rows)
    pasta_titulos = pasta_saida(args.saida, config.TRABALHO / 'sondagem')
    tab_dir = pasta_saida(None, config.RESULTADOS / 'tabelas')
    n = 0
    contagens = []
    with open(pasta_titulos / 'sondagem_titulos_LEMEP_episodios_juridicos.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';', quoting=csv.QUOTE_MINIMAL)
        w.writerow(['grupo', 'data', 'veiculo', 'tipo_de_peca', 'titulo', 'observacao'])
        for name, pat, lo, hi in GRUPOS:
            p = re.compile(pat)
            n_grupo = 0
            for r in rows:
                if lo <= r['dt'] <= hi and p.search(norm(r['t'])):
                    w.writerow([name, r['dt'], r['j'], r['tipo'], r['t'], 'busca por palavra-chave nos títulos; não é codificação'])
                    n += 1
                    n_grupo += 1
            contagens.append((name, n_grupo))
            print('%-95s %4d títulos' % (name, n_grupo))
    with open(tab_dir / 'sondagem_contagens_por_grupo.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['grupo', 'titulos'])
        w.writerows(contagens)
    print('linhas', n)
    print('gravado:', pasta_titulos / 'sondagem_titulos_LEMEP_episodios_juridicos.csv', '(títulos; não versionar)')
    print('gravado:', tab_dir / 'sondagem_contagens_por_grupo.csv')


if __name__ == '__main__':
    main()
