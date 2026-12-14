from .modelos import cena, final, missao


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
},
    id_="o_farol_apagado",
)
