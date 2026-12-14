from .modelos import cena, final, missao


MARES_DE_NEVOA = missao("A caravana sob a névoa", 9, "posto", {
    "posto": cena(
        "A caravana de sal devia chegar antes do meio-dia. Em seu lugar veio "
        "um bilhete. Os carregadores teriam roubado a carga e fugido para a serra. "
        "A intendente tem até o anoitecer para registrar o roubo.",
        ("Pedir a via do bilhete", "bilhete"),
        ("Ir ao posto da serra", "posto_serra"),
        ("Seguir pela estrada de lama", "lama"),
        ato="Ato I · A acusação",
    ),
    "bilhete": cena(
        "O bilhete manda procurar três carregadores pelo nome. No verso, "
        "uma mancha de tinta cobre parte de um carimbo de pagamento. "
        "A intendente lhe dá uma cópia.",
        ("Mostrar a cópia no posto da serra", "posto_serra"),
        ("Seguir pela estrada de lama", "lama"),
        ("Voltar à intendente", "posto"),
    ),
    "posto_serra": cena(
        "«Vi o guia mudar a rota quando a névoa fechou», diz o sinaleiro. "
        "«Disse que a ponte tinha cedido. Passei por ela esta manhã.» "
        "Ele aponta o caminho da pedreira.",
        ("Seguir as marcas na lama", "lama"),
        ("Ir ao carro tombado", "carro"),
        ("Voltar para pedir uma cópia do bilhete", "bilhete"),
    ),
    "lama": cena(
        "Você encontra um rastro de rodas e outro de sacos arrastados. "
        "Os dois seguem em direções diferentes. Um assovio curto vem da estrada.",
        ("Seguir o assovio até o carro", "carro"),
        ("Seguir os sacos arrastados", "beira"),
        ("Voltar ao posto da serra", "posto_serra"),
    ),
    "carro": cena(
        "O pino da roda foi serrado. Alguém assovia debaixo do carro. "
        "Um saqueador ronda o outro lado, com a mão no cabo da espada.",
        ("Afastar o saqueador do carro", "batedor",
         {"combate": ("Montanha", "Saqueador da serra", 9)}),
        ("Chegar pelo lado cego do carro", "batedor",
         {"prova": ("AGI", 4, 12), "falha": "vigia_alertado"}),
        ("Voltar à estrada de lama", "lama"),
    ),
    "vigia_alertado": cena(
        "O cascalho desliza sob sua bota. O saqueador para diante da roda "
        "e a pessoa debaixo do carro prende o fôlego.",
        ("Enfrentar o saqueador", "batedor",
         {"combate": ("Montanha", "Saqueador da serra", 9)}),
        ("Recuar para a estrada", "lama"),
    ),
    "batedor": cena(
        "O batedor segura um pano contra o braço. «Pensei que fossem voltar "
        "para me levar com os outros.» Ele aponta um abrigo na encosta.",
        ("Enfaixar o ferimento e ouvir o relato", "relato", {"item": "Bandagem"}),
        ("Levá-lo até o abrigo", "abrigo"),
        ("Seguir o rastro até o galpão", "beira"),
    ),
    "abrigo": cena(
        "No abrigo há uma manta seca. Você ajuda o batedor a amarrá-la "
        "sobre o ferimento. Quando consegue falar, ele pede que procure os homens da fila de trás.",
        ("Ouvir o que ele viu", "relato"),
        ("Seguir o rastro até o galpão", "beira"),
    ),
    "relato": cena(
        "Na troca de estrada, o guia entregou botas iguais às dos carregadores "
        "aos homens que o esperavam. Um deles deixou pegadas com o calcanhar quebrado "
        "junto aos sacos arrastados.",
        ("Seguir o rastro", "beira"),
        ("Voltar ao abrigo", "abrigo"),
    ),
    "beira": cena(
        "O rastro termina num galpão. Você ouve alguém chamar pelo pai lá dentro. "
        "Um homem do lado de fora manda que ele fique calado.",
        ("Examinar o saco rasgado", "saco"),
        ("Subir até a entrada coberta", "alpendre"),
        ("Investigar a passarela da encosta", "patrulha"),
        ato="Ato II · A carga marcada",
    ),
    "saco": cena(
        "Por cima do selo da Guilda há uma segunda marca, ainda úmida. "
        "É a mesma que aparece nas tábuas da passarela.",
        ("Subir até a entrada coberta", "alpendre"),
        ("Investigar a passarela", "patrulha"),
        ("Voltar à beira da serra", "beira"),
    ),
    "patrulha": cena(
        "Um saqueador segura um saco vazio na passarela. Quando vê você, "
        "larga o saco e puxa a espada.",
        ("Enfrentar o saqueador", "costura",
         {"combate": ("Montanha", "Saqueador da serra", 10)}),
        ("Recuar até o saco rasgado", "saco"),
    ),
    "costura": cena(
        "No forro do saco, alguém escreveu um lembrete para a balança. "
        "«Ferro entre sal e erva.» O resto da passarela cedeu.",
        ("Contornar até a entrada coberta", "alpendre"),
        ("Voltar ao saco rasgado", "saco"),
    ),
    "alpendre": cena(
        "A porta está presa a uma balança com três pesos. "
        "Uma tabela pende de um prego. O caderno do guia está aberto sobre um banco.",
        ("Ler a tabela da balança", "tabela"),
        ("Examinar o caderno do guia", "comprovante"),
        ("Usar a balança", "balanca"),
        ("Voltar ao saco rasgado", "saco"),
    ),
    "tabela": cena(
        "«Carregue primeiro o sal. Depois, o ferro. Deixe a erva para o fim.» "
        "O último homem a usar a tabela marcou cada linha com carvão.",
        ("Examinar o caderno do guia", "comprovante"),
        ("Usar a balança", "balanca"),
        ("Voltar à entrada coberta", "alpendre"),
    ),
    "comprovante": cena(
        "Uma ordem assinada pelo guia paga a troca das marcas nos sacos e o "
        "transporte pela estrada da pedreira. Foi emitida na véspera do roubo. "
        "Você dobra a folha e a guarda por dentro da roupa.",
        ("Usar a balança", "balanca"),
        ("Voltar à entrada coberta", "alpendre"),
        ("Voltar ao pátio com a ordem", "patio", {"exige": ("patio",)}),
    ),
    "balanca": cena(
        "Os pesos servem de trava para o portão. Se a ordem estiver errada, "
        "o braço da balança vai voltar com força.",
        ("Voltar à entrada coberta", "alpendre"),
        puzzle={
            "comandos": ("Pendurar a erva", "Pendurar o sal", "Pendurar o ferro"),
            "ordem": ("Pendurar o sal", "Pendurar o ferro", "Pendurar a erva"),
            "destino": "galpao",
            "dano": 14,
        },
    ),
    "galpao": cena(
        "A porta sobe. Os carregadores estão trancados no piso alto. "
        "A guarda da escada se vira para o pátio quando o guia manda engatar as carroças. "
        "Diz que vai entregar o sal antes que alguém perceba que é a mesma carga.",
        ("Subir enquanto a guarda olha para o pátio", "soltar"),
        ("Afastar a guarda da escada", "soltar",
         {"combate": ("Montanha", "Guarda da muralha", 10)}),
        ato="Ato III · As duas caravanas",
    ),
    "soltar": cena(
        "O primeiro carregador reconhece os nomes do bilhete. «O meu está aí? "
        "Ele me fez escrever o nome dos outros com uma faca na mesa.» "
        "Soltos, os homens avisam que o mais novo ainda está no pátio.",
        ("Conferir quem ainda está faltando", "lista"),
        ("Procurar o rapaz pela saída de serviço", "servico"),
    ),
    "lista": cena(
        "Falta o rapaz que conferia os sacos, filho do homem que chamou "
        "por ele no galpão. O pai o viu correr para trás da primeira carroça.",
        ("Abrir a porta de serviço", "servico"),
        ("Voltar aos carregadores soltos", "soltar"),
    ),
    "servico": cena(
        "O rapaz está escondido atrás da roda. Quando ouve a voz do pai, "
        "sai com o pino de engate na mão. «Sem isto o carro dele sobe sozinho. "
        "Os outros ficam.»",
        ("Ajudar o rapaz a separar as carroças", "engate"),
        ("Voltar para buscar o pai dele", "soltar"),
    ),
    "engate": cena(
        "O rapaz solta a trava. O guia dá a ordem de partida. "
        "Seu carro avança um palmo, e o restante da fila fica para trás.",
        ("Reunir os carregadores no pátio", "patio"),
    ),
    "patio": cena(
        "O guia precisa de homens para puxar sua carroça na subida. "
        "Do outro lado do pátio, o rapaz pode levar a prova ao sinaleiro. "
        "Os carregadores pedem que você escolha antes que os guardas voltem.",
        ("Enviar a ordem assinada ao sinaleiro", "atrelar",
         {"exige": ("comprovante",)}),
        ("Trocar a passagem do guia pelo cofre e pela retirada dos carregadores",
         "acordo"),
        ("Retirar os carregadores e os carros pela ladeira", "ladeira"),
        ("Voltar para pegar a ordem assinada", "comprovante"),
    ),
    "atrelar": cena(
        "O rapaz chega ao posto com a ordem assinada. O sinaleiro fecha a estrada "
        "da pedreira enquanto os carregadores levam os carros à rota oficial.",
        ("Acompanhar os carregadores até o posto", "ideal"),
    ),
    "acordo": cena(
        "O guia entrega o cofre da viagem. Em troca, você deixa sua carroça "
        "seguir pela estrada alta. Ele leva parte do sal. O pai abraça o rapaz "
        "enquanto os outros empurram as carroças de volta para a ladeira.",
        ("Escoltar os carregadores pela ladeira", "carga_dividida"),
    ),
    "ladeira": cena(
        "Você tira os carregadores da serra com a carga recuperada. "
        "Quando chegam ao posto, o guia já enviou seu relato por outra estrada. "
        "Nele, os homens aparecem como desertores.",
        ("Entregar a carga recuperada", "amargo"),
    ),
    "ideal": final(
        "Final ideal",
        "A Guilda confere o bilhete com a ordem assinada e cancela a acusação. Os carregadores "
        "recebem o pagamento retido. O batedor lhe entrega o colete de reserva, "
        "e a intendente inclui um rolo de Seda lunar na recompensa.",
        155,
        **{"Bandagem": 1, "Colete do Batedor": 1, "Poção de cura": 1, "Seda lunar": 1},
    ),
    "carga_dividida": final(
        "Final de barganha",
        "Todos voltam vivos, mas uma parte do sal desaparece com o guia. "
        "O pai lhe agradece por trazer o rapaz de volta. A Guilda confisca "
        "as moedas do cofre e lhe entrega o Fragmento arcano que estava junto delas.",
        125,
        **{"Bandagem": 1, "Fragmento arcano": 1, "Poção de cura": 2},
    ),
    "amargo": final(
        "Final amargo",
        "O sal chega a Valdorna. Ter a carga de volta adia o julgamento, "
        "mas os carregadores ainda estão marcados como desertores. "
        "Antes de voltar para a serra, o sinaleiro divide com você seus suprimentos.",
        95,
        **{"Bandagem": 2, "Poção de cura": 1, "Pelagem": 2},
    ),
},
    id_="a_caravana_sob_a_nevoa",
)
