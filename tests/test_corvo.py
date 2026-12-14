"""Regressões da mesa do Corvo no Mercado."""

import unittest

from tests import test_jogo
from valdorna.nucleo.aposta_do_corvo import PAYTABLE, Card
from valdorna.ui.recursos import ASSETS


class TesteCorvo(unittest.TestCase):
    def test_rodada_bloqueia_save_e_paga_uma_vez(self) -> None:
        jogo = test_jogo.TesteJogo().escapar()
        jogo.mundo.viajar("Cidade")
        jogo.mundo.cidade.mercado()
        self.assertTrue(any(opcao.texto == "Jogar Aposta do Corvo" for opcao in jogo.opcoes))
        corvo = jogo.mundo.cidade.corvo
        jogo.personagem.ouro = 5
        corvo.abrir()
        corvo.apostar()
        corvo.apostar()
        self.assertEqual(jogo.personagem.ouro, 0)
        self.assertFalse(jogo.pode_salvar)
        self.assertFalse(jogo.mundo.pode_navegar)
        corvo.sair()
        self.assertTrue(corvo.ativo)

        self.assertEqual(corvo.cartas_visiveis, 1)
        self.assertFalse(jogo.opcoes)
        corvo.finalizar()
        while corvo.revelando:
            corvo.avancar_revelacao()
        self.assertEqual(jogo.sons.count("corvo_carta"), 5)
        corvo.partida.hand = [Card(rank, "spades") for rank in ("10", "J", "Q", "K", "A")]
        corvo.partida.set_holds(range(5))
        corvo.finalizar()
        corvo.finalizar()
        self.assertFalse(jogo.pode_salvar)
        self.assertEqual(jogo.personagem.ouro, 0)
        while corvo.revelando:
            corvo.avancar_revelacao()
        corvo.avancar_revelacao()
        self.assertEqual(jogo.sons.count("corvo_carta"), 10)
        self.assertEqual(jogo.sons.count("corvo_vitoria"), 1)
        self.assertTrue(jogo.pode_salvar)
        self.assertEqual(jogo.personagem.ouro, 375)

    def test_tabela_e_cartas_disponiveis(self) -> None:
        self.assertEqual(PAYTABLE["full_house"], 7)
        self.assertEqual(PAYTABLE["flush"], 5)
        jogo = test_jogo.TesteJogo().escapar()
        deck = jogo.mundo.cidade.corvo.partida.build_deck()
        self.assertEqual(len(set(deck)), 52)
        for card in deck:
            self.assertTrue((ASSETS / "cartas_corvo" / f"{card.rank}_{card.suit}.png").is_file())
