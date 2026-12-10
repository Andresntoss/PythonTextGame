"""Coordena cenas, opções e encontros sem depender de Tkinter."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from random import Random

from balanceamento import ACOES_COMBATE, ESTAMINA_MAXIMA, FURIA_MAXIMA
from combate import Combate
from mundo import Mundo
from personagem import Combatente, Personagem
from prologo import Prologo


@dataclass(frozen=True)
class Opcao:
    texto: str
    executar: Callable[[], None]
    habilitada: bool = True


class Jogo:
    """Ponto de entrada das ações compartilhado por mouse e teclado."""

    def __init__(self, sorteio: Random | None = None) -> None:
        self.sorteio = sorteio if sorteio is not None else Random()
        self.personagem = Personagem("Você")
        self.historico: list[str] = []
        self.cores: list[str] = []
        self.sons: list[str] = []
        self.local = "Prólogo"
        self.opcoes: list[Opcao] = []
        self.combate: Combate | None = None
        self.ao_vencer: Callable[[], None] | None = None
        self.ao_morrer: Callable[[], None] | None = None
        self.ao_fugir: Callable[[], None] | None = None
        self.mundo = Mundo(self)
        self.prologo = Prologo(self)
        self.prologo.iniciar()

    def narrar(self, texto: str, cor: str = "") -> None:
        self.historico.append(texto)
        self.cores.append(cor)

    def som(self, evento: str) -> None:
        self.sons.append(evento)

    @property
    def pode_salvar(self) -> bool:
        return self.mundo.pode_navegar and self.combate is None

    def menu(self, *opcoes: tuple) -> None:
        self.opcoes = [Opcao(*opcao) for opcao in opcoes]

    def escolher(self, numero: str) -> bool:
        for indice, opcao in enumerate(self.opcoes, 1):
            if numero == str(indice) and opcao.habilitada:
                opcao.executar()
                return True
        return False

    def iniciar_combate(
        self, inimigo: Combatente, vencer: Callable[[], None],
        morrer: Callable[[], None], fugir: Callable[[], None] | None = None
    ) -> None:
        self.combate = Combate(self.personagem, inimigo, self.sorteio)
        self.ao_vencer, self.ao_morrer, self.ao_fugir = vencer, morrer, fugir
        self.narrar(f"Combate contra {inimigo.nome}.")
        self.menu_combate()

    def menu_combate(self) -> None:
        if self.combate is None:
            return
        opcoes = []
        for nome, habilitada in self.combate.opcoes():
            rotulo = nome
            if nome in ACOES_COMBATE and ACOES_COMBATE[nome][0]:
                rotulo = f"{nome} ({ACOES_COMBATE[nome][0]} EST)"
            opcoes.append((rotulo, partial(self.turno, nome), habilitada))
        if self.mundo.expedicao:
            opcoes.append(self.mundo.expedicao.opcao_bandagem(self.bandagem_combate))
        if self.ao_fugir:
            opcoes.append(("Fugir", self.confirmar_fuga))
        self.menu(*opcoes)

    def confirmar_fuga(self) -> None:
        self.narrar("Fugir descarta o progresso e o saque desta expedição.")
        self.menu(("Confirmar fuga", self.fugir), ("Voltar", self.menu_combate))

    def fugir(self) -> None:
        fuga = self.ao_fugir
        self.encerrar_combate()
        if fuga:
            fuga()

    def encerrar_combate(self) -> None:
        self.combate = None
        self.personagem.caido = False
        self.ao_vencer = self.ao_morrer = self.ao_fugir = None

    def bandagem_combate(self) -> None:
        expedicao = self.mundo.expedicao
        if expedicao and expedicao.pode_curar():
            self.turno("Bandagem", expedicao.curar)

    def turno(self, nome: str, usar_item: Callable[[], str] | None = None) -> None:
        combate = self.combate
        if combate is None:
            return
        vida_inimigo = combate.inimigo.vida
        vida_jogador = self.personagem.vida
        for mensagem in combate.rodada(nome, usar_item):
            cor = "dano" if " de vida." in mensagem and " perde " in mensagem else ""
            self.narrar(mensagem, cor)
        if combate.inimigo.vida < vida_inimigo or self.personagem.vida < vida_jogador:
            self.som("ataque")
        if self.personagem.vida and combate.inimigo.vida:
            self.menu_combate()
            return
        destino = self.ao_vencer if self.personagem.vida else self.ao_morrer
        self.encerrar_combate()
        if destino:
            destino()

    def ficha(self) -> list[str]:
        p = self.personagem
        if not p.adulto:
            return ["Atributos revelados na vida adulta"]
        xp, proximo = p.progresso()
        return [
            f"Nível {p.nivel} · XP {xp}/{proximo}",
            f"Vida {p.vida}/{p.vida_maxima}",
            f"Estamina {p.estamina}/{ESTAMINA_MAXIMA} · Fúria {p.furia}/{FURIA_MAXIMA}",
            "  ".join(f"{nome} {valor}" for nome, valor in p.atributos.items()),
            f"Arma · {p.arma or 'Desarmado'}",
            f"Armadura · {p.armadura or 'Nenhuma'}",
            f"Ouro · {p.ouro}   Banco · {p.banco}",
            self.mundo.calendario.data,
        ]
