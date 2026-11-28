# Análises do corpus LEMEP e dados extraídos do Manchetômetro (Lava Jato, 2014–2018)

Código e dados de apoio ao TCC **"A Arquitetura da Agnogênese: A Produção Cultural da Ignorância como Instrumento para a
Desestabilização Democrática no Brasil (2013–2018)"** (Ivan Nunes Ricardi, 2026).

O repositório faz duas coisas:

1. **Analisa o corpus do LEMEP** sobre a Operação Lava Jato (6.343 peças, jun/2015–dez/2018; janela de análise set/2015–abr/2018):
   gera as tabelas e as séries do TCC e confere, por script, os números citados no texto.
2. **Extrai os dados dos gráficos públicos do Manchetômetro** (jan/2014–dez/2018) a partir de capturas de tela, com calibração,
   leitura de marcadores e erro estimado. Esses dados cobrem a pré-janela (jan/2014–ago/2015), que o corpus não alcança.

## O que há de mais reutilizável

| Arquivo | O que é |
|---|---|
| `resultados/site_manchetometro/lemep_manchetometro_2014_2018_largo.csv` | **Dados extraídos dos gráficos.** 60 meses x 7 tópicos: contagem mensal por valência lida no site, percentuais e, ao lado, a contagem do corpus |
| `resultados/site_manchetometro/lemep_manchetometro_2014_2018_longo.csv` | Os mesmos dados em formato longo, com valor lido (decimal), inteiro, incerteza, método de leitura e posição em pixels |
| `resultados/site_manchetometro/geracao1_jan2014_jun2015/` | Primeira leitura (6 gráficos, 18 meses, 4 tipos de peça), conferida ponto a ponto |
| `resultados/site_manchetometro/erro_monte_carlo.json` | Erro de leitura nos percentuais por período (IC95%, 3.000 simulações) |
| `resultados/series_e_figuras_14_15/serie_mensal_figuras_14_15.csv` | Série mensal do corpus (set/2015–abr/2018) usada nas Figuras 14 e 15 |
| `resultados/tabelas/` | Tabelas 2 a 7 do TCC em CSV e `lemep_nums.json` (todos os números do texto vindos do corpus) |
| `resultados/efeito_cargo/` | Contrastes de valência antes/depois do afastamento de Dilma (12/05/2016), com IC95% |

**Os dados extraídos são uma reconstrução aproximada**, feita por leitura gráfica: nos percentuais por período, o IC95% fica
dentro de ±0,5 ponto percentual (ver "Método"). Eles **não substituem** a base oficial do LEMEP; ao usá-los, cite o
Manchetômetro/LEMEP (IESP-UERJ) como fonte dos dados originais.

## Dados e autorização

- **O corpus do LEMEP não está neste repositório.** O arquivo `subset_lava_jato_2014_2018.csv` foi cedido ao autor pela universidade
  para a pesquisa, e não há autorização documentada para redistribuí-lo. Anonimizar ou "tratar" as linhas não resolve isso: as
  classificações de valência são trabalho do laboratório e os títulos/URLs têm origem nos veículos. Para rodar os scripts de `corpus/`,
  solicite o arquivo ao LEMEP e copie para `data/raw/subset_lava_jato_2014_2018.csv` (ou aponte com `--corpus` ou `LEMEP_CORPUS`).
- **O que está incluído** do corpus são só agregados: contagens mensais por tópico e valência
  (`data/referencia/corpus_contagens_mensais.json`) e as tabelas do TCC. Não há títulos, URLs nem texto de peças. A lista de
  títulos da sondagem (`corpus/05`) é gerada só na máquina de quem tem o corpus (`trabalho/sondagem/`, fora do versionamento);
  o repositório guarda apenas a contagem por grupo. O Quadro 1 (`data/referencia/quadro1_pecas.csv`) é o do próprio TCC.
- **Sem o corpus, tudo o mais roda.** A digitalização, as análises do site, as figuras e os testes usam os prints e as contagens
  agregadas; só os passos de `corpus/` precisam do arquivo (os testes deles são pulados quando ele falta).
- **Prints do site** (`data/prints_manchetometro/`): capturas dos gráficos públicos do Manchetômetro, incluídas para que a
  digitalização seja reproduzível. Se o LEMEP preferir que não circulem, basta remover a pasta: os testes que dependem dela são pulados.
