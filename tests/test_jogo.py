"""Regressões do ciclo de jogo sem dependência da janela."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from random import Random

from valdorna.regras.balanceamento import FAIXAS, xp_proximo
from valdorna.nucleo.combate import Combate, calcular_dano
from valdorna.dados.conteudo import SITUACOES
from valdorna.nucleo.inimigos import criar_inimigo
from valdorna.jogo import Jogo
from valdorna.nucleo.personagem import Personagem
from valdorna.persistencia.salvamento import Salvamento
from valdorna.nucleo.guilda import CATALOGO, ofertas
from valdorna.nucleo.inventario import distribuir_pilhas


class SorteioPrevisivel(Random):
    """Seleciona a primeira alternativa e faz os testes de chance passarem."""

    def choice(self, alternativas):
        return alternativas[0]

    def sample(self, population, k):
        return list(population[:k])

    def randint(self, a, b):
        return (a + b + 1) // 2

    def random(self):
        return 0.01

    def randrange(self, start, stop=None, step=1):
        if stop is None and start == 1000:
            return 999
        return super().randrange(start, stop, step)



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
        self.assertEqual(jogo.personagem.vida, 140)
        self.assertEqual(jogo.personagem.atributos["VIT"], 2)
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
                    jogo.responder_adversario()
                    break
        self.fail("O combate não terminou")

    def resolver_expedicao(self, jogo: Jogo) -> None:
        for _ in range(25):
            if jogo.mundo.expedicao is None and not jogo.mundo.ocupado:
                return
            for nome in ("Deixar", "Enfrentar", "Recolher a corda",
                         "Contornar", "Seguir pelo terreno", "Dar a volta",
                         "Desviar pela", "Tomar o caminho", "Procurar"):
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
        cidade = jogo.mundo.cidade
        self.assertIn("Contrato aceito: Encontrar o coletor. Vá até Floresta.", jogo.historico)
        self.assertEqual(cidade.resumo_contrato(), "Encontrar o coletor\nDestino · Floresta")
        jogo.mundo.viajar("Floresta")
        self.escolher(jogo, "Lv 1–10")
        self.escolher(jogo, "Encontrar o coletor")
        self.resolver_expedicao(jogo)
        self.assertTrue(cidade.contrato_pronto)
        self.assertIn("Entregue na Taverna da Guilda", cidade.resumo_contrato())
        self.assertEqual(jogo.personagem.ouro, 0)
        jogo.mundo.viajar("Cidade")
        self.escolher(jogo, "Taverna")
        self.escolher(jogo, "Entregar")
        self.assertEqual(jogo.personagem.ouro, 18)
        self.assertEqual(cidade.resumo_contrato(), "Nenhum contrato ativo")
        self.assertFalse(any(o.texto.startswith("Encontrar") for o in jogo.opcoes))
        self.escolher(jogo, "Voltar")
        jogo.personagem.mochila["Fibra"] = 7
        self.escolher(jogo, "Mercado")
        self.escolher(jogo, "Comprar bolsa")
        self.assertEqual(jogo.personagem.capacidade, 8)
        self.assertEqual(jogo.personagem.mochila["Fibra"], 0)
        jogo.mundo.viajar("Esconderijo")
        self.escolher(jogo, "Melhorar atributos")
        forca = jogo.personagem.atributos["FOR"]
        self.escolher(jogo, "FOR")
        self.assertEqual(jogo.personagem.atributos["FOR"], forca + 1)

    def test_caravana_ultima_semana_estoque_e_compra_salva(self):
        from valdorna.nucleo.caravana import preco_caravana

        jogo = self.escapar()
        cidade = jogo.mundo.cidade
        cidade.abrir()
        self.assertFalse(any(o.texto == "Caravana Mercante" for o in jogo.opcoes))
        jogo.mundo.calendario.semanas = 3
        cidade.abrir()
        self.escolher(jogo, "Caravana Mercante")
        estoque = cidade.estoque_caravana
        ofertas = estoque.ofertas.copy()
        self.assertEqual(len(ofertas), 5)
        cidade.abrir()
        self.escolher(jogo, "Caravana Mercante")
        self.assertEqual(estoque.ofertas, ofertas)

        p = jogo.personagem
        p.mochila.clear()
        p.ouro = 1000
        nome = ofertas[0]
        preco = preco_caravana(nome)
        cidade.comprar_caravana(0)
        cidade.comprar_caravana(0)
        self.assertEqual((p.ouro, p.mochila[nome]), (1000 - preco, 1))
        self.assertIsNone(estoque.ofertas[0])
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            novo = saves.carregar(1)
            self.escolher(novo, "Caravana Mercante")
            self.assertEqual(novo.mundo.cidade.estoque_caravana.ofertas, [None, *ofertas[1:]])
            novo.mundo.calendario.semanas = 4
            self.assertFalse(novo.mundo.cidade.caravana_disponivel())
            novo.mundo.calendario.semanas = 7
            novo.mundo.cidade.caravana()
            estoque_novo = novo.mundo.cidade.estoque_caravana
            self.assertEqual(estoque_novo.ciclo, 1)
            self.assertTrue(all(estoque_novo.ofertas))

    def test_caravana_remove_comuns_de_estoques_ja_salvos(self):
        from valdorna.dados.itens import dados_item
        from valdorna.nucleo.caravana import EstoqueCaravana

        estoque = EstoqueCaravana()
        dados = {
            "semente": 123, "ciclo": 0,
            "ofertas": ["Erva simples", None, "Seda lunar", "Minério", "Bandagem"],
        }
        estoque.restaurar(dados, 0)
        ofertas = estoque.ofertas.copy()
        self.assertEqual(ofertas[1:4], [None, "Seda lunar", "Minério"])
        for vaga in (0, 4):
            self.assertEqual(dados_item(ofertas[vaga]).raridade, "Incomum")
        estoque.restaurar(dados, 0)
        self.assertEqual(estoque.ofertas, ofertas)
        for ciclo in range(1, 10):
            estoque.preparar(ciclo)
            self.assertTrue(all(dados_item(nome).raridade != "Comum" for nome in estoque.ofertas))

    def test_modificadores_refino_tetos_e_arma_guardada(self):
        from valdorna.regras.balanceamento import chance_critico, chance_esquiva
        from valdorna.dados.itens import bonus_equipamento, separar_refino
        from valdorna.nucleo.caravana import preco_caravana
        from valdorna.nucleo.refino import tentar

        jogo = self.escapar()
        p = jogo.personagem
        p.mochila.clear()
        arma = "Lança | Crítico +4 p.p."
        vida = "Colete de couro | Vida máxima +40 PV"
        mana = "Gibão acolchoado | Mana máxima +5"
        p.mochila.update({arma: 1, vida: 1, mana: 1})
        atual, teto = p.vida, p.vida_maxima
        self.assertTrue(p.equipar(vida))
        self.assertEqual((p.vida, p.vida_maxima), (atual, teto + 40))
        p.vida = p.vida_maxima
        mana_atual, mana_base = p.mana, p.mana_maxima
        self.assertTrue(p.equipar(mana))
        self.assertEqual((p.vida, p.vida_maxima), (teto, teto))
        self.assertEqual((p.mana, p.mana_maxima), (mana_atual, mana_base + 5))
        self.assertTrue(p.equipar(arma))
        self.assertEqual(preco_caravana(vida), 60)
        self.assertEqual(preco_caravana("Seda lunar"), 42)
        self.assertEqual(chance_critico(100, 6), 250)
        self.assertEqual(chance_esquiva(100, 6), 500)

        p.mochila.clear()
        p.mochila["Fibra"] = 1
        self.assertTrue(tentar(p, Counter({"Fibra": 1}), jogo.sorteio))
        refinada = f"{arma} +1"
        self.assertEqual(separar_refino(p.arma), (arma, 1))
        self.assertEqual(bonus_equipamento(p.arma, "Crítico"), 4)
        p.mochila["Maça"] = 1
        self.assertTrue(p.equipar("Maça"))
        jogo.mundo.capacidade_bau = 2
        jogo.mundo.transferir_bau(refinada, True)
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            novo = saves.carregar(1)
            self.assertIn(refinada, novo.mundo.bau)
            self.assertEqual(novo.personagem.mana_maxima, mana_base + 5)

    def test_xp_da_arma_e_fixado_no_inicio_do_combate(self):
        from valdorna.regras.balanceamento import xp_encontro
        from valdorna.dados.conteudo import Evento

        jogo = self.escapar()
        personagem = jogo.personagem
        jogo.mundo.viajar("Floresta")
        self.escolher(jogo, "Lv 1–10")
        self.escolher(jogo, "Entrar")
        expedicao = jogo.mundo.expedicao
        evento = Evento("Encontro de teste.", (), inimigo="Lobo acuado")
        expedicao.eventos = (evento, *expedicao.eventos[1:])
        personagem.arma = "Lança | XP de combate +10%"
        expedicao.combater()
        nivel = jogo.combate.inimigo.nivel
        xp = xp_encontro(nivel, personagem.nivel, "comum")
        personagem.arma = "Lança"
        jogo.combate.inimigo.vida = 1
        self.escolher(jogo, "Ataque fraco")
        self.assertEqual(expedicao.xp, xp * 110 // 100)
        self.assertEqual(personagem.xp, 0)

    def test_recompensa_modificada_fica_guardada_na_guilda(self):
        from valdorna.dados.missoes.catalogo import CATACUMBAS_DO_ECO
        from valdorna.dados.modificadores import separar_modificadores

        jogo = self.escapar()
        jogo.personagem.maior_nivel = 9
        jogo.personagem.mochila.clear()
        jogo.personagem.mochila["Fibra"] = 20
        especiais = jogo.mundo.especiais
        especiais.iniciar(CATACUMBAS_DO_ECO)
        especiais.entrar("ideal")
        self.escolher(jogo, "Concluir missão")
        peca = next(nome for nome in especiais.pendentes if nome.startswith("Lança | "))
        self.assertEqual(len(separar_modificadores(peca)[1]), 1)
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            novo = saves.carregar(1)
            self.assertEqual(novo.mundo.especiais.pendentes[peca], 1)

    def test_bau_compra_melhorias_limites_e_save(self):
        jogo = self.escapar()
        mundo = jogo.mundo
        p = jogo.personagem
        p.ouro = 135
        self.escolher(jogo, "Baú")
        self.escolher(jogo, "Comprar baú")
        self.assertEqual((mundo.capacidade_bau, p.ouro), (2, 105))

        p.mochila.clear()
        p.mochila.update({"Espada simples +2": 1, "Fibra": 6})
        self.escolher(jogo, "Guardar itens")
        self.escolher(jogo, "Guardar 1 Espada simples +2")
        for _ in range(5):
            self.escolher(jogo, "Guardar 1 Fibra")
        self.assertFalse(mundo.pode_transferir_bau("Fibra", True))
        self.assertEqual(p.mochila["Fibra"], 1)

        p.mochila.clear()
        p.mochila["Pelagem"] = 20
        self.assertFalse(mundo.pode_transferir_bau("Espada simples +2", False))
        mundo.transferir_bau("Espada simples +2", False)
        self.assertEqual(mundo.bau["Espada simples +2"], 1)

        p.mochila.clear()
        p.mochila.update({"Fibra": 5, "Pelagem": 2})
        mundo.melhorar_bau()
        self.assertEqual((mundo.capacidade_bau, p.ouro), (4, 60))
        self.assertFalse(p.mochila)
        p.mochila.update({"Fibra": 7, "Minério": 3, "Cristal bruto": 1})
        mundo.melhorar_bau()
        self.assertEqual((mundo.capacidade_bau, p.ouro), (6, 0))
        self.assertFalse(p.mochila)

        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            novo = saves.carregar(1)
            self.assertEqual(novo.mundo.capacidade_bau, 6)
            self.assertEqual(novo.mundo.bau, {"Espada simples +2": 1, "Fibra": 5})
            novo.mundo.transferir_bau("Espada simples +2", False)
            self.assertEqual(novo.personagem.mochila["Espada simples +2"], 1)
            self.assertEqual(novo.mundo.bau, {"Fibra": 5})
            dados = saves.exportar(jogo)
            dados.pop("capacidade_bau")
            dados.pop("bau")
            saves.caminho(2).write_text(json.dumps(dados), encoding="utf-8")
            antigo = saves.carregar(2)
            self.assertEqual(antigo.mundo.capacidade_bau, 0)
            self.assertFalse(antigo.mundo.bau)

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
        self.assertFalse(jogo.personagem.mochila["Erva simples"])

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
        p.mochila["Seda lunar"] = 2
        jogo.mundo.viajar("Santuário")
        self.escolher(jogo, "Torneio da Centelha")
        self.escolher(jogo, "Enfrentar Guardião da Centelha")
        self.assertFalse(jogo.opcoes[1].habilitada)
        self.escolher(jogo, "Pagar 2 Sedas")
        self.assertFalse(jogo.mundo.pode_navegar)
        self.assertEqual(p.mochila["Seda lunar"], 0)
        self.assertGreaterEqual(jogo.combate.inimigo.vida, 230)
        jogo.combate.inimigo.vida = 1
        self.vencer(jogo)
        self.assertIn("Centelha", p.habilidades)
        self.assertTrue(jogo.mundo.pode_navegar)

        p.descansar()
        jogo.mundo.forrageios = 0
        jogo.mundo.entrar("Floresta")
        expedicao = jogo.mundo.expedicao
        expedicao.vencer_combate(1)
        self.assertEqual(jogo.mundo.forrageios, 3)

    def test_torneio_aceita_fragmento_sem_gastar_sedas(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.mochila.update({"Seda lunar": 2, "Fragmento arcano": 1})
        jogo.mundo.viajar("Santuário")
        self.escolher(jogo, "Torneio da Centelha")
        self.escolher(jogo, "Enfrentar Guardião do Véu")
        self.assertTrue(all(opcao.habilitada for opcao in jogo.opcoes[:2]))
        self.escolher(jogo, "Voltar aos guardiões")
        self.assertEqual((p.mochila["Seda lunar"], p.mochila["Fragmento arcano"]), (2, 1))
        self.escolher(jogo, "Enfrentar Guardião do Véu")
        self.escolher(jogo, "Pagar 1 Fragmento")
        self.assertEqual(jogo.combate.inimigo.nome, "Guardião do Véu")
        self.assertEqual((p.mochila["Seda lunar"], p.mochila["Fragmento arcano"]), (2, 0))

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
        self.assertEqual(p.estamina, p.estamina_maxima - 10)
        self.assertEqual(p.furia, 25)
        vida = p.vida
        combate.rodada("Investida")
        self.assertEqual(p.vida, vida)
        self.assertEqual(p.estamina, p.estamina_maxima - 60)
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
        p.mochila.update({"Corda": 1, "Erva simples": 1, "Lança": 1})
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
        self.assertIn("45", expedicao.curar())
        self.assertEqual(p.vida, 75)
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

    def test_bandagem_no_combate_preserva_turno(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.vida = 50
        p.furia = 0
        p.mochila["Bandagem"] = 1
        jogo.mundo.entrar("Floresta")
        alvo = criar_inimigo("Vigia", 1, 200, 0)
        jogo.iniciar_combate(alvo, lambda: None, jogo.mundo.morrer)
        self.escolher(jogo, "Usar Bandagem")
        self.assertEqual(p.vida, 95)
        self.assertEqual(p.mochila["Bandagem"], 0)
        self.assertEqual(p.furia, 0)
        self.assertEqual(jogo.rodada, 0)
        self.assertIn("cura", jogo.sons)

    def test_perfis_e_pilhas_visuais(self):
        from valdorna.nucleo.inimigos import adversario_regional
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

    def test_quatro_slots_sao_independentes(self):
        jogo = self.escapar()
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            for slot in (1, 2, 3, 4):
                self.assertEqual(saves.resumo(slot), "Vazio")
                jogo.personagem.nome = f"Campanha {slot}"
                jogo.personagem.ouro = slot * 10
                saves.salvar(slot, jogo)
            self.assertEqual(
                [saves.carregar(slot).personagem.ouro for slot in (1, 2, 3, 4)],
                [10, 20, 30, 40],
            )
            self.assertIn("Campanha 3", saves.resumo(3))
            self.assertIn("Campanha 4", saves.resumo(4))
            self.assertRaises(ValueError, saves.caminho, 5)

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


    def test_origens_trilha_e_estamina_do_prologo(self):
        jogo = Jogo(SorteioPrevisivel())
        self.assertEqual(jogo.trilha, "journey")
        self.escolher(jogo, "Nascer")
        for _ in range(3):
            self.assertEqual(len(jogo.opcoes), 5)
            self.assertTrue(jogo.escolher("5"))
        self.assertEqual(jogo.personagem.origem, "itinerante")
        self.assertEqual(jogo.cores.count("poema"), 3)
        self.escolher(jogo, "Começar")
        self.assertEqual((jogo.trilha, jogo.personagem.estamina), ("title", 50))

    def test_mana_magia_pocao_descanso_e_meditacao(self):
        jogo = self.escapar()
        p = jogo.personagem
        self.assertEqual(p.mana_maxima, 5 + p.atributos["INT"])
        self.assertEqual(p.mana, p.mana_maxima)
        p.habilidades.add("Centelha")
        p.mana = 8
        p.mochila["Poção de mana"] = 4
        jogo.mundo.entrar("Floresta")
        alvo = criar_inimigo("Vigia", 1, 400, 0)
        jogo.iniciar_combate(alvo, lambda: None, jogo.mundo.morrer)
        estamina = p.estamina
        self.escolher(jogo, "Centelha")
        jogo.responder_adversario()
        self.assertEqual((p.mana, p.estamina), (0, estamina))
        self.assertEqual(alvo.vida, 400 - 10 * (6 + p.atributos["INT"] // 2))
        for _ in range(3):
            p.mana = 0
            p.vida = p.vida_maxima
            jogo.menu_combate()
            self.escolher(jogo, "Beber Poção")
            self.assertEqual(p.mana, min(10, p.mana_maxima))
        p.mana = 0
        self.assertFalse(jogo.mundo.expedicao.pocoes.disponivel(p))
        jogo.encerrar_combate()
        jogo.mundo.expedicao.fugir()
        p.atributos["INT"] = 6
        p.mana = 3
        jogo.mundo.descansar()
        self.assertEqual(p.mana, 8)
        jogo.mundo.descansar()
        self.assertEqual(p.mana, 11)
        p.mana = 8
        p.mochila["Seda lunar"] = 1
        jogo.mundo.meditar()
        self.assertEqual((p.mana, p.mochila["Seda lunar"]), (p.mana_maxima, 0))

    def test_d20_minimo_chance_e_rolagem_unica(self):
        from valdorna.regras.balanceamento import alvo_prova, chance_prova
        self.assertIsNone(alvo_prova(5, 6, 14))
        self.assertEqual(chance_prova(alvo_prova(7, 6, 14)), 45)
        self.assertEqual(chance_prova(alvo_prova(11, 6, 14)), 80)
        jogo = self.escapar()
        jogo.mundo.entrar("Floresta")
        exp = jogo.mundo.expedicao
        atributo = exp.evento.atributo
        jogo.personagem.atributos[atributo] = 0
        exp.testar_atributo()
        self.assertEqual(exp.xp, 0)
        jogo.personagem.atributos[atributo] = 10
        exp.testar_atributo()
        self.assertIsNotNone(jogo.prova_pendente)
        self.assertEqual(exp.xp, 0)
        self.assertFalse(jogo.escolher("1"))
        jogo.cancelar_dado()
        self.assertIsNone(jogo.rolar_dado())
        exp.testar_atributo()
        self.assertIsNotNone(jogo.rolar_dado())
        self.assertIsNone(jogo.rolar_dado())
        self.assertGreater(exp.xp, 0)

    def test_capitulo_tres_marcos_e_cinco_etapas(self):
        jogo = self.escapar()
        p = jogo.personagem
        capitulo = jogo.capitulo
        self.assertFalse(capitulo.opcoes_guilda()[0][2])
        for atributo in p.atributos:
            p.atributos[atributo] = 20
        p.recalcular_vida()
        p.descansar()
        p.ganhar_xp(sum(xp_proximo(nivel) for nivel in range(1, 10)))
        jogo.mundo.cidade.taverna()
        self.escolher(jogo, "História")
        p.ouro = 20
        self.escolher(jogo, "Conversar com o barqueiro")
        self.escolher(jogo, "Pagar 20 moedas")
        self.assertEqual(p.ouro, 0)
        self.escolher(jogo, "Ler bilhete 2")
        self.escolher(jogo, "Abrir a porta azul")
        self.escolher(jogo, "Enfrentar o chefe")
        self.vencer(jogo)
        self.escolher(jogo, "Levar os indícios")
        self.assertEqual(capitulo.concluidos, 1)
        p.descansar()
        jogo.mundo.regiao("Floresta")
        self.escolher(jogo, "Lv 11–30")
        self.escolher(jogo, "Entrar")
        self.assertEqual(len(jogo.mundo.expedicao.eventos), 5)
        jogo.mundo.expedicao.fugir()
        self.assertEqual(len([c for _, c in ofertas(0, set(), True) if c.faixa == 1]), 6)
        p.ganhar_xp(sum(xp_proximo(nivel) for nivel in range(p.nivel, 20)))
        jogo.mundo.cidade.taverna()
        self.escolher(jogo, "História")
        self.escolher(jogo, "Investigar o depósito")
        self.escolher(jogo, "Mostrar a ordem")
        self.escolher(jogo, "Guardar as coordenadas")
        self.assertEqual(capitulo.concluidos, 2)
        p.ganhar_xp(sum(xp_proximo(nivel) for nivel in range(p.nivel, 30)))
        p.descansar()
        jogo.mundo.cidade.taverna()
        self.escolher(jogo, "História")
        self.escolher(jogo, "Conversar com o cozinheiro")
        self.escolher(jogo, "Preparar a fuga do cozinheiro")
        self.escolher(jogo, "Usar a passagem")
        jogo.sorteio.randint = lambda a, b: 20
        self.escolher(jogo, "Esperar o clarão")
        self.assertTrue(jogo.rolar_dado().passou)
        self.escolher(jogo, "Enfrentar o comandante")
        self.vencer(jogo)
        self.escolher(jogo, "Escoltar o cozinheiro")
        self.escolher(jogo, "Voltar à Guilda")
        self.assertTrue({"originais", "testemunho_cozinheiro"} <= capitulo.resultados)
        self.escolher(jogo, "Apresentar as provas")
        self.assertTrue(any("suspende os acordos" in linha for linha in jogo.historico))
        self.assertEqual(capitulo.concluidos, 3)
        self.assertEqual(capitulo.opcoes_guilda(), [])

    def test_capitulo_testemunha_abre_recibo_e_persiste(self):
        jogo = self.escapar()
        personagem = jogo.personagem
        personagem.atributos["FOR"] = 20
        personagem.descansar()
        personagem.ganhar_xp(sum(xp_proximo(nivel) for nivel in range(1, 20)))
        capitulo = jogo.capitulo
        capitulo.iniciar()
        capitulo.portas()
        self.escolher(jogo, "Abrir a porta azul")
        self.escolher(jogo, "Soltar o carregador")
        self.vencer(jogo)
        self.escolher(jogo, "Levar os indícios")
        self.assertEqual(capitulo.resultados, {"testemunha_cais"})

        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            dados = saves.exportar(jogo)
            dados.pop("resultados_capitulo")
            saves.caminho(2).write_text(json.dumps(dados), encoding="utf-8")
            self.assertFalse(saves.carregar(2).capitulo.resultados)

            novo = saves.carregar(1)
            self.assertEqual(novo.capitulo.resultados, {"testemunha_cais"})
            novo.capitulo.iniciar()
            self.escolher(novo, "Investigar o depósito")
            self.escolher(novo, "Pedir à testemunha")
            self.escolher(novo, "Levar o recibo")
            self.escolher(novo, "Guardar as coordenadas")
            self.assertEqual(
                novo.capitulo.resultados,
                {"testemunha_cais", "recibo", "chefe_colaborou"},
            )

    def test_capitulo_alerta_e_audiencia_com_ou_sem_originais(self):
        for interceptar in (False, True):
            with self.subTest(interceptar=interceptar):
                jogo = self.escapar()
                personagem = jogo.personagem
                personagem.atributos["FOR"] = 80
                personagem.atributos["VIT"] = 50
                personagem.recalcular_vida()
                personagem.descansar()
                personagem.ganhar_xp(sum(xp_proximo(nivel) for nivel in range(1, 30)))
                capitulo = jogo.capitulo
                capitulo.concluidos = 2
                capitulo.resultados.update({"recibo", "chefe_colaborou"})
                capitulo.iniciar()
                self.escolher(jogo, "Avançar pela entrada")
                for _ in range(2):
                    self.vencer(jogo)
                self.escolher(jogo, "Enfrentar o comandante")
                self.vencer(jogo)
                self.assertNotIn("originais", capitulo.visitados)
                if interceptar:
                    self.escolher(jogo, "Interceptar o mensageiro")
                self.escolher(jogo, "Voltar à Guilda")
                self.assertEqual("originais" in capitulo.resultados, interceptar)
                with TemporaryDirectory() as pasta:
                    saves = Salvamento(Path(pasta))
                    saves.salvar(1, jogo)
                    novo = saves.carregar(1)
                    self.assertEqual(novo.capitulo.resultados, capitulo.resultados)
                    self.escolher(novo, "Apresentar as provas")
                    frase = "suspende os acordos" if interceptar else "atribui as ordens"
                    self.assertTrue(any(frase in linha for linha in novo.historico))

    def test_musica_por_entrega_e_rejeicao_de_save_antigo(self):
        jogo = self.escapar()
        cidade = jogo.mundo.cidade
        cidade.aceitar(CATALOGO["Ecos do lar"])
        self.assertNotIn("echoes", jogo.musicas)
        cidade.contrato_pronto = True
        cidade.entregar()
        self.assertIn("echoes", jogo.musicas)
        jogo.mundo.esconderijo()
        jogo.mundo.escolher_musica("echoes")
        with TemporaryDirectory() as pasta:
            salva = Salvamento(Path(pasta))
            salva.salvar(1, jogo)
            nova = salva.carregar(1)
            self.assertEqual(nova.trilha_esconderijo, "echoes")
            dados = salva.exportar(jogo)
            dados["versao"] = 1
            for campo in ("mana", "origem"):
                dados["personagem"].pop(campo)
            for campo in ("capitulo", "provas", "musicas", "trilha"):
                dados.pop(campo)
            salva.caminho(2).write_text(json.dumps(dados), encoding="utf-8")
            self.assertEqual(salva.resumo(2), "Save inválido ou inacessível")
            with self.assertRaisesRegex(ValueError, "incompatível"):
                salva.carregar(2)


    def test_esquiva_sem_furia_e_critico(self):
        from valdorna.regras.balanceamento import chance_critico, chance_esquiva
        self.assertEqual(chance_esquiva(34), 306)
        self.assertEqual(chance_critico(23), 250)
        sorteio = SorteioPrevisivel()
        sorteio.randrange = lambda *args: 0
        p = Personagem("Você", atributos={"AGI": 10, "SOR": 10, "DES": 10,
                                          "INT": 2, "VIT": 2, "FOR": 4})
        p.tornar_adulto()
        alvo = criar_inimigo("Adversário", 1, 160, 0)
        combate = Combate(p, alvo, sorteio)
        combate.rodada("Ataque fraco")
        self.assertEqual(alvo.vida, 115)
        self.assertEqual((p.vida, p.furia), (p.vida_maxima, 0))
        self.assertEqual(combate.efeitos, ["critico", "esquiva"])

    def test_expedicoes_altas_regioes_e_recompensa_provisoria(self):
        for regiao in SITUACOES:
            with self.subTest(regiao=regiao):
                jogo = self.escapar()
                jogo.capitulo.concluidos = 1
                jogo.personagem.atributos["VIT"] = 20
                jogo.personagem.recalcular_vida()
                jogo.personagem.descansar()
                anterior = jogo.personagem.xp
                jogo.mundo.entrar(regiao, faixa=1)
                self.assertEqual(jogo.mundo.expedicao.nivel, 11)
                self.assertEqual(len(jogo.mundo.expedicao.eventos), 5)
                self.resolver_expedicao(jogo)
                self.assertGreater(jogo.personagem.xp, anterior)
                self.assertEqual(jogo.personagem.ouro, 0)

    def test_abertura_corta_uma_vez_e_dano_fatal_reinicia(self):
        from valdorna.regras.balanceamento import AGILIDADE_ABERTURA, DANO_ABERTURA

        jogo = Jogo(SorteioPrevisivel())
        for _ in range(5):
            self.assertTrue(jogo.escolher("1"))
        p = jogo.personagem
        p.atributos["AGI"] = AGILIDADE_ABERTURA - 1
        self.escolher(jogo, "Avançar sem a tocha")
        vida = p.vida
        self.escolher(jogo, "Passar pela abertura")
        self.escolher(jogo, "Voltar ao corredor")
        self.escolher(jogo, "Passar pela abertura")
        self.assertEqual(p.vida, vida - DANO_ABERTURA)

        jogo.prologo.tentar_de_novo()
        self.escolher(jogo, "Avançar sem a tocha")
        p.vida = 1
        self.escolher(jogo, "Passar pela abertura")
        self.assertEqual((p.vida, jogo.mortes), (0, 1))
        self.assertIsNone(jogo.combate)
        self.escolher(jogo, "Tentar de novo")
        self.assertEqual(p.vida, p.vida_maxima)
        self.assertFalse(jogo.prologo.cortou_na_abertura)

        p.vida = 1
        self.escolher(jogo, "Avançar sem a tocha")
        self.assertEqual((p.vida, jogo.mortes), (0, 2))
        self.assertTrue(jogo.opcoes[0].texto.startswith("Tentar de novo"))

    def test_brasao_opcional_persiste_e_muda_a_fala_do_cais(self):
        for examinar in (False, True):
            with self.subTest(examinar=examinar), TemporaryDirectory() as pasta:
                jogo = Jogo(SorteioPrevisivel())
                for _ in range(5):
                    self.assertTrue(jogo.escolher("1"))
                if examinar:
                    self.escolher(jogo, "Examinar a parede")
                jogo.prologo.escapar()
                jogo.personagem.ganhar_xp(sum(xp_proximo(n) for n in range(1, 10)))
                saves = Salvamento(Path(pasta))
                saves.salvar(1, jogo)
                novo = saves.carregar(1)
                self.assertEqual(novo.prologo.viu_brasao, examinar)
                novo.capitulo.iniciar()
                texto = "Você reconhece o brasão" if examinar else "É a marca das caravanas"
                self.assertIn(texto, novo.historico[-1])
                self.escolher(novo, "Avançar ao entreposto")
                self.escolher(novo, "Voltar ao cais")
                self.escolher(novo, "Conversar com o barqueiro")
                novo.personagem.ouro = 20
                novo.capitulo.barqueiro()
                self.escolher(novo, "Pagar 20")
                self.assertFalse(any(o.texto.startswith("Voltar") for o in novo.opcoes))

    def test_d20_do_ataque_tem_criticos_equivalentes_e_queda(self):
        p = Personagem("Você")
        p.tornar_adulto()
        p.atributos["SOR"] = 20
        alvo = criar_inimigo("Alvo", 1, 400, 0)
        sorteio = SorteioPrevisivel()
        combate = Combate(p, alvo, sorteio)
        sorteio.randrange = lambda *args: 0
        base = calcular_dano(p, alvo, "Ataque forte", False)
        for dado, fator in ((19, 150), (20, 150), (1, 75)):
            sorteio.randint = lambda a, b: dado
            alvo.vida = alvo.vida_maxima
            combate.atacar(p, alvo, "Ataque forte", "")
            self.assertEqual(alvo.vida_maxima - alvo.vida, (base * fator + 50) // 100)
            self.assertEqual(p.caido, dado == 1)

    def test_guardioes_seguem_nivel_e_magias_tem_duracao(self):
        from valdorna.nucleo.guardioes import GUARDIOES

        self.assertEqual(
            [guardiao.criar(30).nivel for guardiao in GUARDIOES.values()],
            [30, 27, 34],
        )
        p = Personagem("Você")
        p.atributos["INT"] = 15
        p.tornar_adulto()
        p.habilidades = {"Véu", "Veneno"}
        alvo = criar_inimigo("Alvo", 1, 400, 0)
        combate = Combate(p, alvo, SorteioPrevisivel())
        mensagens = combate.rodada("Véu")
        self.assertTrue(any("turno 1/3" in msg and "Véu ativo" in msg for msg in mensagens))
        self.assertEqual(combate.veu, 2)
        self.assertEqual(p.mana, p.mana_maxima - 7)
        mensagens = combate.rodada("Veneno")
        self.assertTrue(any("Véu ativo" in msg and "turno 2/3" in msg for msg in mensagens))
        self.assertEqual((combate.veneno, alvo.vida), (3, 400))
        for turno in range(1, 4):
            mensagens = combate.rodada("Ataque fraco")
            self.assertEqual(combate.veneno, 3 - turno)
            self.assertTrue(any(f"Veneno ativo · turno {turno}/3" in msg for msg in mensagens))
            if turno == 1:
                self.assertTrue(any("Véu ativo" in msg and "turno 3/3" in msg for msg in mensagens))
            elif turno == 2:
                self.assertIn("Efeito do Véu acabou.", mensagens)
        self.assertEqual(alvo.vida, 400 - 3 * (27 + 20))
        self.assertIn("Efeito do Veneno acabou.", combate.rodada("Ataque fraco"))
        self.assertNotIn("Efeito do Veneno acabou.", combate.rodada("Ataque fraco"))

    def test_portas_convergem_e_barqueiro_valida_ouro(self):
        jogo = self.escapar()
        capitulo = jogo.capitulo
        personagem = jogo.personagem
        capitulo.ativo = True
        personagem.ouro = 19
        capitulo.barqueiro()
        self.assertFalse(jogo.opcoes[0].habilitada)
        capitulo.pagar_barqueiro()
        self.assertEqual(personagem.ouro, 19)
        capitulo.sentinela()
        self.assertEqual(jogo.combate.inimigo.vida, 250)
        jogo.encerrar_combate()
        capitulo.portas()
        for numero in range(1, 4):
            self.escolher(jogo, f"Ler bilhete {numero}")
        personagem.vida = 50
        self.escolher(jogo, "Abrir a porta vermelha")
        self.assertEqual(personagem.vida, 30)
        self.escolher(jogo, "Enfrentar o chefe")
        chefe = jogo.combate.inimigo
        self.assertEqual((chefe.nivel, chefe.vida), (12, 400))
        jogo.encerrar_combate()
        capitulo.portas()
        self.escolher(jogo, "Abrir a porta amarela")
        self.assertEqual(jogo.combate.inimigo.nome, "Fera da mata")

    def test_refino_preserva_peca_pedido_e_save(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.nome = "Íria"
        p.capacidade = 8
        cidade = jogo.mundo.cidade
        cidade.armeiro()
        self.escolher(jogo, "Refinar arma")
        pedido = cidade.pedido_refino.copy()
        self.assertEqual(sum(pedido.values()), 5)
        self.assertEqual(len(pedido), 1)
        self.escolher(jogo, "Voltar ao Armeiro")
        self.escolher(jogo, "Refinar arma")
        self.assertEqual(cidade.pedido_refino, pedido)
        self.assertFalse(jogo.opcoes[0].habilitada)
        alvo = criar_inimigo("Alvo", 1, 200, 0)
        dano_base = calcular_dano(p, alvo, "Ataque forte", False)
        p.mochila.update(pedido)
        cidade.menu_refino()
        self.escolher(jogo, "Confirmar refino")
        self.assertEqual(p.arma, "Espada simples +1")
        self.assertEqual(calcular_dano(p, alvo, "Ataque forte", False), dano_base + 2)
        self.assertTrue(all(p.mochila[nome] == 0 for nome in pedido))
        p.mochila.update({"Lança": 1, "Espada simples": 1})
        self.assertTrue(p.equipar("Lança"))
        self.assertEqual((p.mochila["Espada simples"], p.mochila["Espada simples +1"]), (1, 1))
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            self.assertIn("Íria", saves.resumo(1))
            carregado = saves.carregar(1)
            self.assertEqual(carregado.personagem.nome, "Íria")
            self.assertEqual(carregado.personagem.mochila["Espada simples +1"], 1)
            self.assertEqual(carregado.mundo.cidade.pedido_refino, cidade.pedido_refino)

    def test_refino_chances_e_falha_consumem_o_pedido(self):
        from valdorna.regras.balanceamento import CHANCES_REFINO
        from valdorna.nucleo.refino import oferta, tentar

        self.assertEqual(CHANCES_REFINO, (100, 100, 100, 90, 75, 50, 35, 30, 25, 15))
        p = Personagem("Você", arma="Lança +6")
        pedido = Counter({"Fibra": 3, "Pelagem": 1, "Minério": 1})
        sorteio = SorteioPrevisivel()
        sorteio.randint = lambda a, b: 36
        self.assertEqual(oferta(p.arma), (6, 35))
        self.assertIsNone(tentar(p, pedido, sorteio))
        p.mochila.update(pedido)
        self.assertFalse(tentar(p, pedido, sorteio))
        self.assertEqual(p.arma, "Lança +5")
        self.assertFalse(p.mochila)
        self.assertIsNone(oferta("Lança +10"))

    def test_fragmento_no_refino_tem_limite_exato_e_custo_proprio(self):
        jogo = self.escapar()
        p = jogo.personagem
        cidade = jogo.mundo.cidade
        for dado, arma_esperada in ((45, "Lança +10"), (46, "Lança +8")):
            p.arma = "Lança +9"
            cidade.pedido_refino = Counter({"Fibra": 5})
            fibra = 5 if dado == 46 else 0
            p.mochila = Counter({"Fibra": fibra})
            cidade.menu_refino()
            self.assertFalse(jogo.opcoes[1].habilitada)
            p.mochila["Fragmento arcano"] = 1
            cidade.menu_refino()
            self.assertIn("22,5%", jogo.opcoes[1].detalhe)

            def rolar(minimo, maximo):
                self.assertEqual((minimo, maximo), (1, 200))
                return dado

            jogo.sorteio.randint = rolar
            self.escolher(jogo, "Refinar com Fragmento arcano")
            self.assertEqual(p.arma, arma_esperada)
            self.assertEqual(p.mochila["Fragmento arcano"], 0)
            self.assertEqual(p.mochila["Fibra"], fibra)

        p.arma = "Lança +3"
        cidade.pedido_refino = Counter({"Fibra": 5})
        p.mochila = Counter({"Fibra": 5, "Fragmento arcano": 1})
        cidade.menu_refino()
        self.assertIn("100%", jogo.opcoes[1].detalhe)
        self.escolher(jogo, "Refinar com Fragmento arcano")
        self.assertEqual(p.arma, "Lança +4")

    def test_prova_abaixo_desvio_fixo_e_tocha(self):
        from valdorna.regras.balanceamento import chance_prova
        from valdorna.dados.modelos_conteudo import Evento

        jogo = self.escapar()
        p = jogo.personagem
        jogo.mundo.entrar("Caverna")
        expedicao = jogo.mundo.expedicao
        obstaculo = Evento("Uma fenda escura.", (), "AGI", uso_tocha="Iluminar a fenda")
        expedicao.eventos = (obstaculo, obstaculo)
        expedicao.nivel = 11
        p.atributos["AGI"] = 5
        self.assertEqual(chance_prova(expedicao.prova()[1]), 35)
        rotulo, percentual = expedicao.desvio_da_etapa()
        self.assertTrue(4 <= percentual <= 9)
        self.assertEqual(expedicao.dano_provacao(11), 15)
        p.vida_maxima = 420
        self.assertEqual(expedicao.dano_provacao(11), 46)
        expedicao.menu_evento()
        self.assertTrue(any("Falha −46 PV (11%)" in opcao.detalhe for opcao in jogo.opcoes))
        expedicao.menu_evento()
        expedicao.menu_evento()
        self.assertEqual(expedicao.desvio_da_etapa(), (rotulo, percentual))
        p.arma = "Tocha"
        expedicao.menu_evento()
        self.escolher(jogo, "Iluminar a fenda")
        self.assertIsNone(p.arma)
        self.assertEqual(expedicao.etapa, 1)
        self.assertEqual(chance_prova(expedicao.prova()[1]), 15)
        p.atributos["AGI"] = 4
        self.assertIsNone(expedicao.prova()[1])
        vida = p.vida
        expedicao.falhar_provacao()
        self.assertEqual(p.vida, vida - 46)

    def test_quadro_mensal_preserva_sorteio_e_contrato_ativo(self):
        jogo = self.escapar()
        cidade = jogo.mundo.cidade
        cidade.taverna()
        quadro = cidade.quadro.copy()
        self.assertEqual(len(set(quadro)), 5)
        cidade.taverna()
        self.assertEqual(cidade.quadro, quadro)
        self.escolher(jogo, quadro[0])
        cidade.contrato_pronto = True
        cidade.menu_taverna()
        self.escolher(jogo, "Entregar contrato")
        self.assertEqual(cidade.quadro, quadro)
        self.assertFalse(any(o.texto.startswith(quadro[0]) for o in jogo.opcoes))
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            novo = saves.carregar(1)
            self.assertEqual(novo.mundo.cidade.quadro, quadro)
            self.assertFalse(any(o.texto.startswith(quadro[0]) for o in novo.opcoes))
        self.escolher(jogo, quadro[1])
        calendario = jogo.mundo.calendario
        for _ in range(4):
            jogo.personagem.vida = 1
            jogo.mundo.descansar()
        self.assertEqual(cidade.contrato.nome, quadro[1])
        self.assertEqual(cidade.ciclo_quadro, calendario.ciclo)
        self.assertNotIn(quadro[1], cidade.quadro)
        self.assertEqual(len(set(cidade.quadro)), 5)

    def test_estalo_paga_vitoria_e_preserva_a_trapaca_no_save(self):
        jogo = self.escapar()
        jogo.personagem.ouro = 20
        jogo.mundo.viajar("Cidade")
        self.escolher(jogo, "Mercado")
        self.escolher(jogo, "Jogar Estalo")

        def partida(atual):
            dados = iter((20, 20, 1, 20, 20, 20))
            atual.sorteio.randint = lambda a, b: next(dados)
            self.escolher(atual, "Apostar")
            self.assertFalse(atual.pode_salvar)
            self.assertFalse(atual.mundo.pode_navegar)
            for _ in range(3):
                self.escolher(atual, "Rolar d20")
            estalo = atual.mundo.cidade.estalo
            self.escolher(atual, "Parar")
            self.assertTrue(estalo.vez_da_banca)
            self.assertFalse(atual.pode_salvar)
            self.assertEqual(estalo.total_banca, 0)
            self.assertFalse(atual.opcoes)
            estalo.rolar()
            self.assertEqual(estalo.total, 41)
            for total in (20, 40):
                sons_antes = atual.sons.count("dado")
                estalo.rolar_banca()
                self.assertEqual(estalo.total_banca, total)
                self.assertEqual(atual.sons.count("dado"), sons_antes + 1)
                self.assertTrue(estalo.vez_da_banca)
            estalo.rolar_banca()
            self.assertFalse(estalo.vez_da_banca)

        for _ in range(3):
            partida(jogo)
        estalo = jogo.mundo.cidade.estalo
        self.assertEqual((estalo.total, estalo.sequencia, jogo.personagem.ouro), (41, 3, 35))
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            saves.salvar(1, jogo)
            carregado = saves.carregar(1)
            self.escolher(carregado, "Mercado")
            self.escolher(carregado, "Jogar Estalo")
            partida(carregado)
            estalo = carregado.mundo.cidade.estalo
            self.assertEqual((estalo.total, estalo.total_banca), (41, 41))
            self.assertEqual((estalo.sequencia, carregado.personagem.ouro), (0, 30))
            partida(carregado)
            self.assertEqual((estalo.sequencia, carregado.personagem.ouro), (1, 35))

    def test_estalo_bloqueia_aposta_sem_ouro_e_perde_ao_estourar(self):
        jogo = self.escapar()
        jogo.personagem.ouro = 4
        jogo.mundo.viajar("Cidade")
        self.escolher(jogo, "Mercado")
        self.escolher(jogo, "Jogar Estalo")
        self.assertFalse(jogo.opcoes[0].habilitada)
        estalo = jogo.mundo.cidade.estalo
        estalo.apostar()
        self.assertFalse(estalo.ativo)
        self.assertEqual(jogo.personagem.ouro, 4)
        jogo.personagem.ouro = 5
        estalo.menu_aposta()
        self.escolher(jogo, "Apostar")
        jogo.sorteio.randint = lambda a, b: 20
        for _ in range(3):
            self.escolher(jogo, "Rolar d20")
        self.assertEqual((estalo.total, estalo.total_banca, jogo.personagem.ouro), (60, 0, 0))
        self.assertFalse(estalo.ativo)
        self.assertIn("passou de 41", jogo.historico[-1])
        self.escolher(jogo, "Voltar ao Mercado")
        self.assertFalse(estalo.visivel)

    def test_combate_publica_acao_antes_da_resposta_e_vence_sem_pausa(self):
        jogo = Jogo(SorteioPrevisivel())
        jogo.personagem.tornar_adulto()
        alvo = criar_inimigo("Oponente", 1, 300, 0)
        vitorias = []
        jogo.iniciar_combate(alvo, lambda: vitorias.append(True), lambda: None)
        self.assertTrue(jogo.tutorial_combate_pendente)
        jogo.tutorial_combate_pendente = False
        jogo.tutorial_combate_exibido = True
        inicio = len(jogo.historico)
        vida = jogo.personagem.vida

        self.escolher(jogo, "Ataque fraco")
        self.assertLess(alvo.vida, 300)
        self.assertEqual(jogo.personagem.vida, vida)
        self.assertTrue(jogo.vez_do_adversario)
        self.assertFalse(jogo.opcoes)
        self.assertFalse(any("Oponente: Ataque" in linha for linha in jogo.historico[inicio:]))
        self.assertEqual(len(jogo.dados_combate), 1)

        jogo.responder_adversario()
        self.assertLess(jogo.personagem.vida, vida)
        self.assertEqual(len(jogo.dados_combate), 2)
        self.assertFalse(jogo.vez_do_adversario)
        self.assertEqual(jogo.historico[-1], jogo.combate.intencao)

        alvo.vida = 1
        self.escolher(jogo, "Ataque fraco")
        self.assertIsNone(jogo.combate)
        self.assertEqual(vitorias, [True])
        self.assertFalse(jogo.vez_do_adversario)

        jogo.iniciar_combate(alvo, lambda: None, lambda: None)
        self.assertFalse(jogo.tutorial_combate_pendente)

    def test_achado_mostra_raridade_antes_de_descartar(self):
        jogo = self.escapar()
        p = jogo.personagem
        p.capacidade = 1
        p.mochila = Counter({"Fragmento arcano": 1})
        jogo.mundo.oferecer_achado("Cristal bruto", lambda: None)
        pegar, descartar = jogo.opcoes[:2]
        self.assertFalse(pegar.habilitada)
        self.assertEqual((pegar.raridade, pegar.detalhe), ("Incomum", "Incomum"))
        self.assertEqual((descartar.raridade, descartar.detalhe), ("Raro", "Raro"))
        self.assertIn("Fragmento arcano", descartar.texto)
        self.assertIn("Cristal bruto [Incomum]", jogo.historico[-2])

    def test_rolagem_de_ataque_mostra_o_modificador_do_dado(self):
        sorteio = SorteioPrevisivel()
        jogador = Personagem("Você")
        inimigo = criar_inimigo("Escorpião das cinzas", 1, 560, 0)
        combate = Combate(jogador, inimigo, sorteio)
        for dado, percentual in ((1, "-25"), (9, "-6"), (11, "0"), (13, "+6"), (20, "+50")):
            with self.subTest(dado=dado):
                sorteio.randint = lambda _a, _b, valor=dado: valor
                passos = combate.passos_ataque(inimigo, jogador, "Ataque forte", "")
                self.assertEqual(
                    next(passos),
                    (f"{inimigo.nome} · d20 de ataque: {dado}. ({percentual}% no ataque)", False),
                )
                passos.close()

    def test_adversario_revela_dado_queda_dano_e_furia_em_etapas(self):
        jogo = self.escapar()
        alvo = criar_inimigo("Chefe dos bandidos", 20, 330, 8, "Machado", "Colete de couro")
        jogo.personagem.furia = 75
        vida = jogo.personagem.vida
        jogo.iniciar_combate(alvo, lambda: None, jogo.mundo.morrer)
        jogo.combate.acao_prevista = "Ataque forte"
        jogo.sorteio.randint = lambda a, b: 1
        self.escolher(jogo, "Defender")
        self.assertIn("Você: Defender.", jogo.historico[-1])
        esperado = (
            "Chefe dos bandidos: Ataque forte.",
            "Chefe dos bandidos · d20 de ataque: 1. (-25% no ataque)",
            "Chefe dos bandidos perde o equilíbrio e cai.",
            "Você perde ",
            "Fúria cheia. Golpe especial pronto!",
        )
        for indice, prefixo in enumerate(esperado):
            inicio = len(jogo.historico)
            jogo.avancar_resposta_adversario()
            self.assertTrue(jogo.historico[inicio].startswith(prefixo))
            self.assertEqual(len(jogo.historico) - inicio, 1 if indice < 4 else 2)
            if indice < 3:
                self.assertEqual(jogo.personagem.vida, vida)
            self.assertEqual(alvo.caido, indice >= 2)
            self.assertEqual(jogo.personagem.furia, 75 if indice < 4 else 100)
        self.assertEqual(jogo.dados_combate[0], ("Chefe dos bandidos", 1))
        self.assertLess(jogo.personagem.vida, vida)
        self.assertEqual(jogo.historico[-1], "Chefe dos bandidos tenta se levantar.")
        self.assertFalse(jogo.vez_do_adversario)
        self.assertTrue(jogo.opcoes)

    def test_precos_do_mercado_e_itens_de_forrageio(self):
        from valdorna.dados.itens import TABELAS_FORRAGEIO

        jogo = self.escapar()
        p = jogo.personagem
        p.capacidade = 8
        p.mochila.update({"Erva simples": 1, "Pedra lisa": 1, "Cogumelo raro": 1})
        cidade = jogo.mundo.cidade
        cidade.loja(False, True)
        for total, nome in enumerate(("Erva simples", "Pedra lisa", "Cogumelo raro"), 1):
            self.escolher(jogo, f"Vender {nome} · 2 ouro")
            self.assertEqual(p.ouro, total * 2)
        for regiao, esperado in (
            ("Floresta", "Erva simples"), ("Montanha", "Pedra lisa"),
            ("Caverna", "Cogumelo raro"),
        ):
            itens = Counter(TABELAS_FORRAGEIO[regiao])
            self.assertEqual(itens.most_common(1)[0][0], esperado)
            self.assertIn("Fibra", itens)

    def test_missao_especial_prova_item_e_combate(self):
        from valdorna.dados.missoes.catalogo import CATACUMBAS_DO_ECO, FAROL_APAGADO

        jogo = self.escapar()
        p = jogo.personagem
        p.ganhar_xp(sum(xp_proximo(n) for n in range(1, 9)))
        p.atributos["INT"] = 5
        especiais = jogo.mundo.especiais
        especiais.iniciar(CATACUMBAS_DO_ECO)
        self.assertFalse(jogo.pode_salvar)
        self.escolher(jogo, "Examinar as runas")
        self.escolher(jogo, "Decifrar o mecanismo")
        jogo.sorteio.randint = lambda a, b: 20
        self.assertTrue(jogo.rolar_dado().passou)
        self.assertEqual(especiais.cena, "camara_baixa")
        especiais.abandonar()

        especiais.iniciar(FAROL_APAGADO)
        especiais.entrar("escada")
        self.escolher(jogo, "Investigar os latidos")
        self.escolher(jogo, "Afastar o lobo")
        self.assertEqual(jogo.combate.inimigo.nome, "Lobo acuado")
        self.escolher(jogo, "Fugir")
        self.escolher(jogo, "Confirmar fuga")
        self.assertFalse(especiais.concluidas)
        especiais.iniciar(FAROL_APAGADO)
        especiais.entrar("escada")
        p.mochila["Corda"] = 1
        especiais.menu_cena()
        self.escolher(jogo, "Subir com uma Corda")
        self.assertTrue(jogo.rolar_dado().passou)
        self.assertEqual(p.mochila["Corda"], 0)
        self.assertEqual(especiais.cena, "oficina")

    def test_farol_chances_fixas_e_corda_gasta_ao_rolar(self):
        from valdorna.dados.missoes.catalogo import FAROL_APAGADO

        jogo = self.escapar()
        p = jogo.personagem
        p.maior_nivel = 8
        especiais = jogo.mundo.especiais
        especiais.iniciar(FAROL_APAGADO)
        especiais.entrar("escada")
        self.assertFalse(jogo.opcoes[0].habilitada)
        p.atributos["AGI"] = 50
        p.mochila["Corda"] = 1
        especiais.menu_cena()
        self.escolher(jogo, "Subir com uma Corda")
        self.assertEqual(jogo.prova_pendente.alvo, 11)
        jogo.cancelar_dado()
        self.assertEqual(p.mochila["Corda"], 1)
        self.escolher(jogo, "Subir com uma Corda")
        jogo.sorteio.randint = lambda a, b: 10
        self.assertFalse(jogo.rolar_dado().passou)
        self.assertEqual(p.mochila["Corda"], 0)
        self.assertEqual(especiais.cena, "queda")
        self.escolher(jogo, "Olhar de onde")
        self.assertEqual(especiais.cena, "lobo")
        for dado, destino in ((14, "queda"), (15, "oficina")):
            especiais.entrar("escada")
            self.escolher(jogo, "Arriscar a viga")
            jogo.sorteio.randint = lambda a, b: dado
            self.assertEqual(jogo.prova_pendente.alvo, 15)
            self.assertEqual(jogo.rolar_dado().passou, dado == 15)
            self.assertEqual(especiais.cena, destino)

    def test_farol_conduto_alerta_o_cao_e_torre_exige_facho(self):
        from valdorna.dados.missoes.catalogo import FAROL_APAGADO

        jogo = self.escapar()
        jogo.personagem.maior_nivel = 8
        jogo.personagem.atributos["DES"] = 4
        especiais = jogo.mundo.especiais
        especiais.iniciar(FAROL_APAGADO)
        self.escolher(jogo, "Ir direto até a rampa")
        self.escolher(jogo, "Perguntar à vigia")
        self.escolher(jogo, "Descer direto ao depósito")
        self.escolher(jogo, "Entrar direto no conduto")
        self.escolher(jogo, "Passar sem tocar")
        jogo.sorteio.randint = lambda a, b: 1
        self.assertFalse(jogo.rolar_dado().passou)
        self.assertEqual(especiais.cena, "alerta_conduto")
        self.escolher(jogo, "Enfrentar o cão de guarda")
        self.assertEqual(jogo.combate.inimigo.nome, "Cão bravo da mata")

        outro_jogo = self.escapar()
        outro_jogo.personagem.maior_nivel = 8
        outro = outro_jogo.mundo.especiais
        outro.iniciar(FAROL_APAGADO)
        outro.entrar("oficina")
        self.assertFalse(outro_jogo.opcoes[-2].habilitada)
        self.escolher(outro_jogo, "Ir à mesa de comando")
        for comando in ("Liberar o ar", "Abrir o óleo", "Acender o pavio"):
            self.escolher(outro_jogo, comando)
        self.assertEqual(outro.cena, "torre")
        self.escolher(outro_jogo, "Olhar os barcos")
        self.assertFalse(outro_jogo.opcoes[0].habilitada)
        self.escolher(outro_jogo, "Voltar à oficina")
        self.assertTrue(outro_jogo.opcoes[-2].habilitada)

    def test_cripta_tres_finais_e_retorno_pelas_provas(self):
        from valdorna.dados.missoes.catalogo import CRIPTA_ANTIGA

        for final, dado in (("ideal", None), ("registro_salvo", 20), ("amargo", 1)):
            with self.subTest(final=final):
                jogo = self.escapar()
                jogo.personagem.maior_nivel = 8
                jogo.personagem.atributos["DES"] = 5
                especiais = jogo.mundo.especiais
                especiais.iniciar(CRIPTA_ANTIGA)
                especiais.entrar("velas")
                for comando in ("Acender Espera", "Acender Luto", "Acender Despedida"):
                    self.escolher(jogo, comando)
                self.escolher(jogo, "Ajudá-la a alcançar")
                self.escolher(jogo, "Examinar a saída")
                self.assertFalse(jogo.opcoes[0].habilitada)
                if dado is None:
                    self.escolher(jogo, "Voltar à sala dos papéis")
                    self.escolher(jogo, "Voltar ao arquivo")
                    self.escolher(jogo, "Ajudá-la a alcançar")
                    self.escolher(jogo, "Examinar a saída")
                    self.escolher(jogo, "Cruzar os nomes")
                    self.escolher(jogo, "Subir com a zeladora")
                    self.escolher(jogo, "Entregar a lista")
                    self.escolher(jogo, "Acompanhar as famílias")
                else:
                    self.escolher(jogo, "Tentar puxar o livro")
                    jogo.sorteio.randint = lambda a, b: dado
                    jogo.rolar_dado()
                    if dado == 20:
                        self.escolher(jogo, "Sair pela grade")
                    else:
                        self.escolher(jogo, "Ajudar a zeladora")
                        self.escolher(jogo, "Voltar à entrada")
                self.assertEqual(especiais.cena, final)
                self.escolher(jogo, "Concluir missão")
                self.assertIn("a_cripta_esquecida", especiais.concluidas)

    def test_puzzles_de_missoes_especiais_falham_e_reiniciam(self):
        from valdorna.dados.missoes.catalogo import MISSOES_ESPECIAIS

        for missao in MISSOES_ESPECIAIS[:3]:
            with self.subTest(missao=missao["id"]):
                jogo = self.escapar()
                p = jogo.personagem
                p.maior_nivel = missao["nivel_minimo"]
                especiais = jogo.mundo.especiais
                especiais.iniciar(missao)
                nome, puzzle = next(
                    (nome, cena["puzzle"]) for nome, cena in missao["cenas"].items()
                    if "puzzle" in cena
                )
                especiais.entrar(nome)
                vida = p.vida
                for comando in reversed(puzzle["ordem"]):
                    self.escolher(jogo, comando)
                self.assertEqual(especiais.cena, nome)
                self.assertFalse(especiais.sequencia)
                self.assertEqual(p.vida, vida - puzzle["dano"])
                for comando in puzzle["ordem"]:
                    self.escolher(jogo, comando)
                self.assertEqual(especiais.cena, puzzle["destino"])
                especiais.entrar(nome)
                p.vida = 1
                for comando in reversed(puzzle["ordem"]):
                    self.escolher(jogo, comando)
                self.assertIsNone(especiais.missao)
                self.assertTrue(jogo.pode_salvar)

    def test_missao_especial_recompensa_pendente_save_e_continuacao(self):
        from valdorna.dados.missoes.catalogo import FAROL_APAGADO
        from valdorna.dados.missoes.modelos import missao

        jogo = self.escapar()
        p = jogo.personagem
        p.ganhar_xp(sum(xp_proximo(n) for n in range(1, 8)))
        especiais = jogo.mundo.especiais
        parte_2 = missao("O farol apagado", 8, "volta", {"volta": {"texto": "A volta."}},
                         parte=2)
        self.assertEqual(parte_2["id"], "o_farol_apagado_2")
        especiais.iniciar(parte_2)
        self.assertIsNone(especiais.missao)
        p.mochila.clear()
        p.mochila["Fibra"] = p.capacidade * 5
        especiais.iniciar(FAROL_APAGADO)
        especiais.entrar("ideal")
        xp = p.xp
        self.escolher(jogo, "Concluir missão")
        especiais.concluir()
        self.assertEqual(p.xp, xp + 130)
        self.assertEqual(especiais.pendentes["Seda lunar"], 1)
        with TemporaryDirectory() as pasta:
            saves = Salvamento(Path(pasta))
            especiais.concluidas.add("a_cripta_esquecida")
            saves.salvar(1, jogo)
            novo = saves.carregar(1)
            especiais = novo.mundo.especiais
            self.assertIn("o_farol_apagado", especiais.concluidas)
            self.assertIn("a_cripta_esquecida", especiais.concluidas)
            self.assertEqual(especiais.pendentes["Seda lunar"], 1)
            novo.personagem.mochila.clear()
            especiais.menu_guilda()
            self.escolher(novo, "Resgatar recompensas")
            self.assertEqual(novo.personagem.mochila["Seda lunar"], 1)
            self.assertFalse(especiais.pendentes)
            especiais.iniciar(parte_2)
            self.assertEqual(especiais.cena, "volta")

    def test_missoes_especiais_tem_tres_atos_e_finais_alcancaveis(self):
        from valdorna.cenas.especiais import validar_missao
        from valdorna.dados.missoes.catalogo import MISSOES_ESPECIAIS

        for missao in MISSOES_ESPECIAIS:
            with self.subTest(missao=missao["id"]):
                validar_missao(missao)
                cenas = missao["cenas"]
                pistas = {
                    pista
                    for cena in cenas.values()
                    for _, _, *extras in cena.get("escolhas", ())
                    for regra in extras
                    for pista in regra.get("exige", ())
                }
                fila = [(missao["inicio"], frozenset())]
                estados = set()
                alcancaveis = set()
                while fila:
                    nome, encontradas = fila.pop()
                    if nome in pistas:
                        encontradas = encontradas | {nome}
                    estado = (nome, encontradas)
                    if estado in estados:
                        continue
                    estados.add(estado)
                    alcancaveis.add(nome)
                    cena = cenas[nome]
                    for _, destino, *extras in cena.get("escolhas", ()):
                        regra = extras[0] if extras else {}
                        if not encontradas.issuperset(regra.get("exige", ())):
                            continue
                        fila.append((destino, encontradas))
                        if "falha" in regra:
                            fila.append((regra["falha"], encontradas))
                    if puzzle := cena.get("puzzle"):
                        fila.append((puzzle["destino"], encontradas))
                self.assertEqual(alcancaveis, set(cenas))
                self.assertEqual(sum("ato" in cena for cena in cenas.values()), 3)
                self.assertTrue(any("recompensa" in cena for cena in cenas.values()))

    def test_missao_especial_valida_destino_inexistente(self):
        from copy import deepcopy
        from valdorna.cenas.especiais import validar_missao
        from valdorna.dados.missoes.catalogo import FAROL_APAGADO

        missao = deepcopy(FAROL_APAGADO)
        missao["cenas"]["cais"]["escolhas"] = [("Subir", "farool")]
        with self.assertRaisesRegex(ValueError, 'Cena "cais".*"farool"'):
            validar_missao(missao)

    def test_morte_mantem_mana_e_capitulo(self):
        jogo = self.escapar()
        jogo.personagem.mana = 1
        jogo.capitulo.concluidos = 1
        jogo.mundo.morrer()
        self.assertEqual(jogo.personagem.mana, 1)
        self.assertEqual(jogo.capitulo.concluidos, 1)


if __name__ == "__main__":
    unittest.main()
