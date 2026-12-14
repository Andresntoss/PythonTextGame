"""Persistência das preferências globais da interface."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from valdorna.persistencia.configuracoes import Configuracoes


class TesteConfiguracoes(unittest.TestCase):
    def test_preferencias_persistem_em_nova_leitura(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "perfil" / "configuracoes.json"
            config = Configuracoes(17, 45, 20, True, True)
            config.salvar(caminho)
            self.assertEqual(Configuracoes.carregar(caminho, 10), config)

            config = Configuracoes(9, 0, 100, False, False)
            config.salvar(caminho)
            self.assertEqual(Configuracoes.carregar(caminho, 10), config)
            self.assertEqual(list(caminho.parent.iterdir()), [caminho])

    def test_arquivo_ausente_ou_invalido_nao_impede_abertura(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "configuracoes.json"
            self.assertEqual(Configuracoes.carregar(caminho, 10), Configuracoes(10))
            caminho.write_text("{", encoding="utf-8")
            self.assertEqual(Configuracoes.carregar(caminho, 10), Configuracoes(10))

    def test_campos_sao_validados_individualmente(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "configuracoes.json"
            caminho.write_text(
                '{"volume": true, "volume_musica": -5, "tamanho_fonte": 50, "mudo": "sim"}',
                encoding="utf-8",
            )
            self.assertEqual(Configuracoes.carregar(caminho, 10), Configuracoes(28, 100, 0))
