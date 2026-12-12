"""Histórias da Guilda. Use o título como ID e acrescente _2 para uma continuação.

Uma escolha recebe rótulo, cena de destino e, se necessário, um dicionário
com item, combate, prova ou cenas que precisam ter sido visitadas em exige.
"""

import re
import unicodedata


def id_do_titulo(titulo: str) -> str:
    """Converte o título em um identificador legível para o save."""
    ascii_titulo = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_titulo.lower()).strip("_")


def parte_anterior(identificador: str) -> str | None:
    """Obtém o ID que precisa estar concluído antes desta parte."""
    base, _, parte = identificador.rpartition("_")
    if parte.isascii() and parte.isdecimal() and int(parte) >= 2:
        numero = int(parte) - 1
        return base if numero == 1 else f"{base}_{numero}"
    return None


def cena(texto: str, *escolhas: tuple, ato: str = "", puzzle: dict | None = None) -> dict:
    dados = {"texto": texto, "escolhas": escolhas}
    if ato:
        dados["ato"] = ato
    if puzzle:
        dados["puzzle"] = puzzle
    return dados


def final(rotulo: str, texto: str, xp: int, *,
          equipamento_modificado: str | None = None, **itens: int) -> dict:
    recompensa = {"xp": xp, "itens": itens}
    if equipamento_modificado is not None:
        recompensa["equipamento_modificado"] = equipamento_modificado
    return {"texto": f"{rotulo}\n\n{texto}", "recompensa": recompensa}


def missao(
    titulo: str, nivel: int, inicio: str, cenas: dict, *, parte: int = 1
) -> dict:
    """Declara a história. Uma parte 2 herda o ID do título com o sufixo _2."""
    identificador = id_do_titulo(titulo)
    if parte > 1:
        identificador = f"{identificador}_{parte}"
        titulo = f"{titulo} · Parte {parte}"
    return {"id": identificador, "titulo": titulo, "nivel_minimo": nivel,
            "inicio": inicio, "cenas": cenas}


