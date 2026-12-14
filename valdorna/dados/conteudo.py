"""Catálogo unificado das regiões e contratos."""
from valdorna.dados.modelos_conteudo import Contrato, Evento, Situacao
from valdorna.dados.regioes import regiao_caverna
from valdorna.dados.regioes import regiao_floresta
from valdorna.dados.regioes import regiao_montanha

REGIOES = {
    "Floresta": regiao_floresta,
    "Montanha": regiao_montanha,
    "Caverna": regiao_caverna,
}
SITUACOES = {nome: dados.SITUACOES for nome, dados in REGIOES.items()}

CONTRATOS_INICIAIS = {
    "Floresta": Contrato(
        "Encontrar o coletor", 1, 18, 0,
        Evento("O coletor está ferido na margem e pede uma bandagem.",
               ("Erva simples",), item="Bandagem", objetivo=True),
        "Seda lunar",
    ),
    "Montanha": Contrato(
        "Recuperar o estandarte", 2, 24, 0,
        Evento("O estandarte está preso entre as pedras do posto.",
               ("Minério",), "FOR", objetivo=True),
    ),
    "Caverna": Contrato(
        "Mapear a galeria", 2, 24, 0,
        Evento("Você encontra a bifurcação que falta no mapa.",
               ("Cristal bruto",), "INT", objetivo=True),
    ),
}


CONTRATOS = {
    "Floresta": (
        CONTRATOS_INICIAIS["Floresta"],
        Contrato(
            "Investigar o acampamento", 2, 22, 1,
            Evento("O diário da caravana ainda está sobre uma caixa.",
                   ("Erva simples",), "INT", objetivo=True),
        ),
    ),
    "Montanha": (
        CONTRATOS_INICIAIS["Montanha"],
        Contrato(
            "Sinalizar o desfiladeiro", 3, 26, 1,
            Evento("Do alto da trilha, você pode marcar a passagem segura.",
                   ("Minério",), "AGI", objetivo=True),
        ),
    ),
    "Caverna": (
        CONTRATOS_INICIAIS["Caverna"],
        Contrato(
            "Rastrear o guardião dos ecos", 3, 26, 1,
            Evento("O rastreador desaparecido deixou um sinal. A criatura ainda ronda.",
                   ("Cristal bruto",), inimigo="Rastejador dos ecos", objetivo=True),
        ),
    ),
}


ACOES_ATRIBUTO = {
    "FOR": "Abrir caminho pela força",
    "AGI": "Passar depressa e com equilíbrio",
    "VIT": "Atravessar o trecho mais exigente",
    "INT": "Estudar os sinais e procurar uma solução",
    "DES": "Avançar com movimentos precisos",
    "SOR": "Arriscar a passagem mais promissora",
}

# Eventos de travessia e investigação usados no meio da rota longa.
EXTENSOES = {
    "Floresta": (
        (
            Evento("A cheia arrancou as tábuas. Agora só as longarinas ligam as margens.",
                   ("Erva simples",), "AGI", dificuldade=1),
            Evento("Silvas cobrem a estrada. Uma vala antiga contorna a raiz exposta.",
                   ("Fibra",), "DES"),
        ),
        (
            Evento("Um caçador deixou marcas sob a casca. Interprete a trilha de retorno.",
                   ("Erva simples",), "INT"),
            Evento("Você pisa perto de uma toca. A fera da mata corta a retirada.",
                   ("Pelagem",), inimigo="Fera da mata"),
        ),
    ),
    "Montanha": (
        (
            Evento("A neve cobriu os marcos. Uma corrente prende a passagem ao paredão.",
                   ("Minério",), "FOR", dificuldade=1),
            Evento("Há rocha solta acima de um estreito caminho de mulas.",
                   ("Minério",), "AGI"),
        ),
        (
            Evento("Uma patrulha guarda a travessia alta.", ("Minério",),
                   inimigo="Guarda da muralha"),
            Evento("Os sinos no desfiladeiro revelam em qual direção vem o vento.",
                   ("Minério",), "INT"),
        ),
    ),
    "Caverna": (
        (
            Evento("A água chegou às vigas do túnel. Há uma passagem junto ao teto.",
                   ("Cristal bruto",), "VIT", dificuldade=1),
            Evento("Um mecanismo de retenção mantém os blocos suspensos.",
                   ("Cristal bruto",), "DES"),
        ),
        (
            Evento("Um rastejador emerge de uma boca lateral.", ("Cristal bruto",),
                   inimigo="Rastejador"),
            Evento("Runas fora de ordem indicam qual passagem é falsa.",
                   ("Cristal bruto",), "INT"),
        ),
    ),
}


def missao(nome, nivel, ouro, situacao, texto, saque, atributo, *, faixa=0, musica=""):
    return Contrato(
        nome, nivel, ouro, situacao,
        Evento(texto, (saque,), atributo, objetivo=True),
        faixa=faixa, musica=musica,
    )


MISSOES_NOVAS = {
    "Floresta": (
        missao("Ecos do lar", 3, 26, 0,
               "Uma carta molhada espera sob a pedra que marca o antigo lar.",
               "Erva simples", "DES", musica="echoes"),
        missao("O viveiro de amieiros", 4, 25, 0,
               "A Guilda precisa localizar o viveiro que a cheia isolou.",
               "Erva simples", "INT"),
    ),
    "Montanha": (
        missao("O caminho dos bravos", 5, 28, 1,
               "Você encontra a caixa de partituras sob o marco dos primeiros guias.",
               "Minério", "VIT", musica="brave"),
        missao("Cordões ao vento", 6, 25, 0,
               "Recupere o cordão vermelho com as marcas das pontes seguras.",
               "Minério", "AGI"),
    ),
    "Caverna": (
        missao("Onde a água canta", 5, 25, 1,
               "Anote o ritmo da água no ponto mais estreito da galeria.",
               "Cristal bruto", "INT"),
    ),
}

CONTRATOS_ALTOS = {
    "Floresta": (
        missao("As estacas da cheia", 12, 38, 0,
               "Confira quais estacas ainda resistem à subida do riacho.",
               "Erva simples", "DES", faixa=1),
        missao("O livro do mateiro", 18, 44, 2,
               "Uma bolsa de pele guarda o livro de rotas de um mateiro.",
               "Pelagem", "INT", faixa=1),
    ),
    "Montanha": (
        missao("Os marcos do degelo", 13, 40, 1,
               "Inspecione a fila de marcos partidos pelo degelo do cume.",
               "Minério", "AGI", faixa=1),
        missao("A carga do posto alto", 21, 48, 0,
               "Recupere a lista de carga deixada sob o guincho do posto alto.",
               "Minério", "FOR", faixa=1),
    ),
    "Caverna": (
        missao("Mapa das águas fundas", 14, 42, 0,
               "Trace o curso da água até a inscrição que a Guilda não conhece.",
               "Cristal bruto", "INT", faixa=1),
        missao("A chave dos ecos", 23, 50, 1,
               "Localize a chave de pedra entre três reentrâncias idênticas.",
               "Cristal bruto", "DES", faixa=1),
    ),
}
