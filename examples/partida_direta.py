"""Exemplo: partida direta de motor com selo.

Rode com:  python examples/partida_direta.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ladder_lab import PLC, partida_direta


def main() -> None:
    plc = PLC()
    rungs = partida_direta()

    passos = [
        ("Start apertado", {"Start": True, "Stop": False}),
        ("Start solto (selo segura)", {"Start": False, "Stop": False}),
        ("Stop apertado", {"Start": False, "Stop": True}),
        ("Stop solto (não religa sozinho)", {"Start": False, "Stop": False}),
    ]
    for descricao, entradas in passos:
        for nome, valor in entradas.items():
            plc.set_input(nome, valor)
        saidas = plc.scan(rungs)
        estado = "LIGADO" if saidas["Motor"] else "desligado"
        print(f"{descricao:38} -> Motor {estado}")


if __name__ == "__main__":
    main()
