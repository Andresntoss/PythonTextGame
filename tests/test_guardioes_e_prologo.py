"""Regressões dos efeitos dos guardiões e da recompensa na cela."""

import unittest
from collections import Counter

from tests.test_jogo import SorteioPrevisivel
from valdorna.jogo import Jogo
from valdorna.nucleo.combate import Combate, calcular_dano
from valdorna.nucleo.guardioes import GUARDIOES
from valdorna.nucleo.personagem import Personagem
from valdorna.regras.magias import MAGIAS, REDUCAO_VEU_PERCENTUAL


class TesteGuardioesEPrologo(unittest.TestCase):
    def combate(self, magia: str) -> Combate:
        jogador = Personagem(nome="Jogador", vida=300, estamina=100, mana=4)
        guardiao = GUARDIOES[magia].criar(10)
        return Combate(jogador, guardiao, SorteioPrevisivel(), magia_guardiao=magia)

    def test_centelha_e_anunciada_no_limiar_e_nao_gasta_estamina(self):
        combate = self.combate("Centelha")
        guardiao = combate.inimigo
        guardiao.vida = guardiao.vida_maxima // 2 + 1
        self.assertNotEqual(combate.escolher_inimigo(), "Centelha")
        guardiao.vida -= 1
        combate.acao_prevista = combate.escolher_inimigo()
        self.assertIn("prepara Centelha", combate.intencao)
        estamina_guardiao = guardiao.estamina
        vida_jogador = combate.jogador.vida
        dano = calcular_dano(guardiao, combate.jogador, "Centelha", True)
        combate.rodada("Defender")
        self.assertEqual(combate.jogador.vida, vida_jogador - dano)
        self.assertEqual(combate.jogador.mana, 4)
        self.assertEqual(guardiao.estamina, estamina_guardiao)
        self.assertTrue(combate.magia_guardiao_usada)
        self.assertNotEqual(combate.acao_prevista, "Centelha")

    def test_guardiao_derrubado_adia_magia_e_guardiao_morto_nao_conjura(self):
        combate = self.combate("Veneno")
        guardiao = combate.inimigo
        guardiao.vida = guardiao.vida_maxima // 2
        guardiao.caido = True
        combate.acao_prevista = combate.escolher_inimigo()
        self.assertEqual(combate.acao_prevista, "Levantar")
        combate.rodada("Ataque fraco")
        self.assertEqual(combate.acao_prevista, "Veneno")
        self.assertFalse(combate.magia_guardiao_usada)
        guardiao.vida = 1
        combate.rodada("Ataque fraco")
        self.assertEqual(guardiao.vida, 0)
        self.assertFalse(combate.magia_guardiao_usada)

    def test_veneno_do_guardiao_atinge_jogador_no_turno_seguinte(self):
        combate = self.combate("Veneno")
        jogador = combate.jogador
        combate.acao_prevista = "Veneno"
        combate.inimigo.atributos["INT"] = 20
        jogador.vida_maxima = 560
        vida = jogador.vida
        combate.rodada("Defender")
        self.assertEqual(jogador.vida, vida)
        self.assertEqual(combate.veneno, 0)
        self.assertEqual(combate.veneno_jogador, MAGIAS["Veneno"].turnos)
        combate.vez_do_jogador("Ataque fraco")
        self.assertEqual(jogador.vida, vida - 40)

    def test_veneno_usa_vida_maxima_e_confere_com_previa(self):
        combate = self.combate("Veneno")
        combate.jogador.atributos["INT"] = 5
        combate.inimigo.vida_maxima = 560
        combate.inimigo.vida = 300
        self.assertIn("23 de dano por turno", combate.detalhe_acao("Veneno"))
        combate.jogador.atributos["INT"] = 20
        combate.veneno = MAGIAS["Veneno"].turnos
        self.assertIn("40 de dano por turno", combate.detalhe_acao("Veneno"))
        for _ in range(3):
            combate.aplicar_veneno()
        self.assertEqual(combate.inimigo.vida, 180)
        self.assertEqual(combate.veneno, 0)

    def test_veneno_letal_impede_o_ataque_do_jogador(self):
        combate = self.combate("Veneno")
        combate.veneno_jogador = 1
        combate.jogador.vida = 1
        vida_guardiao = combate.inimigo.vida
        combate.rodada("Ataque fraco")
        self.assertEqual(combate.jogador.vida, 0)
        self.assertEqual(combate.inimigo.vida, vida_guardiao)
        self.assertIsNone(combate.acao_jogador_pendente)

    def test_veu_do_guardiao_protege_tres_turnos(self):
        combate = self.combate("Véu")
        combate.acao_prevista = "Véu"
        combate.rodada("Ataque fraco")
        self.assertEqual(combate.veu, 0)
        jogador, guardiao = combate.jogador, combate.inimigo
        dano = calcular_dano(jogador, guardiao, "Ataque fraco", False)
        for _ in range(MAGIAS["Véu"].turnos):
            combate.acao_prevista = "Ataque fraco"
            antes = guardiao.vida
            combate.rodada("Ataque fraco")
            self.assertEqual(antes - guardiao.vida, dano * (100 - REDUCAO_VEU_PERCENTUAL) // 100)
        self.assertEqual(combate.veu_inimigo, 0)

    def test_bandagem_aguarda_espaco_e_so_e_recolhida_uma_vez(self):
        jogo = Jogo(SorteioPrevisivel())
        jogador = jogo.personagem
        jogador.mochila = Counter({"Fibra": jogador.capacidade * 5})
        jogo.prologo.cela_vizinha()
        self.assertEqual(jogador.mochila["Bandagem"], 0)
        jogador.mochila.clear()
        jogo.prologo.cela_vizinha()
        jogo.prologo.cela_vizinha()
        self.assertEqual(jogador.mochila["Bandagem"], 1)
