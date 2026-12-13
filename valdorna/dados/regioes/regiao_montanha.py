"""Situações e adversários desta região."""

from valdorna.dados.modelos_conteudo import Evento, Situacao

SITUACOES = (
    Situacao(
        "O posto de pedra",
        (
            Evento("A trilha antiga atravessa uma encosta solta.",
                   ("Minério",), "AGI"),
            Evento("Uma ponte perdeu parte do piso.",
                   ("Fibra",), "DES"),
            Evento("A ventania na encosta exige firmeza para seguir sem recuar.",
                   ("Minério",), "VIT"),
        ),
        (
            Evento("O pátio está vazio, mas sulcos recentes na poeira denunciam uma patrulha.",
                   ("Minério",), "INT"),
            Evento("Um carneiro defende o posto.",
                   ("Pelagem",), inimigo="Carneiro selvagem"),
            Evento("Um guarda de placas patrulha a muralha do posto.",
                   ("Minério",), inimigo="Guarda da muralha"),
        ),
        (
            Evento("Um contrapeso emperrado tranca o portão.",
                   ("Minério",), "FOR"),
            Evento("Um saqueador espera no portão.",
                   ("Minério",), inimigo="Saqueador da serra"),
            Evento("Uma brecha entre pedras soltas convida a arriscar o rumo.",
                   ("Minério",), "SOR"),
        ),
    ),
    Situacao(
        "O desfiladeiro",
        (
            Evento("A neblina cobre o desfiladeiro. O vento devolve o som de seus passos por dois caminhos.",
                   ("Minério",), "SOR"),
            Evento("Marcas na pedra indicam um atalho.",
                   ("Minério",), "INT"),
            Evento("Uma cornija úmida estreita a passagem sobre o abismo.",
                   ("Fibra",), "AGI"),
        ),
        (
            Evento("Uma jazida aflora perto do precipício.",
                   ("Minério",), "DES"),
            Evento("Uma fera vigia uma passagem estreita.",
                   ("Pelagem",), inimigo="Lince da serra"),
            Evento("Um bloco de rocha bloqueia a meia encosta.",
                   ("Minério",), "FOR"),
        ),
        (
            Evento("A última subida atravessa pedras instáveis.",
                   ("Minério",), "VIT"),
            Evento("O guardião do cume fecha a passagem. O vento faz ranger as placas de sua couraça.",
                   ("Minério",), inimigo="Guardião do cume"),
            Evento("Um salto curto entre lajes suspensas corta o caminho até o topo.",
                   ("Minério",), "AGI"),
        ),
    ),
    Situacao(
        "A trilha abandonada",
        (
            Evento("Uma trilha estreita contorna uma cerca de estacas tortas.",
                   ("Fibra",), "AGI"),
            Evento("Marcas de machado indicam onde a mata foi aberta.",
                   ("Minério",), "INT"),
            Evento("O vento frio na encosta exige resistência na subida.",
                   ("Fibra",), "VIT"),
        ),
        (
            Evento("Uma ave de rapina observa de um galho alto sobre a picada.",
                   ("Pelagem",), inimigo="Falcão das copas"),
            Evento("Um feixe de fibras secas ficou preso na cerca.",
                   ("Fibra",), "DES"),
            Evento("Um tronco caído atravessa o caminho de forma pesada.",
                   ("Minério",), "FOR"),
        ),
        (
            Evento(
                texto=(
                    "O mateiro deixou três placas penduradas na porteira. "
                    "A instrução riscada na madeira diz: 'Escolha o que o viajante deixa "
                    "para trás sem precisar tirar nada da mochila.'"
                ),
                saque=("Pedra lisa", "Fibra"),
                atributo="DES",
                enigma=("Pegadas", "Corda", "Moedas"),
                solucao="Pegadas",
            ),
            Evento("Um cão selvagem fareja a porteira fechada.",
                   ("Pelagem",), inimigo="Cão bravo da mata"),
            Evento("Uma passagem lateral pede sorte para não acordar o cascalho solto.",
                   ("Fibra",), "SOR"),
        ),
    ),
    Situacao(
        "Zumbidos Mortais",
        (
            Evento("Um zumbido constante ecoa entre as árvores mais altas.",
                   ("Minério",), "INT"),
            Evento("O chão coberto de flores caídas torna o passo escorregadio.",
                   ("Fibra",), "AGI"),
            Evento("Um cheiro doce e forte paira sobre a clareira.",
                   ("Minério",), "SOR"),
        ),
        (
            Evento("Um enxame furioso defende um ninho pendurado no tronco.",
                   ("Pelagem",), inimigo="Vespa gigante"),
            Evento("Uma caixa de coleta está presa por um pino fino.",
                   ("Fibra",), "DES"),
            Evento("O ar rarefeito da encosta cobra fôlego a cada passada.",
                   ("Minério",), "VIT"),
        ),
        (
            Evento(
                texto=(
                    "Um armário de coleta está fechado por três travas talhadas. "
                    "O dono deixou um bilhete: 'Nas flores, recolhem para mim. "
                    "Em casas de seis lados, guardam-me para o inverno.'"
                ),
                saque=("Cogumelo raro",),
                atributo="INT",
                enigma=("Orvalho", "Resina", "Mel"),
                solucao="Mel",
            ),
            Evento("Uma fera atraída pelo doce bloqueia o caminho adiante.",
                   ("Pelagem",), inimigo="Urso do mel"),
            Evento("Uma tábua inchada trava a saída lateral.",
                   ("Fibra",), "FOR"),
        ),
    ),
    Situacao(
        "Arbustos nas Montanhas",
        (
            Evento("Camadas espessas de folhas mortas cobrem o chão da mata.",
                   ("Fibra",), "INT"),
            Evento("Um trecho lamacento exige equilíbrio entre raízes.",
                   ("Minério",), "AGI"),
            Evento("Uma fresta entre troncos mostra um clarão distante.",
                   ("Fibra",), "SOR"),
        ),
        (
            Evento("Uma criatura rasteja por baixo das folhas acumuladas.",
                   ("Pelagem",), inimigo="Víbora da mata"),
            Evento("Um entalhe discreto aponta para a próxima marca.",
                   ("Fibra",), "DES"),
            Evento("A subida íngreme exige resistência firme até o marco.",
                   ("Minério",), "VIT"),
        ),
        (
            Evento(
                texto=(
                    "Três setas de madeira apontam para passagens diferentes. "
                    "Debaixo de folhas úmidas, você encontra a pista do guia: "
                    "'Procure a parte da árvore que bebe sem ter boca e que vive longe do sol.'"
                ),
                saque=("Fibra", "Pedra lisa"),
                atributo="INT",
                enigma=("Folha", "Raiz", "Galho"),
                solucao="Raiz",
            ),
            Evento("Um guardião de casca espessa se ergue junto ao marco.",
                   ("Pelagem",), inimigo="Ente jovem"),
            Evento("Um galho retorcido tranca a passagem estreita adiante.",
                   ("Minério",), "FOR"),
        ),
    ),
    Situacao(
        "O mirante das pedras",
        (
            Evento("Lajes inclinadas formam degraus naturais rumo ao mirante.",
                   ("Minério",), "AGI"),
            Evento("O vento sopra em rajadas secas sobre a crista rochosa.",
                   ("Fibra",), "VIT"),
            Evento("Marcas antigas indicam onde a rocha foi talhada à mão.",
                   ("Minério",), "INT"),
        ),
        (
            Evento("Uma criatura de carapaça escura emerge de uma fenda alta.",
                   ("Pelagem",), inimigo="Escorpião das cinzas"),
            Evento("Um encaixe de roldana oxidada exige ajuste cuidadoso.",
                   ("Fibra",), "DES"),
            Evento("Um bloco deslocado trava a passagem do mirante.",
                   ("Minério",), "FOR"),
        ),
        (
            Evento("Um colosso coberto de areia petrificada guarda a saída do mirante.",
                   ("Minério",), inimigo="Colosso de areia"),
            Evento("Uma fenda estreita entre rochas sugere um desvio arriscado.",
                   ("Fibra",), "SOR"),
            Evento("Uma saliência estreita contorna o paredão até a próxima trilha.",
                   ("Minério",), "AGI"),
        ),
    ),
)

PERFIS = {
    'Carneiro selvagem': ('Contundente', 'Couro'),
    'Guarda da muralha': ('Perfurante', 'Placa'),
    'Saqueador da serra': ('Cortante', 'Placa'),
    'Lince da serra': ('Cortante', 'Couro'),
    'Guardião do cume': ('Contundente', 'Placa'),
    'Falcão das copas': ('Cortante', 'Pano'),
    'Cão bravo da mata': ('Perfurante', 'Couro'),
    'Vespa gigante': ('Perfurante', 'Pano'),
    'Urso do mel': ('Contundente', 'Couro'),
    'Víbora da mata': ('Perfurante', 'Pano'),
    'Ente jovem': ('Contundente', 'Placa'),
    'Escorpião das cinzas': ('Perfurante', 'Couro'),
    'Colosso de areia': ('Contundente', 'Placa'),
}