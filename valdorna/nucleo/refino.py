"""Pedidos de materiais e resolução do refino de uma arma equipada."""

from collections import Counter
from random import Random

from valdorna.regras.balanceamento import CHANCES_REFINO, MULTIPLICADOR_CHANCE_FRAGMENTO, UNIDADES_REFINO
from valdorna.dados.itens import dados_item, separar_refino
from valdorna.nucleo.personagem import Personagem

FRAGMENTO_REFINO = "Fragmento arcano"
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


def chance_com_fragmento(chance: int) -> float:
    return min(100.0, chance * MULTIPLICADOR_CHANCE_FRAGMENTO)


def custo_refino(pedido: Counter[str], usar_fragmento: bool) -> Counter[str]:
    return Counter({FRAGMENTO_REFINO: 1}) if usar_fragmento else pedido


def tentar(
    personagem: Personagem, pedido: Counter[str], sorteio: Random, *,
    usar_fragmento: bool = False,
) -> bool | None:
    """Consome o custo escolhido e altera apenas a arma equipada."""
    arma = personagem.arma
    dados = oferta(arma)
    if not arma or dados is None or (not usar_fragmento and not pedido):
        return None
    nivel, chance = dados
    if usar_fragmento and chance == 100:
        return None
    custo = custo_refino(pedido, usar_fragmento)
    if not custo <= personagem.mochila:
        return None
    base, _ = separar_refino(arma)
    if usar_fragmento:
        chance_especial = chance_com_fragmento(chance)
        sucesso = chance_especial == 100 or sorteio.randint(1, 200) <= chance_especial * 2
    else:
        sucesso = chance == 100 or sorteio.randint(1, 100) <= chance
    personagem.mochila = +(personagem.mochila - custo)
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
