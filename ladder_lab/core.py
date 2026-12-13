"""Núcleo do Ladder Lab BR.

Simulador didático de lógica Ladder (CLP/PLC) em Python puro, sem
dependências. Feito para estudantes de automação industrial praticarem
comandos elétricos e Ladder sem precisar de um CLP físico.

Conceitos modelados:
- Contatos NA (normalmente aberto) e NF (normalmente fechado)
- Ligações em série (AND) e em paralelo (OR)
- Bobinas de saída com memória de varredura (selo / seal-in)
- Temporizadores TON (retardo na energização) e TOF (na desenergização)
- Contador CTU (contagem crescente por borda de subida)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List


class Node:
    """Um elemento de uma linha (rung) Ladder."""

    def evaluate(self, state: Dict[str, bool]) -> bool:  # pragma: no cover
        raise NotImplementedError


@dataclass(frozen=True)
class Contact(Node):
    """Contato NA (normally_open=True) ou NF (normally_open=False)."""

    name: str
    normally_open: bool = True

    def evaluate(self, state: Dict[str, bool]) -> bool:
        value = bool(state.get(self.name, False))
        return value if self.normally_open else not value


def NA(name: str) -> Contact:
    """Contato normalmente aberto."""
    return Contact(name, normally_open=True)


def NF(name: str) -> Contact:
    """Contato normalmente fechado."""
    return Contact(name, normally_open=False)


@dataclass(frozen=True)
class And(Node):
    """Contatos em série: todos precisam conduzir."""

    nodes: tuple

    def __init__(self, *nodes: Node):
        object.__setattr__(self, "nodes", nodes)

    def evaluate(self, state: Dict[str, bool]) -> bool:
        return all(node.evaluate(state) for node in self.nodes)


@dataclass(frozen=True)
class Or(Node):
    """Contatos em paralelo: basta um conduzir."""

    nodes: tuple

    def __init__(self, *nodes: Node):
        object.__setattr__(self, "nodes", nodes)

    def evaluate(self, state: Dict[str, bool]) -> bool:
        return any(node.evaluate(state) for node in self.nodes)


@dataclass(frozen=True)
class Rung:
    """Uma linha Ladder: a lógica `logic` energiza a bobina `output`."""

    output: str
    logic: Node


@dataclass
class TimerTON:
    """Temporizador com retardo na energização (on-delay)."""

    preset_ms: int
    elapsed_ms: int = 0
    done: bool = False

    def update(self, input_on: bool, dt_ms: int) -> bool:
        if not input_on:
            self.elapsed_ms = 0
            self.done = False
            return False
        self.elapsed_ms = min(self.elapsed_ms + dt_ms, self.preset_ms)
        self.done = self.elapsed_ms >= self.preset_ms
        return self.done


@dataclass
class TimerTOF:
    """Temporizador com retardo na desenergização (off-delay)."""

    preset_ms: int
    elapsed_ms: int = 0
    done: bool = False

    def update(self, input_on: bool, dt_ms: int) -> bool:
        if input_on:
            self.elapsed_ms = 0
            self.done = True
            return True
        if self.done:
            self.elapsed_ms += dt_ms
            if self.elapsed_ms >= self.preset_ms:
                self.done = False
        return self.done


@dataclass
class CounterCTU:
    """Contador crescente: conta bordas de subida da entrada."""

    preset: int
    count: int = 0
    done: bool = False
    _previous: bool = field(default=False, repr=False)

    def update(self, input_on: bool, reset: bool = False) -> bool:
        if reset:
            self.count = 0
            self.done = False
            self._previous = bool(input_on)
            return False
        if input_on and not self._previous:
            self.count += 1
        self._previous = bool(input_on)
        self.done = self.count >= self.preset
        return self.done


class PLC:
    """Um CLP simulado com ciclo de varredura (scan).

    A cada `scan`, os contatos enxergam as entradas atuais e as saídas
    da varredura anterior. É isso que faz o selo (seal-in) funcionar:
    a bobina do motor, em paralelo com o botão Start, segura a própria
    energização depois que o botão é solto.
    """

    def __init__(self) -> None:
        self.inputs: Dict[str, bool] = {}
        self.outputs: Dict[str, bool] = {}
        self._tons: Dict[str, TimerTON] = {}
        self._tofs: Dict[str, TimerTOF] = {}
        self._ctus: Dict[str, CounterCTU] = {}

    def set_input(self, name: str, value: bool) -> None:
        self.inputs[name] = bool(value)

    def scan(self, rungs: Iterable[Rung], dt_ms: int = 10) -> Dict[str, bool]:
        state = {**self.inputs, **self.outputs}
        new_outputs = dict(self.outputs)
        for rung in rungs:
            new_outputs[rung.output] = rung.logic.evaluate(state)
        self.outputs = new_outputs
        return dict(self.outputs)

    def ton(self, name: str, input_on: bool, preset_ms: int, dt_ms: int) -> bool:
        timer = self._tons.setdefault(name, TimerTON(preset_ms))
        timer.preset_ms = preset_ms
        return timer.update(input_on, dt_ms)

    def tof(self, name: str, input_on: bool, preset_ms: int, dt_ms: int) -> bool:
        timer = self._tofs.setdefault(name, TimerTOF(preset_ms))
        timer.preset_ms = preset_ms
        return timer.update(input_on, dt_ms)

    def ctu(self, name: str, input_on: bool, preset: int, reset: bool = False) -> bool:
        counter = self._ctus.setdefault(name, CounterCTU(preset))
        counter.preset = preset
        return counter.update(input_on, reset=reset)


def partida_direta() -> List[Rung]:
    """Partida direta de motor com selo: Start liga, Stop desliga.

    Ladder equivalente:
        Stop(NF) --+-- Start(NA) --+-- ( Motor )
                   +-- Motor(NA) --+
    """
    return [
        Rung(
            "Motor",
            And(NF("Stop"), Or(NA("Start"), NA("Motor"))),
        )
    ]


def reversao_intertravada() -> List[Rung]:
    """Reversão de motor com intertravamento elétrico.

    Avanço e reverso nunca energizam juntos: cada bobina tem um contato
    NF da outra em série, além do Stop geral.
    """
    return [
        Rung(
            "Avanco",
            And(NF("Stop"), NF("Reverso"), Or(NA("StartAvanco"), NA("Avanco"))),
        ),
        Rung(
            "Reverso",
            And(NF("Stop"), NF("Avanco"), Or(NA("StartReverso"), NA("Reverso"))),
        ),
    ]
