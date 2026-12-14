from .modelos import cena, final, missao


CATACUMBAS_DO_ECO = missao(
    "As catacumbas do Eco",
    9,
    "portao_frio",
    {
        "portao_frio": cena(
            "O prior disse que o portão cedeu sozinho. Na pedra, você vê "
            "marcas recentes de alavanca. Pelas frestas vem um cheiro "
            "de ferro queimado.",
            ("Examinar as runas do portão", "runas"),
            (
                "Descer pelo poço com Corda",
                "camara_baixa",
                {"alvo_fixo": 11, "falha": "queda_sombra", "item": "Corda"},
            ),
            ("Forçar a passagem lateral", "galeria_pedra"),
            ato="Ato I · O portão aberto",
        ),
        "queda_sombra": cena(
            "A corda raspa na pedra molhada e você cai numa saliência "
            "do poço. Um rastejador sai debaixo dos degraus quebrados.",
            (
                "Enfrentar o rastejador do poço",
                "camara_baixa",
                {"combate": ("Caverna", "Rastejador dos ecos", 9)},
            ),
            ("Arrastar-se pela fresta até a galeria", "galeria_pedra"),
        ),
        "runas": cena(
            "As inscrições dizem que o portão contém o que vive sob a rocha. "
            "O prior omitiu essa parte. Uma sentinela se ergue junto ao "
            "portão. Mais adiante, você ouve passos pesados na galeria.",
            (
                "Decifrar o mecanismo e abrir a passagem de serviço",
                "camara_baixa",
                {"prova": ("INT", 5, 13), "falha": "galeria_pedra"},
            ),
            (
                "Enfrentar a sentinela do portão",
                "galeria_pedra",
                {"combate": ("Caverna", "Sentinela de pedra", 10)},
            ),
            ("Voltar ao portão", "portao_frio"),
        ),
        "galeria_pedra": cena(
            "Uma segunda sentinela guarda o corredor que leva às catacumbas. "
            "Uma pedra estala sob sua bota, e ela vira a cabeça na sua direção.",
            (
                "Enfrentar a sentinela da galeria",
                "camara_baixa",
                {"combate": ("Caverna", "Sentinela de pedra", 10)},
            ),
            ("Recuar até o portão", "portao_frio"),
        ),
        "camara_baixa": cena(
            "Um fio de luz corre pelos canais abertos na parede. "
            "Do outro lado, martelos batem num ritmo constante.",
            ("Investigar os canais na pedra", "calhas"),
            ("Seguir o som até a forja", "forja"),
            ("Voltar pela galeria de pedra", "galeria_pedra"),
        ),
        "calhas": cena(
            "Os cortes nas paredes são recentes. Alguém abriu novos canais "
            "para levar a luz até a forja. Um guardião vigia a curva, "
            "de costas para uma abertura baixa junto ao chão.",
            (
                "Enfrentar o guardião da curva",
                "forja",
                {"combate": ("Caverna", "Guardião dos ecos", 9)},
            ),
            ("Passar pela abertura enquanto ele olha para a forja", "forja"),
            ("Voltar à câmara baixa", "camara_baixa"),
        ),
        "forja": cena(
            "A luz dos canais entra nos moldes das lâminas. Cada molde "
            "carrega o selo das forjas da Guilda. Sob a bancada, você "
            "encontra uma caixa de entrega vazia e marcas de corrente.",
            ("Ler as marcas de entrega nos moldes", "marca"),
            ("Procurar a caixa que falta na contagem", "caixote"),
            ("Voltar aos canais", "calhas"),
        ),
        "marca": cena(
            "Os moldes foram registrados como remessa para o Santuário. "
            "Numa das etiquetas, alguém anotou o número da caixa levada "
            "para o alojamento.",
            ("Procurar a caixa marcada", "caixote"),
            ("Seguir direto ao alojamento", "catacumba"),
        ),
        "caixote": cena(
            "A caixa contém restos de pão e uma corrente aberta. "
            "No chão, migalhas seguem até a porta do alojamento.",
            ("Seguir as migalhas", "catacumba"),
            ("Voltar à forja", "forja"),
        ),
        "catacumba": cena(
            "Há dois pratos sobre um banco. Um deles ainda está morno. "
            "Atrás das colunas, alguém tenta conter a respiração.",
            ("Chamar pela pessoa escondida", "novico"),
            ("Examinar o corredor atrás das colunas", "rastreador_alojamento"),
            ato="Ato II · O preço do aço",
        ),
        "rastreador_alojamento": cena(
            "Outro rastejador remexe os restos de comida no corredor. "
            "A pessoa escondida ergue a mão, pedindo silêncio.",
            (
                "Afastar o rastejador do alojamento",
                "novico",
                {"combate": ("Caverna", "Rastejador dos ecos", 9)},
            ),
            ("Recuar e chamar a pessoa pelo outro lado", "catacumba"),
        ),
        "novico": cena(
            "Um noviço sai de trás da coluna. «Eu assinei a entrega dos "
            "moldes. Depois vi a ordem do prior. Ele mandou manter a forja "
            "acesa mesmo depois de aparecerem rachaduras nas casas da "
            "encosta. Quando perguntei pelas famílias, me trancaram aqui.»",
            ("Pedir que ele mostre onde a ordem foi guardada", "estante"),
            ("Acompanhar o noviço até o cruzamento", "estante"),
        ),
        "estante": cena(
            "O noviço aponta o arquivo do outro lado do canal. "
            "Uma passagem estreita leva ao ossuário. À direita, "
            "o canal segue na direção do núcleo.",
            ("Examinar o arquivo do prior", "arquivo"),
            ("Investigar o barulho no ossuário", "ossuario"),
            ("Seguir pelo canal", "canal"),
            ("Voltar ao alojamento", "catacumba"),
        ),
        "arquivo": cena(
            "A ordem traz a assinatura do emissário e o selo do prior. "
            "Ela manda desviar a energia do núcleo para os moldes, "
            "mesmo que as galerias sob as casas comecem a ceder.",
            ("Copiar a ordem e o selo do prior", "copia_guardada"),
            ("Seguir pelo canal", "canal"),
            ("Voltar ao cruzamento", "estante"),
        ),
        "copia_guardada": cena(
            "Você copia a ordem e desenha o selo na margem. "
            "O noviço confere os nomes. «Se sairmos daqui, eu digo "
            "à Guilda onde vi o original.»",
            ("Seguir pelo canal com a cópia", "canal"),
            ("Voltar ao cruzamento", "estante"),
        ),
        "ossuario": cena(
            "Entre os ossos empilhados, outro guardião protege uma "
            "mesa de pedra. Sobre ela há uma folha presa sob um peso.",
            (
                "Enfrentar o guardião do ossuário",
                "folha",
                {"combate": ("Caverna", "Guardião dos ecos", 10)},
            ),
            ("Recuar até o cruzamento", "estante"),
        ),
        "folha": cena(
            "A nota explica como interromper o fluxo. Há uma trava "
            "de cobre sob o painel, marcada com três riscos. "
            "Até agora você só tinha visto esse desenho nas portas.",
            ("Guardar a instrução e voltar ao cruzamento", "estante"),
            ("Seguir pelo canal", "canal"),
        ),
        "canal": cena(
            "O vapor sai pelas frestas do piso. Uma sentinela guarda "
            "a passagem principal. O noviço aponta uma borda baixa "
            "que permite passar por trás dela.",
            (
                "Enfrentar a sentinela do canal",
                "placa",
                {"combate": ("Caverna", "Sentinela de pedra", 10)},
            ),
            ("Passar pela borda por trás da sentinela", "placa"),
            ("Voltar ao cruzamento", "estante"),
        ),
        "placa": cena(
            "O ponteiro sobe a cada martelada. O desenho na placa "
            "mostra onde a água vai passar se você abrir a drenagem. "
            "O canal da forja enche primeiro, mas a escada de serviço "
            "fica livre por alguns instantes.",
            ("Combinar a retirada com o noviço", "aviso"),
            ("Ir até a grade de proteção", "grade"),
        ),
        "aviso": cena(
            "«Eu espero na escada de serviço», diz o noviço. "
            "«Tem um sino ali. Minha mãe mora na segunda casa da encosta. "
            "Se ouvir três toques, ela sabe que precisa sair.»",
            ("Ir até a grade de proteção", "grade"),
        ),
        "grade": cena(
            "Pela grade, você vê o emissário romper outro selo. "
            "Um guarda vigia a escada. Há espaço para observar o núcleo "
            "debaixo do patamar, fora da vista dele.",
            ("Observar o núcleo debaixo do patamar", "fluxo"),
            (
                "Afastar o guarda junto à grade",
                "fluxo",
                {"combate": ("Montanha", "Guarda da muralha", 10)},
            ),
        ),
        "fluxo": cena(
            "A cada golpe no selo, a luz aumenta nos moldes. "
            "Acima da câmara, uma viga sai do lugar. Se o último selo "
            "ceder, a forja recebe toda a energia de uma vez. As casas "
            "da encosta estão bem acima das galerias.",
            ("Confrontar o emissário diante do núcleo", "emissario"),
            ato="Ato III · O núcleo",
        ),
        "emissario": cena(
            "«O prior garantiu que cada lâmina valeria ouro.» O emissário "
            "ergue a mão, e vários guardiões saem das aberturas na parede. "
            "O mais próximo avança. Outro fica junto ao painel, e um "
            "terceiro guarda a passagem para a forja.",
            (
                "Enfrentar o primeiro guardião",
                "painel",
                {"combate": ("Montanha", "Guardião do cume", 11)},
            ),
            ("Desviar do primeiro guardião e correr para o painel", "painel"),
        ),
        "painel": cena(
            "A fenda pulsa acima do painel. O guardião que ficou de vigia "
            "se vira para você. Pó de pedra cai do teto a cada batida "
            "do núcleo.",
            (
                "Vedar a fenda com Cristal bruto",
                "isolado",
                {"item": "Cristal bruto"},
            ),
            (
                "Estabilizar o selo do núcleo",
                "isolado",
                {"prova": ("INT", 6, 14), "falha": "confronto"},
            ),
            (
                "Soltar a trava de cobre marcada na nota",
                "isolado",
                {"exige": ("folha",)},
            ),
            (
                "Enfrentar o guardião e fechar o condutor à mão",
                "isolado",
                {"combate": ("Montanha", "Guardião do cume", 11)},
            ),
        ),
        "confronto": cena(
            "A tentativa faz o painel estalar. O guardião que estava de "
            "vigia ocupa a passagem enquanto você tenta alcançar a trava.",
            (
                "Derrotar o guardião e fechar o condutor",
                "isolado",
                {"combate": ("Montanha", "Guardião do cume", 11)},
            ),
        ),
        "isolado": cena(
            "O fluxo recua e o núcleo esfria. O emissário corre para a "
            "forja com o livro. O guardião que estava junto à saída se põe "
            "entre vocês enquanto o teto começa a rachar.",
            ("Acionar a grade da forja por trás do painel", "grade_oficina"),
            (
                "Enfrentar o guardião que cobre a fuga do emissário",
                "grade_oficina",
                {"combate": ("Montanha", "Guardião do cume", 11)},
            ),
        ),
        "grade_oficina": cena(
            "A grade cai. Do outro lado, os passos do emissário se afastam. "
            "Da escada de serviço vêm duas batidas. O noviço achou a saída, "
            "mas uma viga caiu entre ele e a porta.",
            ("Seguir as batidas até a escada", "resgate"),
        ),
        "resgate": cena(
            "O noviço está atrás da viga. Com a cópia da ordem, vocês podem "
            "fechar o desvio, levar o documento à Guilda e preservar a forja "
            "para uma inspeção. Abrir a drenagem libera a escada, mas inunda "
            "as bancadas. Pela passagem rachada, só dá para sair depressa "
            "carregando o noviço.",
            (
                "Fechar o desvio e retirar o noviço com a cópia",
                "preservar",
                {"exige": ("copia_guardada",)},
            ),
            (
                "Abrir a drenagem e retirar o noviço pela escada",
                "drenagem",
            ),
            (
                "Carregar o noviço pela passagem rachada",
                "fuga_sangrenta",
                {"prova": ("AGI", 5, 13), "falha": "morte_aliado"},
            ),
        ),
        "preservar": cena(
            "Com o desvio fechado, o tremor diminui. Vocês erguem a viga "
            "o suficiente para passar. Na escada, o noviço toca o sino "
            "três vezes. Do lado de fora, as famílias começam a deixar "
            "as casas da encosta.",
            ("Entregar a cópia e levar o noviço à Guilda", "ideal"),
        ),
        "drenagem": cena(
            "A água invade a forja. Os moldes somem sob a correnteza, "
            "e o acesso às bancadas desaba. Você e o noviço sobem pela "
            "escada de serviço antes que a água chegue aos degraus.",
            ("Levar o noviço até a superfície", "contencao_dura"),
        ),
        "fuga_sangrenta": cena(
            "Você passa com o noviço apoiado no ombro. Um bloco acerta "
            "a perna dele quando vocês cruzam a porta. Ambos saem vivos, "
            "mas o corredor desaba e deixa a forja inacessível.",
            ("Levar o noviço ferido até a superfície", "contencao_dura"),
        ),
        "morte_aliado": cena(
            "Um pilar desaba quando o noviço tenta firmar o pé. Você o "
            "puxa para fora dos escombros e tenta estancar o sangramento. "
            "Ele morre antes de vocês alcançarem a escada.",
            ("Carregar o noviço até a superfície", "amargo"),
        ),
        "ideal": final(
            "Final ideal",
            "A Guilda ouve o noviço e envia uma equipe à forja. Os moldes "
            "e os canais confirmam a ordem assinada pelo prior. A produção "
            "é suspensa, e as famílias recebem abrigo enquanto as casas "
            "são vistoriadas. Quando o fluxo volta ao repouso, a equipe "
            "retira do selo um Fragmento arcano e o entrega a você. "
            "A Guilda também libera uma das lanças apreendidas na forja.",
            175,
            equipamento_modificado="Lança",
            **{
                "Bandagem": 1,
                "Fragmento arcano": 1,
                "Poção de cura": 1,
                "Seda lunar": 1,
            },
        ),
        "contencao_dura": final(
            "Final de contenção",
            "O noviço sobrevive e a forja para. Com a câmara inacessível, "
            "a Guilda suspende a remessa, mas adia a acusação contra o "
            "prior até conseguir vistoriar o local. O noviço pede para "
            "ficar na cidade, perto da mãe, até poder prestar depoimento.",
            135,
            **{"Bandagem": 1, "Poção de cura": 2, "Seda lunar": 1},
        ),
        "amargo": final(
            "Final amargo",
            "O núcleo foi contido, mas o noviço não volta para casa. "
            "À superfície, a mãe dele espera junto à escada. Enquanto "
            "você conta o que aconteceu, o prior já atribui o desabamento "
            "a uma falha na rocha. O emissário desaparece.",
            110,
            **{"Bandagem": 2, "Poção de cura": 2},
        ),
    },
    id_="as_catacumbas_do_eco",
)
