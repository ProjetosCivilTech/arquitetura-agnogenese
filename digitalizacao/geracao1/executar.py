#!/usr/bin/env python3
"""Roda a digitalização da geração 1 (jan/2014–jun/2015, 6 gráficos) do início ao fim.

Ordem: etapa 1 (calibração e marcadores) -> 2 (segmentos) -> 3 (conciliação) -> 4 (valores) -> 5 (tabelas e sobreposições).
A etapa 0 (exploração da grade) é só diagnóstico e fica de fora; rode-a à parte se quiser.

Uso: python digitalizacao/geracao1/executar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rodar import rodar  # noqa: E402

PASSOS = ['etapa1_calibrar_e_marcadores.py', 'etapa2_segmentos.py', 'etapa3_conciliar.py', 'etapa4_valores.py',
          'etapa5_tabelas_sobreposicoes.py']

if __name__ == '__main__':
    rodar(PASSOS, Path(__file__).resolve().parent, 'Digitalização, geração 1 (18 meses)')
