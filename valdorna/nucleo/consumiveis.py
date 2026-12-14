"""Poções de Mana para expedições e encontros narrativos."""

from collections import Counter
from dataclasses import dataclass

from valdorna.regras.balanceamento import (
    CURA_BANDAGEM, CURA_POCAO, LIMITE_BANDAGENS, LIMITE_POCOES_MANA,
    RECUPERACAO_POCAO_MANA,
)
from valdorna.nucleo.personagem import Personagem

POCAO = "Poção de mana"


@dataclass
class PocoesMana:
    usadas: int = 0

    def disponivel(self, personagem: Personagem, saque: Counter[str] | None = None) -> bool:
        itens = personagem.mochila[POCAO] + (saque[POCAO] if saque is not None else 0)
        return bool(
            itens and self.usadas < LIMITE_POCOES_MANA
            and pode_beber(personagem)
        )

    def usar(self, personagem: Personagem, saque: Counter[str] | None = None) -> int:
        if not self.disponivel(personagem, saque):
            return 0
        self.usadas += 1
        origem = saque if saque is not None and saque[POCAO] else personagem.mochila
        return beber(personagem, origem)


def pode_beber(personagem: Personagem) -> bool:
    return 0 < personagem.vida and not personagem.caido and personagem.mana < personagem.mana_maxima


def beber(personagem: Personagem, origem: Counter[str]) -> int:
    if not pode_beber(personagem) or not origem[POCAO]:
        return 0
    origem[POCAO] -= 1
    return personagem.restaurar_mana(RECUPERACAO_POCAO_MANA)

CURAS = {"Bandagem": CURA_BANDAGEM, "Poção de cura": CURA_POCAO}


@dataclass
class Curas:
    """Compartilha um limite entre os dois consumíveis de vida."""

    usadas: int = 0

    def disponivel(self, personagem: Personagem, nome: str, saque=None) -> bool:
        quantidade = personagem.mochila[nome] + (saque[nome] if saque is not None else 0)
        return bool(
            quantidade and self.usadas < LIMITE_BANDAGENS and not personagem.caido
            and 0 < personagem.vida < personagem.vida_maxima
        )

    def usar(self, personagem: Personagem, nome: str, saque=None) -> int:
        if not self.disponivel(personagem, nome, saque):
            return 0
        origem = saque if saque is not None and saque[nome] else personagem.mochila
        origem[nome] -= 1
        self.usadas += 1
        return personagem.curar(CURAS[nome])