FAROL_APAGADO = missao("O farol apagado", 8, "cais", {
    "cais": cena(
        ('O farol apagou há duas noites. Um sino vindo da neblina responde a cada barco '
         'que pede entrada.'),
        ('Falar com a prática do porto', 'pratica'),
        ('Descer direto para as estacas do cais', 'estacas'),
        ('Ir direto até a rampa do farol', 'rampa'),
        ato='Ato I · A luz errada',
    ),
    "pratica": cena(
        ('Lia põe uma caneca perto de cada recife desenhado na mesa. «Quem seguir esse '
         'sino vai passar entre as duas piores pedras.»'),
        ('Marcar o canal seguro com Lia', 'mapa'),
        ('Pegar os registros na mesa', 'registro'),
        ('Voltar ao cais', 'cais'),
    ),
    "mapa": cena(
        ('Lia traça uma linha pelo lado de fora do recife. Deixa a carta à mão para quem '
         'for rebocar os barcos.'),
        ('Pedir os registros das travessias', 'registro'),
        ('Ir direto para as estacas com o mapa', 'estacas'),
        ('Voltar ao cais', 'cais'),
    ),
    "registro": cena(
        ('Três capitães anotaram o mesmo sinal. No livro da Guilda, as três tripulações '
         'aparecem como se ainda estivessem em alto-mar.'),
        ('Seguir as marcas de amarração', 'estacas'),
        ('Ir direto à rampa checar a vigia', 'rampa'),
        ('Voltar à mesa de Lia', 'pratica'),
    ),
    "estacas": cena(
        'As cordas têm sal fresco. Uma delas foi cortada por dentro da alça.',
        ('Rastrear a corda arrastada pela maré', 'rampa'),
        ('Subir até a rampa da vigia', 'vigia'),
        ('Voltar ao cais', 'cais'),
    ),
    "rampa": cena(
        ('A rampa baixa termina numa porta empenada. A vigia segura a maçaneta por dentro '
         'para que ela pare de bater.'),
        ('Perguntar à vigia pelo sinal', 'vigia'),
        ('Forçar a passagem pelos fundos', 'lobo'),
        ('Voltar ao cais', 'cais'),
    ),
    "vigia": cena(
        ('«Ouço a campainha, mas o nosso badalo está comigo.» Ela desenrola um pano e '
         'mostra a peça que retirou para consertar.'),
        ('Comparar o badalo ao desenho antigo', 'casa'),
        ('Pedir para ver a tábua de marés', 'mare'),
        ('Descer direto ao depósito', 'deposito'),
    ),
    "casa": cena(
        ('O desenho mostra dois sinais. O outro pertencia a um ancoradouro de manutenção '
         'que devia estar interditado.'),
        ('Consultar a tábua de marés', 'mare'),
        ('Ir direto ao depósito', 'deposito'),
        ('Voltar à vigia', 'vigia'),
    ),
    "mare": cena(
        ('A água vai cobrir os recifes em breve. Os barcos encalhados ainda podem refazer '
         'o caminho se enxergarem o facho.'),
        ('Ir ao depósito do farol', 'deposito'),
        ('Subir logo até a escada quebrada', 'escada'),
    ),
    "deposito": cena(
        ('Alguém esvaziou os barris de óleo. Sob o último aro, há uma trilha de gotas rumo '
         'à escada.'),
        ('Ver onde a escada cedeu', 'escada'),
        ('Entrar direto no conduto lateral', 'conduto'),
        ('Voltar à tábua de marés', 'mare'),
    ),
    "escada": cena(
        'A viga de cima está firme. Um conduto estreito acompanha a parede.',
        ('Subir com uma Corda',
         'oficina',
         {'alvo_fixo': 11, 'falha': 'queda', 'item': 'Corda'}),
        ('Arriscar a viga estreita', 'oficina', {'alvo_fixo': 15, 'falha': 'queda'}),
        ('Atravessar o conduto', 'conduto'),
        ('Investigar os latidos nos fundos', 'lobo'),
    ),
    "queda": cena(
        ('Você escorrega e cai sobre um toldo de manutenção. O pano rasga e o baque acorda '
         'o lobo que dormia perto da escada de serviço.'),
        ('Olhar de onde veio o rosnado', 'lobo'),
    ),
    "lobo": cena(
        ('Um lobo acuado protege a escada de serviço. Atrás dele há uma fita de carga '
         'presa a um prego.'),
        ('Afastar o lobo', 'fita', {'combate': ('Floresta', 'Lobo acuado', 8)}),
        ('Voltar à escada', 'escada'),
        ('Ir direto ao conduto', 'conduto'),
    ),
    "fita": cena(
        ('A fita traz a sigla do ancoradouro interditado. A escada desemboca de volta no '
         'corredor principal.'),
        ('Voltar à escada', 'escada'),
        ('Seguir pelo conduto até a oficina', 'conduto'),
    ),
    "conduto": cena(
        ('Pegadas frescas levam a um tubo solto. Além da curva, um cão de guarda fareja o '
         'chão. O tubo bate na parede ao menor toque.'),
        ('Passar sem tocar no tubo',
         'oficina',
         {'falha': 'alerta_conduto', 'prova': ('DES', 4, 13)}),
        ('Avançar e enfrentar o cão',
         'oficina',
         {'combate': ('Floresta', 'Cão bravo da mata', 8)}),
        ('Voltar ao depósito', 'deposito'),
    ),
    "alerta_conduto": cena(
        'O tubo bate na pedra. O cão se vira e ocupa toda a passagem.',
        ('Enfrentar o cão de guarda',
         'oficina',
         {'combate': ('Floresta', 'Cão bravo da mata', 8)}),
        ('Recuar até a escada', 'escada'),
    ),
    "oficina": cena(
        ('Três válvulas alimentam o facho. Os rótulos da ordem foram raspados. Ainda '
         'restam instruções nas salas laterais.'),
        ('Examinar a placa do fole', 'fole'),
        ('Ler a ordem de serviço', 'oleo'),
        ('Ir à mesa de comando', 'comando'),
        ('Descer de volta para a escada', 'escada'),
        ('Voltar à torre com o facho aceso', 'torre', {'exige': ('torre',)}),
    ),
    "fole": cena(
        'O gravador deixou duas palavras intactas no latão. «Ar primeiro.»',
        ('Voltar à oficina', 'oficina'),
        ('Ir direto à mesa de comando', 'comando'),
        ('Ler a ordem de serviço', 'oleo'),
    ),
    "oleo": cena(
        ('«Só abra o óleo com o fole correndo. Acenda por último.» Abaixo, alguém anotou o '
         'número de registro do barqueiro que levou os barris.'),
        ('Copiar a anotação e voltar', 'oficina'),
        ('Ir direto à mesa de comando', 'comando'),
        ('Examinar a placa do fole', 'fole'),
    ),
    "comando": cena(
        ('Você precisa acionar os três controles em ordem. Um retorno de pressão já '
         'escureceu o punho das válvulas.'),
        ('Voltar à oficina', 'oficina'),
        ato='Ato II · O mecanismo',
        puzzle={'comandos': ('Acender o pavio', 'Abrir o óleo', 'Liberar o ar'),
                'dano': 12,
                'destino': 'torre',
                'ordem': ('Liberar o ar', 'Abrir o óleo', 'Acender o pavio')},
    ),
    "torre": cena(
        ('O óleo sobe pelos tubos. Do alto, você vê um bote levar caixotes de um navio '
         'encalhado enquanto outra luz nasce no cais fechado.'),
        ('Observar de onde vem o sinal', 'sinal'),
        ('Olhar os barcos pedindo passagem', 'janela'),
        ato='Ato III · A falsa entrada',
    ),
    "sinal": cena(
        ('A campainha vem do ancoradouro de manutenção. Os próprios falsos socorristas '
         'guiam os navios até as pedras para saquear as cargas.'),
        ('Cruzar o sinal com o caderno da lanterna', 'caderno'),
        ('Ir direto até a janela da torre', 'janela'),
    ),
    "caderno": cena(
        ('O caderno traz os horários dos carregamentos. Só as ordens de serviço ligam um '
         'deles a um registro oficial do porto.'),
        ('Ver se os barcos conseguem voltar', 'janela'),
        ('Voltar a observar o ancoradouro', 'sinal'),
    ),
    "janela": cena(
        ('Uma tripulação iça um pano branco. Se Lia souber para onde apontar os holofotes, '
         'pode cercar a enseada e rebocar os barcos.'),
        ('Sinalizar o ancoradouro e entregar a anotação', 'resgate', {'exige': ('oleo',)}),
        ('Reacender o facho e orientar os barcos', 'rebocar'),
        ('Voltar à oficina para buscar a anotação', 'oficina'),
    ),
    "resgate": cena(
        ('Lia cruza sua anotação com o registro do porto e fecha a saída do ancoradouro. O '
         'primeiro navio já contorna as pedras.'),
        ('Conferir a chegada dos três barcos', 'ideal'),
    ),
    "rebocar": cena(
        ('O facho orienta a retirada. Enquanto os barcos se afastam das pedras, os '
         'saqueadores lançam os primeiros papéis ao fogo e empurram o bote para a névoa.'),
        ('Acompanhar o último barco até o cais', 'amargo'),
        ('Tentar interceptar o bote antes da neblina',
         'emboscada_bote',
         {'falha': 'amargo', 'prova': ('AGI', 5, 13)}),
    ),
    "emboscada_bote": cena(
        ('Você alcança o bote junto à rampa e puxa um caixote para o cais. Os saqueadores '
         'cortam a amarra e somem na neblina.'),
        ('Levar o caixote recuperado para a Guilda', 'saque_recuperado'),
    ),
    "ideal": final(
        'Final ideal',
        ('O porto recupera as cargas. Lia lhe entrega um rolo de Seda lunar de um caixote '
         'que a Guilda devolveu ao dono.'),
        130,
        **{'Seda lunar': 1},
    ),
    "saque_recuperado": final(
        'Final de risco',
        ('Os saqueadores escapam, mas você salva parte da carga. No fundo do caixote há um '
         'Fragmento arcano.'),
        115,
        **{'Fragmento arcano': 1, 'Poção de cura': 1},
    ),
    "amargo": final(
        'Final amargo',
        ('As tripulações estão a salvo. O livro do porto continua registrando os barcos '
         'como ausentes, e ninguém sabe quem o adulterou.'),
        80,
        **{'Poção de cura': 1},
    ),
})

"""============================================================================="""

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
})

"""============================================================================="""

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
})

"""============================================================================="""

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
)


MISSOES_ESPECIAIS = (FAROL_APAGADO, CRIPTA_ANTIGA, MARES_DE_NEVOA, CATACUMBAS_DO_ECO)

IDS_ANTIGOS = {
    "farol_apagado": FAROL_APAGADO["id"],
    "cripta_antiga": CRIPTA_ANTIGA["id"],
    "mares_de_nevoa": MARES_DE_NEVOA["id"],
    "catacumbas_do_eco": CATACUMBAS_DO_ECO["id"],
}
