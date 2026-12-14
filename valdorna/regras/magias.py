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
VENENO_BASE = 7
VENENO_PERCENTUAL_BASE = 2
VENENO_DECIMOS_PERCENTUAIS_POR_INT = 2


def dano_base_veneno(inteligencia: int, vida_maxima: int) -> int:
    """Calcula o dano de um turno de Veneno, arredondado para baixo."""
    decimos_percentuais = (
        VENENO_PERCENTUAL_BASE * 10 + VENENO_DECIMOS_PERCENTUAIS_POR_INT * inteligencia
    )
    return VENENO_BASE + vida_maxima * decimos_percentuais // 1000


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
        percentual_por_int = f"{VENENO_DECIMOS_PERCENTUAIS_POR_INT / 10:g}".replace(".", ",")
        return (
            f"{custo} Por {magia.turnos} turnos, causa {VENENO_BASE} de dano base "
            f"mais {VENENO_PERCENTUAL_BASE}% da vida máxima do alvo, com mais "
            f"{percentual_por_int}% da vida máxima por ponto de {magia.atributo}. "
            "O primeiro dano ocorre no turno seguinte à conjuração."
        )
    return (
        f"{custo} Causa {magia.base_dano * ESCALA_DANO} de dano mágico base "
        f"em um golpe, mais {ESCALA_DANO} a cada 2 pontos de {magia.atributo}, "
        "antes da rolagem e das reduções de dano."
    )
