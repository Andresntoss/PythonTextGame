"""Ofertas únicas e emissões mensais de contratos recorrentes."""

from dataclasses import replace

from conteudo import CONTRATOS, CONTRATOS_INICIAIS, Contrato, Evento

UNICOS = {contrato.nome for contrato in CONTRATOS_INICIAIS.values()}
ALTERNATIVAS = {
    "Floresta": (
        "Inspecionar os marcos da mata", 2,
        Evento("Pegadas apagam os marcos da trilha. Ache o último sinal da "
               "Guilda antes que a mata feche o caminho.",
               ("Erva rara",), "INT", objetivo=True),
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
    for lista in (*CONTRATOS.values(), *ROTINAS.values())
    for contrato in lista
}


def ofertas(ciclo: int, entregues: set[str]) -> list[tuple[str, Contrato]]:
    quadro = []
    for regiao, unico in CONTRATOS_INICIAIS.items():
        for contrato in (unico, ROTINAS[regiao][ciclo % len(ROTINAS[regiao])]):
            if chave_contrato(contrato, ciclo) not in entregues:
                quadro.append((regiao, contrato))
    return quadro


def chave_contrato(contrato: Contrato, ciclo: int) -> str:
    if contrato.nome in UNICOS:
        return contrato.nome
    return f"{ciclo}:{contrato.nome}"


def pertence_regiao(contrato: Contrato, regiao: str) -> bool:
    nomes = {item.nome for item in (*CONTRATOS[regiao], *ROTINAS[regiao])}
    return contrato.nome in nomes
