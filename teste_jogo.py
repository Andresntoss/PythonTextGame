"""Regressões do ciclo de jogo sem dependência da janela."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from random import Random

from balanceamento import FAIXAS, xp_proximo
from combate import Combate, calcular_dano
from conteudo import SITUACOES
from inimigos import criar_inimigo
from jogo import Jogo
from personagem import Personagem
from salvamento import Salvamento
from guilda import ofertas
from itens import distribuir_pilhas


class SorteioPrevisivel(Random):
    """Seleciona a primeira alternativa e faz os testes de chance passarem."""

    def choice(self, alternativas):
        return alternativas[0]

    def random(self):
        return 0.01


class TesteJogo(unittest.TestCase):
    def escolher(self, jogo: Jogo, prefixo: str) -> None:
        for indice, opcao in enumerate(jogo.opcoes, 1):
            if opcao.habilitada and opcao.texto.startswith(prefixo):
                self.assertTrue(jogo.escolher(str(indice)))
                return
        self.fail(f"{prefixo!r} ausente: {[opcao.texto for opcao in jogo.opcoes]}")

    def escapar(self, tocha: bool = False) -> Jogo:
        jogo = Jogo(SorteioPrevisivel())
        for _ in range(5):
            self.assertTrue(jogo.escolher("1"))
        self.assertEqual(jogo.personagem.vida, 120)
        self.assertEqual(jogo.personagem.atributos["VIT"], 1)
        self.assertFalse(jogo.mundo.pode_navegar)
        if tocha:
            self.escolher(jogo, "Pegar")
            self.escolher(jogo, "Seguir")
        else:
            self.escolher(jogo, "Avançar")
        self.escolher(jogo, "Levantar")
        self.escolher(jogo, "Enfrentar" if tocha else "Esperar")
        if tocha:
            self.vencer(jogo)
        self.escolher(jogo, "Enfrentar")
        self.vencer(jogo)
        self.assertTrue(jogo.mundo.pode_navegar)
        self.assertEqual(jogo.personagem.capacidade, 4)
        self.assertEqual(jogo.personagem.arma, "Espada simples")
        return jogo

    def vencer(self, jogo: Jogo) -> None:
        for _ in range(20):
            if jogo.combate is None:
                return
            for nome in ("Levantar", "Investida", "Ataque forte", "Ataque fraco",
                         "Recobrar", "Golpe especial"):
                if any(o.habilitada and o.texto.startswith(nome) for o in jogo.opcoes):
                    self.escolher(jogo, nome)
                    break
        self.fail("O combate não terminou")

    def resolver_expedicao(self, jogo: Jogo) -> None:
        for _ in range(25):
            if jogo.mundo.expedicao is None and not jogo.mundo.ocupado:
                return
            for nome in ("Deixar", "Enfrentar", "Recolher a corda",
                         "Contornar", "Procurar"):
                if any(o.habilitada and o.texto.startswith(nome) for o in jogo.opcoes):
                    self.escolher(jogo, nome)
                    if jogo.combate:
                        self.vencer(jogo)
                    break
            else:
                self.fail(f"Etapa sem saída: {jogo.opcoes}")
        self.fail("A expedição não terminou")

    def test_duas_rotas_do_prologo(self):
        for tocha in (False, True):
            with self.subTest(tocha=tocha):
                jogo = self.escapar(tocha)
                lutas = [
                    texto for texto in jogo.historico if texto.startswith("Combate")
                ]
                self.assertEqual(len(lutas), 2 if tocha else 1)

    def test_contrato_mochila_banco_e_atributo(self):
        jogo = self.escapar()
        self.escolher(jogo, "Descansar")
        jogo.mundo.viajar("Cidade")
        self.escolher(jogo, "Taverna")
        self.escolher(jogo, "Encontrar o coletor")
        jogo.mundo.viajar("Floresta")
        self.escolher(jogo, "Lv 1–10")
        self.escolher(jogo, "Encontrar o coletor")
        self.resolver_expedicao(jogo)
        self.assertTrue(jogo.mundo.cidade.contrato_pronto)
        self.assertEqual(jogo.personagem.ouro, 0)
        jogo.mundo.viajar("Cidade")
        self.escolher(jogo, "Taverna")
        self.escolher(jogo, "Entregar")
        self.assertEqual(jogo.personagem.ouro, 18)
        self.assertFalse(any(o.texto.startswith("Encontrar") for o in jogo.opcoes))
        self.escolher(jogo, "Voltar")
        jogo.personagem.mochila["Fibra"] = 10
        self.escolher(jogo, "Mercado")
        self.escolher(jogo, "Comprar bolsa")
        self.assertEqual(jogo.personagem.capacidade, 8)
        jogo.mundo.viajar("Esconderijo")
        self.escolher(jogo, "Melhorar atributos")
        forca = jogo.personagem.atributos["FOR"]
        self.escolher(jogo, "FOR")
        self.assertEqual(jogo.personagem.atributos["FOR"], forca + 1)

    def test_expedicao_livre_confirma_xp_sem_ouro(self):
        for regiao in SITUACOES:
            with self.subTest(regiao=regiao):
                jogo = self.escapar()
                self.escolher(jogo, "Descansar")
                jogo.mundo.viajar(regiao)
                self.assertEqual(len(FAIXAS), 5)
                self.assertFalse(jogo.escolher("2"))
                self.escolher(jogo, "Lv 1–10")
                self.escolher(jogo, "Entrar")
                self.resolver_expedicao(jogo)
                self.assertGreater(jogo.personagem.xp, 0)
                self.assertEqual(jogo.personagem.ouro, 0)

    def test_fuga_descarta_recompensas(self):
        jogo = self.escapar()
        jogo.mundo.viajar("Floresta")
        self.escolher(jogo, "Lv 1–10")
        self.escolher(jogo, "Entrar")
        self.escolher(jogo, "Contornar")
        self.escolher(jogo, "Pegar")
        expedicao = jogo.mundo.expedicao
        self.assertGreater(expedicao.xp, 0)
        self.assertTrue(expedicao.saques)
        vida = jogo.personagem.vida
        self.escolher(jogo, "Fugir")
        self.escolher(jogo, "Confirmar")
        self.assertEqual(jogo.personagem.vida, vida)
        self.assertEqual(jogo.personagem.xp, 0)
        self.assertFalse(jogo.personagem.mochila["Erva rara"])

    def test_forrageio_compartilhado_e_venda(self):
        jogo = self.escapar()
        for regiao in SITUACOES:
            jogo.mundo.viajar(regiao)
            self.escolher(jogo, "Forragear")
            self.escolher(jogo, "Pegar")
        self.assertEqual(jogo.mundo.forrageios, 0)
        self.assertEqual(jogo.personagem.ouro, 0)
        self.assertFalse(jogo.escolher("6"))
        jogo.mundo.viajar("Cidade")
        self.escolher(jogo, "Mercado")
        self.escolher(jogo, "Vender itens")
        self.escolher(jogo, "Vender Erva simples")
        self.assertGreater(jogo.personagem.ouro, 0)

    def test_material_magico_torneio_e_recarga(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.descansar()
        p.mochila["Fragmento arcano"] = 1
        jogo.mundo.viajar("Santuário")
        self.escolher(jogo, "Sacrificar")
        self.assertFalse(jogo.mundo.pode_navegar)
        self.assertEqual(p.mochila["Fragmento arcano"], 0)
        self.vencer(jogo)
        self.assertIn("Centelha", p.habilidades)
        self.assertTrue(jogo.mundo.pode_navegar)

        p.descansar()
        jogo.mundo.forrageios = 0
        jogo.mundo.entrar("Floresta")
        expedicao = jogo.mundo.expedicao
        expedicao.vencer_combate(1)
        self.assertEqual(jogo.mundo.forrageios, 3)

    def test_situacao_livre_nao_repete_e_corda_provisoria_funciona(self):
        jogo = self.escapar()
        jogo.mundo.viajar("Floresta")
        self.escolher(jogo, "Lv 1–10")
        self.escolher(jogo, "Entrar")
        primeira = jogo.mundo.expedicao.titulo
        self.escolher(jogo, "Fugir")
        self.escolher(jogo, "Confirmar")
        self.escolher(jogo, "Lv 1–10")
        self.escolher(jogo, "Entrar")
        expedicao = jogo.mundo.expedicao
        self.assertNotEqual(primeira, expedicao.titulo)

        expedicao.saques["Corda"] = 1
        self.assertTrue(expedicao.tem_item("Corda"))
        self.assertFalse(jogo.personagem.mochila["Corda"])

    def test_morte_e_recuperacao_de_nivel(self):
        p = Personagem("Você")
        p.tornar_adulto()
        p.ganhar_xp(50)
        self.assertTrue(p.melhorar("AGI"))
        p.ouro, p.banco, p.capacidade = 25, 50, 8
        perda, ouro = p.morrer()
        self.assertEqual((p.nivel, p.maior_nivel, p.pontos), (1, 2, 0))
        self.assertEqual((ouro, p.ouro, p.banco, p.capacidade), (25, 0, 50, 8))
        self.assertEqual(p.ganhar_xp(perda), 0)
        self.assertEqual(p.atributos["AGI"], 3)
        self.assertEqual(p.ganhar_xp(xp_proximo(2)), 1)
        self.assertEqual(xp_proximo(61), 208010)

    def test_estamina_defesa_furia_e_derrubada(self):
        p = Personagem("Você")
        p.tornar_adulto()
        alvo = criar_inimigo("Vigia", 1, 400, 0, "Lança", "Gibão acolchoado")
        combate = Combate(p, alvo, SorteioPrevisivel())
        combate.rodada("Defender")
        self.assertEqual(p.estamina, 90)
        self.assertEqual(p.furia, 25)
        vida = p.vida
        combate.rodada("Investida")
        self.assertEqual(p.vida, vida)
        self.assertEqual(p.estamina, 40)
        p.estamina = 0
        combate.rodada("Recobrar o fôlego")
        self.assertEqual(p.estamina, 25)
        p.furia = 100
        p_antes = alvo.vida
        combate.rodada("Golpe especial")
        self.assertLess(alvo.vida, p_antes)
        self.assertEqual(p.furia, 25)

    def test_vantagens_e_espaco_compartilhado(self):
        p = Personagem("Você", arma="Espada simples")
        alvo = criar_inimigo("Vigia", 1, 400, 0, armadura="Gibão acolchoado")
        self.assertGreater(calcular_dano(p, alvo, "Ataque forte", False), 40)
        alvo.armadura = "Peitoral de placa"
        self.assertEqual(calcular_dano(p, alvo, "Ataque forte", False), 32)
        self.assertEqual(calcular_dano(p, alvo, "Ataque forte", True), 8)
        p.mochila.update({"Corda": 1, "Erva rara": 1, "Lança": 1})
        self.assertFalse(p.pode_carregar("Pelagem", Counter({"Fibra": 1})))
        self.assertTrue(p.pode_carregar("Corda", Counter({"Fibra": 1})))


    def test_calendario_contrato_antigo_e_mantimentos(self):
        jogo = self.escapar()
        cidade = jogo.mundo.cidade
        calendario = jogo.mundo.calendario
        p = jogo.personagem
        p.ouro = 15
        primeiro = next(c for _, c in ofertas(0, set()) if c.ouro == 25)
        cidade.aceitar(primeiro)
        for semana in range(1, 5):
            p.vida -= 1
            jogo.mundo.descansar()
            self.assertEqual(calendario.semanas, semana)
        self.assertEqual(calendario.ciclo, 1)
        self.assertEqual(calendario.mantimentos, 0)
        self.assertIs(cidade.contrato, primeiro)
        cidade.contrato_pronto = True
        cidade.entregar()
        self.assertEqual(p.ouro, 40)
        self.assertTrue(any(c.ouro == 25 for _, c in ofertas(1, cidade.entregues)))
        jogo.mundo.repor()
        self.assertEqual((p.ouro, calendario.semanas, calendario.mantimentos), (25, 4, 4))

    def test_bandagens_corda_e_furia(self):
        jogo = self.escapar()
        p = jogo.personagem
        jogo.mundo.entrar("Floresta")
        expedicao = jogo.mundo.expedicao
        p.vida = 30
        p.mochila["Bandagem"] = 4
        self.assertIn("35", expedicao.curar())
        self.assertEqual(p.vida, 65)
        p.vida = 40
        expedicao.curar()
        expedicao.curar()
        self.assertEqual(p.mochila["Bandagem"], 1)
        p.vida = 40
        self.assertEqual(expedicao.curar(), "")
        expedicao.saques["Corda"] = 1
        self.assertTrue(expedicao.consumir("Corda"))
        self.assertFalse(expedicao.tem_item("Corda"))
        p.furia = 100
        expedicao.fugir()
        self.assertEqual(p.furia, 0)

    def test_bandagem_no_combate_consome_turno(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.vida = 50
        p.mochila["Bandagem"] = 1
        jogo.mundo.entrar("Floresta")
        alvo = criar_inimigo("Vigia", 1, 200, 0)
        jogo.iniciar_combate(alvo, lambda: None, jogo.mundo.morrer)
        self.escolher(jogo, "Usar Bandagem")
        self.assertEqual(p.vida, 75)
        self.assertEqual(p.mochila["Bandagem"], 0)
        self.assertEqual(p.furia, 25)
        self.assertIn("cura", jogo.sons)

    def test_perfis_e_pilhas_visuais(self):
        from inimigos import adversario_regional
        alvo = adversario_regional("Caverna", "Sentinela de pedra", 10, True)
        self.assertEqual((alvo.tipo_ataque, alvo.tipo_protecao, alvo.vida),
                         ("Contundente", "Placa", 240))
        pilhas = distribuir_pilhas(Counter({"Fibra": 9}), Counter({"Fibra": 2}))
        self.assertEqual([(p.total, p.provisoria) for p in pilhas],
                         [(5, 0), (5, 1), (1, 1)])

    def test_receita_reforcada_e_efeitos_de_venda(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.capacidade = 8
        p.ouro = 71
        p.mochila = Counter({"Seda lunar": 4, "Minério": 3, "Pelagem": 5,
                             "Cristal bruto": 2, "Fibra": 1})
        cidade = jogo.mundo.cidade
        cidade.produzir_mochila()
        self.assertEqual(p.capacidade, 8)
        cidade.negociar("Fibra", 1, False, True)
        cidade.produzir_mochila()
        self.assertEqual((p.capacidade, p.ouro, +p.mochila), (12, 0, Counter()))
        self.assertEqual(jogo.sons[-2:], ["venda", "craft"])

    def test_dois_saves_bardo_e_corrupcao(self):
        jogo = self.escapar()
        p = jogo.personagem
        mundo = jogo.mundo
        p.ouro = 8
        mundo.cidade.taverna()
        self.escolher(jogo, "Pagar 1 ouro")
        mundo.cidade.bardo()
        self.assertEqual(p.ouro, 7)
        mundo.cidade.aceitar(ofertas(0, set())[0][1])
        mundo.cidade.contrato_pronto = True
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            self.assertEqual(saves.resumo(1), "Vazio")
            saves.salvar(1, jogo)
            p.ouro = 23
            saves.salvar(2, jogo)
            um, dois = saves.carregar(1), saves.carregar(2)
            self.assertEqual((um.personagem.ouro, dois.personagem.ouro), (7, 23))
            self.assertEqual(um.local, "Taverna")
            self.assertEqual(um.mundo.cidade.ultima_semana_bardo, 0)
            self.assertTrue(um.mundo.cidade.contrato_pronto)
            um.mundo.cidade.bardo()
            self.assertEqual(um.personagem.ouro, 7)
            um.mundo.entrar("Floresta")
            with self.assertRaises(ValueError):
                saves.salvar(1, um)
            self.assertEqual(saves.carregar(1).personagem.ouro, 7)
            saves.caminho(1).write_text("corrompido", encoding="utf-8")
            self.assertIn("inválido", saves.resumo(1))
            self.assertEqual(saves.carregar(2).personagem.ouro, 23)


if __name__ == "__main__":
    unittest.main()
