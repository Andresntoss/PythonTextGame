"""Mesa da Aposta do Corvo no Mercado de Valdorna."""

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from valdorna.nucleo.aposta_do_corvo import (
    CATEGORY_LABELS,
    NOME_JOGO_FANTASIOSO,
    PAYTABLE,
    ApostaDoCorvoGame,
)
from valdorna.regras.balanceamento import APOSTA_CORVO

if TYPE_CHECKING:
    from valdorna.jogo import Jogo


class Corvo:
    def __init__(self, jogo: "Jogo", voltar: Callable[[], None]) -> None:
        self.jogo = jogo
        self.voltar_ao_mercado = voltar
        self.partida = ApostaDoCorvoGame(jogo.sorteio)
        self.visivel = False
        self.revelando = False
        self.cartas_visiveis = 0

    @property
    def ativo(self) -> bool:
        return self.revelando or self.partida.phase == "holding"

    def abrir(self) -> None:
        self.visivel = True
        self.jogo.narrar(f"{NOME_JOGO_FANTASIOSO}. Receba cinco cartas, marque as que quer "
                         "manter e troque as demais uma única vez.", "local")
        self.menu()

    def menu(self) -> None:
        if self.revelando:
            self.jogo.menu()
            return
        if self.ativo:
            opcoes = [
                (
                    f"{carta} · {'Mantida' if mantida else 'Trocar'}",
                    partial(self.alternar, i),
                    True,
                    "Alterne para trocar." if mantida else "Alterne para manter.",
                )
                for i, (carta, mantida) in enumerate(
                    zip(self.partida.hand, self.partida.held, strict=True)
                )
            ]
            self.jogo.menu(
                *opcoes,
                ("Finalizar mão" if all(self.partida.held) else "Trocar e finalizar", self.finalizar),
            )
            return
        saldo = self.jogo.personagem.ouro
        self.jogo.menu(
            (f"Apostar {APOSTA_CORVO} ouro", self.apostar, saldo >= APOSTA_CORVO,
             f"Saldo: {saldo} ouro" if saldo >= APOSTA_CORVO else "Ouro insuficiente"),
            ("Ver pagamentos", self.pagamentos),
            ("Voltar ao Mercado", self.sair),
        )

    def apostar(self) -> None:
        p = self.jogo.personagem
        if not self.visivel or self.ativo or p.ouro < APOSTA_CORVO:
            return
        self.partida.start_round(APOSTA_CORVO, player_gold=p.ouro)
        p.ouro -= APOSTA_CORVO
        self.iniciar_revelacao()

    def alternar(self, indice: int) -> None:
        if self.ativo and not self.revelando:
            self.partida.toggle_hold(indice)
            self.menu()

    def finalizar(self) -> None:
        if not self.ativo or self.revelando:
            return
        self.partida.draw()
        self.iniciar_revelacao()

    def iniciar_revelacao(self) -> None:
        self.revelando = True
        self.cartas_visiveis = 0
        self.menu()
        self.avancar_revelacao()

    def avancar_revelacao(self) -> None:
        if not self.revelando:
            return
        if self.cartas_visiveis < len(self.partida.hand):
            self.cartas_visiveis += 1
            self.jogo.som("corvo_carta")
            return

        if resultado := self.partida.last_result:
            premio = self.partida.calculate_payout()
            self.jogo.personagem.ouro += premio
            liquido = premio - self.partida.bet
            self.jogo.narrar(
                f"{resultado.label}. Recebeu {premio} ouro. Saldo da rodada: {liquido:+d}.",
                "ganho" if liquido > 0 else "aviso",
            )
            if liquido:
                self.jogo.som("corvo_vitoria" if liquido > 0 else "corvo_derrota")
        self.revelando = False
        self.menu()

    def pagamentos(self) -> None:
        if self.ativo:
            return
        for categoria, multiplicador in PAYTABLE.items():
            self.jogo.narrar(f"{CATEGORY_LABELS[categoria]}: {multiplicador}×")
        self.menu()

    def sair(self) -> None:
        if not self.ativo:
            self.visivel = False
            self.partida = ApostaDoCorvoGame(self.jogo.sorteio)
            self.cartas_visiveis = 0
            self.voltar_ao_mercado()
