"""Ladder Lab BR — simulador didático de Ladder/CLP em Python."""

from .core import (
    NA,
    NF,
    PLC,
    And,
    Contact,
    CounterCTU,
    Or,
    Rung,
    TimerTOF,
    TimerTON,
    partida_direta,
    reversao_intertravada,
)

__all__ = [
    "NA",
    "NF",
    "PLC",
    "And",
    "Contact",
    "CounterCTU",
    "Or",
    "Rung",
    "TimerTOF",
    "TimerTON",
    "partida_direta",
    "reversao_intertravada",
]

__version__ = "0.1.0"
