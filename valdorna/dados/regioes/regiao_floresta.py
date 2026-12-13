"""Situações e adversários desta região."""

from valdorna.dados.modelos_conteudo import Evento, Situacao

SITUACOES = (
    Situacao(
        "A cheia do riacho",
        (
            Evento("O riacho engoliu a trilha. Um tronco escuro, ainda coberto de musgo, faz as vezes de ponte.",
                   ("Erva simples",), "AGI"),
            Evento("A margem baixa ainda oferece passagem.",
                   ("Fibra",), "DES"),
            Evento("A água turva encobre raízes que servem de apoio.",
                   ("Erva simples",), "FOR"),
        ),
        (
            Evento("Uma bolsa ficou presa nas raízes.",
                   ("Erva simples",), "DES"),
            Evento("Uma corda aparece enrolada num galho.",
                   ("Erva simples",), item="Corda"),
            Evento("Um galho baixo se estende sobre a correnteza.",
                   ("Fibra",), "AGI"),
        ),
        (
            Evento("A água fechou o caminho de volta. Um lobo encharcado guarda o único barranco seco.",
                   ("Pelagem",), inimigo="Lobo acuado"),
            Evento("A correnteza empurra um baú contra a comporta. A trilha continua atrás dela.",
                   ("Erva simples",), "FOR"),
            Evento("Pedras lisas formam um passo curto sob a névoa da água.",
                   ("Erva simples",), "SOR"),
        ),
    ),
    Situacao(
        "O acampamento abandonado",
        (
            Evento("Uma coluna de fumaça sobe atrás das árvores.",
                   ("Erva simples",), "INT"),
            Evento("Pegadas de carroça entram na mata.",
                   ("Fibra",), "SOR"),
            Evento("Restos de cerca quebrada marcam a borda da clareira.",
                   ("Fibra",), "FOR"),
        ),
        (
            Evento("O diário da caravana está úmido. Na última página, alguém marcou um depósito com carvão.",
                   ("Erva simples",), "INT"),
            Evento("Um animal ronda as provisões deixadas para trás.",
                   ("Pelagem",), inimigo="Javali"),
            Evento("Uma lona rasgada esconde uma caixa de ferramentas.",
                   ("Erva simples",), "DES"),
        ),
        (
            Evento("Uma grade bloqueia a saída do depósito.",
                   ("Erva simples",), "FOR"),
            Evento("Um predador ocupa a clareira.",
                   ("Pelagem",), inimigo="Lince da clareira"),
            Evento("Um emaranhado de cipós toma conta da trilha de saída.",
                   ("Fibra",), "AGI"),
        ),
    ),
    Situacao(
        "O rastro na mata",
        (
            Evento("Pegadas profundas cortam a trilha.",
                   ("Erva simples",), "INT"),
            Evento("Uma árvore subida revela uma trilha lateral.",
                   ("Fibra",), "AGI"),
            Evento("A névoa baixa entre os troncos esconde o rumo exato.",
                   ("Erva simples",), "SOR"),
        ),
        (
            Evento("Um arbusto de folhas prateadas cresce na encosta.",
                   ("Erva simples",), "DES"),
            Evento("Um javali protege o caminho do vale.",
                   ("Pelagem",), inimigo="Javali do vale"),
            Evento("Uma encosta íngreme exige fôlego firme na subida.",
                   ("Fibra",), "VIT"),
        ),
        (
            Evento("Você precisa cruzar o território sem chamar atenção.",
                   ("Erva simples",), "AGI"),
            Evento("Uma fera vigia a saída.",
                   ("Pelagem",), inimigo="Fera da mata"),
            Evento("Um tronco oco forma uma passagem estreita no fim do trecho.",
                   ("Erva simples",), "DES"),
        ),
    ),
    Situacao(
        "A porteira do mateiro",
        (
            Evento("Uma trilha estreita contorna uma cerca de estacas tortas.",
                   ("Fibra",), "AGI"),
            Evento("Marcas de machado indicam onde a mata foi aberta.",
                   ("Erva simples",), "INT"),
            Evento("O mato alto esconde um desnível próximo à cerca.",
                   ("Fibra",), "SOR"),
        ),
        (
            Evento("Uma ave de rapina observa de um galho alto sobre a picada.",
                   ("Pelagem",), inimigo="Falcão das copas"),
            Evento("Um feixe de fibras secas ficou preso na cerca.",
                   ("Fibra",), "DES"),
            Evento("Um tronco caído atravessa o caminho de forma pesada.",
                   ("Erva simples",), "FOR"),
        ),
        (
            Evento(
                texto=(
                    "O mateiro deixou três placas penduradas na porteira. "
                    "A instrução riscada na madeira diz: 'Escolha o que o viajante deixa "
                    "para trás sem precisar tirar nada da mochila.'"
                ),
                saque=("Erva simples", "Fibra"),
                atributo="DES",
                enigma=("Pegadas", "Corda", "Moedas"),
                solucao="Pegadas",
            ),
            Evento("Um cão selvagem fareja a porteira fechada.",
                   ("Pelagem",), inimigo="Cão bravo da mata"),
            Evento("A tranca da porteira exige firmeza para ceder.",
                   ("Fibra",), "VIT"),
        ),
    ),
    Situacao(
        "O armário dos enxames",
        (
            Evento("Um zumbido constante ecoa entre as árvores mais altas.",
                   ("Erva simples",), "INT",
                   uso_tocha="Usar a fumaça da tocha para afastar o enxame"),
            Evento("O chão coberto de flores caídas torna o passo escorregadio.",
                   ("Fibra",), "AGI"),
            Evento("Um cheiro doce e forte paira sobre a clareira.",
                   ("Erva simples",), "SOR"),
        ),
        (
            Evento("Um enxame furioso defende um ninho pendurado no tronco.",
                   ("Pelagem",), inimigo="Vespa gigante"),
            Evento("Uma caixa de coleta está presa por um pino fino.",
                   ("Fibra", "Tocha"), "DES"),
            Evento("O calor abafado sob a copa pesa a cada passo.",
                   ("Erva simples",), "VIT"),
        ),
        (
            Evento(
                texto=(
                    "Um armário de coleta está fechado por três travas talhadas. "
                    "O dono deixou um bilhete: 'Nas flores, recolhem para mim. "
                    "Em casas de seis lados, guardam-me para o inverno.'"
                ),
                saque=("Erva simples",),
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
        "O marco sob as folhas",
        (
            Evento("Camadas espessas de folhas mortas cobrem o chão da mata.",
                   ("Fibra",), "INT"),
            Evento("Um trecho lamacento exige equilíbrio entre raízes.",
                   ("Erva simples",), "AGI"),
            Evento("Uma fresta entre troncos mostra um clarão distante.",
                   ("Fibra",), "SOR"),
        ),
        (
            Evento("Uma criatura rasteja por baixo das folhas acumuladas.",
                   ("Pelagem",), inimigo="Víbora da mata"),
            Evento("Um entalhe discreto aponta para a próxima marca.",
                   ("Erva simples",), "DES"),
            Evento("O solo fofo afunda sob o peso de quem passa.",
                   ("Fibra",), "VIT"),
        ),
        (
            Evento(
                texto=(
                    "Três setas de madeira apontam para passagens diferentes. "
                    "Debaixo de folhas úmidas, você encontra a pista do guia: "
                    "'Procure a parte da árvore que bebe sem ter boca e que vive longe do sol.'"
                ),
                saque=("Fibra", "Erva simples"),
                atributo="INT",
                enigma=("Folha", "Raiz", "Galho"),
                solucao="Raiz",
            ),
            Evento("Um guardião de casca espessa se ergue junto ao marco.",
                   ("Pelagem",), inimigo="Ente jovem"),
            Evento("Um galho retorcido tranca a passagem estreita adiante.",
                   ("Erva simples",), "FOR"),
        ),
    ),
    Situacao(
        "A clareira das sombras",
        (
            Evento("A copa fechada deixa a clareira em penumbra quase total.",
                   ("Erva simples",), "SOR"),
            Evento("Apenas estreitas faixas de luz tocam o solo da clareira.",
                   ("Fibra",), "AGI"),
            Evento("Padrões estranhos riscam a casca das árvores ao redor.",
                   ("Erva simples",), "INT"),
        ),
        (
            Evento("Uma silhueta silenciosa se move entre as árvores da borda.",
                   ("Pelagem",), inimigo="Pantera das sombras"),
            Evento("Um laço antigo ficou armado junto a uma moita.",
                   ("Fibra",), "DES"),
            Evento("O ar frio da sombra exige resistência para atravessar.",
                   ("Erva simples",), "VIT"),
        ),
        (
            Evento("Uma criatura de olhos brilhantes espreita a saída da clareira.",
                   ("Pelagem",), inimigo="Lobo sombrio"),
            Evento("Uma pedra caída bloqueia o estreito entre as árvores.",
                   ("Fibra",), "FOR"),
            Evento("Apenas um caminho firme segue além das sombras.",
                   ("Erva simples",), "AGI"),
        ),
    ),
)

PERFIS = {
    'Lobo acuado': ('Cortante', 'Couro'),
    'Javali': ('Perfurante', 'Couro'),
    'Lince da clareira': ('Cortante', 'Couro'),
    'Javali do vale': ('Perfurante', 'Couro'),
    'Fera da mata': ('Cortante', 'Couro'),
    'Falcão das copas': ('Cortante', 'Pano'),
    'Cão bravo da mata': ('Perfurante', 'Couro'),
    'Vespa gigante': ('Perfurante', 'Pano'),
    'Urso do mel': ('Contundente', 'Couro'),
    'Víbora da mata': ('Perfurante', 'Pano'),
    'Ente jovem': ('Contundente', 'Placa'),
    'Pantera das sombras': ('Cortante', 'Couro'),
    'Lobo sombrio': ('Cortante', 'Couro'),
}