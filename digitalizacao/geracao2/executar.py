#!/usr/bin/env python3
"""Roda a digitalização da geração 2 (jan/2014–dez/2018, 7 gráficos) do início ao fim.

Ordem: passo 1 (rede x) -> 2 (marcadores) -> 3 (valores) -> 4 (validação) -> 5 (sobreposições) -> 6 (erro Monte Carlo).
Pré-requisito do passo 4: CSV largo da geração 1 (rode antes digitalizacao/geracao1/executar.py, ou use o de tests/referencia/).
`validar_moldes_geracao1.py` é uma validação à parte (precisa da saída da geração 1 em trabalho/geracao1/).

Uso: python digitalizacao/geracao2/executar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rodar import rodar  # noqa: E402

PASSOS = ['passo1_rede_x.py', 'passo2_ler_marcadores.py', 'passo3_montar_valores.py', 'passo4_validar.py',
          'passo5_sobreposicoes.py', 'passo6_erro_monte_carlo.py']

if __name__ == '__main__':
    rodar(PASSOS, Path(__file__).resolve().parent, 'Digitalização, geração 2 (60 meses)')
