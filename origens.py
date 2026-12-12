ETAPAS = [
    (
        "NASCIMENTO", "Cada história tem um início. Suas escolhas no nascimento, na infância "
        "e na juventude vão definir suas habilidades e seus atributos na vida "
        "adulta. Talvez você cresça forte ou inteligente, rápido ou perspicaz.\n\n"
        "Então me conte, em que circunstâncias você nasceu?",
        [
            ("Em uma família pobre", {"FOR": 1, "DES": 1, "INT": -1, "VIT": 1}),
            ("Em uma família rica", {"FOR": -2, "SOR": 1, "INT": 3}),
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

ETAPAS[0][2].extend([
    ("Em uma família de artesãos", {"DES": 2}),
    ("Em uma família itinerante", {"AGI": 1, "SOR": 1}),
])
ETAPAS[1][2].extend([
    ("Aprendendo numa oficina", {"DES": 1, "FOR": 1}),
    ("Guiando viajantes pelas trilhas", {"AGI": 1, "VIT": 1}),
])
ETAPAS[2][2].extend([
    ("Como aprendiz de boticário", {"INT": 2, "DES": 1, "SOR": 1}),
    ("Como batedor de caravanas", {"AGI": 2, "DES": 1, "VIT": 1}),
])

ESTROFES = (
    (
        "O pão era contado sobre a mesa.\n"
        "As mãos da casa, sempre ocupadas.\n"
        "Ainda assim havia lugar no banco\n"
        "para quem voltasse da estrada.",
        "Talheres de prata pesavam pouco.\n"
        "O nome da casa pesava mais.\n"
        "Por trás da porta do salão,\n"
        "você aprendeu a ouvir os silêncios.",
        "Sua mãe guardava seu nome em voz baixa.\n"
        "A chave do portão não era dela.\n"
        "Quando lhe contava histórias de estrada,\n"
        "você dormia imaginando uma aberta.",
        "Você dormia perto da bancada.\n"
        "O pó de madeira grudava no lençol.\n"
        "Pela manhã, formas saíam dos restos,\n"
        "e suas mãos pediam para aprender.",
        "Antes de ter idade para andar,\n"
        "você já dormia em carroças.\n"
        "Sua mãe marcava a distância em canções,\n"
        "seu pai reconhecia a chuva pelo cheiro.",
    ),
    (
        "Você desenhava letras na poeira.\n"
        "À tarde, repetia o golpe no quintal.\n"
        "Quando a chuva levava as primeiras,\n"
        "o corpo ainda lembrava o segundo.",
        "A água pesava na volta do poço.\n"
        "A lenha cortava o braço por dentro.\n"
        "No fim da tarde, a casa acendia,\n"
        "e bastava o calor por um momento.",
        "No mercado, aprendeu os intervalos,\n"
        "o olho que vira, a mão que hesita.\n"
        "Um dia, correu sem levar nada.\n"
        "Até o susto tinha utilidade.",
        "A primeira agulha entortou no couro.\n"
        "A segunda furou seu polegar.\n"
        "No inverno, alguém trouxe uma bota rasgada.\n"
        "Dessa vez, foi você quem soube consertar.",
        "Você dava nome às pedras da trilha.\n"
        "Uma servia de assento, outra de seta.\n"
        "Quando um viajante perdeu o rumo,\n"
        "foi seguindo seus nomes que voltou.",
    ),
    (
        "Você levou recados a portas fechadas.\n"
        "Pesou encomendas, afiou ferramentas.\n"
        "Na Guilda, cada favor tinha memória,\n"
        "e você aprendeu a lembrar dos seus.",
        "A geada roubava parte da colheita.\n"
        "O sol devolvia pouco a pouco.\n"
        "Você cavava mesmo com as mãos frias,\n"
        "pois o chão não esperava ninguém.",
        "Seu contrato cabia no fundo da bota.\n"
        "A estrada cobrava mais do que o papel.\n"
        "Você aprendeu a reconhecer uma luta\n"
        "pelo jeito que as aves se calavam.",
        "Na botica, você media gotas à luz baixa.\n"
        "Uma raiz amarga servia de remédio.\n"
        "Outra, parecida, servia de aviso.\n"
        "Você aprendeu a diferença pelo cheiro.",
        "Você ia à frente, onde a estrada sumia.\n"
        "Terra mexida, brasa fria, um ramo partido.\n"
        "Quando voltava para mudar o caminho,\n"
        "ninguém perguntava duas vezes.",
    ),
)
