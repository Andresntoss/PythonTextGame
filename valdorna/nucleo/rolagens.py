"""Dados de uma provação e seu resultado, independentes da interface."""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Prova:
    acao: str
    atributo: str | None
    valor: int
    alvo: int
    sucesso: Callable[[], None]
    falha: Callable[[], None]


@dataclass(frozen=True)
class ResultadoDado:
    valor: int
    alvo: int

    @property
    def passou(self) -> bool:
        return self.valor >= self.alvo

    @property
    def texto(self) -> str:
        return "Sucesso!" if self.passou else "Falha!"
