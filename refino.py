"""Pedidos de materiais e resolução do refino de uma arma equipada."""

from collections import Counter
from random import Random

from balanceamento import CHANCES_REFINO, UNIDADES_REFINO
from itens import dados_item, separar_refino
from personagem import Personagem

MATERIAIS_REFINO = ("Fibra", "Pelagem", "Minério", "Pedra lisa", "Erva simples")


def sortear_pedido(sorteio: Random) -> Counter[str]:
    """Sorteia cada unidade independentemente, permitindo repetições."""
    return Counter(sorteio.choice(MATERIAIS_REFINO) for _ in range(UNIDADES_REFINO))


def oferta(arma: str | None) -> tuple[int, int] | None:
    """Retorna o refino atual e a chance para o próximo nível."""
    if not arma or arma == "Tocha" or dados_item(arma).categoria != "arma":
        return None
    _, nivel = separar_refino(arma)
    if nivel >= len(CHANCES_REFINO):
        return None
    return nivel, CHANCES_REFINO[nivel]


def tentar(
    personagem: Personagem, pedido: Counter[str], sorteio: Random
) -> bool | None:
    """Consome o pedido e altera apenas a peça que o jogador equipou."""
    arma = personagem.arma
    dados = oferta(arma)
    if not arma or dados is None or not pedido or not pedido <= personagem.mochila:
        return None
    nivel, chance = dados
    base, _ = separar_refino(arma)
    sucesso = chance == 100 or sorteio.randint(1, 100) <= chance
    personagem.mochila = +(personagem.mochila - pedido)
    novo_nivel = nivel + 1 if sucesso else max(0, nivel - 1)
    personagem.arma = f"{base} +{novo_nivel}" if novo_nivel else base
    return sucesso


def validar_pedido(dados: dict) -> Counter[str]:
    """Aceita apenas pedidos vazios ou com o total de materiais previsto."""
    if not isinstance(dados, dict) or any(
        nome not in MATERIAIS_REFINO or type(qtd) is not int or qtd <= 0
        for nome, qtd in dados.items()
    ) or (dados and sum(dados.values()) != UNIDADES_REFINO):
        raise ValueError("Pedido de refino inválido.")
    return Counter(dados)
