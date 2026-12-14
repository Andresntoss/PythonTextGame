"""Representação estável de itens no formato de save v3."""

from collections import Counter
from typing import TypedDict

from valdorna.dados.itens import ITENS, dados_item, separar_refino
from valdorna.dados.modificadores import SEPARADOR, rotulo, separar_modificadores

NOMES_POR_ID = {item.id: nome for nome, item in ITENS.items()}
MODIFICADORES_POR_ID = {
    "critico": "Crítico",
    "dano_fisico": "Dano físico",
    "xp_combate": "XP de combate",
    "esquiva": "Esquiva",
    "vida_maxima": "Vida máxima",
    "mana_maxima": "Mana máxima",
    "estamina_maxima": "Estamina máxima",
}
IDS_MODIFICADORES = {nome: id_ for id_, nome in MODIFICADORES_POR_ID.items()}


class ItemSalvo(TypedDict):
    id: str
    refino: int
    modificadores: dict[str, int]


class PilhaSalva(TypedDict):
    item: ItemSalvo
    quantidade: int


def codificar_item(nome: str) -> ItemSalvo:
    identidade, nivel = separar_refino(nome)
    base, modificadores = separar_modificadores(identidade)
    return {
        "id": ITENS[base].id,
        "refino": nivel,
        "modificadores": {IDS_MODIFICADORES[efeito]: valor for efeito, valor in modificadores},
    }


def decodificar_item(dados: object) -> str:
    if not isinstance(dados, dict):
        raise ValueError("Identidade de item inválida.")
    id_, nivel, modificadores = (dados.get(chave) for chave in ("id", "refino", "modificadores"))
    if (
        not isinstance(id_, str) or id_ not in NOMES_POR_ID
        or type(nivel) is not int or nivel < 0
        or not isinstance(modificadores, dict)
    ):
        raise ValueError("Identidade de item inválida.")
    nome = NOMES_POR_ID[id_]
    for efeito, valor in modificadores.items():
        if efeito not in MODIFICADORES_POR_ID or type(valor) is not int:
            raise ValueError("Modificador de item inválido.")
        nome += SEPARADOR + rotulo(MODIFICADORES_POR_ID[efeito], valor)
    if nivel:
        nome += f" +{nivel}"
    try:
        dados_item(nome)
    except KeyError as erro:
        raise ValueError("Equipamento salvo inválido.") from erro
    return nome


def codificar_carga(carga: Counter[str]) -> list[PilhaSalva]:
    if any(type(n) is not int or n < 0 for n in carga.values()):
        raise ValueError("Quantidade de item inválida.")
    return [
        {"item": codificar_item(nome), "quantidade": n}
        for nome, n in carga.items() if n
    ]


def decodificar_carga(dados: object) -> Counter[str]:
    if not isinstance(dados, list):
        raise ValueError("Inventário inválido.")
    carga: Counter[str] = Counter()
    for pilha in dados:
        if not isinstance(pilha, dict):
            raise ValueError("Pilha inválida.")
        quantidade = pilha.get("quantidade")
        if type(quantidade) is not int or quantidade <= 0:
            raise ValueError("Quantidade de item inválida.")
        nome = decodificar_item(pilha.get("item"))
        if nome in carga:
            raise ValueError("Item repetido no inventário salvo.")
        carga[nome] = quantidade
    return carga
