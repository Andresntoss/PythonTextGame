"""Serviços urbanos, comércio e contratos da Guilda."""

from collections import Counter
from functools import partial
from typing import TYPE_CHECKING

from balanceamento import (
    CAPACIDADE_MOCHILA_INICIAL, CAPACIDADE_BOLSA, CAPACIDADE_MOCHILA_REFORCADA,
    CHANCES_REFINO, BOLSA_PRECO, PRECO_BARDO, RECEITA_BOLSA, RECEITA_MOCHILA, REFORCADA_PRECO,
)
from conteudo import Contrato
from estalo import Estalo
from falas_bardo import FALAS_BARDO
from guilda import CATALOGO, chave_contrato, regiao_contrato, sortear_quadro
from itens import ITENS, dados_item
from caravana import EstoqueCaravana, preco_caravana
from refino import (
    FRAGMENTO_REFINO, chance_com_fragmento, custo_refino, oferta, sortear_pedido, tentar,
)
from personagem import Personagem

if TYPE_CHECKING:
    from jogo import Jogo


class Cidade:
    """Controla transações e o ciclo de entrega dos contratos."""

    def __init__(self, jogo: "Jogo") -> None:
        self.jogo = jogo
        self.estalo = Estalo(jogo)
        self.contrato: Contrato | None = None
        self.contrato_pronto = False
        self.ciclo_aceite = 0
        self.ciclo_quadro = -1
        self.quadro: list[str] = []
        self.ultima_semana_bardo = -1
        self.estoque_caravana = EstoqueCaravana()
        self.entregues: set[str] = set()
        self.pedido_refino: Counter[str] = Counter()

    @property
    def p(self) -> Personagem:
        return self.jogo.personagem

    def abrir(self) -> None:
        self.jogo.local = "Cidade"
        self.jogo.apresentar_local("Cidade")
        opcoes = [
            ("Mercado", self.mercado), ("Armeiro", self.armeiro),
            ("Banco", self.banco), ("Taverna da Guilda", self.taverna),
        ]
        if self.caravana_disponivel():
            opcoes.append(("Caravana Mercante", self.caravana))
        self.jogo.menu(*opcoes)

    def caravana_disponivel(self) -> bool:
        return self.jogo.mundo.calendario.ultima_semana

    def caravana(self) -> None:
        if not self.caravana_disponivel():
            self.abrir()
            return
        self.jogo.narrar("Caravana Mercante", "local")
        self.jogo.narrar(
            "Carroças dos reinos vizinhos ocupam a praça de Valdorna. "
            "Sob os toldos, os mercadores abrem os caixotes que trouxeram "
            "das minas e oficinas do outro lado da fronteira."
        )
        self.jogo.narrar(
            "«Chegue mais. Guardei o melhor da viagem para Valdorna. "
            "Se algo lhe servir na próxima expedição, leve hoje. "
            "Quando o mês virar, seguimos viagem.»"
        )
        self.estoque_caravana.preparar(self.jogo.mundo.calendario.ciclo)
        self.menu_caravana()

    def menu_caravana(self) -> None:
        opcoes = []
        for vaga, nome in enumerate(self.estoque_caravana.ofertas):
            if nome is None:
                continue
            preco = preco_caravana(nome)
            raro = dados_item(nome).raridade
            opcoes.append((
                f"Comprar {nome} · {preco} ouro", partial(self.comprar_caravana, vaga),
                self.p.ouro >= preco and self.p.pode_carregar(nome), raro, raro,
            ))
        if not opcoes:
            self.jogo.narrar("O vendedor já negociou toda a mercadoria deste mês.")
        self.jogo.menu(*opcoes, ("Voltar à Cidade", self.abrir))

    def comprar_caravana(self, vaga: int) -> None:
        estoque = self.estoque_caravana
        if (
            not self.caravana_disponivel()
            or estoque.ciclo != self.jogo.mundo.calendario.ciclo
            or not 0 <= vaga < len(estoque.ofertas)
        ):
            return
        nome = estoque.ofertas[vaga]
        if nome is None:
            return
        preco = preco_caravana(nome)
        if self.p.ouro < preco or not self.p.pode_carregar(nome):
            return
        self.p.ouro -= preco
        self.p.mochila[nome] += 1
        estoque.ofertas[vaga] = None
        self.jogo.narrar(f"Você compra {nome} por {preco} ouro.")
        self.menu_caravana()

    def mercado(self) -> None:
        self.jogo.apresentar_local("Mercado")
        self.jogo.menu(
            ("Comprar itens", partial(self.loja, False, False)),
            ("Vender itens", partial(self.loja, False, True)),
            ("Jogar Estalo", self.estalo.abrir),
            (f"Comprar bolsa de viagem · {BOLSA_PRECO} ouro + 10 Fibras", self.bolsa,
             self.p.capacidade == CAPACIDADE_MOCHILA_INICIAL and self.pode_fabricar(BOLSA_PRECO, RECEITA_BOLSA)),
            ("Produzir mochila reforçada", self.receita, self.p.capacidade == CAPACIDADE_BOLSA),
            ("Voltar", self.abrir),
        )

    def armeiro(self) -> None:
        self.jogo.apresentar_local("Armeiro")
        self.jogo.menu(
            ("Comprar equipamento", partial(self.loja, True, False)),
            ("Vender equipamento", partial(self.loja, True, True)),
            ("Equipar item da mochila", self.equipar), ("Refinar arma", self.refinador),
            ("Conversar", self.conversar_armeiro),
            ("Voltar", self.abrir),
        )

    def refinador(self) -> None:
        self.jogo.narrar(
            "«A cidade está precisando de materiais. Traga os que estão na lista "
            "e eu tento refinar sua arma. A partir do +4, posso falhar.»"
        )
        self.menu_refino()

    def menu_refino(self) -> None:
        arma = self.p.arma
        dados = oferta(arma)
        if dados is None:
            self.jogo.narrar(f"Equipe uma arma refinável abaixo de +{len(CHANCES_REFINO)}.", "aviso")
            self.jogo.menu(("Voltar ao Armeiro", self.armeiro))
            return
        if not self.pedido_refino:
            self.pedido_refino = sortear_pedido(self.jogo.sorteio)
        nivel, chance = dados
        materiais = ", ".join(f"{nome} ×{qtd}" for nome, qtd in self.pedido_refino.items())
        consequencia = (
            f" Na falha, a arma volta para +{nivel - 1}." if chance < 100 else ""
        )
        self.jogo.narrar(f"{arma} → +{nivel + 1} · {chance}% de chance.{consequencia}")
        self.jogo.narrar(f"Materiais para o refino normal: {materiais}.")
        disponivel = self.pedido_refino <= self.p.mochila
        opcoes = [
            ("Confirmar refino normal", self.refinar, disponivel,
             f"{chance}%" if disponivel else "Faltam materiais"),
        ]
        if chance < 100:
            disponivel_especial = custo_refino(self.pedido_refino, True) <= self.p.mochila
            chance_especial = f"{chance_com_fragmento(chance):g}".replace(".", ",")
            opcoes.append((
                f"Refinar com {FRAGMENTO_REFINO}", partial(self.refinar, usar_fragmento=True),
                disponivel_especial, f"{chance_especial}% · consome 1 {FRAGMENTO_REFINO}",
            ))
        self.jogo.menu(*opcoes, ("Voltar ao Armeiro", self.armeiro))

    def refinar(self, *, usar_fragmento: bool = False) -> None:
        sucesso = tentar(self.p, self.pedido_refino, self.jogo.sorteio, usar_fragmento=usar_fragmento)
        if sucesso is None:
            return
        self.pedido_refino = sortear_pedido(self.jogo.sorteio)
        self.jogo.som("craft")
        resultado = "Refino bem-sucedido" if sucesso else "Refino falhou"
        self.jogo.narrar(f"{resultado}. Sua arma agora é {self.p.arma}.",
                         "ganho" if sucesso else "dano")
        self.menu_refino()

    def loja(self, equipamento: bool, vendendo: bool) -> None:
        voltar = self.armeiro if equipamento else self.mercado
        opcoes = []
        nomes = self.p.mochila if vendendo else ITENS
        for nome in nomes:
            item = dados_item(nome)
            if (item.categoria in ("arma", "armadura")) != equipamento:
                continue
            if vendendo and self.p.mochila[nome] > 0:
                valor = max(1, item.preco // 2)
            elif not vendendo and item.compravel and (
                equipamento or item.categoria == "consumível"
            ):
                valor = item.preco
            else:
                continue
            verbo = "Vender" if vendendo else "Comprar"
            opcoes.append((f"{verbo} {nome} · {valor} ouro",
                           partial(self.negociar, nome, valor, equipamento, vendendo),
                           True, item.raridade, item.raridade))
        self.jogo.menu(*opcoes, ("Voltar", voltar))

    def negociar(self, nome: str, valor: int, equipamento: bool, venda: bool) -> None:
        if valor <= 0 or (venda and self.p.mochila[nome] <= 0):
            self.jogo.narrar("Esta oferta não está mais disponível.", "aviso")
            self.loja(equipamento, venda)
            return
        if venda:
            self.p.mochila[nome] -= 1
            if not self.p.mochila[nome]:
                del self.p.mochila[nome]
            self.p.ouro += valor
            self.jogo.som("venda")
            self.jogo.narrar(f"Você vende {nome} por {valor} ouro.")
        elif self.p.ouro >= valor and self.p.pode_carregar(nome):
            self.p.ouro -= valor
            self.p.mochila[nome] += 1
            self.jogo.narrar(f"Você compra {nome}.")
        else:
            self.jogo.narrar("Falta ouro ou espaço na mochila.")
        self.loja(equipamento, venda)

    def equipar(self) -> None:
        opcoes = [
            (nome, partial(self.trocar_equipamento, nome), True,
             dados_item(nome).raridade, dados_item(nome).raridade)
            for nome, quantidade in self.p.mochila.items()
            if quantidade and dados_item(nome).categoria in ("arma", "armadura")
        ]
        self.jogo.menu(*opcoes, ("Voltar", self.armeiro))

    def trocar_equipamento(self, nome: str) -> None:
        if self.p.equipar(nome):
            self.jogo.narrar(f"Você equipa {nome}.")
        else:
            self.jogo.narrar("O equipamento anterior não cabe na mochila.")
        self.equipar()

    def pode_fabricar(self, ouro: int, receita: dict[str, int]) -> bool:
        return self.p.ouro >= ouro and all(
            self.p.mochila[nome] >= n for nome, n in receita.items()
        )

    def fabricar(self, nome: str, capacidade: int, ouro: int,
                 receita: dict[str, int]) -> None:
        if self.pode_fabricar(ouro, receita):
            self.p.ouro -= ouro
            self.p.mochila.subtract(receita)
            self.p.capacidade = capacidade
            self.jogo.som("craft")
            self.jogo.narrar(f"{nome}. Capacidade: {capacidade} espaços.", "ganho")
        self.mercado()

    def bolsa(self) -> None:
        if self.p.capacidade == CAPACIDADE_MOCHILA_INICIAL:
            self.fabricar("Bolsa de viagem comprada", CAPACIDADE_BOLSA, BOLSA_PRECO, RECEITA_BOLSA)

    def receita(self) -> None:
        materiais = ", ".join(f"{nome} ×{n}" for nome, n in RECEITA_MOCHILA.items())
        self.jogo.narrar(f"Mochila reforçada: {REFORCADA_PRECO} ouro, {materiais}.")
        habilitada = self.p.capacidade == CAPACIDADE_BOLSA and self.pode_fabricar(
            REFORCADA_PRECO, RECEITA_MOCHILA
        )
        self.jogo.menu(("Produzir", self.produzir_mochila, habilitada),
                       ("Voltar", self.mercado))

    def produzir_mochila(self) -> None:
        if self.p.capacidade == CAPACIDADE_BOLSA:
            self.fabricar(
                "Mochila reforçada produzida", CAPACIDADE_MOCHILA_REFORCADA, REFORCADA_PRECO, RECEITA_MOCHILA
            )

    def banco(self) -> None:
        self.jogo.apresentar_local("Banco")
        opcoes = [
            (f"Depositar {n} ouro", partial(self.transferir, n, True))
            for n in sorted({1, 10, self.p.ouro}) if 0 < n <= self.p.ouro
        ]
        opcoes.extend(
            (f"Sacar {n} ouro", partial(self.transferir, n, False))
            for n in sorted({1, 10, self.p.banco}) if 0 < n <= self.p.banco
        )
        self.jogo.menu(*opcoes, ("Voltar", self.abrir))

    def transferir(self, valor: int, deposito: bool) -> None:
        disponivel = self.p.ouro if deposito else self.p.banco
        if not 0 < valor <= disponivel:
            self.jogo.narrar("Valor inválido ou saldo insuficiente.", "aviso")
            self.banco()
            return
        saldo = valor if deposito else -valor
        self.p.ouro -= saldo
        self.p.banco += saldo
        self.jogo.narrar(f"Transferência concluída. Banco: {self.p.banco} ouro.")
        self.banco()

    def taverna(self) -> None:
        self.jogo.local = "Taverna"
        if self.jogo.apresentar_local("Taverna"):
            self.jogo.narrar(
                "A intendente fecha o livro. «O quadro de contratos muda no início de cada mês.»"
            )
            self.jogo.narrar(self.jogo.mundo.calendario.data, "local")
        self.menu_taverna()

    def atualizar_quadro(self) -> None:
        ciclo = self.jogo.mundo.calendario.ciclo
        if self.ciclo_quadro == ciclo:
            return
        self.quadro = sortear_quadro(
            self.jogo.sorteio, ciclo, self.entregues,
            self.jogo.capitulo.concluidos > 0, self.contrato,
        )
        self.ciclo_quadro = ciclo

    def menu_taverna(self) -> None:
        self.atualizar_quadro()
        if self.contrato:
            status = "pronto para entregar" if self.contrato_pronto else "em andamento"
            self.jogo.narrar(f"{self.contrato.nome} · {status}.")
            opcoes = [
                ("Entregar contrato", self.entregar, self.contrato_pronto),
                ("Abandonar contrato", self.abandonar),
            ]
        else:
            opcoes = [
                (f"{contrato.nome} · {regiao_contrato(contrato)} · {contrato.ouro} ouro",
                 partial(self.aceitar, contrato))
                for contrato in map(CATALOGO.__getitem__, self.quadro)
                if chave_contrato(contrato, self.ciclo_quadro) not in self.entregues
            ]
        semana = self.jogo.mundo.calendario.semanas
        disponivel = self.p.ouro >= PRECO_BARDO and semana != self.ultima_semana_bardo
        rotulo = (
            "O bardo já tocou nesta semana" if semana == self.ultima_semana_bardo
            else f"Pagar {PRECO_BARDO} ouro ao bardo"
        )
        self.jogo.menu(
            (rotulo, self.bardo, disponivel),
            *opcoes,
            *self.jogo.capitulo.opcoes_guilda(),
            ("Missões especiais", self.jogo.mundo.especiais.menu_guilda),
            ("Conversar", self.conversar_guilda),
            ("Voltar", self.abrir),
        )

    def bardo(self) -> None:
        semana = self.jogo.mundo.calendario.semanas
        if semana == self.ultima_semana_bardo or self.p.ouro < PRECO_BARDO:
            return
        self.p.ouro -= PRECO_BARDO
        self.ultima_semana_bardo = semana
        self.jogo.som("bardo")
        fala = self.jogo.sorteio.choice(FALAS_BARDO)
        self.jogo.narrar(f"O bardo ajeita o instrumento. «{fala}»", "poema")
        self.menu_taverna()

    def aceitar(self, contrato: Contrato) -> None:
        self.contrato = contrato
        self.ciclo_aceite = self.jogo.mundo.calendario.ciclo
        self.jogo.narrar(
            f"Contrato aceito: {contrato.nome}. Vá até {regiao_contrato(contrato)}."
        )
        self.menu_taverna()

    def resumo_contrato(self) -> str:
        contrato = self.contrato
        if contrato is None:
            return "Nenhum contrato ativo"
        if self.contrato_pronto:
            return f"{contrato.nome}\nEntregue na Taverna da Guilda"
        return f"{contrato.nome}\nDestino · {regiao_contrato(contrato)}"

    def abandonar(self) -> None:
        self.contrato = None
        self.contrato_pronto = False
        self.menu_taverna()

    def entregar(self) -> None:
        contrato = self.contrato
        if contrato is None or not self.contrato_pronto:
            return
        chave = chave_contrato(contrato, self.ciclo_aceite)
        if chave in self.entregues:
            return
        if contrato.recompensa and not self.p.pode_carregar(contrato.recompensa):
            self.jogo.narrar("Libere espaço para receber o item do contrato.")
            return
        self.entregues.add(chave)
        self.p.ouro += contrato.ouro
        self.jogo.ganhar_xp(contrato.xp)
        if contrato.recompensa:
            self.p.mochila[contrato.recompensa] += 1
        if contrato.musica:
            from trilhas import TRILHAS
            self.jogo.musicas.add(contrato.musica)
            self.jogo.narrar(f"Música liberada no Esconderijo: {TRILHAS[contrato.musica]}.", "ganho")
        self.jogo.som("contrato")
        self.jogo.narrar(
            f"Contrato entregue: +{contrato.ouro} ouro e +{contrato.xp} XP."
        )
        self.abandonar()



    def dica(self, texto: str, voltar) -> None:
        self.jogo.narrar(texto, "aviso")
        self.jogo.menu(("Voltar à conversa", voltar))

    def conversar_armeiro(self) -> None:
        self.jogo.menu(
            ("Tipos de dano", partial(
                self.dica, "«Cada tipo de arma funciona melhor contra uma armadura: "
            "lâminas cortam fácil o pano acolchoado, pontas atravessam o couro "
            "e pancadas pesadas amassam a placa. Por isso, sempre vale olhar "
            "o que o inimigo tá vestindo antes de escolher como atacar.»",
                self.conversar_armeiro)),
            ("Preparar a expedição", partial(
                self.dica, "«Cada região também tem seu padrão: na floresta você vai encontrar "
    "mais inimigos usando couro; nas cavernas, pano; e na serra, placa. "
    "Só não se acostume demais com isso, porque um guardião pode aparecer "
    "vestindo algo diferente e quebrar essa lógica.»", self.conversar_armeiro)),
            ("Espada simples", partial(
                self.dica, "«A espada escala com FOR e causa dano cortante. "
                "Ganha 10% de dano no Ataque fraco. Use contra pano e conte com "
                "golpes curtos para recuperar estamina.»", self.conversar_armeiro)),
            ("Machado", partial(
                self.dica, "«O machado escala com FOR e causa dano cortante. "
                "Ganha 20% de dano no Ataque forte. É bom contra pano e sofre contra placa.»",
                self.conversar_armeiro)),
            ("Lança", partial(
                self.dica, "«A lança escala com FOR e causa dano perfurante. "
                "Ganha 15% de dano na Investida. Couro cede bem, mas pano segura a ponta.»",
                self.conversar_armeiro)),
            ("Maça", partial(
                self.dica, "«A maça escala com FOR e causa dano contundente. "
                "Ganha 20% de dano no Ataque forte. Castiga placa e perde impacto contra couro.»",
                self.conversar_armeiro)),
            ("Tocha", partial(
                self.dica, "«A tocha bate com FOR e causa dano contundente. "
                "Serve também para iluminar certas travessias. O ferreiro não refina tochas.»",
                self.conversar_armeiro)),
            ("Adagas duplas", partial(
                self.dica, "«As adagas causam dano perfurante e escalam com DES. "
                "São fortes contra couro e fracas contra pano. Enquanto equipadas, "
                "reduzem em 10% o dano final que você causa, inclusive críticos e magias. "
                "Dobram a chance de crítico dada pela SOR, com teto de 50%. "
                "Some o bônus de crítico da arma depois de dobrar a chance da SOR, "
                "respeitando o mesmo teto. O 20 natural continua sendo crítico.»",
                self.conversar_armeiro)),
            ("Cajado Arcano", partial(
                self.dica, "«O cajado bate com INT e causa dano contundente. "
                "Os golpes físicos causam 30% menos dano. Suas magias mantêm seu poder. "
                "O cajado dobra sua mana máxima antes de somar o bônus da própria arma, "
                "e equipá-lo não recupera mana. A cada luta, você recebe 5 pontos de escudo "
                "por ponto de INT. Depois da defesa e do Véu, ele absorve até metade do "
                "dano de cada golpe, enquanto houver escudo. Só o escudo se recompõe "
                "ao entrar em outra luta.»", self.conversar_armeiro)),
            ("Voltar ao Armeiro", self.armeiro),
        )

    def conversar_guilda(self) -> None:
        self.jogo.menu(
            (
    "Contratos e calendário",
    partial(
        self.dica,
        (
            "«O quadro de contratos muda todo começo de mês, mas se você já pegou um "
            "contrato, ele continua sendo seu. Só lembre que a recompensa "
            "só sai quando você voltar e entregar a prova.»"
        ),
        self.conversar_guilda,
    ),
),
(
    "Preparar a travessia",
    partial(
        self.dica,
        (
            "«Levar uma corda ajuda a abrir novos caminhos, mas ela pode "
            "ficar presa onde você usou. Além disso, fique atento: se "
            "precisar recuar no meio da aventura, tudo o que você encontrou "
            "fica pra trás.»"
        ),
        self.conversar_guilda,
    ),
),
(
    "Pontos de atributo",
    partial(
        self.dica,
        (
            "«Cada nível inédito que você alcançar vale um ponto de "
            "atributo. Se você perder progresso e depois recuperar o mesmo "
            "nível, não ganha ponto de novo.»"
        ),
        self.conversar_guilda,
    ),
),
("Voltar à Taverna", self.taverna),
        )
