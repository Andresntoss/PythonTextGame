"""Catálogo unificado das regiões e contratos."""
from modelos_conteudo import Contrato, Evento, Situacao
import regiao_caverna
import regiao_floresta
import regiao_montanha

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
               ("Erva rara",), item="Bandagem", objetivo=True),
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
                   ("Erva rara",), "INT", objetivo=True),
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
