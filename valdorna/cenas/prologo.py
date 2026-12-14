from functools import partial
from typing import TYPE_CHECKING
from valdorna.regras.balanceamento import AGILIDADE_ABERTURA, DANO_ABERTURA, DANO_TROPECO, ESTAMINA_PROLOGO, FORCA_GRADE
from valdorna.nucleo.inimigos import criar_inimigo
from valdorna.dados.origens import ESTROFES, ETAPAS

if TYPE_CHECKING:
    from valdorna.jogo import Jogo

LORE_PAREDE = {
    'rica': 'As marcas na pedra não são de picareta comum. Alguém pagou caro para manter este lugar escondido das rotas oficiais.',
    'escravizada': 'Argolas enferrujadas ainda pendem da rocha. Você reconhece o peso desse tipo de corrente antes mesmo de tocá-la.',
    'artesa': 'O corte da rocha é antigo, feito com cinzel largo de pedreiro. Esta galeria já serviu de depósito antes de virar prisão.',
    'itinerante': 'Uma corrente de ar frio entra por uma fresta alta, trazendo cheiro de pinho e rio. A saída não está longe.',
    'pobre': 'Há nomes riscados às pressas perto do chão, quase apagados pela umidade. Você não foi o primeiro a acordar aqui.',
}


class Prologo:
    def __init__(self, jogo: 'Jogo') -> None:
        self.jogo = jogo
        self.dicas: set[str] = set()
        self.visitados: set[str] = set()
        self.viu_brasao = False
        self.tropecou = False
        self.cortou_na_abertura = False

    def iniciar(self) -> None:
        self.jogo.narrar(
            'ANTES DO PRIMEIRO FÔLEGO\n\n'
            'Antes do nome, havia o escuro.\n'
            'Antes dos passos, o chão por vir.\n'
            'O mundo já tinha pedras e caminhos,\n'
            'e ninguém sabia qual você iria seguir.\n\n'
            'Um dia, a pedra guardaria seu silêncio.\n'
            'Por ora, bastava respirar.'
        )
        self.jogo.menu(('Nascer', partial(self.etapa, 0)))

    def etapa(self, indice: int) -> None:
        (titulo, pergunta, opcoes) = ETAPAS[indice]
        self.jogo.narrar(f'{titulo}\n{pergunta}', 'local')
        self.jogo.menu(*[
            (rotulo, partial(self.responder, indice, escolha, mudancas))
            for (escolha, (rotulo, mudancas)) in enumerate(opcoes)
        ])

    def responder(self, indice: int, escolha: int, mudancas: dict[str, int]) -> None:
        if indice == 0:
            self.jogo.personagem.origem = ('pobre', 'rica', 'escravizada', 'artesa', 'itinerante')[escolha]
        self.jogo.narrar(ESTROFES[indice][escolha], 'poema')
        self.jogo.personagem.aplicar_atributos(mudancas)
        if indice + 1 < len(ETAPAS):
            self.etapa(indice + 1)
            return
        self.jogo.personagem.tornar_adulto()
        self.jogo.narrar('Você chegou à vida adulta.')
        self.jogo.menu(('Começar a aventura', self.comecar))

    def comecar(self) -> None:
        self.jogo.trilha = 'title'
        self.jogo.personagem.estamina = ESTAMINA_PROLOGO
        self.dicas.clear()
        self.visitados.clear()
        self.tropecou = False
        self.cortou_na_abertura = False
        self.jogo.narrar(
            'Sua vida poderia ter seguido muitos caminhos.\n'
            'Todos levavam àquela noite. Você estava destinado a cair.\n'
            'A última coisa de que se lembra é de ter sido capturado.\n'
            'Você desperta no chão frio de uma galeria escavada na rocha. '
            'Uma tocha arde num suporte junto à entrada do corredor. '
            'À luz trêmula, você distingue riscos fundos na parede, como marcas de ferramenta. '
            'Pelas barras tortas da cela vizinha, dá para ver um retalho de pano no chão.'
        )
        self.caverna()

    def caverna(self) -> None:
        if 'caverna' in self.visitados:
            self.jogo.narrar('Você retorna ao ponto onde acordou. O ar úmido continua imóvel.', 'local')
        self.visitados.add('caverna')

        opcoes = []
        if self.jogo.personagem.arma != 'Tocha':
            opcoes.append(('Pegar e equipar a tocha', self.pegar_tocha))
            opcoes.append(('Avançar sem a tocha', self.passagem))
        else:
            opcoes.append(('Seguir pela passagem', self.passagem))
            opcoes.append(('Devolver a tocha ao suporte', self.largar_tocha))

        opcoes.extend([
            ('Examinar a parede riscada', self.examinar),
            ('Explorar a cela vizinha de grade torta', self.cela_vizinha),
        ])
        self.jogo.menu(*opcoes)

    def examinar(self) -> None:
        origem = self.jogo.personagem.origem
        self.viu_brasao = True
        self.jogo.narrar(
            'De perto, os riscos na parede formam um brasão. '
            'Alguém gravou três arcos sobre um monte de sal.'
        )
        if origem in LORE_PAREDE:
            self.jogo.narrar(LORE_PAREDE[origem], 'poema')
        self.caverna()

    def cela_vizinha(self) -> None:
        if 'cela' not in self.visitados:
            self.visitados.add('cela')
            self.jogo.narrar(
                'A grade da cela ao lado está torta. No chão, um pedaço de pano rasgado '
                'carrega um selo de cera escura — o mesmo brasão das caravanas que cruzam Valdorna, '
                'mas riscado com uma adaga. Quem quer que estivesse aqui foi levado às pressas.'
            )
        else:
            self.jogo.narrar('A cela vizinha continua vazia, com o pano rasgado no chão.')
        if 'bandagem da cela' not in self.visitados:
            p = self.jogo.personagem
            if p.pode_carregar('Bandagem'):
                p.mochila['Bandagem'] += 1
                self.visitados.add('bandagem da cela')
                self.jogo.narrar('Sob a palha, você encontra uma Bandagem e a guarda.', 'ganho')
            else:
                self.jogo.narrar('Há uma Bandagem sob a palha. Sua mochila está cheia.')
        self.jogo.menu(('Voltar ao ponto inicial', self.caverna))

    def pegar_tocha(self) -> None:
        self.jogo.personagem.arma = 'Tocha'
        self.jogo.narrar('Você retira a tocha do suporte e a empunha.')
        self.caverna()

    def largar_tocha(self) -> None:
        self.jogo.personagem.arma = None
        self.jogo.narrar('Você encaixa a tocha de volta na parede. O corredor mergulha na penumbra.')
        self.caverna()

    def passagem(self) -> None:
        if self.jogo.personagem.arma == 'Tocha':
            self.jogo.narrar('A tocha ilumina as pedras soltas do corredor.')
        elif not self.tropecou:
            self.tropecou = True
            if not self.dano(DANO_TROPECO, 'Você tropeça no escuro.'):
                return
        self.jogo.narrar(
            'Uma grade de ferro bloqueia o corredor. Logo depois das barras, a passagem faz '
            'uma curva e some de vista. Junto ao chão, à direita da grade, uma fenda parece '
            'larga o suficiente para passar de lado. Depois da curva, você ouve passos na pedra.'
        )
        self.menu_passagem()

    def menu_passagem(self) -> None:
        self.jogo.menu(
            ('Levantar a grade', self.grade),
            ('Passar pela abertura', self.abertura),
            ('Voltar à caverna', self.caverna),
        )

    def dano(self, valor: int, texto: str) -> bool:
        personagem = self.jogo.personagem
        dano = personagem.sofrer_dano(valor)
        self.jogo.narrar(f'{texto} Você perde {dano} de vida.', 'dano')
        if personagem.vida == 0:
            self.derrota()
            return False
        return True

    def grade(self) -> None:
        if self.jogo.personagem.atributos['FOR'] < FORCA_GRADE:
            self.jogo.narrar('A grade sobe alguns centímetros e cai de volta. Falta força para erguê-la.')
            self.menu_passagem()
            return
        self.jogo.narrar(
            'Você ergue a grade, passa por baixo e a baixa de novo. Depois da curva, '
            'o corredor termina no pé de uma escadaria de pedra.'
        )
        self.escadaria()

    def abertura(self) -> None:
        if not self.cortou_na_abertura and self.jogo.personagem.atributos['AGI'] < AGILIDADE_ABERTURA:
            self.cortou_na_abertura = True
            if not self.dano(DANO_ABERTURA, 'Uma pedra afiada corta seu braço.'):
                return
        self.jogo.narrar(
            'Você se espreme pela fenda e sai do outro lado da grade. Ao contornar '
            'a curva, chega ao pé de uma escadaria de pedra.'
        )
        self.escadaria()

    def escadaria(self) -> None:
        if self.jogo.personagem.arma == 'Tocha':
            self.jogo.narrar('O brilho da tocha denuncia sua presença ao vigia no topo da escada.')
            self.jogo.menu(('Enfrentar o vigia', self.vigia))
        else:
            self.jogo.narrar('Passos descem a escadaria. Você se esconde na escuridão.')
            self.menu_escadaria()

    def menu_escadaria(self) -> None:
        opcoes = [('Esperar o vigia passar', self.passar_escondido)]
        if 'escutou' not in self.visitados:
            opcoes.append(('Ouvir a conversa dos guardas', self.ouvir_guardas))
        opcoes.append(('Voltar ao corredor da grade', self.passagem))
        self.jogo.menu(*opcoes)

    def ouvir_guardas(self) -> None:
        self.visitados.add('escutou')
        self.jogo.narrar(
            '«O carregamento de Alto da Salina atrasou de novo», resmunga uma voz acima. '
            '«Fique de olho nos fundos. Se alguém sair dessa galeria antes da troca, '
            'a culpa cai sobre nós.»',
            'aviso',
        )
        self.menu_escadaria()

    def vigia(self) -> None:
        inimigo = criar_inimigo('Vigia', 1, 60, 0, 'Lança', 'Colete de couro')
        self.jogo.iniciar_combate(inimigo, self.vencer_vigia, self.derrota)

    def passar_escondido(self) -> None:
        self.jogo.narrar('O vigia passa sem notar você. Num nicho da parede, você encontra equipamento de soldado.')
        self.recolher('Lança', 'Colete de couro')
        self.segundo_guarda()

    def vencer_vigia(self) -> None:
        self.recolher('Lança', 'Colete de couro')
        self.segundo_guarda()

    def segundo_guarda(self) -> None:
        self.jogo.narrar('Um segundo guarda bloqueia a saída da caverna.')
        self.jogo.menu(('Enfrentar o segundo guarda', self.guarda))

    def guarda(self) -> None:
        inimigo = criar_inimigo('Segundo guarda', 2, 70, 0, 'Espada simples', 'Gibão acolchoado')
        self.jogo.iniciar_combate(inimigo, self.escapar, self.derrota)

    def recolher(self, arma: str, armadura: str) -> None:
        p = self.jogo.personagem
        for item in (arma, armadura):
            if p.pode_carregar(item):
                p.mochila[item] += 1
                p.equipar(item)
                self.jogo.narrar(f'Você recolhe e equipa {item}.')

    def escapar(self) -> None:
        self.jogo.trilha = 'final'
        self.recolher('Espada simples', 'Gibão acolchoado')
        self.jogo.narrar(
            'Luz do dia. Você sai da caverna e finalmente está livre. '
            'Quem deu a ordem para prendê-lo? Talvez alguém na Taverna da Guilda, '
            'na Cidade, saiba quem anda fazendo prisioneiros nas cavernas.'
        )
        self.jogo.mundo.liberar()

    def dica_combate(self, acao: str, inimigo, dano: int, estamina_anterior: int) -> None:
        p = self.jogo.personagem
        if not p.vida or not inimigo.vida or self.jogo.mundo.liberado:
            return
        if dano and p.arma == 'Tocha' and (inimigo.tipo_protecao == 'Couro'):
            self.dizer_dica('couro', '«Essa tocha mal atravessa meu couro. Vai pagar pela fuga», diz o vigia.')
        if acao == 'Investida' and p.estamina < 10:
            self.dizer_dica('folego', 'Você sente as pernas pesarem. Precisa recobrar o fôlego antes de atacar de novo.')
        if acao == 'Ataque fraco' and p.estamina > estamina_anterior:
            self.dizer_dica('fraco', 'Um golpe curto. Dá para manter a pressão enquanto recupera o fôlego.')

    def dizer_dica(self, chave: str, texto: str) -> None:
        if chave not in self.dicas:
            self.dicas.add(chave)
            self.jogo.narrar(texto, 'aviso')

    def derrota(self) -> None:
        self.jogo.mortes += 1
        self.jogo.narrar('Você cai antes de escapar da caverna.')
        self.jogo.menu(('Tentar de novo desde a caverna', self.tentar_de_novo))

    def tentar_de_novo(self) -> None:
        p = self.jogo.personagem
        p.descansar()
        p.furia = 0
        p.mochila.clear()
        p.arma = p.armadura = None
        self.comecar()
