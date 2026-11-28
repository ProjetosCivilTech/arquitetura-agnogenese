# Atalhos (em Windows, use os comandos `python ...` equivalentes, descritos no README).
PY ?= python

tudo:            ## roda tudo (pula a etapa do corpus se ele não estiver em data/raw/)
	$(PY) executar_tudo.py

sem-corpus:      ## roda tudo menos o que precisa do corpus bruto
	$(PY) executar_tudo.py --sem-corpus

teste:           ## todos os testes (os que dependem de arquivo ausente são pulados)
	$(PY) -m pytest -q

teste-rapido:    ## só os testes rápidos (sem rodar os pipelines completos)
	$(PY) -m pytest -q -m "not lento"

limpar:          ## apaga os intermediários regeneráveis
	rm -rf trabalho .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +

.PHONY: tudo sem-corpus teste teste-rapido limpar
