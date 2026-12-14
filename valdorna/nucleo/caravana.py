"""Ofertas mensais da Caravana Mercante e estado persistido do estoque."""

from random import Random
from secrets import randbits

from valdorna.dados.itens import ITENS, MATERIAIS_RAROS, dados_item, separar_refino
from valdorna.dados.modificadores import gerar_modificado, separar_modificadores

from valdorna.regras.balanceamento import (
    CHANCE_CARAVANA_EQUIPAMENTO, CHANCE_CARAVANA_RARO,
    MULTIPLICADOR_PRECO_CARAVANA, PERCENTUAL_PRECO_INCOMUM, VAGAS_CARAVANA,
)

EQUIPAMENTOS = (
    "Espada simples", "Machado", "Lança", "Maça", "Adagas duplas", "Cajado Arcano",
    "Gibão acolchoado", "Colete de couro", "Peitoral de placa",
)
MERCADORIAS_LEGADAS = tuple(
    nome for nome, item in ITENS.items()
    if item.categoria in ("vendável", "consumível") and item.raridade != "Raro"
    and item.preco * PERCENTUAL_PRECO_INCOMUM // 100 > max(1, item.preco // 2)
)

MERCADORIAS_INCOMUNS = tuple(
    nome for nome in MERCADORIAS_LEGADAS if ITENS[nome].raridade == "Incomum"
)


def preco_caravana(nome: str) -> int:
    item = dados_item(nome)
    if item.raridade == "Raro":
        return item.preco * MULTIPLICADOR_PRECO_CARAVANA
    return item.preco * PERCENTUAL_PRECO_INCOMUM // 100


def sortear_oferta(sorteio: Random) -> str:
    dado = sorteio.randrange(100)
    if dado < CHANCE_CARAVANA_RARO:
        return sorteio.choice(MATERIAIS_RAROS)
    if dado < CHANCE_CARAVANA_RARO + CHANCE_CARAVANA_EQUIPAMENTO:
        return gerar_modificado(sorteio.choice(EQUIPAMENTOS), sorteio)
    return sorteio.choice(MERCADORIAS_INCOMUNS)


class EstoqueCaravana:
    """Mantém as mesmas cinco vagas até o fim do mês."""

    def __init__(self) -> None:
        self.semente = randbits(64)
        self.ciclo = -1
        self.ofertas: list[str | None] = []

    def preparar(self, ciclo: int) -> None:
        if ciclo == self.ciclo:
            return
        sorteio = Random(f"{self.semente}:{ciclo}")
        self.ofertas = [sortear_oferta(sorteio) for _ in range(VAGAS_CARAVANA)]
        self.ciclo = ciclo

    def exportar(self) -> dict:
        return {
            "semente": self.semente, "ciclo": self.ciclo, "ofertas": self.ofertas.copy(),
        }

    def restaurar(self, dados: dict, ciclo_atual: int) -> None:
        if not isinstance(dados, dict):
            raise ValueError("Estoque da Caravana Mercante inválido.")
        semente = dados.get("semente")
        ciclo = dados.get("ciclo")
        ofertas = dados.get("ofertas")
        if (
            type(semente) is not int or not 0 <= semente < 2**64
            or type(ciclo) is not int or not -1 <= ciclo <= ciclo_atual
            or not isinstance(ofertas, list)
            or len(ofertas) != (0 if ciclo == -1 else VAGAS_CARAVANA)
        ):
            raise ValueError("Estoque da Caravana Mercante inválido.")
        try:
            for nome in ofertas:
                if nome is None or nome in MERCADORIAS_LEGADAS or nome in MATERIAIS_RAROS:
                    continue
                if not isinstance(nome, str):
                    raise ValueError("Oferta inválida na Caravana Mercante.")
                identidade, refino = separar_refino(nome)
                base, bonus = separar_modificadores(identidade)
                if refino or base not in EQUIPAMENTOS or not bonus:
                    raise ValueError("Oferta inválida na Caravana Mercante.")
        except KeyError as erro:
            raise ValueError("Oferta desconhecida na Caravana Mercante.") from erro
        # Troca apenas os itens comuns que ainda estavam à venda na V5.
        sorteio = Random(f"{semente}:{ciclo}:caravana")
        self.semente, self.ciclo = semente, ciclo
        self.ofertas = [
            sorteio.choice(MERCADORIAS_INCOMUNS)
            if nome in MERCADORIAS_LEGADAS and nome not in MERCADORIAS_INCOMUNS
            else nome
            for nome in ofertas
        ]
