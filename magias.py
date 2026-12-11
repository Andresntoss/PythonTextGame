"""Catálogo das magias e duração dos efeitos em combate."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Magia:
    custo_mana: int
    base_dano: int = 0
    atributo: str = "INT"
    turnos: int = 0


MAGIAS = {
    "Centelha": Magia(8, 6),
    "Véu": Magia(7, turnos=3),
    "Veneno": Magia(6, turnos=3),
}

REDUCAO_VEU_PERCENTUAL = 25
VENENO_BASE = 15
