"""Executa uma sequência de scripts, em ordem, cada um num processo próprio, mostrando o tempo gasto. Para no primeiro erro."""
import subprocess
import sys
import time
from pathlib import Path


def rodar(passos, base, titulo=''):
    base = Path(base)
    if titulo:
        print(f'##### {titulo}', flush=True)
    t_total = time.time()
    for p in passos:
        print(f'\n=== {p}', flush=True)
        t0 = time.time()
        r = subprocess.run([sys.executable, str(base / p)])
        print(f'--- {p}: {time.time() - t0:.1f} s', flush=True)
        if r.returncode != 0:
            sys.exit(f'FALHOU: {p} (código {r.returncode})')
    print(f'\n##### {titulo or base.name}: concluído em {time.time() - t_total:.1f} s', flush=True)
