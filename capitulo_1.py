from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING
from balanceamento import alvo_prova, chance_prova
from consumiveis import Curas, PocoesMana
from inimigos import adversario_regional, criar_inimigo
from rolagens import Prova

if TYPE_CHECKING:
    from jogo import Jogo

MARCOS = (
    (10, 'O selo de latão'),
    (20, 'Um contato na Cidade'),
    (30, 'O acampamento do lorde'),
)
PAGAMENTOS = ((250, 30), (650, 48), (1100, 72))
PRECO_BARQUEIRO = 20
DANO_PORTA_VERMELHA = 20
BILHETES_ENTREPOSTO = (
    'Onde o fogo não arde e a pressa não chega, o caminho exige menos de quem passa.',
    'Deixe de lado o brilho que alerta e a chama que provoca; siga o tom que acalma o fôlego.',
    'Entre o que chama pelo perigo e o que pede atenção, a cor mais serena guarda o passo mais leve.',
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

    def opcoes_guilda(self) -> list[tuple]:
        if self.provas:
            return [('Apresentar as provas à Guilda', self.apresentar)]
        if self.concluidos >= len(MARCOS):
            return []
        (nivel, titulo) = MARCOS[self.concluidos]
        return [(f'História · {titulo}', self.iniciar, self.jogo.personagem.maior_nivel >= nivel, f'Lv {nivel}')]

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
            ('Conversar com o barqueiro', self.barqueiro),
            ('Examinar o quadro de marés', self.quadro_mares),
            ('Avançar ao entreposto', self.entreposto),
        )

    def quadro_mares(self) -> None:
        self.jogo.narrar(
            'As tábuas listam barcaças vindas de Alto da Salina. Nos últimos meses, '
            'metade das cargas foi marcada como "perdida no rio", mas os carregadores '
            'comentam que os carros de boi saem cheios do entreposto à noite.'
        )
        self.cais()

    def caixotes(self) -> None:
        self.selo_lido = True
        self.jogo.narrar(
            'A cera parece nobre, mas o selo é de latão barato. Alguém está imitando outra casa '
            'para desviar o sal sem levantar suspeita na alfândega.'
        )
        self.menu(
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
            ('Abrir a porta azul', self.porta_azul),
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
        self.jogo.narrar('O capitão do entreposto arrasta uma arca de despachos para o braseiro.')
        self.menu(('Enfrentar o chefe do entreposto', self.chefe))

    def chefe(self) -> None:
        self.lutar('Capitão do entreposto', 12, 400, 4, 'Espada simples', 'Peitoral de placa', self.despachos, chefe=True, trilha='battle')

    def despachos(self) -> None:
        origem = self.jogo.personagem.origem
        versao = {
            'rica': 'Você reconhece a letra de alguém da sua própria casa num despacho adulterado.',
            'escravizada': 'A ordem forjada põe o nome de um criado no lugar da assinatura de quem a comprou.',
        }.get(origem, 'Seu nome foi escrito à margem depois. Precisavam de alguém que ninguém defendesse.')
        self.jogo.narrar(
            versao + ' Os papéis apontam para o lorde de Alto da Salina: sabotar a rota comercial de Valdorna '
            'e culpar a família que jurou protegê-la.'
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
            '«Eu trabalhava nos registros da rota antes do lorde de Alto da Salina começar a trocar os fiscais», '
            'diz Iara. «Se você conseguir tirar essa quadrilha daqui, eu marco no mapa o caminho exato '
            'por onde eles levam as carroças.»'
        )
        self.contato()

    def deposito(self) -> None:
        self.informado = True
        self.jogo.narrar(
            'As caixas roubadas ainda estão no depósito. A quadrilha foi paga para deixar tudo ali '
            'e assustar quem viesse buscar.'
        )
        self.menu(
            ('Mostrar a ordem à chefe dos bandidos', self.negociar),
            ('Abrir uma saída pelos telhados', self.coordenadas),
            ('Voltar ao pátio de Iara', self.contato),
        )

    def negociar(self) -> None:
        if self.informado:
            self.jogo.narrar('A chefe lê o despacho. Recolhe os seus e abandona o depósito.')
            self.coordenadas()
            return
        self.jogo.narrar('«Mostre quem pagou pelo serviço e talvez eu escute», ela diz.')
        self.menu(
            ('Investigar o depósito', self.deposito),
            ('Enfrentar os bandidos', self.bandidos),
            ('Voltar ao pátio de Iara', self.contato),
        )

    def bandidos(self) -> None:
        self.lutar('Chefe dos bandidos', 20, 330, 8, 'Machado', 'Colete de couro', self.coordenadas)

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
        self.informado = True
        self.protecao = True
        self.jogo.narrar('O cozinheiro quer sair antes da próxima marcha. Ele revela uma abertura atrás dos sacos.')
        self.menu(
            ('Perguntar sobre o lorde de Alto da Salina', self.lore_cozinheiro),
            ('Aproximar do acampamento', self.aproximar),
            ('Voltar à orla', self.acampamento),
        )

    def lore_cozinheiro(self) -> None:
        self.jogo.narrar(
            '«O lorde não quer só o sal», ele sussurra. «Ele quer que Valdorna quebre para comprar as dívidas '
            'da cidade. Os papéis originais estão na tenda do comandante.»'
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
        self.jogo.narrar('Uma sentinela ergue a lanterna e toca o sino.', 'aviso')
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
        self.alerta += 1
        self.lutar('Guarda da tenda', 28, 325, 10, 'Espada simples', 'Gibão acolchoado', self.tenda)

    def tenda(self) -> None:
        self.jogo.narrar('A cera do último despacho ainda está morna. O comandante saca a maça.')
        self.menu(('Enfrentar o comandante da guarda', self.comandante))

    def comandante(self) -> None:
        self.lutar('Comandante da guarda', 30, 465, 12, 'Maça', 'Peitoral de placa', self.recolher_provas, chefe=True)

    def recolher_provas(self) -> None:
        self.provas = True
        self.jogo.narrar(
            'Pagamentos, ordens de ataque e duas versões do mesmo despacho. '
            'Só resta apresentar os documentos à Guilda.',
            'ganho',
        )
        self.jogo.menu(('Voltar à Guilda com as provas', self.sair))

    def apresentar(self) -> None:
        if not self.provas or self.concluidos != 2 or self.ativo:
            return
        self.provas = False
        self.jogo.narrar(
            'A intendente coteja os lacres. Seu nome é riscado da acusação, '
            'e os despachos seguem para as cidades da rota.',
            'ganho',
        )
        self.concluir()

    def prova(self, texto: str, atributo: str, minimo: int, sucesso: Callable[[], None], falha: Callable[[], None]) -> tuple:
        valor = self.jogo.personagem.atributos[atributo]
        alvo = alvo_prova(valor, minimo, 11 if self.informado else 14)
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
        (xp, ouro) = PAGAMENTOS[self.concluidos]
        self.jogo.ganhar_xp(xp)
        self.jogo.personagem.ouro += ouro
        self.jogo.personagem.trofeus.add(MARCOS[self.concluidos][1])
        self.concluidos += 1
        self.jogo.narrar(f'Marco concluído · +{xp} XP · +{ouro} ouro.', 'ganho')
        if self.concluidos == 1:
            self.jogo.narrar('Expedições Lv 11–30 liberadas.', 'ganho')
        self.sair()
