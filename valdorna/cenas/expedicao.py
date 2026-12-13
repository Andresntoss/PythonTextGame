"""Percurso sorteado e recompensas provisórias de uma expedição."""

from collections import Counter
from functools import partial
from typing import TYPE_CHECKING

from valdorna.regras.balanceamento import (
    LIMITES_FAIXAS, CHANCE_BANDAGEM_POR_MIL, CHANCE_SAQUE, PERCENTUAL_DESVIO_MAXIMO,
    PERCENTUAL_DESVIO_MINIMO, PERCENTUAL_FALHA_EVENTO,
    alvo_prova, chance_prova, dano_provacao, minimo_prova, xp_encontro,
)
from valdorna.dados.conteudo import ACOES_ATRIBUTO, EXTENSOES, Contrato, Evento, Situacao
from valdorna.nucleo.consumiveis import Curas, PocoesMana
from valdorna.nucleo.inimigos import adversario_regional
from valdorna.dados.itens import bonus_equipamento
from valdorna.nucleo.rolagens import Prova

if TYPE_CHECKING:
    from valdorna.cenas.mundo import Mundo

DESVIOS = (
    "Contornar pelo caminho difícil",
    "Seguir pelo terreno irregular",
    "Dar a volta pelo trecho mais íngreme",
    "Desviar pela passagem estreita",
    "Tomar o caminho mais áspero",
)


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
        piso, teto = LIMITES_FAIXAS[faixa]
        if teto is None:
            raise ValueError("Faixa sem limite definido para expedições.")
        self.limite_nivel = teto
        self.saques: Counter[str] = Counter()
        self.xp = 0
        self.curas = Curas()
        self.etapa = 0
        self.objetivo = False
        self.tentou_enigma = False
        self.ajudou_coletor = False
        piso = max(piso, contrato.nivel) if faixa and contrato else piso
        self.nivel = min(self.limite_nivel, max(piso, self.jogo.personagem.nivel))
        sorteio = self.jogo.sorteio
        self.titulo = situacao.titulo
        primeira = sorteio.choice(situacao.chegadas)
        meio = contrato.evento if contrato else sorteio.choice(situacao.descobertas)
        final = sorteio.choice(situacao.finais)
        extras: tuple[Evento, ...] = ()
        if faixa:
            travessias, buscas = EXTENSOES[regiao]
            adicionais = [evento for evento in buscas if not (meio.inimigo and evento.inimigo)]
            extras = (sorteio.choice(travessias), sorteio.choice(adicionais))
        self.eventos = (primeira, meio, *extras, final)
        self.desvios: dict[int, tuple[str, int]] = {}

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
                           ("Fugir", self.confirmar_fuga), *self.jogo.opcoes_cura(self.menu_evento),
                           self.jogo.opcao_pocao(self.menu_evento))
            return

        minimo, alvo = self.prova()
        valor = self.jogo.personagem.atributos[evento.atributo]
        dano_falha = self.dano_provacao(PERCENTUAL_FALHA_EVENTO)
        detalhe = (
            f"{evento.atributo} {valor} de {minimo} · Chance {chance_prova(alvo)}% "
            f"· Falha −{dano_falha} PV ({PERCENTUAL_FALHA_EVENTO}%)"
            if alvo is not None else f"Requer {evento.atributo} {minimo - 1} · você tem {valor}"
        )
        rotulo_desvio, percentual_desvio = self.desvio_da_etapa()
        dano_desvio = self.dano_provacao(percentual_desvio)
        opcoes = [
            (ACOES_ATRIBUTO[evento.atributo], self.testar_atributo, alvo is not None, detalhe),
            (rotulo_desvio, self.desviar, True, f"−{dano_desvio} PV ({percentual_desvio}%) garantidos"),
        ]
        if evento.enigma and not self.tentou_enigma:
            opcoes[0:0] = [
                (f"Escolher: {resposta}", partial(self.resolver_enigma, resposta))
                for resposta in evento.enigma
            ]
        if evento.uso_tocha:
            opcoes.insert(0, (evento.uso_tocha, self.usar_tocha, self.pode_usar_tocha(),
                              "Consome 1 Tocha"))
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
        self.jogo.menu(*opcoes, ("Fugir", self.confirmar_fuga), *self.jogo.opcoes_cura(self.menu_evento),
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

    def curar(self) -> str:
        return self.jogo.aplicar_cura("Bandagem", self.curas, self.saques)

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

    def pode_usar_tocha(self) -> bool:
        return self.tem_item("Tocha") or self.jogo.personagem.arma == "Tocha"

    def usar_tocha(self) -> None:
        if not self.evento.uso_tocha or not self.pode_usar_tocha():
            return
        if not self.consumir("Tocha"):
            self.jogo.personagem.arma = None
        self.jogo.narrar(f"{self.evento.uso_tocha}. Você gasta uma tocha e supera o obstáculo.")
        self.concluir_etapa()

    def prova(self) -> tuple[int, int | None]:
        minimo = minimo_prova(self.nivel, self.evento.dificuldade)
        base = 14 if self.final or self.evento.dificuldade > 0 else 11
        valor = self.jogo.personagem.atributos[self.evento.atributo]
        return minimo, alvo_prova(valor, minimo, base, alvo_abaixo=18 if base == 14 else 14)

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
            self.dano_provacao(PERCENTUAL_FALHA_EVENTO),
            "Você atravessa, mas o terreno cobra seu preço.",
        )

    def desvio_da_etapa(self) -> tuple[str, int]:
        if self.etapa not in self.desvios:
            sorteio = self.jogo.sorteio
            anterior = self.desvios.get(self.etapa - 1, ("", 0))[0]
            frases = [frase for frase in DESVIOS if frase != anterior]
            self.desvios[self.etapa] = (
                sorteio.choice(frases),
                sorteio.randint(PERCENTUAL_DESVIO_MINIMO, PERCENTUAL_DESVIO_MAXIMO),
            )
        return self.desvios[self.etapa]

    def desviar(self) -> None:
        _, percentual = self.desvio_da_etapa()
        self.vencer_com_dano(self.dano_provacao(percentual), "O desvio cobra seu preço.")

    def dano_provacao(self, percentual: int) -> int:
        return dano_provacao(self.jogo.personagem.vida_maxima, percentual)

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
        bonus_xp = bonus_equipamento(self.jogo.personagem.arma, "XP de combate")
        self.jogo.iniciar_combate(
            criatura, partial(self.vencer_combate, nivel, bonus_xp), self.mundo.morrer,
            self.fugir,
        )

    def vencer_combate(self, nivel: int, bonus_xp: int = 0) -> None:
        self.mundo.recarregar_forrageio()
        self.concluir_etapa(nivel, "comum", bonus_xp)

    def concluir_etapa(
        self, nivel: int | None = None, tipo: str = "evento", bonus_xp: int = 0,
    ) -> None:
        self.objetivo = self.objetivo or self.evento.objetivo
        nivel = nivel if nivel is not None else min(self.limite_nivel, self.nivel + int(self.final))
        tipo = "final" if self.final else tipo
        xp = xp_encontro(nivel, self.jogo.personagem.nivel, tipo)
        adicional = xp * bonus_xp // 100
        self.xp += xp + adicional
        if adicional:
            self.jogo.narrar(f"A arma concede +{adicional} XP provisório.", "ganho")
        if self.jogo.sorteio.randrange(1000) < CHANCE_BANDAGEM_POR_MIL:
            self.mundo.oferecer_achado("Bandagem", self.avancar, self.saques)
        elif self.evento.saque and self.jogo.sorteio.random() < CHANCE_SAQUE:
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
