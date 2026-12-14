"""Catálogo das magias e duração dos efeitos em combate."""

from dataclasses import dataclass

from valdorna.regras.balanceamento import ESCALA_DANO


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


def descrever_magia(nome: str) -> str:
    """Descreve o efeito da magia antes de o jogador escolher o desafio."""
    magia = MAGIAS[nome]
    custo = f"Custa {magia.custo_mana} de mana."
    if nome == "Véu":
        return (
            f"{custo} Reduz o dano recebido em {REDUCAO_VEU_PERCENTUAL}% por "
            f"{magia.turnos} turnos, incluindo o turno da conjuração."
        )
    if nome == "Veneno":
        return (
            f"{custo} Causa {VENENO_BASE} de dano base + 1 por ponto de "
            f"{magia.atributo} a cada turno, por {magia.turnos} turnos. "
            "O primeiro dano ocorre no turno seguinte à conjuração."
        )
    return (
        f"{custo} Causa {magia.base_dano * ESCALA_DANO} de dano mágico base "
        f"em um golpe, mais {ESCALA_DANO} a cada 2 pontos de {magia.atributo}, "
        "antes da rolagem e das reduções de dano."
    )
