"""Cobertura das invariantes de estado, armas e entradas da V6."""

import json
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock

from tests import test_jogo
from valdorna.nucleo.combate import Combate, calcular_dano
from valdorna.nucleo.inimigos import criar_inimigo
from valdorna.persistencia.salvamento import ErroDeSave, Salvamento
from valdorna.jogo import Opcao
from valdorna.ui.janela import COR_FLASH_CRITICO, Janela


class TesteRegressoesV6(unittest.TestCase):
    def test_banco_venda_e_recompensa_revalidam_estado(self) -> None:
        jogo = test_jogo.TesteJogo().escapar()
        p = jogo.personagem
        cidade = jogo.mundo.cidade
        p.ouro = 3
        cidade.transferir(10, True)
        cidade.transferir(-1, True)
        cidade.transferir(1, False)
        self.assertEqual((p.ouro, p.banco), (3, 0))
        p.mochila = Counter({"Espada simples": 1})
        for _ in range(2):
            cidade.negociar("Espada simples", 10, True, True)
        self.assertEqual((p.ouro, p.mochila["Espada simples"]), (13, 0))
        jogo.sorteio.random = lambda: 0.99
        expedicao = SimpleNamespace(
            saques=Counter({"Fibra": 2}), xp=10, contrato=None, objetivo=False,
            titulo="Teste", regiao="Floresta",
        )
        jogo.mundo.expedicao = expedicao
        xp = p.xp
        for _ in range(2):
            jogo.mundo.concluir_expedicao(expedicao)
        self.assertEqual((p.xp - xp, p.mochila["Fibra"]), (10, 2))

    def test_flash_critico_pertence_ao_jogador(self) -> None:
        jogo = test_jogo.TesteJogo().escapar()
        roll = test_jogo.SorteioPrevisivel()
        roll.randint = lambda *_: 20
        p = jogo.personagem
        alvo = criar_inimigo("Teste", 2, 300, 0)
        combate = Combate(p, alvo, roll)
        mensagens = combate.vez_do_jogador("Ataque fraco")
        jogo.narrar_turno(combate, mensagens)
        self.assertEqual(jogo.criticos_do_jogador, 1)
        efeitos_anteriores = len(combate.efeitos)
        jogo.narrar_turno(combate, combate.vez_do_adversario(), efeitos_anteriores)
        self.assertEqual(jogo.criticos_do_jogador, 1)
        self.assertEqual(jogo.sons.count("critico"), 2)

    def test_flash_critico_restabelece_a_cor_sem_mudar_o_tamanho(self) -> None:
        janela = SimpleNamespace(
            raiz=Mock(), moldura_inimigo=Mock(), texto_critico=Mock(),
            cor_moldura_inimigo="cinza", timer_critico=None,
        )
        janela.encerrar_flash_critico = lambda: Janela.encerrar_flash_critico(janela)
        janela.raiz.after.side_effect = ["primeiro", "segundo"]
        Janela.flash_critico(janela)
        Janela.flash_critico(janela)
        janela.raiz.after_cancel.assert_called_once_with("primeiro")
        janela.moldura_inimigo.config.assert_called_with(
            highlightbackground=COR_FLASH_CRITICO, highlightcolor=COR_FLASH_CRITICO,
        )
        janela.texto_critico.place.assert_called_with(relx=0.5, rely=0.5, anchor="center")
        janela.encerrar_flash_critico()
        janela.texto_critico.place_forget.assert_called_once_with()
        janela.moldura_inimigo.config.assert_called_with(
            highlightbackground="cinza", highlightcolor="cinza",
        )
        self.assertIsNone(janela.timer_critico)

    def test_detalhe_por_numero_inclui_opcao_bloqueada(self) -> None:
        executar = Mock()
        bloqueada = Opcao("Lv 11–30", executar, False, "Conclua o primeiro marco.")
        janela = SimpleNamespace(
            detalhe_opcao=Mock(),
            numero_opcao=Mock(),
            jogo=SimpleNamespace(opcoes=[bloqueada]),
        )
        janela.mostrar_detalhe_opcao = lambda opcao: Janela.mostrar_detalhe_opcao(janela, opcao)
        janela.numero_opcao.get.return_value = "1"
        Janela.mostrar_detalhe_digitado(janela)
        janela.detalhe_opcao.config.assert_called_with(
            text="Lv 11–30\nConclua o primeiro marco.", foreground="#475569",
        )
        executar.assert_not_called()
        janela.numero_opcao.get.return_value = "2"
        Janela.mostrar_detalhe_digitado(janela)
        self.assertIn("Passe o mouse", janela.detalhe_opcao.config.call_args.kwargs["text"])

    def test_bardo_em_primeiro_inclusive_depois_de_tocar(self) -> None:
        jogo = test_jogo.TesteJogo().escapar()
        jogo.personagem.ouro = 1
        jogo.mundo.cidade.taverna()
        self.assertEqual(jogo.opcoes[0].texto, "Pagar 1 ouro ao bardo")
        self.assertTrue(jogo.escolher("1"))
        self.assertFalse(jogo.opcoes[0].habilitada)
        self.assertEqual(jogo.personagem.ouro, 0)

    def test_rodinha_solta_o_terminal_e_rola_as_opcoes(self) -> None:
        canvas = Mock()
        terminal = SimpleNamespace(master=None)
        widget = SimpleNamespace(master=SimpleNamespace(master=canvas))
        raiz = Mock()
        janela = SimpleNamespace(raiz=raiz, rolagem_acoes=canvas)
        evento = SimpleNamespace(x_root=20, y_root=25, num=None, delta=-120)
        raiz.winfo_containing.return_value = terminal
        self.assertIsNone(Janela.rolar_opcoes(janela, evento))
        canvas.yview_scroll.assert_not_called()
        raiz.winfo_containing.return_value = widget
        self.assertEqual(Janela.rolar_opcoes(janela, evento), "break")
        canvas.yview_scroll.assert_called_once_with(1, "units")
        evento.num, evento.delta = 4, 0
        self.assertEqual(Janela.rolar_opcoes(janela, evento), "break")
        canvas.yview_scroll.assert_called_with(-1, "units")

    def test_armas_arcanas_e_entrada_validada_do_combate(self) -> None:
        jogo = test_jogo.TesteJogo().escapar()
        p = jogo.personagem
        p.atributos.update(INT=20, DES=16, SOR=10)
        p.arma = "Cajado Arcano | Mana máxima +5"
        p.armadura = None
        p.vida, p.mana = 140, 0
        p.habilidades.add("Centelha")
        alvo = criar_inimigo("Teste", 25, 500, 18)
        combate = Combate(p, alvo, test_jogo.SorteioPrevisivel())
        self.assertEqual((p.mana_maxima, combate.escudo), (55, 100))
        self.assertEqual(combate.rodada("Centelha"), [])
        self.assertEqual(p.mana, 0)
        self.assertEqual(calcular_dano(p, alvo, "Ataque fraco", False), 77)
        self.assertEqual(calcular_dano(p, alvo, "Centelha", False), 160)
        combate.atacar(alvo, p, "Ataque fraco", "Ataque fraco")
        self.assertEqual((p.vida, combate.escudo), (90, 50))
        p.vida = 20
        nova = Combate(p, alvo, test_jogo.SorteioPrevisivel())
        self.assertEqual((nova.escudo, p.mana), (100, 0))
        nova.atacar(alvo, p, "Ataque fraco", "Ataque fraco")
        self.assertEqual((p.vida, nova.escudo), (0, 50))
        p.vida, p.mana = 140, 55
        arma = "Adagas duplas | Crítico +6 p.p."
        p.mochila = Counter({arma: 1})
        self.assertTrue(p.equipar(arma))
        self.assertEqual((p.mana, p.mana_maxima, p.chance_critico), (25, 25, 380))
        p.atributos["SOR"] = 24
        self.assertEqual(p.chance_critico, 500)
        combate = Combate(p, alvo, test_jogo.SorteioPrevisivel())
        combate.atacar(p, alvo, "Centelha", "Ataque fraco")
        self.assertEqual(alvo.vida, 356)

    def test_save_v3_usa_ids_e_protege_o_slot_anterior(self) -> None:
        jogo = test_jogo.TesteJogo().escapar()
        p = jogo.personagem
        p.arma = "Cajado Arcano | Mana máxima +5 +2"
        p.mochila = Counter({"Fibra": 2})
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            original = saves.caminho(1).read_bytes()
            dados = json.loads(original)
            self.assertEqual(dados["versao"], 3)
            self.assertEqual(dados["personagem"]["arma"], {
                "id": "cajado_arcano", "refino": 2, "modificadores": {"mana_maxima": 5},
            })
            self.assertIn("caravana", dados)
            self.assertEqual(saves.carregar(1).personagem.arma, p.arma)
            p.ouro = -1
            with self.assertRaises(ErroDeSave):
                saves.salvar(1, jogo)
            self.assertEqual(saves.caminho(1).read_bytes(), original)
            dados["personagem"]["vida"] = 9999
            saves.caminho(2).write_text(json.dumps(dados), encoding="utf-8")
            carregado = saves.carregar(2).personagem
            self.assertEqual(carregado.vida, carregado.vida_maxima)
