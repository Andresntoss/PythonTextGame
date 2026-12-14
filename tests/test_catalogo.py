"""Verifica o registro de missões e equipamentos declarativos."""

import unittest

from valdorna.cenas.especiais import validar_missao
from valdorna.dados.itens import ITENS
from valdorna.dados.missoes.catalogo import MISSOES_ESPECIAIS
from valdorna.dados.missoes.modelos import parte_anterior
from valdorna.dados.modificadores import BASES_MODIFICAVEIS
from valdorna.nucleo.caravana import EQUIPAMENTOS, MERCADORIAS_INCOMUNS
from valdorna.nucleo.guilda import CATALOGO, IDS_CONTRATOS


class TesteCatalogo(unittest.TestCase):
    def test_missoes_registradas_sao_validas(self) -> None:
        ids = [missao["id"] for missao in MISSOES_ESPECIAIS]
        self.assertEqual(len(ids), len(set(ids)))
        for missao in MISSOES_ESPECIAIS:
            with self.subTest(missao=missao["id"]):
                validar_missao(missao)
                anterior = parte_anterior(missao["id"])
                if anterior is not None:
                    self.assertIn(anterior, ids[:ids.index(missao["id"])])

    def test_catalogos_sao_consistentes(self) -> None:
        ids = [item.id for item in ITENS.values()]
        self.assertTrue(all(ids))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(CATALOGO.keys(), IDS_CONTRATOS.keys())
        self.assertEqual(len(IDS_CONTRATOS), len(set(IDS_CONTRATOS.values())))
        self.assertTrue(MERCADORIAS_INCOMUNS)
        for nome in EQUIPAMENTOS:
            self.assertIn(nome, BASES_MODIFICAVEIS[ITENS[nome].categoria])
