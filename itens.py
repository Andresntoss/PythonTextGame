"""Catálogo de itens e regras de ocupação da mochila."""

from collections import Counter
from dataclasses import dataclass

from balanceamento import CHANCES_REFINO, PRECO_POCAO_CURA, PRECO_POCAO_MANA


@dataclass(frozen=True)
class Item:
    categoria: str
    preco: int
    pilha: int = 1
    dano: str = "—"
    armadura: str = "Sem armadura"
    golpe: str = ""
    bonus: int = 0
    magico: bool = False
    raridade: str = "Comum"
    compravel: bool = True


ITENS = {
    "Tocha": Item("arma", 4, dano="Contundente"),
    "Espada simples": Item(
        "arma", 20, dano="Cortante", golpe="Ataque fraco", bonus=10
    ),
    "Machado": Item(
        "arma", 24, dano="Cortante", golpe="Ataque forte", bonus=20
    ),
    "Lança": Item("arma", 18, dano="Perfurante", golpe="Investida", bonus=15),
    "Maça": Item("arma", 22, dano="Contundente", golpe="Ataque forte", bonus=20),
    "Gibão acolchoado": Item("armadura", 16, armadura="Pano"),
    "Colete de couro": Item("armadura", 20, armadura="Couro"),
    "Colete do Batedor": Item(
        "armadura", 20, armadura="Couro", raridade="Raro", compravel=False
    ),
    "Peitoral de placa": Item("armadura", 30, armadura="Placa"),
    "Jaqueta comum": Item("roupa", 4),
    "Corda": Item("consumível", 6, pilha=5),
    "Bandagem": Item("consumível", 12, pilha=5),
    "Poção de cura": Item("consumível", PRECO_POCAO_CURA, pilha=5),
    "Poção de mana": Item("consumível", PRECO_POCAO_MANA, pilha=5),
    "Fibra": Item("vendável", 2, pilha=5),
    "Erva simples": Item("vendável", 4, pilha=5),
    "Pedra lisa": Item("vendável", 4, pilha=5),
    "Cogumelo raro": Item("vendável", 4, pilha=5),
    "Pelagem": Item("vendável", 10, pilha=5, raridade="Incomum"),
    "Minério": Item("vendável", 10, pilha=5, raridade="Incomum"),
    "Cristal bruto": Item("vendável", 12, pilha=5, raridade="Incomum"),
    "Seda lunar": Item("material", 14, pilha=5, raridade="Raro"),
    "Fragmento arcano": Item("material", 14, pilha=5, magico=True, raridade="Raro"),
}

def separar_refino(nome: str) -> tuple[str, int]:
    """Localiza o modelo da arma e o nível da peça individual."""
    if nome in ITENS:
        return nome, 0
    base, separador, sufixo = nome.rpartition(" +")
    if separador and base in ITENS and ITENS[base].categoria == "arma":
        for nivel in range(1, len(CHANCES_REFINO) + 1):
            if sufixo == str(nivel) and base != "Tocha":
                return base, nivel
    raise KeyError(nome)


def dados_item(nome: str) -> Item:
    return ITENS[separar_refino(nome)[0]]


TABELAS_FORRAGEIO = {
    "Floresta": (
        ("Erva simples",) * 9
        + ("Fibra",) * 5
        + ("Cogumelo raro",) * 6
    ),
    "Montanha": (
        ("Pedra lisa",) * 9
        + ("Fibra",) * 5
        + ("Erva simples",) * 6
    ),
    "Caverna": (
        ("Pedra lisa",) * 6
        + ("Cogumelo raro",) * 9
        + ("Fibra",) * 5
    ),
}


def espacos_ocupados(itens: Counter[str]) -> int:
    return sum(
        (quantidade + dados_item(nome).pilha - 1) // dados_item(nome).pilha
        for nome, quantidade in itens.items()
        if quantidade > 0
    )

MATERIAIS_RAROS = ("Seda lunar", "Fragmento arcano")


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
