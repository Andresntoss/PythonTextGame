"""Valores de progressão, combate e economia."""

LIMITES_FAIXAS = ((1, 10), (11, 30), (31, 60), (61, 99), (100, None))
FAIXAS = tuple(f"{piso}–{teto}" if teto is not None else f"{piso}+" for piso, teto in LIMITES_FAIXAS)
CHANCE_SAQUE = 0.40
CHANCE_FORRAGEIO = 0.90
MAX_FORRAGEIO = 3
ESCALA_DANO = 10
VIDA_BASE = 100
VIDA_POR_VIT = 20
CAPACIDADE_MOCHILA_INICIAL = 4
CAPACIDADE_BOLSA = 8
CAPACIDADE_MOCHILA_REFORCADA = 12
CAPACIDADES_MOCHILA = (CAPACIDADE_MOCHILA_INICIAL, CAPACIDADE_BOLSA, CAPACIDADE_MOCHILA_REFORCADA)
ESCALA_VIDA = ESCALA_DANO  # Alias para simulações existentes.
ESTAMINA_MAXIMA = 100
RECUPERACAO_ESTAMINA = 25
FURIA_MAXIMA = 100
FURIA_POR_GOLPE = 25
CHANCE_DERRUBAR = 0.10
DEFESA_PERCENTUAL = 75
DANO_TROPECO = 10
DANO_ABERTURA = 20
BOLSA_PRECO = 18
REFORCADA_PRECO = 72
RECEITA_BOLSA = {"Fibra": 7}
RECEITA_MOCHILA = {
    "Seda lunar": 4, "Minério": 3, "Pelagem": 5, "Cristal bruto": 2,
}
DESCANSOS_MENSAIS = 4
PRECO_MANTIMENTOS = 15
PRECO_BARDO = 1
APOSTA_CORVO = 5
CURA_BANDAGEM = 45
CURA_POCAO = 65
RECUPERACAO_POCAO_MANA = 10
PRECO_POCAO_CURA = 26
D20_NEUTRO = 11
D20_MARGEM_PERCENTUAL = 3
D20_FALHA_PERCENTUAL = 75
LIMITE_BANDAGENS = 3
RECUPERACAO_MORTE_PERCENTUAL = 50

# Nome: (custo de estamina, dano base antes da escala, recupera estamina).
ACOES_COMBATE = {
    "Ataque fraco": (10, 1, True),
    "Ataque forte": (30, 3, False),
    "Defender": (35, 0, True),
    "Investida": (50, 5, False),
    "Recobrar o fôlego": (0, 0, True),
    "Golpe especial": (0, 7, False),
}
ACOES_BASICAS = ("Ataque fraco", "Ataque forte", "Defender", "Investida")

VANTAGENS = {
    "Cortante": {"Pano": 120, "Couro": 100, "Placa": 80},
    "Perfurante": {"Pano": 80, "Couro": 120, "Placa": 100},
    "Contundente": {"Pano": 100, "Couro": 80, "Placa": 120},
}
MULTIPLICADORES_XP = {"comum": 100, "evento": 140, "final": 300}


def xp_proximo(nivel: int) -> int:
    """Custo do nível atual ao seguinte."""
    base = 25 * nivel * (nivel + 1)
    return base * 22 // 10 if nivel >= 61 else base


