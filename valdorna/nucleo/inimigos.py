"""Fichas de adversários para o mesmo sistema de combate do jogador."""

from valdorna.dados.itens import separar_refino
from valdorna.dados.modificadores import separar_modificadores
from valdorna.nucleo.personagem import Combatente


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
    from valdorna.regras.balanceamento import parametros_adversario
    from valdorna.dados.conteudo import REGIOES

    vida, forca = parametros_adversario(nivel, final)
    inimigo = criar_inimigo(nome, nivel, vida, forca)
    ataque, protecao = REGIOES[regiao].PERFIS[nome]
    inimigo.tipo_ataque_natural = ataque
    inimigo.protecao_natural = protecao
    return inimigo


RETRATOS = {
    "Aranha das fendas": 22,
    "Autômato de fuligem": 26,
    "Besouro blindado": 11,
    "Cão bravo da mata": 6,
    "Carneiro selvagem": 11,
    "Colosso de areia": 26,
    "Ente jovem": 25,
    "Escorpião das cinzas": 38,
    "Falcão das copas": 28,
    "Fera da mata": 6,
    "Guarda da muralha": 14,
    "Guardião do cume": 26,
    "Guardião dos ecos": 10,
    "Javali": 30,
    "Javali do vale": 30,
    "Lince da clareira": 6,
    "Lince da serra": 6,
    "Lobo acuado": 6,
    "Lobo sombrio": 6,
    "Morcego das pedras": 40,
    "Pantera das sombras": 6,
    "Rastejador": 25,
    "Rastejador dos ecos": 25,
    "Salamandra pálida": 24,
    "Sanguessuga gigante": 25,
    "Saqueador da serra": 15,
    "Sentinela de pedra": 26,
    "Urso do mel": 21,
    "Vespa gigante": 7,
    "Víbora da mata": 39,
    "Vigia": 14,
    "Segundo guarda": 14,
    "Sentinela do entreposto": 14,
    "Capitão do entreposto": 36,
    "Chefe dos bandidos": 1,
    "Sentinela do acampamento": 14,
    "Guarda da tenda": 14,
    "Comandante da guarda": 36,
    "Guardião da Centelha": 34,
    "Guardião do Véu": 34,
    "Guardião do Veneno": 34,
    "Gárgula": 29,
}

ESTILOS = {
    "Lobo acuado": "Garras", "Lobo sombrio": "Garras", "Lince da clareira": "Garras",
    "Lince da serra": "Garras", "Fera da mata": "Garras", "Pantera das sombras": "Garras",
    "Urso do mel": "Garras",
    "Javali": "Presas", "Javali do vale": "Presas", "Cão bravo da mata": "Presas",
    "Aranha das fendas": "Presas", "Víbora da mata": "Presas",
    "Rastejador": "Presas", "Rastejador dos ecos": "Presas",
    "Salamandra pálida": "Presas", "Sanguessuga gigante": "Presas",
    "Vespa gigante": "Ferrão", "Escorpião das cinzas": "Ferrão",
    "Sentinela de pedra": "Construto", "Autômato de fuligem": "Construto",
    "Colosso de areia": "Construto", "Guardião do cume": "Construto",
    "Guardião dos ecos": "Construto", "Ente jovem": "Construto",
    "Carneiro selvagem": "Cabeçada", "Besouro blindado": "Cabeçada",
    "Falcão das copas": "Voo", "Morcego das pedras": "Voo",
    "Guarda da muralha": "Lança", "Saqueador da serra": "Espada simples",
}

SINAIS = {
    "Ataque fraco": "prepara um golpe rápido",
    "Ataque forte": "recolhe o braço para um golpe pesado",
    "Investida": "baixa o corpo e prepara uma investida",
    "Defender": "se fecha em guarda",
    "Recobrar o fôlego": "para para recuperar o fôlego",
    "Levantar": "tenta se levantar",
}

SINAIS_POR_ESTILO = {
    "Garras": {
        "Ataque fraco": "ergue uma pata para desferir um golpe curto",
        "Ataque forte": "expõe as garras e se arma para golpear",
    },
    "Presas": {
        "Ataque fraco": "abre a mandíbula para uma mordida rápida",
        "Ataque forte": "recua a cabeça antes de cravar as presas",
    },
    "Lança": {
        "Ataque fraco": "estica a lança para uma estocada curta",
        "Ataque forte": "firma a haste com as duas mãos e mira uma estocada profunda",
        "Investida": "abaixa a ponta da lança e se prepara para avançar",
    },
    "Maça": {
        "Ataque fraco": "puxa a maça para um golpe de lado",
        "Ataque forte": "ergue a maça acima da cabeça",
        "Investida": "inclina o ombro e avança com a maça junto ao corpo",
    },
    "Espada simples": {
        "Ataque fraco": "vira o pulso para um corte curto",
        "Ataque forte": "leva a espada para trás do ombro",
        "Investida": "aponta a lâmina para a frente e firma o pé",
    },
    "Machado": {
        "Ataque fraco": "vira o machado para um golpe de lado",
        "Ataque forte": "agarra o cabo com as duas mãos e ergue o machado",
        "Investida": "abaixa o machado e toma impulso",
    },
    "Tocha": {
        "Ataque fraco": "projeta a tocha num movimento curto",
        "Ataque forte": "leva a tocha para trás e espalha fagulhas",
        "Investida": "estende a tocha à frente e toma impulso",
    },
    "Ferrão": {
        "Ataque fraco": "vira o ferrão na sua direção",
        "Ataque forte": "arqueia o corpo e mantém o ferrão suspenso",
        "Investida": "alinha o ferrão e se prepara para disparar em linha reta",
    },
    "Construto": {
        "Ataque fraco": "gira o tronco para um golpe curto",
        "Ataque forte": "ergue os braços pesados para golpear de cima",
        "Investida": "inclina o corpo e dá um passo pesado à frente",
        "Recobrar o fôlego": "fica imóvel por um instante para recompor a postura",
    },
    "Cabeçada": {
        "Ataque fraco": "pende a cabeça para um golpe lateral",
        "Ataque forte": "recolhe a cabeça e firma o corpo",
        "Investida": "baixa a cabeça e toma impulso",
    },
    "Voo": {
        "Ataque fraco": "inclina as asas para uma passagem rasante",
        "Ataque forte": "ganha altura e se arma para mergulhar",
        "Investida": "fecha as asas e aponta o corpo na sua direção",
    },
}


def descrever_intencao(inimigo: Combatente, acao: str) -> str:
    """Usa o mesmo sinal para inimigos que atacam da mesma maneira."""
    estilo = separar_modificadores(separar_refino(inimigo.arma)[0])[0] if inimigo.arma else ESTILOS.get(inimigo.nome, "")
    sinal = SINAIS_POR_ESTILO.get(estilo, {}).get(acao, SINAIS[acao])
    return f"{inimigo.nome} {sinal}."
