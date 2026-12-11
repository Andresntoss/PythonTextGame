"""Fichas de adversários para o mesmo sistema de combate do jogador."""

from personagem import Combatente


def criar_inimigo(
    nome: str, nivel: int, vida: int, forca: int,
    arma: str | None = None, armadura: str | None = None
) -> Combatente:
    inimigo = Combatente(
        nome, nivel, vida, vida, arma=arma, armadura=armadura
    )
    inimigo.atributos["FOR"] = forca
    inimigo.estamina = inimigo.estamina_maxima
    return inimigo


def adversario_regional(
    regiao: str, nome: str, nivel: int, final: bool
) -> Combatente:
    """Cria um adversário com vida e perfil próprios do encontro."""
    from balanceamento import parametros_adversario
    from conteudo import REGIOES

    vida, forca = parametros_adversario(nivel, final)
    inimigo = criar_inimigo(nome, nivel, vida, forca)
    ataque, protecao = REGIOES[regiao].PERFIS[nome]
    inimigo.tipo_ataque_natural = ataque
    inimigo.protecao_natural = protecao
    return inimigo


RETRATOS = {
    "Lobo acuado": 6, "Lobo sombrio": 6, "Javali": 30, "Javali do vale": 30,
    "Sentinela de pedra": 26, "Urso do mel": 21, "Vespa gigante": 4,
    "Besouro blindado": 11, "Morcego das pedras": 40, "Aranha das fendas": 22,
    "Gárgula": 29, "Vigia": 14, "Segundo guarda": 14, "Sentinela do entreposto": 14,
    "Capitão do entreposto": 36, "Guardião da Centelha": 34,
    "Guardião do Véu": 34, "Guardião do Veneno": 34,
}

ESTILOS = {
    "Lobo acuado": "Garras", "Lobo sombrio": "Garras", "Lince da clareira": "Garras",
    "Lince da serra": "Garras", "Fera da mata": "Garras", "Pantera das sombras": "Garras",
    "Javali": "Presas", "Javali do vale": "Presas", "Cão bravo da mata": "Presas",
}

SINAIS = {
    "Ataque fraco": "prepara um golpe rápido",
    "Ataque forte": "recolhe o braço para um golpe pesado",
    "Investida": "baixa o corpo e prepara uma investida",
    "Defender": "se fecha em guarda",
    "Recobrar o fôlego": "para para recuperar o fôlego",
    "Levantar": "tenta se levantar",
}

SINAIS_FERAS = {
    "Garras": {
        "Ataque fraco": "ergue uma pata para um bote curto",
        "Ataque forte": "expõe as garras e se arma para golpear",
    },
    "Presas": {
        "Ataque fraco": "vira o focinho para um golpe curto",
        "Ataque forte": "inclina a cabeça para golpear com as presas",
    },
}


def descrever_intencao(inimigo: Combatente, acao: str) -> str:
    """Usa o mesmo sinal para inimigos que atacam da mesma maneira."""
    estilo = ESTILOS.get(inimigo.nome, "")
    sinal = SINAIS_FERAS.get(estilo, {}).get(acao, SINAIS[acao])
    return f"{inimigo.nome} {sinal}."
