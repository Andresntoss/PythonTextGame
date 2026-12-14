"""Arquivos locais inválidos não impedem o acesso aos outros slots."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from valdorna.persistencia.configuracoes import Configuracoes
from valdorna.persistencia.salvamento import ErroDeSave, Salvamento
from valdorna.ui.janela import Janela, abrir_menu_inicial


class TesteArquivosCorrompidos(unittest.TestCase):
    def test_menu_inicial_abre_com_slot_corrompido(self):
        with TemporaryDirectory() as pasta, patch("valdorna.ui.janela.ttk") as ttk:
            saves = Salvamento(Path(pasta))
            saves.caminho(1).write_bytes(b"\xff")
            abrir_menu_inicial(Mock(), saves)
            self.assertEqual(ttk.Button.call_args_list[1].kwargs["state"], "disabled")
            self.assertIn("Save inválido", ttk.Button.call_args_list[1].kwargs["text"])

    def test_erro_de_recursao_do_decoder_e_tratado(self):
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            caminho = Path(pasta) / "configuracoes.json"
            caminho.write_text("{}", encoding="utf-8")
            saves.caminho(1).write_text("{}", encoding="utf-8")
            with patch("valdorna.persistencia.salvamento.json.load", side_effect=RecursionError):
                with self.assertRaises(ErroDeSave):
                    saves.carregar(1)
            with patch("valdorna.persistencia.configuracoes.json.loads", side_effect=RecursionError):
                self.assertEqual(Configuracoes.carregar(caminho, 10), Configuracoes(10))

    def test_imagem_corvo_e_carregada_e_reduzida_uma_vez(self):
        janela = SimpleNamespace(raiz=Mock(), imagens_corvo={})
        with TemporaryDirectory() as pasta, patch("valdorna.ui.janela.tk.PhotoImage") as imagem:
            caminho = Path(pasta) / "A_hearts.png"
            caminho.touch()
            carta = Janela.imagem_carta_corvo(janela, caminho)
            self.assertIs(carta, Janela.imagem_carta_corvo(janela, caminho))
            imagem.assert_called_once_with(master=janela.raiz, file=str(caminho))
            imagem.return_value.subsample.assert_called_once_with(2, 2)
