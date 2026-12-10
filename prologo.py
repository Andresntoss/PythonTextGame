"""Origens e fuga da caverna inicial."""

from functools import partial
from typing import TYPE_CHECKING

from balanceamento import (
    AGILIDADE_ABERTURA, DANO_ABERTURA, DANO_TROPECO, FORCA_GRADE,
)
from inimigos import criar_inimigo
from origens import ETAPAS

if TYPE_CHECKING:
    from jogo import Jogo


class Prologo:
    def __init__(self, jogo: "Jogo") -> None:
        self.jogo = jogo

    def iniciar(self) -> None:
        self.jogo.narrar(
            "Antes do primeiro fôlego, havia o escuro,\n"
            "o nome não dito e o chão por vir.\n"
            "As pedras já guardavam o peso dos passos,\n"
            "mas ninguém sabia qual trilha ia abrir.\n\n"
            "Nada tinha dono, promessa ou memória,\n"
            "nenhuma cicatriz contava o que foi;\n"
            "o mundo era apenas o espaço em branco\n"
            "onde o risco se esconde e o destino constrói.\n\n"
            "O mundo já tinha pedras e caminhos,\n"
            "e ninguém sabia qual iria se revelar.\n\n"
            "Um dia, a pedra guardaria seu silêncio.\n"
            "Por ora, bastava respirar."
        )
        self.jogo.menu(("Nascer", partial(self.etapa, 0)))

    def etapa(self, indice: int) -> None:
        titulo, pergunta, opcoes = ETAPAS[indice]
        self.jogo.narrar(f"{titulo}\n{pergunta}")
        self.jogo.menu(*[
            (rotulo, partial(self.responder, indice, rotulo, mudancas))
            for rotulo, mudancas in opcoes
        ])

    def responder(self, indice: int, rotulo: str, mudancas: dict[str, int]) -> None:
        self.jogo.narrar(f"Você escolheu: {rotulo}.")
        self.jogo.personagem.aplicar_atributos(mudancas)
        if indice + 1 < len(ETAPAS):
            self.etapa(indice + 1)
            return
        self.jogo.personagem.tornar_adulto()
        self.jogo.narrar("Você chegou à vida adulta.")
        self.jogo.menu(("Começar a aventura", self.caverna))

    def caverna(self) -> None:
        self.jogo.narrar(
            "Sua vida poderia ter seguido muitos caminhos.\n"
            "Todos levavam àquela noite. Você estava destinado a cair.\n"
            "A última coisa de que se lembra é de ter sido capturado.\n"
            "Você acorda no chão frio de uma caverna. Uma tocha ilumina a saída."
        )
        self.jogo.menu(
            ("Pegar e equipar a tocha", self.pegar_tocha),
            ("Examinar o local", self.examinar),
            ("Avançar sem a tocha", self.passagem),
        )

    def examinar(self) -> None:
        self.jogo.narrar("Ao redor, o cheiro de resina queimada ainda é recente,a tocha foi acesa há pouco, e algumas pedras soltas parecem ter sido mexidas há pegadas secas perto da saída.")

    def pegar_tocha(self) -> None:
        self.jogo.personagem.arma = "Tocha"
        self.jogo.narrar("Você retira a tocha do suporte e a empunha.")
        self.jogo.menu(("Seguir pela passagem", self.passagem),
                       ("Examinar o local", self.examinar))

    def passagem(self) -> None:
        if self.jogo.personagem.arma == "Tocha":
            self.jogo.narrar("A tocha ilumina as pedras soltas do corredor.")
        else:
            self.dano(DANO_TROPECO, "Você tropeça no escuro.")
        self.jogo.narrar(
            "Uma grade pesada bloqueia o corredor. Ao lado, há uma abertura estreita."
        )
        self.jogo.menu(("Levantar a grade", self.grade),
                       ("Passar pela abertura", self.abertura))

    def dano(self, valor: int, texto: str) -> None:
        dano = self.jogo.personagem.sofrer_dano(valor)
        self.jogo.narrar(f"{texto} Você perde {dano} de vida.")

    def grade(self) -> None:
        if self.jogo.personagem.atributos["FOR"] < FORCA_GRADE:
            self.jogo.narrar("A grade sobe alguns centímetros e cai de volta.")
            return
        self.escadaria()

    def abertura(self) -> None:
        if self.jogo.personagem.atributos["AGI"] < AGILIDADE_ABERTURA:
            self.dano(DANO_ABERTURA, "Uma pedra afiada corta seu braço.")
        self.escadaria()

    def escadaria(self) -> None:
        if self.jogo.personagem.arma == "Tocha":
            self.jogo.narrar("O brilho da tocha denuncia sua presença ao vigia.")
            self.jogo.menu(("Enfrentar o vigia", self.vigia))
        else:
            self.jogo.narrar("Passos descem a escadaria. Você se esconde na escuridão.")
            self.jogo.menu(("Esperar o vigia passar", self.passar_escondido))

    def vigia(self) -> None:
        inimigo = criar_inimigo("Vigia", 1, 60, 0, "Lança", "Gibão acolchoado")
        self.jogo.iniciar_combate(inimigo, self.vencer_vigia, self.derrota)

    def passar_escondido(self) -> None:
        self.jogo.narrar("O vigia passa. Num nicho você encontra equipamento de soldado.")
        self.recolher("Lança", "Gibão acolchoado")
        self.segundo_guarda()

    def vencer_vigia(self) -> None:
        self.recolher("Lança", "Gibão acolchoado")
        self.segundo_guarda()

    def segundo_guarda(self) -> None:
        self.jogo.narrar("Um segundo guarda bloqueia a saída da caverna.")
        self.jogo.menu(("Enfrentar o segundo guarda", self.guarda))

    def guarda(self) -> None:
        inimigo = criar_inimigo(
            "Segundo guarda", 2, 70, 0, "Espada simples", "Colete de couro"
        )
        self.jogo.iniciar_combate(inimigo, self.escapar, self.derrota)

    def recolher(self, arma: str, armadura: str) -> None:
        p = self.jogo.personagem
        for item in (arma, armadura):
            if p.pode_carregar(item):
                p.mochila[item] += 1
                p.equipar(item)
                self.jogo.narrar(f"Você recolhe e equipa {item}.")

    def escapar(self) -> None:
        self.recolher("Espada simples", "Colete de couro")
        self.jogo.narrar("Luz do dia. Você sai da caverna e finalmente está livre.")
        self.jogo.mundo.liberar()

    def derrota(self) -> None:
        self.jogo.narrar("Você cai antes de escapar da caverna.")
        self.jogo.menu(("Tentar de novo desde a caverna", self.tentar_de_novo))

    def tentar_de_novo(self) -> None:
        p = self.jogo.personagem
        p.descansar()
        p.furia = 0
        p.mochila.clear()
        p.arma = p.armadura = None
        self.caverna()
