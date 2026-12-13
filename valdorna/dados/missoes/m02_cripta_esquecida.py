from .modelos import cena, final, missao


CRIPTA_ANTIGA = missao("A cripta esquecida", 8, "entrada", {
    "entrada": cena(
        "Três toques vêm debaixo do chão. Depois do último, alguém chama por Tomás. "
        "A irmã dele aperta contra o peito a autorização do enterro.",
        ("Ouvir a irmã de Tomás", "familia_entrada"),
        ("Falar com o coveiro na grade", "grade"),
        ("Ir às lápides do corredor", "lapide"),
        ato="Ato I · O nome riscado",
    ),
    "familia_entrada": cena(
        "«Enterrei meu irmão aqui há seis dias. Ontem vieram cobrar uma dívida "
        "de um tal de Duarte. Disseram que era o nome de verdade dele.» "
        "Na autorização, alguém riscou o nome de Tomás depois que ela assinou.",
        ("Mostrar a autorização ao coveiro", "grade"),
        ("Examinar a lápide de Tomás", "lapide"),
        ("Voltar à entrada", "entrada"),
    ),
    "grade": cena(
        "O coveiro abre a grade e pega uma lamparina. «Se ouvir o sino de perto, "
        "fique junto da parede. O canal sob a capela encheu com a chuva.»",
        ("Perguntar quem trocou a lápide", "coveiro"),
        ("Examinar a lápide de Tomás", "lapide"),
        ("Voltar à entrada", "entrada"),
    ),
    "coveiro": cena(
        "«Trouxeram a pedra pronta, com um selo do cartório. Mandei pôr por cima "
        "da antiga. Foi tudo o que consegui fazer sem perder o emprego.» Ele lhe "
        "mostra o selo e aponta outras pedras claras no fundo do corredor.",
        ("Comparar o recibo com a lápide", "lapide"),
        ("Seguir as pedras novas até o salão", "nave"),
        ("Voltar à grade", "grade"),
    ),
    "lapide": cena(
        "A data do enterro continua a mesma. Onde devia estar o nome de Tomás, "
        "a pedra nova traz o de Duarte e um número pintado em vermelho.",
        ("Olhar sob a borda da pedra nova", "inscricao"),
        ("Seguir pelo corredor até o salão", "nave"),
        ("Voltar para falar com o coveiro", "coveiro"),
    ),
    "inscricao": cena(
        "O nome de Tomás ainda está gravado por baixo. Na sepultura ao lado, "
        "você lê o de um aprendiz que desapareceu há três anos. "
        "Uma mulher na entrada segura uma carta endereçada a ele.",
        ("Seguir a fileira de pedras trocadas", "nave"),
        ("Voltar à lápide de Tomás", "lapide"),
    ),
    "nave": cena(
        "O chão afundou antes da capela. Um banco de pedra serve de apoio para "
        "uma corda. Pela beirada, você vê arranhões recentes perto de uma abertura.",
        ("Descer com uma Corda", "capela",
         {"alvo_fixo": 11, "falha": "queda_cripta", "item": "Corda"}),
        ("Arriscar a beirada estreita", "capela",
         {"alvo_fixo": 15, "falha": "queda_cripta"}),
        ("Investigar os arranhões na abertura", "fresta"),
        ("Voltar às inscrições do corredor", "inscricao"),
    ),
    "queda_cripta": cena(
        "A pedra se solta e você cai sobre bancos quebrados. "
        "Uma criatura sai da abertura e bloqueia a passagem de serviço.",
        ("Enfrentar a criatura", "papel",
         {"combate": ("Caverna", "Rastejador dos ecos", 8)}),
        ("Recuar pelo monte de bancos", "nave"),
    ),
    "fresta": cena(
        "O Rastejador dos ecos revira um túmulo aberto. Atrás dele, "
        "uma escada de serviço sobe até a capela.",
        ("Afastar o rastejador da escada", "papel",
         {"combate": ("Caverna", "Rastejador dos ecos", 8)}),
        ("Voltar ao salão", "nave"),
    ),
    "papel": cena(
        "No degrau de baixo há uma folha encerada. Ao lado de cada número, "
        "aparecem dois selos iguais aos do recibo. O número pintado "
        "na sepultura de Tomás é o último da lista.",
        ("Subir pela escada de serviço", "capela"),
        ("Voltar ao salão", "nave"),
    ),
    "capela": cena(
        "Atrás da porta do arquivo, uma mulher bate três vezes. «A tranca "
        "prendeu do meu lado. Procure as velas perto do altar!»",
        ("Examinar a tranca junto ao altar", "campanario"),
        ("Ir à mesa onde preparavam as velas", "pedestal"),
        ato="Ato II · A porta fechada",
    ),
    "campanario": cena(
        "Uma haste liga a tranca a três suportes de metal. Há cera ressecada "
        "sobre os encaixes e marcas de queimadura onde o metal se fecha.",
        ("Examinar a mesa de preparação", "pedestal"),
        ("Voltar à capela", "capela"),
    ),
    "pedestal": cena(
        "A mesa fica entre duas salas. Numa delas, as famílias esperavam "
        "pelo enterro. Na outra, quem cuidava da capela guardava os papéis.",
        ("Ler o livro na sala das famílias", "vigilia"),
        ("Examinar a sala dos papéis", "sacristia"),
        ("Ir ao salão das velas", "velas"),
        ("Voltar ao altar", "campanario"),
    ),
    "vigilia": cena(
        "O livro diz que quem chega primeiro acende a vela da Espera "
        "e fica ao lado do morto até que a família entre.",
        ("Procurar o resto do rito na sala dos papéis", "sacristia"),
        ("Ir ao salão das velas", "velas"),
        ("Voltar à mesa", "pedestal"),
    ),
    "sacristia": cena(
        "Um pano bordado mostra duas velas depois da primeira. Luto e, por último, "
        "Despedida. Sob o pano há uma lista com os números dos túmulos e os nomes "
        "de quem realmente foi enterrado. Você dobra a lista e a guarda no casaco.",
        ("Ir ao salão das velas", "velas"),
        ("Voltar à mesa", "pedestal"),
        ("Voltar ao arquivo já aberto", "arquivo", {"exige": ("arquivo",)}),
    ),
    "velas": cena(
        "Cada vela aquece um encaixe da tranca. A ordem do enterro abre a porta. "
        "Ao lado dos suportes, uma placa avisa que a pressão volta se a ordem estiver errada.",
        ("Voltar à mesa de preparação", "pedestal"),
        puzzle={
            "comandos": ("Acender Despedida", "Acender Espera", "Acender Luto"),
            "ordem": ("Acender Espera", "Acender Luto", "Acender Despedida"),
            "destino": "arquivo",
            "dano": 12,
        },
    ),
    "arquivo": cena(
        "A porta abre e a mulher põe a mão na corda do sino. «Era eu. Chamei "
        "o nome dele três vezes e fui trancada antes de conseguir subir.» "
        "Atrás dela, a água já corre sob as prateleiras.",
        ("Ouvir quem a trancou", "zeladora"),
        ("Ajudá-la a alcançar o livro de cobranças", "livro"),
        ato="Ato III · A conta dos mortos",
    ),
    "zeladora": cena(
        "«O escrivão vinha depois do enterro e trocava as pedras. Uma família "
        "recebia a cobrança da dívida de um estranho. Se não pagasse, ele levava "
        "ferramentas, carroças, o que encontrasse. Quando viu que eu tinha guardado "
        "os nomes, trancou a porta e levou a chave.»",
        ("Ver o que ficou no livro de cobranças", "livro"),
        ("Voltar à porta do arquivo", "arquivo"),
    ),
    "livro": cena(
        "Na linha de Duarte estão o número do túmulo de Tomás, o endereço "
        "da irmã e a ordem de levar a carroça dela ao amanhecer. "
        "A água já alcança a prateleira de baixo.",
        ("Examinar a saída e a comporta", "comporta"),
        ("Perguntar à zeladora sobre as cobranças", "zeladora"),
    ),
    "comporta": cena(
        "A corrente pressiona a grade de saída. Abrir o desvio baixa a água "
        "junto à grade, mas a correnteza passa pela estante. "
        "Com a lista dos túmulos, vocês podem separar as folhas certas a tempo.",
        ("Cruzar os nomes e retirar as folhas carimbadas", "retirada",
         {"exige": ("sacristia",)}),
        ("Tentar puxar o livro pela parte seca da capa", "resgate_livro",
         {"prova": ("DES", 5, 13), "falha": "inundacao"}),
        ("Abrir o desvio e tirar a zeladora daqui", "inundacao"),
        ("Voltar à sala dos papéis pela porta aberta", "sacristia"),
    ),
    "retirada": cena(
        "A zeladora chama os números e você arranca do livro as páginas "
        "correspondentes. Com a lista e as folhas dentro do casaco, "
        "vocês abrem o desvio e alcançam a escada.",
        ("Subir com a zeladora", "escadaria"),
    ),
    "escadaria": cena(
        "O coveiro desce uma corda para ajudar. A irmã de Tomás pergunta, "
        "lá de cima, se vocês encontraram o nome dele.",
        ("Entregar a lista e mostrar a cobrança forjada", "familias"),
    ),
    "familias": cena(
        "A irmã reconhece o número da sepultura. Ao lado dela, a mãe do aprendiz "
        "senta no último degrau e pede tempo para ler o nome do filho.",
        ("Acompanhar as famílias à Guilda", "ideal"),
    ),
    "resgate_livro": cena(
        "Você apoia o braço na estante e arrasta o livro pela capa. "
        "As primeiras páginas se rasgam, mas as ordens de cobrança "
        "saem inteiras. A zeladora abre o desvio enquanto você protege o livro.",
        ("Sair pela grade com as ordens carimbadas", "registro_salvo"),
    ),
    "inundacao": cena(
        "O desvio abre. O livro escapa da estante, e a água leva as folhas "
        "pelo canal. A zeladora ainda está do outro lado da sala.",
        ("Ajudar a zeladora a alcançar a grade", "saida_inundada"),
    ),
    "saida_inundada": cena(
        "No último degrau, a zeladora repete os nomes de que se lembra. "
        "Diante da irmã de Tomás, promete contar à Guilda o que viu.",
        ("Voltar à entrada com a zeladora", "amargo"),
    ),
    "ideal": final(
        "Final ideal",
        "A Guilda suspende as cobranças e as famílias recuperam os nomes de "
        "seus mortos. Antes de fechar a capela, a zeladora lhe entrega um "
        "Fragmento arcano que guardava para trocar por uma passagem para fora da cidade.",
        140,
        **{"Bandagem": 1, "Fragmento arcano": 1, "Poção de cura": 1},
    ),
    "registro_salvo": final(
        "Final de registro",
        "As ordens carimbadas bastam para suspender as cobranças. "
        "A irmã de Tomás fica com a carroça. As folhas arrancadas pela água "
        "deixam outras famílias sem resposta. A Guilda lhe entrega Seda lunar "
        "pelas ordens recuperadas.",
        115,
        **{"Bandagem": 1, "Poção de cura": 1, "Seda lunar": 1},
    ),
    "amargo": final(
        "Final amargo",
        "A zeladora sai viva. Sem os documentos, a Guilda só consegue adiar "
        "a cobrança da carroça. Enquanto a irmã de Tomás espera uma decisão, "
        "o coveiro lhe entrega o que resta dos suprimentos da capela.",
        85,
        **{"Bandagem": 2, "Poção de cura": 1},
    ),
},
    id_="a_cripta_esquecida",
)
