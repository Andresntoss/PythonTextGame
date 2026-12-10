"""Percurso sorteado e recompensas provisórias de uma expedição."""

from collections import Counter
from functools import partial
from typing import TYPE_CHECKING

from balanceamento import (
    CHANCE_SAQUE, CURA_BANDAGEM, DANO_DESVIO_EVENTO, DANO_FALHA_EVENTO,
    LIMITE_BANDAGENS, CURA_POCAO,
    alvo_prova, chance_prova, minimo_prova, xp_encontro,
)
from conteudo import ACOES_ATRIBUTO, EXTENSOES, Contrato, Evento, Situacao
from consumiveis import PocoesMana
from inimigos import adversario_regional
from rolagens import Prova

if TYPE_CHECKING:
    from mundo import Mundo


class Expedicao:
    """Mantém os ganhos separados até o jogador concluir o desfecho."""

    def __init__(
        self, mundo: "Mundo", regiao: str, situacao: Situacao,
        contrato: Contrato | None, faixa: int = 0
    ) -> None:
        self.mundo = mundo
        self.jogo = mundo.jogo
        self.regiao = regiao
        self.contrato = contrato
        self.pocoes = PocoesMana()
        self.limite_nivel = 30 if faixa else 10
        self.saques: Counter[str] = Counter()
        self.xp = 0
        self.bandagens_usadas = 0
        self.etapa = 0
        self.objetivo = False
        self.tentou_enigma = False
        self.ajudou_coletor = False
        piso = max(11, contrato.nivel if contrato else 11) if faixa else 1
        self.nivel = min(self.limite_nivel, max(piso, self.jogo.personagem.nivel))
        sorteio = self.jogo.sorteio
        self.titulo = situacao.titulo
        primeira = sorteio.choice(situacao.chegadas)
        meio = contrato.evento if contrato else sorteio.choice(situacao.descobertas)
        final = sorteio.choice(situacao.finais)
        extras = ()
        if faixa:
            travessias, buscas = EXTENSOES[regiao]
            adicionais = [evento for evento in buscas if not (meio.inimigo and evento.inimigo)]
            extras = (sorteio.choice(travessias), sorteio.choice(adicionais))
        self.eventos = (primeira, meio, *extras, final)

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
        self.jogo.narrar(f"Etapa {self.etapa + 1}/{len(self.eventos)} · {self.evento.texto}", "local")
        self.menu_evento()

    def tem_item(self, nome: str) -> bool:
        return bool(self.saques[nome] or self.jogo.personagem.mochila[nome])

    def menu_evento(self) -> None:
        evento = self.evento
        if evento.inimigo:
            self.jogo.menu(("Enfrentar", self.combater),
                           ("Fugir", self.confirmar_fuga), self.opcao_bandagem(), self.opcao_bandagem(item="Poção de cura"),
                           self.jogo.opcao_pocao(self.menu_evento))
            return

        minimo, alvo = self.prova()
        valor = self.jogo.personagem.atributos[evento.atributo]
        detalhe = (
            f"Mín. {evento.atributo} {minimo} · {chance_prova(alvo)}% · −{DANO_FALHA_EVENTO} PV se falhar"
            if alvo is not None else f"Requer {evento.atributo} {minimo} · você tem {valor}"
        )
        opcoes = [
            (ACOES_ATRIBUTO[evento.atributo], self.testar_atributo, alvo is not None, detalhe),
            ("Contornar pelo terreno difícil", self.desviar, True,
             f"−{DANO_DESVIO_EVENTO} PV garantidos"),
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
        self.jogo.menu(*opcoes, ("Fugir", self.confirmar_fuga), self.opcao_bandagem(), self.opcao_bandagem(item="Poção de cura"),
                           self.jogo.opcao_pocao(self.menu_evento))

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

    def pode_curar(self, item: str = "Bandagem") -> bool:    
            p = self.jogo.personagem
            return (
            0 < p.vida < p.vida_maxima
            and not p.caido
            and self.bandagens_usadas < LIMITE_BANDAGENS
            and self.tem_item(item)
        )

    def opcao_bandagem(self, acao=None, item: str = "Bandagem") -> tuple:
        cura = CURA_BANDAGEM if item == "Bandagem" else CURA_POCAO
        restantes = LIMITE_BANDAGENS - self.bandagens_usadas
        detalhe = f"+{cura} PV · {restantes} usos de cura"
        if acao:
            detalhe += " · usa o turno"
        rotulo = "Usar Bandagem" if item == "Bandagem" else f"Usar {item}"
        return (
            rotulo,
            acao or partial(self.curar_fora_combate, item),
            self.pode_curar(item),
            detalhe,
        )

    def curar(self, item: str = "Bandagem") -> str:
        if not self.pode_curar(item) or not self.consumir(item):
            return ""

        self.bandagens_usadas += 1
        cura = CURA_BANDAGEM if item == "Bandagem" else CURA_POCAO
        ganho = self.jogo.personagem.curar(cura)
        self.jogo.som("cura")
        return f"{item}: você recupera {ganho} de vida."

    def curar_fora_combate(self, item: str = "Bandagem") -> None:
        mensagem = self.curar(item)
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

    def prova(self) -> tuple[int, int | None]:
        minimo = minimo_prova(self.nivel, self.evento.dificuldade)
        base = 14 if self.final or self.evento.dificuldade > 0 else 11
        valor = self.jogo.personagem.atributos[self.evento.atributo]
        return minimo, alvo_prova(valor, minimo, base)

    def testar_atributo(self) -> None:
        _, alvo = self.prova()
        if alvo is None:
            return
        atributo = self.evento.atributo
        valor = self.jogo.personagem.atributos[atributo]
        self.jogo.solicitar_dado(
            Prova(
                ACOES_ATRIBUTO[atributo], atributo, valor, alvo,
                self.passar_provacao, self.falhar_provacao,
            )
        )

    def passar_provacao(self) -> None:
        self.jogo.narrar("Você supera o obstáculo sem se ferir.")
        self.concluir_etapa()

    def falhar_provacao(self) -> None:
        self.vencer_com_dano(
            DANO_FALHA_EVENTO, "Você atravessa, mas o terreno cobra seu preço."
        )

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
        nivel = min(self.limite_nivel, self.nivel + int(self.final))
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
        nivel = nivel if nivel is not None else min(self.limite_nivel, self.nivel + int(self.final))
        tipo = "final" if self.final else tipo
        self.xp += xp_encontro(nivel, self.jogo.personagem.nivel, tipo)
        if self.jogo.sorteio.random() < CHANCE_SAQUE:
            item = self.jogo.sorteio.choice(self.evento.saque)
            self.mundo.achado_vendavel(item, self.avancar, self.saques)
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