- **Licença:** ainda não definida. Sem licença, o padrão é "todos os direitos reservados". Defina antes de divulgar (por exemplo,
  uma licença de código para os scripts; para os dados extraídos, lembre que os originais são do LEMEP).

## Estrutura

```
config.py                    caminhos, constantes (janela, cortes, veículos); pastas de saída configuráveis por variável de ambiente
executar_tudo.py             roda tudo na ordem certa (--sem-corpus, --etapas, --corpus)
corpus/                      análises do corpus (precisam do arquivo do LEMEP)
digitalizacao/geracao1/      leitura dos 6 gráficos jan/2014–jun/2015 (etapas 0 a 5)
digitalizacao/geracao2/      leitura dos 7 gráficos jan/2014–dez/2018 (passos 1 a 6 + validação dos moldes)
analises_site/               agregados, CSV finais, pré-janela e conferência com o texto do TCC
figuras/                     figuras do TCC e do site (estilo comum em estilo.py)
data/prints_manchetometro/   capturas de tela dos gráficos (entrada da digitalização)
data/referencia/             dados de referência pequenos (contagens agregadas, Quadro 1, Datafolha, curva da Fig. 5)
data/raw/                    coloque aqui o corpus do LEMEP (ignorado pelo git)
resultados/                  saídas versionadas
trabalho/                    intermediários regeneráveis (JSON; ignorado pelo git)
tests/                       testes e arquivos de referência
```

## Mapa: script, produto no TCC

Numeração conforme a versão de 27/11/2026 do TCC; confira se ela mudou.

