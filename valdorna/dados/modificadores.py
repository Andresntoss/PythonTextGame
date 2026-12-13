"""Regras para gerar e preservar modificadores de equipamentos."""

from random import Random

BASES_MODIFICAVEIS = {
    "arma": ("Espada simples", "Machado", "Lança", "Maça", "Adagas duplas", "Cajado Arcano"),
    "armadura": ("Gibão acolchoado", "Colete de couro", "Peitoral de placa"),
}
MODIFICADORES = {
    "Crítico": (("arma",), " p.p.", (2, 4, 6)),
    "Dano físico": (("arma",), "%", (3, 5, 7)),
    "XP de combate": (("arma",), "%", (4, 7, 10)),
    "Esquiva": (("armadura",), " p.p.", (2, 4, 6)),
    "Vida máxima": (("armadura",), " PV", (20, 30, 40)),
    "Mana máxima": (("arma", "armadura"), "", (1, 3, 5)),
    "Estamina máxima": (("armadura",), "", (5, 8, 12)),
}
PESOS_INTENSIDADE = (60, 30, 10)
LIMITE_MODIFICADORES = 1
SEPARADOR = " | "


def rotulo(efeito: str, valor: int) -> str:
    return f"{efeito} +{valor}{MODIFICADORES[efeito][1]}"


def separar_modificadores(peca: str) -> tuple[str, tuple[tuple[str, int], ...]]:
    """Lê a lista de bônus sem alterar as chaves legadas de inventário."""
    base, *rotulos = peca.split(SEPARADOR)
    if not rotulos:
        return base, ()
    categoria = next((tipo for tipo, bases in BASES_MODIFICAVEIS.items() if base in bases), None)
    if not categoria or len(rotulos) > LIMITE_MODIFICADORES:
        raise KeyError(peca)
    permitidos = {
        rotulo(efeito, valor): (efeito, valor)
        for efeito, (tipos, _, valores) in MODIFICADORES.items() if categoria in tipos
        for valor in valores
    }
    bonus = tuple(permitidos[texto] for texto in rotulos)
    if len({efeito for efeito, _ in bonus}) != len(bonus):
        raise KeyError(peca)
    return base, bonus


def gerar_modificado(base: str, sorteio: Random) -> str:
    categoria = next(tipo for tipo, bases in BASES_MODIFICAVEIS.items() if base in bases)
    efeito = sorteio.choice(tuple(
        nome for nome, (tipos, _, _) in MODIFICADORES.items() if categoria in tipos
    ))
    valor = sorteio.choices(MODIFICADORES[efeito][2], weights=PESOS_INTENSIDADE)[0]
    return SEPARADOR.join((base, rotulo(efeito, valor)))
