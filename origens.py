ETAPAS = [
    (
        "NASCIMENTO", "Em que circunstâncias você nasceu?",
        [
            ("Em uma família pobre", {"FOR": 1, "DES": 1}),
            ("Em uma família rica", {"SOR": 1, "INT": 1}),
            ("Em uma família escravizada",
             {"AGI": 1, "SOR": -1, "VIT": 1}),
        ],
    ),
    (
        "INFÂNCIA", "Como você passou a maior parte da sua infância?",
        [
            ("Estudando e treinando",
             {"INT": 1, "VIT": -1, "DES": 1}),
            ("Fazendo trabalhos domésticos",
             {"FOR": 1, "VIT": 1, "INT": -1}),
            ("Vivendo de pequenos furtos", {"AGI": 2, "SOR": -1}),
        ],
    ),
    (
        "JUVENTUDE", "Como você ganhou a vida na juventude?",
        [
            ("Trabalhando em uma guilda",
             {"SOR": 1, "DES": 1, "FOR": 1, "INT": 1}),
            ("Trabalhando no campo",
             {"FOR": 1, "DES": 1, "VIT": 2}),
            ("Trabalhando como mercenário", {"FOR": 2, "AGI": 2}),
        ],
    ),
]