def xp_encontro(nivel_alvo: int, nivel_jogador: int, tipo: str) -> int:
    diferenca = nivel_alvo - nivel_jogador
    if diferenca > 0:
        multiplicador = min(250, 100 + 15 * diferenca)
    else:
        multiplicador = max(15, 100 + 10 * diferenca)
    base = 25 * nivel_alvo
    if nivel_alvo >= 61:
        base = base * 16 // 10
    ganho = base * multiplicador * MULTIPLICADORES_XP[tipo]
    return max(5, (ganho + 5000) // 10000)


def perda_xp(nivel: int) -> int:
    """Aplica a taxa à largura do patamar anterior."""
    taxa = min(500, 250 + 5 * (nivel - 1))
    return (xp_proximo(max(1, nivel - 1)) * taxa + 500) // 1000

CHANCE_MATERIAL_RARO = 0.20
PERCENTUAL_FALHA_EVENTO = 11
PERCENTUAL_DESVIO_MINIMO = 4
PERCENTUAL_DESVIO_MAXIMO = 9
CHANCE_BANDAGEM_POR_MIL = 50
CHANCES_REFINO = (100, 100, 100, 90, 75, 50, 35, 30, 25, 15)
UNIDADES_REFINO = 5
DANO_POR_REFINO = 2
MULTIPLICADOR_CHANCE_FRAGMENTO = 1.5

VAGAS_CARAVANA = 5
CHANCE_CARAVANA_RARO = 20
CHANCE_CARAVANA_EQUIPAMENTO = 30
MULTIPLICADOR_PRECO_CARAVANA = 3
PERCENTUAL_PRECO_INCOMUM = 80

MELHORIAS_BAU = {
    0: (2, 30, {}),
    2: (4, 45, {"Fibra": 5, "Pelagem": 2}),
    4: (6, 60, {"Fibra": 7, "Minério": 3, "Cristal bruto": 1}),
}
CAPACIDADES_BAU = (0, *(melhoria[0] for melhoria in MELHORIAS_BAU.values()))

FORCA_GRADE = 4
AGILIDADE_ABERTURA = 4
XP_CONTRATO_POR_NIVEL = 45


def dano_provacao(vida_maxima: int, percentual: int) -> int:
    """Converte o perigo da travessia em PV, arredondando ao inteiro mais próximo."""
    return max(1, (vida_maxima * percentual + 50) // 100)


def dificuldade_evento(nivel: int) -> int:
    return 3 + (nivel - 1) // 3


def parametros_adversario(nivel: int, final: bool) -> tuple[int, int]:
    """Vida e força da criatura da expedição."""
    return 2 * (35 + 7 * nivel + (15 if final else 0)), (nivel - 1) // 2

MANA_BASE = 5
PRECO_POCAO_MANA = 21
LIMITE_POCOES_MANA = 3
MANA_POR_DESCANSO = 5
PERCENTUAL_MANA_DESCANSO = 50
ESTAMINA_PROLOGO = 50
DANO_CRITICO_PERCENTUAL = 150
# Chances em décimos de ponto percentual.
CRITICO_POR_SOR = 16
TETO_CRITICO = 250
ESQUIVA_POR_AGI = 9
TETO_ESQUIVA = 500
DUPLICACAO_POR_SOR = 20
TETO_DUPLICACAO = 500


def estamina_maxima(destreza: int) -> int:
    return ESTAMINA_MAXIMA + 3 * destreza // 2


def chance_critico(sorte: int, bonus_pp: int = 0, multiplicador: int = 1) -> int:
    """Retorna a chance em décimos de ponto percentual."""
    return min(TETO_CRITICO * multiplicador, sorte * CRITICO_POR_SOR * multiplicador + 10 * bonus_pp)


def chance_esquiva(agilidade: int, bonus_pp: int = 0) -> int:
    return min(TETO_ESQUIVA, agilidade * ESQUIVA_POR_AGI + 10 * bonus_pp)


def chance_duplicar(sorte: int) -> int:
    return min(TETO_DUPLICACAO, sorte * DUPLICACAO_POR_SOR)


def minimo_prova(nivel: int, dificuldade: int = 0) -> int:
    base = dificuldade_evento(nivel) if nivel <= 10 else 6 + (nivel - 11) // 6
    return max(1, base + dificuldade)


def alvo_prova(
    atributo: int, minimo: int, alvo_base: int = 11, *,
    alvo_abaixo: int | None = None,
) -> int | None:
    if atributo < minimo:
        return alvo_abaixo if atributo == minimo - 1 else None
    return max(5, alvo_base - 2 * (atributo - minimo))


def chance_prova(alvo: int | None) -> int:
    return (21 - alvo) * 5 if alvo is not None else 0
