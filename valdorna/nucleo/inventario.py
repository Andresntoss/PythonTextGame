"""Ocupação e mutações de inventário compartilhadas por jogo e interface."""

from collections import Counter
from dataclasses import dataclass

from valdorna.dados.itens import dados_item


def retirar(carga: Counter[str], nome: str, quantidade: int = 1) -> bool:
    """Retira uma quantidade positiva somente quando houver estoque."""
    if not 0 < quantidade <= carga[nome]:
        return False
    carga[nome] -= quantidade
    if not carga[nome]:
        del carga[nome]
    return True


def espacos_ocupados(itens: Counter[str]) -> int:
    return sum(
        (quantidade + dados_item(nome).pilha - 1) // dados_item(nome).pilha
        for nome, quantidade in itens.items()
        if quantidade > 0
    )


@dataclass(frozen=True)
class Pilha:
    nome: str
    total: int
    limite: int
    provisoria: int


def distribuir_pilhas(
    mochila: Counter[str], saque: Counter[str] | None = None
) -> list[Pilha]:
    """Representa os espaços compartilhados, com o saque no fim de cada item."""
    saque = saque or Counter()
    pilhas = []
    for nome, total in (mochila + saque).items():
        limite = dados_item(nome).pilha
        for inicio in range(0, total, limite):
            fim = min(inicio + limite, total)
            provisoria = max(0, fim - max(inicio, mochila[nome]))
            pilhas.append(Pilha(nome, fim - inicio, limite, provisoria))
    return pilhas