| Script | Produto |
|---|---|
| `corpus/01_tabelas_tcc.py` | Tabelas 2 a 7 e Quadro 1; confere 85 números do texto e termina com erro se algum divergir |
| `corpus/02_efeito_cargo.py` | Efeito do cargo: valência por ator antes/depois do afastamento de Dilma (12/05/2016) em 8 variantes, com IC95% (Newcombe e bootstrap por mês, 5.000 reamostragens, semente 7); cortes mais finos (interino, set–dez/2016, JBS) como exploratório |
| `corpus/03_series_mensais_figuras_14_15.py` | Série mensal e Figuras 14 e 15 (redesenhadas) |
| `corpus/04_contagens_mensais_por_topico.py` | Contagens mensais agregadas por tópico e valência (entrada das comparações site x corpus) |
| `corpus/05_sondagem_titulos.py` | Sondagem de títulos por palavra-chave (episódios jurídicos); não é codificação |
| `digitalizacao/geracao1/executar.py` | Leitura dos gráficos da geração 1 (jan/2014–jun/2015) |
| `digitalizacao/geracao2/executar.py` | Leitura dos gráficos da geração 2 (60 meses), validações e erro Monte Carlo |
| `analises_site/tabela_pre_janela_tcc.py` | Tabela 1 (pré-janela) e as 33 conferências com o texto; funciona só com o CSV publicado |
| `analises_site/pre_janela_estatisticas.py` | Relatório de apoio (subperíodos, sensibilidade, Tabela 3) |
| `figuras/fig_prejanela.py` | Figura 12 (pré-janela, jan/2014–ago/2015) |
| `figuras/fig_60_meses.py` | Figura complementar dos 60 meses (não usada no texto) |
| `figuras/fig_ciclo_mcis.py` | Figura 11 (ciclo MCIS) |
| `figuras/figuras_tcc_2013.py` | Figuras 1 a 3 e 5 a 10 (capítulo de 2013) |

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python executar_tudo.py                                   # tudo; pula `corpus` se o arquivo não estiver em data/raw/
python executar_tudo.py --corpus /caminho/subset_lava_jato_2014_2018.csv
python executar_tudo.py --sem-corpus                      # só digitalização, análises do site e figuras
python -m pytest -q                                       # testes (cerca de 35 s com tudo disponível)
```

Cada script tem `--help` quando aceita argumentos. Para gravar em outras pastas, defina `LEMEP_RESULTADOS` e `LEMEP_TRABALHO`.
Verificado em 28/11/2026 com Python 3.13 (`requirements-testado.txt`); a digitalização completa leva cerca de 20 s.

## Método da digitalização (resumo)

1. **Calibração do eixo y:** reta pixel = y0 − k·valor ajustada às linhas de grade e à linha de base de cada gráfico.
2. **Rede x:** posição dos 60 (ou 18) meses ajustada por mínimos quadrados a partir dos marcadores simétricos.
3. **Marcadores:** casamento de molde (círculo = Favorável, triângulo = Contrária, quadrado = Neutra, losango = Ambivalente), com
   tratamento de oclusão pela ordem de desenho do site (F < C < N < A).
4. **Segmentos:** quando o marcador está oculto, o vértice é estimado pelas retas que o ligam aos vizinhos.
5. **Rede de inteiros:** a contagem real é inteira, então valores lidos perto de inteiros indicam calibração certa; a calibração é
   refinada (deslocamento e escala) em PT, Lula, Governo Federal e Judiciário.
6. **Erro:** Monte Carlo (3.000 simulações, semente 20261122) com ruído por método de leitura e erro sistemático de calibração.

Validações (rodam em `digitalizacao/geracao2/passo4_validar.py` e `validar_moldes_geracao1.py`):

- em jan/2014–jun/2015, a contagem da geração 2 (6 tipos de peça) é maior ou igual à da geração 1 (4 tipos) em 99,8% dos 432 pontos;
- de jun/2015 em diante, o corpus (5 veículos) nunca supera o site (0 violações nos 7 tópicos);
- os moldes reproduzem a leitura conferida da geração 1 com viés mediano de até 0,05 px e erro abaixo de 1 px em todos os marcadores sem oclusão;
- erro nos percentuais por período: IC95% de até ±0,49 ponto percentual.

## Limitações

- **Oposição no Legislativo Federal** tem gráfico no site, mas não foi digitalizado (print salvo com o sufixo `__nao_digitalizado`).
- O TCC usa do site **só a pré-janela** (jan/2014–ago/2015). Na janela do corpus (set/2015–abr/2018) vale o corpus. O site conta
  as peças dos tópicos nos cinco veículos do painel, não só as sobre a Lava Jato (o corpus é esse subconjunto), então
  `corpus5` fica sempre abaixo ou igual a `site`.
- **Um ajuste manual documentado:** PT / Favorável / jan-2014 (círculo oculto atrás do losango): vértice fixado em y = 660,0 px,
  incerteza de 1 unidade (`AJUSTE_MANUAL` em `digitalizacao/geracao1/etapa5_tabelas_sobreposicoes.py`).
- As **Figuras 14 e 15** são redesenhadas a partir da série mensal do corpus, não são cópia das originais do TCC.
- A curva da **Figura 5** (`data/referencia/fig5_curva_reconstituida.csv`) é uma reconstituição ilustrativa a partir de figura publicada.
- As classes de leitura A a C (colunas `classe_leitura`) refletem a escala do gráfico: escala pequena lê com mais precisão (A); a
  de Política, a maior, é a menos precisa (C).

## Dicionário dos CSV extraídos (geração 2)

`largo`: `topico`, `mes` (AAAA-MM), `site_contraria|favoravel|neutra|ambivalente` (contagem mensal inteira lida no gráfico),
`site_total`, `pct_*` (percentuais do mês), `corpus5_*` (contagem do corpus nos cinco veículos do painel, agregada),
`pontos_nao_diretos` (valências do mês lidas sem marcador forte), `classe_leitura`, `uso_no_tcc`.

`longo`: `topico`, `mes`, `valencia`, `valor_lido` (decimal), `valor_inteiro`, `incerteza_1dp_unidades`, `metodo`
(marcador, marcador parcial + segmento, segmento ancorado, segmento ancorado fraco, oculto/inferido), `y_px`, `classe_leitura`, `uso_no_tcc`.

Separador `;`, decimal com vírgula, UTF-8 com BOM (abre direto no Excel).

## Publicar no GitHub

```bash
git init -b main
git add .
git commit -m "Análises do corpus LEMEP e extração dos gráficos do Manchetômetro"
git remote add origin https://github.com/ProjetosCivilTech/Psicologia-Pol-tica-.git
git push -u origin main
```

Antes do `git add`, confira que `data/raw/` não tem o corpus a versionar (o `.gitignore` já o exclui) e decida a licença.

## Como citar

Ricardi, I. N. (2026). *Análises do corpus LEMEP e dados extraídos do Manchetômetro (Lava Jato, 2014–2018)* [código e dados]. GitHub.
Dados originais: LEMEP/IESP-UERJ, Manchetômetro.
