"""Catálogo de itens e regras de ocupação da mochila."""

from collections import Counter
from dataclasses import dataclass, replace

from balanceamento import CHANCES_REFINO, PRECO_POCAO_CURA, PRECO_POCAO_MANA
from modificadores import separar_modificadores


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
    compravel: bool = False
    id: str = ""


@dataclass(frozen=True)
class Arma(Item):
    """Parâmetros de combate exclusivos das armas."""

    atributo_ataque: str = "FOR"
    percentual_dano_fisico: int = 100
    percentual_dano_final: int = 100
    multiplicador_critico: int = 1
    multiplicador_mana: int = 1
    escudo_por_int: int = 0
    absorcao_escudo_percentual: int = 0


ITENS = {
    "Tocha": Arma("arma", 4, dano="Contundente", id="tocha", compravel=True),
    "Espada simples": Arma(
        "arma", 20, dano="Cortante", golpe="Ataque fraco", bonus=10,
        id="espada_simples", compravel=True,
    ),
    "Machado": Arma(
        "arma", 24, dano="Cortante", golpe="Ataque forte", bonus=20,
        id="machado", compravel=True,
    ),
    "Lança": Arma("arma", 18, dano="Perfurante", golpe="Investida", bonus=15, id="lanca", compravel=True),
    "Maça": Arma("arma", 22, dano="Contundente", golpe="Ataque forte", bonus=20, id="maca", compravel=True),
    "Adagas duplas": Arma(
        "arma", 22, dano="Perfurante", atributo_ataque="DES",
        percentual_dano_final=90, multiplicador_critico=2,
        id="adagas_duplas", compravel=True,
    ),
    "Cajado Arcano": Arma(
        "arma", 30, dano="Contundente", magico=True, atributo_ataque="INT",
        percentual_dano_fisico=70, multiplicador_mana=2, escudo_por_int=5, absorcao_escudo_percentual=50,
        id="cajado_arcano", compravel=True,
    ),
    "Gibão acolchoado": Item("armadura", 16, armadura="Pano", id="gibao_acolchoado", compravel=True),
    "Colete de couro": Item("armadura", 20, armadura="Couro", id="colete_de_couro", compravel=True),
    "Colete do Batedor": Item(
        "armadura", 20, armadura="Couro", raridade="Raro", compravel=False,
        id="colete_do_batedor",
    ),
    "Peitoral de placa": Item("armadura", 30, armadura="Placa", id="peitoral_de_placa", compravel=True),
    "Jaqueta comum": Item("roupa", 4, id="jaqueta_comum"),
    "Corda": Item("consumível", 6, pilha=5, id="corda", compravel=True),
    "Bandagem": Item("consumível", 12, pilha=5, id="bandagem", compravel=True),
    "Poção de cura": Item("consumível", PRECO_POCAO_CURA, pilha=5, id="pocao_de_cura", compravel=True),
    "Poção de mana": Item("consumível", PRECO_POCAO_MANA, pilha=5, id="pocao_de_mana", compravel=True),
    "Fibra": Item("vendável", 2, pilha=5, id="fibra"),
    "Erva simples": Item("vendável", 4, pilha=5, id="erva_simples"),
    "Pedra lisa": Item("vendável", 4, pilha=5, id="pedra_lisa"),
    "Cogumelo raro": Item("vendável", 4, pilha=5, id="cogumelo_raro"),
    "Pelagem": Item("vendável", 10, pilha=5, raridade="Incomum", id="pelagem"),
    "Minério": Item("vendável", 10, pilha=5, raridade="Incomum", id="minerio"),
    "Cristal bruto": Item("vendável", 12, pilha=5, raridade="Incomum", id="cristal_bruto"),
    "Seda lunar": Item("material", 14, pilha=5, raridade="Raro", id="seda_lunar"),
    "Fragmento arcano": Item("material", 14, pilha=5, magico=True, raridade="Raro", id="fragmento_arcano"),
}

def separar_refino(nome: str) -> tuple[str, int]:
    """Separa o nível de refino da identidade completa da arma."""
    try:
        base, _ = separar_modificadores(nome)
        if base in ITENS:
            return nome, 0
    except KeyError:
        pass
    identidade, separador, sufixo = nome.rpartition(" +")
    if separador and sufixo in {str(n) for n in range(1, len(CHANCES_REFINO) + 1)}:
        base, _ = separar_modificadores(identidade)
        if base != "Tocha" and base in ITENS and ITENS[base].categoria == "arma":
            return identidade, int(sufixo)
    raise KeyError(nome)


def dados_item(nome: str) -> Item:
    identidade, _ = separar_refino(nome)
    base, bonus = separar_modificadores(identidade)
    item = ITENS[base]
    return replace(item, raridade="Raro", compravel=False) if bonus else item


def dados_arma(nome: str | None) -> Arma | None:
    """Obtém a definição da arma, inclusive se ela estiver refinada."""
    item = dados_item(nome) if nome else None
    return item if isinstance(item, Arma) else None


def bonus_equipamento(peca: str | None, efeito: str) -> int:
    if not peca:
        return 0
    identidade, _ = separar_refino(peca)
    _, bonus = separar_modificadores(identidade)
    return sum(valor for nome, valor in bonus if nome == efeito)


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
