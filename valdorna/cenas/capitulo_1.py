from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING
from valdorna.regras.balanceamento import alvo_prova, chance_prova
from valdorna.nucleo.consumiveis import Curas, PocoesMana
from valdorna.nucleo.inimigos import adversario_regional, criar_inimigo
from valdorna.nucleo.rolagens import Prova

if TYPE_CHECKING:
    from valdorna.jogo import Jogo

MARCOS = (
    (10, 'O selo de latão'),
    (20, 'Um contato na Cidade'),
    (30, 'O acampamento do lorde'),
)
PAGAMENTOS = ((250, 30), (650, 48), (1100, 72))
PRECO_BARQUEIRO = 20
DANO_PORTA_VERMELHA = 20
RESULTADOS_CAPITULO = frozenset({
    "despachos", "testemunha_cais", "recibo", "chefe_colaborou",
    "originais", "testemunho_cozinheiro",
})
BILHETES_ENTREPOSTO = (
    'Corredor azul: passagem para o pátio na maré baixa.',
    'Porta vermelha interditada. A saída do forno ainda está aberta.',
    'Não abrir a porta amarela. A fera foi trancada até a troca da guarda.',
)


class CapituloUm:
    def __init__(self, jogo: 'Jogo') -> None:
        self.jogo = jogo
        self.concluidos = 0
        self.provas = False
        self.ativo = False
        self.pocoes = PocoesMana()
        self.curas = Curas()
        self.alerta = 0
        self.informado = False
        self.selo_lido = False
        self.protecao = False
        self.visitados: set[str] = set()
        self.resultados: set[str] = set()

    def opcoes_guilda(self) -> list[tuple]:
        if self.provas:
            return [('Apresentar as provas à Guilda', self.apresentar)]
        if self.concluidos >= len(MARCOS):
            return []
        (nivel, titulo) = MARCOS[self.concluidos]
        habilitada = self.jogo.personagem.maior_nivel >= nivel
        detalhe = f'Lv {nivel}' if habilitada else f'Alcance o nível {nivel} para iniciar.'
        return [(f'História · {titulo}', self.iniciar, habilitada, detalhe)]

    def menu(self, *acoes: tuple) -> None:
        self.jogo.menu(*acoes, self.jogo.opcao_pocao(), ('Abandonar investigação', self.confirmar_saida))

    def confirmar_saida(self) -> None:
        anteriores = self.jogo.opcoes.copy()
        self.jogo.narrar('A próxima tentativa começará no início deste marco.', 'aviso')
        self.jogo.menu(('Confirmar abandono', self.sair), ('Continuar investigação', partial(self.restaurar_menu, anteriores)))

    def restaurar_menu(self, opcoes: list) -> None:
        self.jogo.opcoes = opcoes

    def iniciar(self) -> None:
        if self.ativo or self.concluidos >= len(MARCOS) or self.provas or (self.jogo.personagem.maior_nivel < MARCOS[self.concluidos][0]):
            return
        self.ativo = True
        self.pocoes = PocoesMana()
        self.curas = Curas()
        self.alerta = 0
        self.informado = self.selo_lido = self.protecao = False
        self.visitados.clear()
        self.jogo.narrar(f'CAPÍTULO 1 · {MARCOS[self.concluidos][1]}', 'local')
        (self.cais, self.contato, self.acampamento)[self.concluidos]()

    # --- MARCO 1: O SELO DE LATÃO ---

    def cais(self) -> None:
        if 'cais' not in self.visitados:
            self.visitados.add('cais')
            if self.jogo.prologo.viu_brasao:
                marca = (
                    'Você reconhece o brasão que examinou na parede da caverna: '
                    'três arcos sobre um monte de sal.'
                )
            else:
                marca = (
                    'A intendente aponta o desenho. «Três arcos sobre um monte de sal. '
                    'É a marca das caravanas da rota do sal.»'
                )
            self.jogo.narrar(
                'A intendente abre o despacho apreendido de uma carga desviada '
                'para o velho entreposto do cais. ' + marca
            )
        else:
            self.jogo.narrar('Você retorna à beira do cais. As lanternas dos barcos balançam na neblina.', 'local')
        self.menu(
            ('Investigar os caixotes', self.caixotes),
            ('Ouvir o carregador do cais', self.carregador),
            ('Conversar com o barqueiro', self.barqueiro),
            ('Examinar o quadro de marés', self.quadro_mares),
            ('Avançar ao entreposto', self.entreposto),
        )

    def quadro_mares(self) -> None:
        self.visitados.add('mares')
        self.jogo.narrar(
            'A maré está baixa. O quadro marca o corredor azul como rota para o pátio. '
            'As tábuas listam barcaças vindas de Alto da Salina. Nos últimos meses, '
            'metade das cargas foi marcada como "perdida no rio", mas os carregadores '
            'comentam que os carros de boi saem cheios do entreposto à noite.'
        )
        self.cais()

    def carregador(self) -> None:
        self.visitados.add('carregador')
        self.jogo.narrar(
            '«Meu irmão ficou no pátio», diz o carregador. «O capitão trancou '
            'o portão depois que ele viu os caixotes trocados. A porta vermelha '
            'foi interditada por causa do forno. Se eu entrar, vou pelo azul.»'
        )
        self.menu(('Mostrar o selo falso ao carregador', self.mostrar_selo,
                   self.selo_lido, 'Examine os caixotes'),
                  ('Voltar ao cais', self.cais))

    def mostrar_selo(self) -> None:
        self.visitados.add('ajuda_carregador')
        self.jogo.narrar(
            'Ele pesa o selo na mão. «Se é de latão, meu irmão dizia a verdade. '
            'Vou seguir pelo corredor azul. Se você segurar o capitão, tiro a arca dali.»'
        )
        self.cais()

    def caixotes(self) -> None:
        self.selo_lido = True
        self.jogo.narrar(
            'A cera parece nobre, mas o selo é de latão barato. Alguém está imitando outra casa '
            'para desviar o sal sem levantar suspeita na alfândega.'
        )
        self.menu(
            ('Ouvir o carregador do cais', self.carregador),
            ('Conversar com o barqueiro', self.barqueiro),
            ('Avançar ao entreposto', self.entreposto),
            ('Voltar ao cais', self.cais),
        )

    def barqueiro(self) -> None:
        self.jogo.narrar('«O sentinela olha só a estrada. Por vinte moedas, levo você pela água», diz o barqueiro.')
        self.menu(
            (f'Pagar {PRECO_BARQUEIRO} moedas ao barqueiro', self.pagar_barqueiro, self.jogo.personagem.ouro >= PRECO_BARQUEIRO),
            ('Perguntar sobre a carga', self.lore_barqueiro),
            ('Avançar ao entreposto', self.entreposto),
            ('Voltar ao cais', self.cais),
        )

    def lore_barqueiro(self) -> None:
        self.jogo.narrar(
            '«Ninguém aqui pergunta de onde vem o sal desde que o pagador tenha prata», '
            'ele murmura, cuspindo na água. «Mas esses caixotes novos têm escolta armada. '
            'Coisa de gente grande de Alto da Salina.»'
        )
        self.barqueiro()

    def pagar_barqueiro(self) -> None:
        personagem = self.jogo.personagem
        if personagem.ouro < PRECO_BARQUEIRO:
            return
        personagem.ouro -= PRECO_BARQUEIRO
        self.jogo.narrar('O barqueiro atraca longe da vigia da ponte.')
        self.portas()

    def entreposto(self) -> None:
        self.jogo.narrar('A ponte está vigiada. Um canal estreito passa sob a amurada.')
        self.menu(
            self.prova('Passar pelo canal', 'AGI', 4, self.portas, self.sentinela),
            ('Forçar a passagem', self.sentinela),
            ('Voltar ao cais', self.cais),
        )

    def sentinela(self) -> None:
        self.lutar('Sentinela do entreposto', 8, 250, 2, 'Maça', 'Colete de couro', self.portas)

    def portas(self) -> None:
        self.jogo.narrar('Um corredor separa a entrada do pátio. Três portas pintadas fecham as passagens. Há três bilhetes presos à parede.')
        self.menu_portas()

    def menu_portas(self) -> None:
        bilhetes = [(f'Ler bilhete {numero}', partial(self.ler_bilhete, texto)) for (numero, texto) in enumerate(BILHETES_ENTREPOSTO, start=1)]
        self.menu(
            *bilhetes,
            ('Abrir a porta vermelha', self.porta_vermelha),
            ('Abrir a porta azul', self.porta_azul, True,
             'O quadro indica passagem livre' if 'mares' in self.visitados else ''),
            ('Abrir a porta amarela', self.porta_amarela),
        )

    def ler_bilhete(self, texto: str) -> None:
        self.jogo.narrar(f'«{texto}»')
        self.menu_portas()

    def porta_vermelha(self) -> None:
        personagem = self.jogo.personagem
        dano = personagem.sofrer_dano(DANO_PORTA_VERMELHA)
        self.jogo.narrar(f'Uma rajada de fogo dispara da soleira. Você perde {dano} PV.', 'aviso')
        if personagem.vida == 0:
            self.derrota()
            return
        self.patio()

    def porta_azul(self) -> None:
        self.jogo.narrar('A porta azul se abre sem resistência. Você atravessa em segurança.')
        self.patio()

    def porta_amarela(self) -> None:
        self.jogo.narrar('Uma fera salta de trás de um caixote e bloqueia a passagem.', 'aviso')
        inimigo = adversario_regional('Floresta', 'Fera da mata', 8, final=False)
        self.jogo.trilha = 'battle'
        self.jogo.iniciar_combate(inimigo, self.patio, self.derrota, self.sair)

    def patio(self) -> None:
        if not self.selo_lido:
            self.jogo.narrar('No pátio há caixotes com selos de latão imitando o brasão da rota.')
        self.jogo.narrar(
            'O capitão arrasta uma arca para o braseiro. Um carregador está '
            'preso atrás dos caixotes. Quando vê a fumaça, ele bate na madeira.'
        )
        self.menu(
            ('Enfrentar o chefe e cortar o caminho até o fogo', self.chefe),
            ('Pedir ao carregador que retire a arca', partial(self.chefe, 'ajuda'),
             'ajuda_carregador' in self.visitados, 'Combine no cais'),
            ('Soltar o carregador preso antes da luta', partial(self.chefe, 'resgate')),
        )

    def chefe(self, abordagem: str = 'direta') -> None:
        efeitos = {
            'ajuda': (
                {'despachos', 'testemunha_cais'},
                'O carregador tira a arca pelo corredor azul. O irmão segue com ele.',
            ),
            'resgate': (
                {'testemunha_cais'},
                'Você solta o homem. O capitão aproveita a abertura para jogar '
                'parte dos despachos no fogo.',
            ),
            'direta': (
                {'despachos'},
                'Você se interpõe entre a arca e o fogo. O carregador solta '
                'a madeira e se esconde atrás das pilhas.',
            ),
        }
        resultados, fala = efeitos[abordagem]
        self.jogo.narrar(fala)
        self.lutar(
            'Capitão do entreposto', 12, 400, 4, 'Espada simples',
            'Peitoral de placa', partial(self.registrar_despachos, resultados),
            chefe=True, trilha='battle',
        )

    def registrar_despachos(self, resultados: set[str]) -> None:
        self.visitados.update(resultados)
        self.despachos()

    def despachos(self) -> None:
        origem = self.jogo.personagem.origem
        versao = {
            'rica': 'Você reconhece a letra de alguém da sua própria casa num despacho adulterado.',
            'escravizada': 'A ordem forjada põe o nome de um criado no lugar da assinatura de quem a comprou.',
        }.get(origem, 'Seu nome foi escrito à margem depois. Precisavam de alguém que ninguém defendesse.')
        if 'despachos' in self.visitados:
            self.jogo.narrar(
                versao + ' Os despachos apontam para Alto da Salina. '
                'Uma ordem manda deixar as caixas do próximo desvio no depósito de Iara.'
            )
        else:
            self.jogo.narrar(
                'A arca abre no fogo. Você retira uma folha com o endereço de Iara, '
                'mas a assinatura se desfaz. O carregador confirma que a ordem veio '
                'de Alto da Salina. Ele aceita repetir isso diante da Guilda.'
            )
        self.jogo.menu(('Levar os indícios à Guilda', self.concluir))

    # --- MARCO 2: UM CONTATO NA CIDADE ---

    def contato(self) -> None:
        if 'contato' not in self.visitados:
            self.visitados.add('contato')
            self.jogo.narrar(
                'Iara, a despachante, reconhece o selo. «Sei por onde chegam os homens do lorde. '
                'Primeiro preciso que a quadrilha deixe meu depósito em paz.»'
            )
        else:
            self.jogo.narrar('Você volta ao pátio de Iara. As lanternas do depósito iluminam as pilhas de madeira.', 'local')
        self.menu(
            ('Investigar o depósito', self.deposito),
            ('Conversar com Iara', self.conversar_iara),
            ('Conversar com a chefe dos bandidos', self.negociar),
            ('Enfrentar os bandidos', self.bandidos),
        )

    def conversar_iara(self) -> None:
        self.jogo.narrar(
            '«Os homens da quadrilha me deixam sair, mas revistam qualquer pessoa '
            'que se aproxime das caixas. Quando a Guilda vier, o recibo vai apontar '
            'para eles e para mim. O homem que pagou pelo serviço já terá ido embora.»'
        )
        self.contato()

    def deposito(self) -> None:
        self.jogo.narrar(
            'Uma guarda vigia os caixotes. No piso alto, pela janela, '
            'você vê o livro de pagamentos sobre a mesa.'
        )
        self.menu(
            ('Mostrar a ordem à chefe dos bandidos', self.negociar),
            ('Subir pelo telhado até a sala dos registros', self.telhado),
            ('Pedir à testemunha do cais que identifique o pagador',
             self.identificar_pagador, 'testemunha_cais' in self.resultados,
             'Requer a testemunha do entreposto'),
            ('Voltar ao pátio de Iara', self.contato),
        )

    def telhado(self) -> None:
        self.jogo.narrar(
            'Pelas telhas soltas você passa acima da guarda. Na sala, '
            'o mesmo selo de latão aparece no livro de pagamentos. '
            'O recibo manda entregar a quadrilha à Guilda junto com as caixas.'
        )
        self.recolher_recibo()

    def identificar_pagador(self) -> None:
        self.jogo.narrar(
            'O carregador reconhece o nome do homem que levou o pagamento. '
            'Iara encontra a via deixada na portaria e mostra a linha que manda '
            'incriminar a quadrilha assim que a carga for entregue.'
        )
        self.recolher_recibo()

    def recolher_recibo(self) -> None:
        self.visitados.add('recibo')
        self.menu(
            ('Levar o recibo à chefe dos bandidos', self.negociar),
            ('Retomar o depósito pela força', self.bandidos),
            ('Voltar ao pátio de Iara', self.contato),
        )

    def negociar(self) -> None:
        if 'recibo' in self.visitados or 'despachos' in self.resultados:
            self.visitados.add('chefe_colaborou')
            self.jogo.narrar(
                'A chefe lê a ordem duas vezes. Depois chama os seus e lê em voz alta '
                'a linha que manda entregá-los. «Deixem as caixas. Eu digo à Guilda '
                'quem nos pagou. Também sei por onde esse homem leva os papéis.»'
            )
            self.coordenadas()
            return
        self.jogo.narrar('«Traga a ordem assinada. Meus homens não vão sair só pela sua palavra.»')
        self.menu(
            ('Investigar o depósito', self.deposito),
            ('Enfrentar os bandidos', self.bandidos),
            ('Voltar ao pátio de Iara', self.contato),
        )

    def bandidos(self) -> None:
        self.lutar(
            'Chefe dos bandidos', 20, 330, 8, 'Machado', 'Colete de couro',
            self.deposito_retomado,
        )

    def deposito_retomado(self) -> None:
        self.visitados.add('recibo')
        self.jogo.narrar(
            'Iara reabre o depósito e retira o recibo da sala dos registros. '
            'A chefe fugiu com os sobreviventes e não estará lá para depor.'
        )
        self.coordenadas()

    def coordenadas(self) -> None:
        self.jogo.narrar(
            'Iara marca três pedras no mapa. Entre a pedreira e o leito seco, uma corta-vento esconde o acampamento. '
            'O arquivo fica na tenda de comando.'
        )
        self.jogo.menu(('Guardar as coordenadas', self.concluir))

    # --- MARCO 3: O ACAMPAMENTO DO LORDE ---

    def acampamento(self) -> None:
        if 'acampamento' not in self.visitados:
            self.visitados.add('acampamento')
            self.jogo.narrar(
                'Você chega antes da troca da guarda. Há luz perto da entrada, uma vala atrás das tendas '
                'e um cozinheiro sozinho perto da lenha.'
            )
        else:
            self.jogo.narrar('Você retorna à orla escura ao redor do acampamento.', 'local')
        self.menu(
            ('Investigar as rondas', self.rondas),
            ('Conversar com o cozinheiro', self.cozinheiro),
            ('Avançar pela entrada', self.guarda_externo),
        )

    def rondas(self) -> None:
        self.informado = True
        self.jogo.narrar('A ronda some por alguns instantes quando passa atrás da tenda das carroças.')
        self.aproximar()

    def cozinheiro(self) -> None:
        self.jogo.narrar(
            'O cozinheiro aponta os sacos perto da cerca. «Posso tirar a tranca '
            'por dentro. Deixe a saída da lenha livre e eu espero por você ali.»'
        )
        self.menu(
            ('Perguntar sobre o lorde de Alto da Salina', self.lore_cozinheiro),
            ('Preparar a fuga do cozinheiro', self.preparar_fuga),
            ('Aproximar do acampamento', self.aproximar),
            ('Voltar à orla', self.acampamento),
        )

    def lore_cozinheiro(self) -> None:
        self.jogo.narrar(
            '«O lorde não quer só o sal», ele sussurra. «Ele quer que Valdorna quebre para comprar as dívidas '
            'da cidade. Os papéis originais estão na tenda do comandante.»'
        )
        self.cozinheiro()

    def preparar_fuga(self) -> None:
        self.protecao = True
        self.jogo.narrar(
            'Você deixa o portão da lenha encostado. O cozinheiro retira '
            'a tranca da passagem e combina esperar ali com a via que guardou.'
        )
        self.aproximar()

    def aproximar(self) -> None:
        selo = ('Usar a passagem do cozinheiro', self.patrulhas, self.protecao)
        self.menu(
            self.prova('Seguir pela vala', 'AGI', 7, self.patrulhas, self.guarda_externo),
            selo,
            ('Forçar entrada', self.guarda_externo),
            ('Voltar à orla', self.acampamento),
        )

    def guarda_externo(self) -> None:
        self.alerta += 1
        self.jogo.narrar('Uma sentinela toca o sino. O comandante manda retirar os originais.', 'aviso')
        self.lutar('Sentinela do acampamento', 26, 295, 9, 'Lança', 'Colete de couro', self.patrulhas)

    def patrulhas(self) -> None:
        self.jogo.narrar('Do outro lado da vala, uma patrulha se aproxima da tenda de comando.')
        if self.alerta:
            self.guarda_interno()
            return
        self.menu(
            self.prova('Esperar o clarão das tochas passar', 'DES', 7, self.tenda, self.guarda_interno),
            ('Cortar caminho pela ronda', self.guarda_interno),
        )

    def guarda_interno(self) -> None:
        if not self.alerta:
            self.jogo.narrar(
                'O guarda dá o alarme. Um mensageiro sai da tenda com os originais.',
                'aviso',
            )
        self.alerta += 1
        self.lutar('Guarda da tenda', 28, 325, 10, 'Espada simples', 'Gibão acolchoado', self.tenda)

    def tenda(self) -> None:
        self.jogo.narrar('A cera do último despacho ainda está morna. O comandante saca a maça.')
        self.menu(('Enfrentar o comandante da guarda', self.comandante))

    def comandante(self) -> None:
        self.lutar('Comandante da guarda', 30, 465, 12, 'Maça', 'Peitoral de placa', self.recolher_provas, chefe=True)

    def recolher_provas(self) -> None:
        if not self.alerta:
            self.visitados.add('originais')
            self.jogo.narrar('Os originais ainda estão na mesa do comandante.', 'ganho')
        else:
            self.jogo.narrar(
                'A gaveta dos originais está vazia. Sob a mesa ficou uma via '
                'que mostra como falsificaram a acusação contra você.'
            )
        self.menu_retirada()

    def menu_retirada(self) -> None:
        conhece_rota = bool(self.resultados & {'recibo', 'chefe_colaborou'})
        self.menu(
            ('Interceptar o mensageiro na saída das carroças', self.interceptar,
             bool(self.alerta) and conhece_rota and 'originais' not in self.visitados,
             'Requer alerta e a rota dos carregamentos'),
            ('Escoltar o cozinheiro e recolher a via dele', self.escoltar_cozinheiro,
             self.protecao and 'testemunho_cozinheiro' not in self.visitados,
             'Requer combinar a fuga'),
            ('Voltar à Guilda com as provas', self.entregar_provas),
        )

    def interceptar(self) -> None:
        self.visitados.add('originais')
        self.jogo.narrar(
            'Você corta caminho pela saída indicada nos registros. O mensageiro '
            'larga a pasta para passar por baixo da carroça. Dentro estão '
            'as ordens originais, com o selo do lorde.'
        )
        self.menu_retirada()

    def escoltar_cozinheiro(self) -> None:
        self.visitados.add('testemunho_cozinheiro')
        self.jogo.narrar(
            'O cozinheiro espera no portão da lenha com a via dentro do avental. '
            'Você o leva pela abertura combinada. «Quando chegar a hora, eu conto '
            'quem assinou e quem estava na sala.»'
        )
        self.menu_retirada()

    def entregar_provas(self) -> None:
        self.resultados.update(self.visitados & {'originais', 'testemunho_cozinheiro'})
        self.provas = True
        self.sair()

    def apresentar(self) -> None:
        if not self.provas or self.concluidos != 2 or self.ativo:
            return
        self.provas = False
        if 'originais' in self.resultados and self.resultados & {
            'testemunho_cozinheiro', 'chefe_colaborou'
        }:
            desfecho = (
                'O depoimento confirma de onde vieram as ordens originais. '
                'Seu nome é retirado da acusação. A Guilda suspende os acordos '
                'do lorde na rota e envia os documentos a Alto da Salina.'
            )
        else:
            desfecho = (
                'A intendente coteja os despachos e risca seu nome da acusação. '
                'A Guilda reforça a escolta da rota. Em Alto da Salina, o lorde '
                'atribui as ordens ao comandante e ainda evita responder por elas.'
            )
        origem = self.jogo.personagem.origem
        if origem == 'rica' and 'despachos' in self.resultados:
            desfecho += ' A intendente guarda a carta assinada por alguém da sua casa.'
        elif origem == 'escravizada':
            desfecho += ' O nome do criado também é retirado da ordem forjada.'
        self.jogo.narrar(desfecho, 'ganho')
        self.concluir()

    def prova(self, texto: str, atributo: str, minimo: int, sucesso: Callable[[], None], falha: Callable[[], None]) -> tuple:
        valor = self.jogo.personagem.atributos[atributo]
        base = 11 if self.informado else 14
        alvo = alvo_prova(valor, minimo, base)
        detalhe = f'{chance_prova(alvo)}% · falha: combate' if alvo else f'Requer {atributo} {minimo}'
        if alvo is None:
            return (texto, sucesso, False, detalhe)
        prova = Prova(texto, atributo, valor, alvo, sucesso, falha)
        return (texto, partial(self.jogo.solicitar_dado, prova), True, detalhe)

    def lutar(self, nome, nivel, vida, forca, arma, armadura, vitoria, chefe=False, *, trilha: str='') -> None:
        inimigo = criar_inimigo(nome, nivel, vida, forca, arma, armadura)
        if not trilha:
            self.jogo.trilha = 'boss' if chefe else 'battle'
        self.jogo.iniciar_combate(inimigo, vitoria, self.derrota, self.sair, trilha=trilha)

    def derrota(self) -> None:
        self.ativo = False
        self.jogo.trilha = self.jogo.trilha_esconderijo or 'final'
        self.jogo.mundo.morrer()

    def sair(self) -> None:
        self.ativo = False
        self.jogo.personagem.furia = 0
        self.jogo.trilha = self.jogo.trilha_esconderijo or 'final'
        self.jogo.mundo.cidade.taverna()

    def concluir(self) -> None:
        if self.concluidos >= len(MARCOS):
            return
        if self.ativo and self.concluidos < 2:
            self.resultados.update(self.visitados & RESULTADOS_CAPITULO)
        (xp, ouro) = PAGAMENTOS[self.concluidos]
        self.jogo.ganhar_xp(xp)
        self.jogo.personagem.ouro += ouro
        self.jogo.personagem.trofeus.add(MARCOS[self.concluidos][1])
        self.concluidos += 1
        self.jogo.narrar(f'Marco concluído · +{xp} XP · +{ouro} ouro.', 'ganho')
        if self.concluidos == 1:
            self.jogo.narrar('Expedições Lv 11–30 liberadas.', 'ganho')
        self.sair()
