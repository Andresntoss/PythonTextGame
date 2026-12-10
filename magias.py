"""Catálogo de magia. Mana e dano são independentes das ações físicas."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Magia:
    custo_mana: int
    base_dano: int
    atributo: str = "INT"


MAGIAS = {"Centelha": Magia(8, 6)}
