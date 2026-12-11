"""Ofertas únicas e emissões mensais de contratos recorrentes."""

from dataclasses import replace
from random import Random

from conteudo import (
    CONTRATOS, CONTRATOS_ALTOS, CONTRATOS_INICIAIS, MISSOES_NOVAS, Contrato, Evento,
)

LIMITE_QUADRO = 5

UNICOS = {contrato.nome for contrato in CONTRATOS_INICIAIS.values()}
UNICOS.update(contrato.nome for lista in MISSOES_NOVAS.values() for contrato in lista)
ALTERNATIVAS = {
    "Floresta": (
        "Inspecionar os marcos da mata", 2,
        Evento("Pegadas apagam os marcos da trilha. Ache o último sinal da "
               "Guilda antes que a mata feche o caminho.",
               ("Erva simples",), "INT", objetivo=True),
    ),
    "Montanha": (
        "Vistoriar a ponte do posto", 0,
        Evento("A ponte do posto geme ao vento. Você precisa marcar as tábuas "
               "que ainda suportam a próxima caravana.",
               ("Minério",), "DES", objetivo=True),
    ),
    "Caverna": (
        "Medir a passagem da galeria", 0,
        Evento("O mapa antigo promete uma saída. Compare a marca na parede "
               "com a direção do ar que vem do fundo.",
               ("Cristal bruto",), "INT", objetivo=True),
    ),
}
ROTINAS = {
    regiao: (
        replace(contratos[1], ouro=25),
        Contrato(nome, contratos[1].nivel, 25, situacao, evento),
    )
    for regiao, contratos in CONTRATOS.items()
    for nome, situacao, evento in (ALTERNATIVAS[regiao],)
}
CATALOGO = {
    contrato.nome: contrato
    for lista in (*CONTRATOS.values(), *ROTINAS.values(),
                  *MISSOES_NOVAS.values(), *CONTRATOS_ALTOS.values())
    for contrato in lista
}


def ofertas(ciclo: int, entregues: set[str], faixa_alta: bool = False) -> list[tuple[str, Contrato]]:
    quadro = []
    for regiao, unico in CONTRATOS_INICIAIS.items():
        disponiveis = (unico, ROTINAS[regiao][ciclo % len(ROTINAS[regiao])],
                       *MISSOES_NOVAS[regiao])
        if faixa_alta:
            disponiveis += CONTRATOS_ALTOS[regiao]
        for contrato in disponiveis:
            if chave_contrato(contrato, ciclo) not in entregues:
                quadro.append((regiao, contrato))
    return quadro


def sortear_quadro(
    sorteio: Random, ciclo: int, entregues: set[str], faixa_alta: bool,
    ativo: Contrato | None,
) -> list[str]:
    """Escolhe até cinco nomes distintos dentre os contratos elegíveis."""
    nomes = list(dict.fromkeys(
        contrato.nome for _, contrato in ofertas(ciclo, entregues, faixa_alta)
        if ativo is None or ativo.nome != contrato.nome
    ))
    return sorteio.sample(nomes, min(LIMITE_QUADRO, len(nomes)))


def chave_contrato(contrato: Contrato, ciclo: int) -> str:
    if contrato.nome in UNICOS:
        return contrato.nome
    return f"{ciclo}:{contrato.nome}"


def pertence_regiao(contrato: Contrato, regiao: str) -> bool:
    nomes = {item.nome for item in (*CONTRATOS[regiao], *ROTINAS[regiao],
                                    *MISSOES_NOVAS[regiao], *CONTRATOS_ALTOS[regiao])}
    return contrato.nome in nomes


def regiao_contrato(contrato: Contrato) -> str:
    return next((nome for nome in CONTRATOS if pertence_regiao(contrato, nome)), "—")
