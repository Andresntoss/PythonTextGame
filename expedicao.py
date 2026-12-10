"""Percurso sorteado e recompensas provisórias de uma expedição."""

from collections import Counter
from functools import partial
from typing import TYPE_CHECKING

from balanceamento import (
    CHANCE_SAQUE, CURA_BANDAGEM, DANO_DESVIO_EVENTO, DANO_FALHA_EVENTO,
    LIMITE_BANDAGENS,
    dificuldade_evento, xp_encontro,
)
from conteudo import ACOES_ATRIBUTO, Contrato, Evento, Situacao
from inimigos import adversario_regional

if TYPE_CHECKING:
    from mundo import Mundo


class Expedicao:
    """Mantém os ganhos separados até o jogador concluir o desfecho."""

    def __init__(
        self, mundo: "Mundo", regiao: str, situacao: Situacao,
        contrato: Contrato | None
    ) -> None:
        self.mundo = mundo
        self.jogo = mundo.jogo
        self.regiao = regiao
        self.contrato = contrato
        self.saques: Counter[str] = Counter()
        self.xp = 0
        self.bandagens_usadas = 0
        self.etapa = 0
        self.objetivo = False
        self.tentou_enigma = False
        self.ajudou_coletor = False
        self.nivel = min(10, self.jogo.personagem.nivel)
        sorteio = self.jogo.sorteio
        self.titulo = situacao.titulo
        self.eventos = (
            sorteio.choice(situacao.chegadas),
            contrato.evento if contrato else sorteio.choice(situacao.descobertas),
            sorteio.choice(situacao.finais),
        )

    @property
    def evento(self) -> Evento:
        return self.eventos[self.etapa]

    @property
    def final(self) -> bool:
        return self.etapa == len(self.eventos) - 1

    def iniciar(self) -> None:
        self.jogo.narrar(f"{self.regiao} · {self.titulo}", "local")
        self.mostrar_evento()

    def mostrar_evento(self) -> None:
        self.jogo.narrar(f"Etapa {self.etapa + 1}/3 · {self.evento.texto}", "local")
        self.menu_evento()

    def tem_item(self, nome: str) -> bool:
        return bool(self.saques[nome] or self.jogo.personagem.mochila[nome])

    def menu_evento(self) -> None:
        evento = self.evento
        if evento.inimigo:
            self.jogo.menu(("Enfrentar", self.combater),
                           ("Fugir", self.confirmar_fuga), self.opcao_bandagem())
            return

        opcoes = [
            (f"{ACOES_ATRIBUTO[evento.atributo]} · {evento.atributo} · falha: −{DANO_FALHA_EVENTO} PV",
             self.testar_atributo),
            (f"Contornar pelo terreno difícil · −{DANO_DESVIO_EVENTO} PV", self.desviar),
        ]
        if evento.enigma and not self.tentou_enigma:
            opcoes[0:0] = [
                (f"Escolher: {resposta}", partial(self.resolver_enigma, resposta))
                for resposta in evento.enigma
            ]
        if evento.item == "Corda":
            opcoes.insert(0, ("Recolher a corda", self.recolher_corda))
        if evento.item == "Bandagem":
            opcoes.insert(0, ("Ajudar com Bandagem", self.ajudar,
                              self.tem_item("Bandagem")))
        if self.final:
            opcoes.insert(0, ("Gastar 1 Corda para assegurar a passagem",
                              self.usar_corda, self.tem_item("Corda")))
            if self.ajudou_coletor:
                opcoes.insert(0, ("Seguir o atalho do coletor", self.concluir_etapa))
        self.jogo.menu(*opcoes, ("Fugir", self.confirmar_fuga), self.opcao_bandagem())

    def resolver_enigma(self, resposta: str) -> None:
        if resposta == self.evento.solucao:
            self.jogo.narrar("A pista estava certa. A passagem se abre.")
            self.concluir_etapa()
            return

        self.tentou_enigma = True
        self.jogo.narrar("A passagem continua fechada. Tente outra abordagem.")
        self.menu_evento()

    def consumir(self, nome: str) -> bool:
        if not self.tem_item(nome):
            return False
        origem = self.saques if self.saques[nome] else self.jogo.personagem.mochila
        origem[nome] -= 1
        return True

    def pode_curar(self) -> bool:
        p = self.jogo.personagem
        return (
            0 < p.vida < p.vida_maxima and not p.caido
            and self.bandagens_usadas < LIMITE_BANDAGENS and self.tem_item("Bandagem")
        )

    def opcao_bandagem(self, acao=None) -> tuple:
        restantes = LIMITE_BANDAGENS - self.bandagens_usadas
        return (
            f"Usar Bandagem (+{CURA_BANDAGEM} PV · {restantes} usos)",
            acao or self.curar_fora_combate,
            self.pode_curar(),
        )

    def curar(self) -> str:
        if not self.pode_curar() or not self.consumir("Bandagem"):
            return ""
        self.bandagens_usadas += 1
        ganho = self.jogo.personagem.curar(CURA_BANDAGEM)
        self.jogo.som("cura")
        return f"A bandagem recupera {ganho} de vida."

    def curar_fora_combate(self) -> None:
        mensagem = self.curar()
        if mensagem:
            self.jogo.narrar(mensagem, "ganho")
            self.menu_evento()

    def ajudar(self) -> None:
        if not self.consumir("Bandagem"):
            return
        self.ajudou_coletor = True
        self.jogo.narrar(
            "Você estanca o ferimento. Em agradecimento, o coletor risca no barro "
            "um atalho que evita a correnteza."
        )
        self.concluir_etapa()

    def usar_corda(self) -> None:
        if not self.consumir("Corda"):
            return
        self.jogo.narrar(
            "Você prende a corda à margem e atravessa. O nó fica fora de alcance."
        )
        self.concluir_etapa()

    def testar_atributo(self) -> None:
        valor = self.jogo.personagem.atributos[self.evento.atributo]
        if valor >= dificuldade_evento(self.nivel):
            self.jogo.narrar("Você supera o obstáculo sem se ferir.")
            self.concluir_etapa()
        else:
            self.vencer_com_dano(DANO_FALHA_EVENTO, "Você atravessa, mas o terreno cobra seu preço.")

    def desviar(self) -> None:
        self.vencer_com_dano(DANO_DESVIO_EVENTO, "O desvio leva a um trecho áspero e você se machuca.")

    def vencer_com_dano(self, dano: int, texto: str) -> None:
        p = self.jogo.personagem
        self.jogo.narrar(f"{texto} Você perde {p.sofrer_dano(dano)} de vida.", "dano")
        if p.vida:
            self.concluir_etapa()
        else:
            self.mundo.morrer()

    def recolher_corda(self) -> None:
        self.mundo.oferecer_achado(
            "Corda", self.concluir_etapa, self.saques
        )

    def combater(self) -> None:
        nivel = min(10, self.nivel + int(self.final))
        criatura = adversario_regional(self.regiao, self.evento.inimigo, nivel, self.final)
        self.jogo.iniciar_combate(
            criatura, partial(self.vencer_combate, nivel), self.mundo.morrer,
            self.fugir,
        )

    def vencer_combate(self, nivel: int) -> None:
        self.mundo.recarregar_forrageio()
        self.concluir_etapa(nivel, "comum")

    def concluir_etapa(self, nivel: int | None = None, tipo: str = "evento") -> None:
        self.objetivo = self.objetivo or self.evento.objetivo
        nivel = nivel if nivel is not None else min(10, self.nivel + int(self.final))
        tipo = "final" if self.final else tipo
        self.xp += xp_encontro(nivel, self.jogo.personagem.nivel, tipo)
        if self.jogo.sorteio.random() < CHANCE_SAQUE:
            item = self.jogo.sorteio.choice(self.evento.saque)
            self.mundo.oferecer_achado(item, self.avancar, self.saques)
        else:
            self.avancar()

    def avancar(self) -> None:
        if self.final:
            self.mundo.concluir_expedicao(self)
        else:
            self.etapa += 1
            self.tentou_enigma = False
            self.mostrar_evento()

    def confirmar_fuga(self) -> None:
        self.jogo.narrar("Fugir descarta o saque e o XP provisórios.")
        self.jogo.menu(("Confirmar fuga", self.fugir), ("Voltar", self.menu_evento))

    def fugir(self) -> None:
        self.mundo.expedicao = None
        self.jogo.personagem.furia = 0
        self.jogo.narrar("Você abandona a expedição. Sua vida restante é preservada.")
        self.mundo.regiao(self.regiao)
