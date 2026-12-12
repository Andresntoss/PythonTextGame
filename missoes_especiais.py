"""Coleção de histórias da Guilda. Para escrever outra, copie FAROL_APAGADO.

Cada cena tem texto e escolhas. Uma escolha simples é (rótulo, destino).
Escolhas com uma regra extra têm um terceiro valor, como nos exemplos abaixo.
A cena com recompensa encerra a missão ao confirmar no terminal.
"""

FAROL_APAGADO = {
    "id": "farol_apagado",
    "titulo": "O farol apagado",
    "nivel_minimo": 8,
    "inicio": "cais",
    "cenas": {
        "cais": {
            "texto": "Há duas noites que a luz do farol não aparece no cais. "
                     "Os barcos esperam o amanhecer para entrar.",
            "escolhas": [
                ("Conversar com a vigia", "vigia"),
                ("Subir até o farol", "farol"),
            ],
        },
        "vigia": {
            "texto": "«A escada cedeu com a chuva», diz a vigia. "
                     "«Há uma porta nos fundos, mas um lobo se abrigou ali.»",
            "escolhas": [
                ("Seguir pela entrada dos fundos", "fundos"),
                ("Voltar ao cais", "cais"),
            ],
        },
        "farol": {
            "texto": "A escada está quebrada. Pela janela, você vê a lanterna intacta.",
            "escolhas": [
                ("Passar pela viga", "desfecho", {"prova": ("AGI", 4, 11), "falha": "fundos"}),
                ("Subir com uma Corda", "desfecho", {"item": "Corda"}),
                ("Voltar ao cais", "cais"),
            ],
        },
        "fundos": {
            "texto": "O lobo rosna junto à porta. A maré alta cortou a retirada dele.",
            "escolhas": [
                ("Enfrentar o lobo", "desfecho", {"combate": ("Floresta", "Lobo acuado", 8)}),
                ("Voltar ao cais", "cais"),
            ],
        },
        "desfecho": {
            "texto": "Você reacende a lanterna. No cais, alguém toca o sino em resposta.",
            "recompensa": {"ouro": 12, "xp": 80},
        },
    },
}
CRIPTA_ANTIGA = {
    "id": "cripta_antiga",
    "titulo": "A cripta esquecida",
    "nivel_minimo": 8,
    "inicio": "entrada",
    "cenas": {
        "entrada": {
            "texto": (
                "O ar frio sobe pelas lajes rachadas da cripta. "
                "Lá embaixo, um som metálico ecoa de tempos em tempos."
            ),
            "escolhas": [
                ("Falar com o coveiro", "coveiro"),
                ("Descer pela nave central", "nave"),
            ],
        },
        "coveiro": {
            "texto": (
                "«Os degraus desabaram faz dias», murmura o coveiro, sem tirar "
                "os olhos do chão. «Há uma fresta lateral, mas algo "
                "esqueletizado se esconde lá dentro.»"
            ),
            "escolhas": [
                ("Entrar pela fresta lateral", "fresta"),
                ("Voltar à entrada", "entrada"),
            ],
        },
        "nave": {
            "texto": (
                "A escadaria ruiu no escuro. Pela fresta da parede, você "
                "avista o relicário intocado."
            ),
            "escolhas": [
                (
                    "Cruzar pela cornija",
                    "desfecho",
                    {"prova": ("AGI", 4, 11), "falha": "fresta"},
                ),
                ("Descer com uma Corda", "desfecho", {"item": "Corda"}),
                ("Voltar à entrada", "entrada"),
            ],
        },
        "fresta": {
            "texto": (
                "Uma criatura seca estala as juntas perto da passagem. O "
                "desmoronamento bloqueou a saída dela."
            ),
            "escolhas": [
                (
                    "Enfrentar a criatura",
                    "desfecho",
                    {"combate": ("Caverna", "Rastejador dos ecos", 8)},
                ),
                ("Voltar à entrada", "entrada"),
            ],
        },
        "desfecho": {
            "texto": (
                "Você sela o relicário com a chama sagrada. Ao longe, um sino "
                "fúnebre responde no silêncio."
            ),
            "recompensa": {"ouro": 12, "xp": 80},
        },
    },
}
MISSOES_ESPECIAIS = (FAROL_APAGADO, CRIPTA_ANTIGA)
