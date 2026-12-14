"""Navegação, serviços da cidade e retorno das expedições."""

from collections import Counter
from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING
from dataclasses import replace

from valdorna.regras.balanceamento import (
    CAPACIDADES_BAU, MELHORIAS_BAU, CHANCE_FORRAGEIO, CHANCE_MATERIAL_RARO, DESCANSOS_MENSAIS, FAIXAS,
    LIMITES_FAIXAS, MAX_FORRAGEIO, PERCENTUAL_MANA_DESCANSO, PRECO_MANTIMENTOS, chance_duplicar,ESCALA_DANO, chance_esquiva
)
from valdorna.nucleo.calendario import Calendario
from valdorna.cenas.cidade import Cidade
from valdorna.cenas.especiais import Especiais
from valdorna.dados.conteudo import SITUACOES, Contrato
from valdorna.nucleo.guilda import pertence_regiao
from valdorna.cenas.expedicao import Expedicao
from valdorna.dados.itens import ITENS, MATERIAIS_RAROS, TABELAS_FORRAGEIO, dados_item, bonus_equipamento, dados_arma
from valdorna.nucleo.inventario import Pilha, distribuir_pilhas, espacos_ocupados, retirar
from valdorna.nucleo.personagem import Personagem
from valdorna.nucleo.guardioes import GUARDIOES, PAGAMENTOS_TORNEIO, PRECO_TORNEIO
from valdorna.dados.trilhas import TRILHAS, TRILHAS_BLOQUEADAS
from valdorna.regras.magias import descrever_magia

if TYPE_CHECKING:
    from valdorna.jogo import Jogo


class Mundo:
    """Mantém contratos, destinos e transações do jogo após a fuga."""

    def __init__(self, jogo: "Jogo") -> None:
        self.jogo = jogo
        self.liberado = False
        self.expedicao: Expedicao | None = None
        self.ultima_situacao: dict[str, str] = {}
        self.forrageios = MAX_FORRAGEIO
        self.cidade = Cidade(jogo)
        self.especiais = Especiais(jogo)
        self.calendario = Calendario()
        self.capacidade_bau = 0
        self.bau: Counter[str] = Counter()
        self.no_torneio = False
        self.ocupado = False
        self.destinos = {
            "Cidade": self.cidade.abrir,
            **{regiao: partial(self.regiao, regiao) for regiao in SITUACOES},
            "Santuário": self.santuario,
            "Esconderijo": self.esconderijo,
        }

    @property
    def p(self) -> Personagem:
        return self.jogo.personagem

    @property
    def pode_navegar(self) -> bool:
        return (
            self.liberado and self.expedicao is None and self.jogo.combate is None
            and not self.no_torneio and not self.ocupado and not self.jogo.capitulo.ativo
            and self.especiais.missao is None
            and not self.cidade.estalo.ativo and not self.cidade.corvo.ativo
            and self.jogo.prova_pendente is None
        )

    def viajar(self, destino: str) -> None:
        if self.pode_navegar and destino in self.destinos:
            self.cidade.estalo.visivel = False
            self.cidade.corvo.visivel = False
            self.destinos[destino]()

    def liberar(self) -> None:
        self.liberado = True
        self.jogo.narrar("O menu de navegação está disponível.")
        self.esconderijo()

    def regiao(self, nome: str) -> None:
        self.jogo.local = nome
        if self.jogo.apresentar_local(nome):
            armadura = {"Floresta": "Couro", "Montanha": "Placa", "Caverna": "Pano"}
            self.jogo.narrar(f"Proteção mais comum: {armadura[nome]}.", "local")
        faixas = []
        for indice, (piso, teto) in enumerate(LIMITES_FAIXAS):
            niveis = f"níveis {piso} a {teto}" if teto is not None else f"nível {piso} em diante"
            detalhe = f"Expedições de {niveis}."
            habilitada = indice == 0 or (indice == 1 and self.jogo.capitulo.concluidos > 0)
            if indice == 1 and not habilitada:
                detalhe += " Conclua o primeiro marco do Capítulo 1."
            elif indice > 1:
                detalhe += " Em desenvolvimento."
            faixas.append((f"Lv {FAIXAS[indice]}", partial(self.preparar, nome, indice),
                           habilitada, detalhe))
        self.jogo.menu(*faixas, (
            f"Forragear ({self.forrageios}/{MAX_FORRAGEIO})",
            partial(self.forragear, nome), self.forrageios > 0,
            "Ao forragear, você pode encontrar itens comuns desta área. "
            f"Você tem até {MAX_FORRAGEIO} tentativas. Vencer um combate de expedição "
            "recarrega as tentativas.",
        ))

    def preparar(self, regiao: str, faixa: int = 0) -> None:
        opcoes = [("Entrar em uma expedição livre", partial(self.entrar, regiao, faixa=faixa))]
        contrato = self.cidade.contrato
        if (
            contrato is not None and pertence_regiao(contrato, regiao)
            and not self.cidade.contrato_pronto and contrato.faixa == faixa
        ):
            opcoes.append((contrato.nome, partial(self.entrar, regiao, contrato, faixa)))
        self.jogo.menu(*opcoes, ("Voltar", partial(self.regiao, regiao)))

    def entrar(self, regiao: str, contrato: Contrato | None = None, faixa: int = 0) -> None:
        if faixa not in (0, 1) or (faixa == 1 and not self.jogo.capitulo.concluidos):
            return
        situacoes = SITUACOES[regiao]
        if contrato:
            situacao = situacoes[contrato.situacao]
        else:
            anterior = self.ultima_situacao.get(regiao)
            candidatas = [situacao for situacao in situacoes if situacao.titulo != anterior]
            situacao = self.jogo.sorteio.choice(candidatas or situacoes)
        self.ultima_situacao[regiao] = situacao.titulo
        self.expedicao = Expedicao(self, regiao, situacao, contrato, faixa)
        self.expedicao.iniciar()

    def recarregar_forrageio(self) -> None:
        self.forrageios = MAX_FORRAGEIO

    def forragear(self, regiao: str) -> None:
        if not self.forrageios:
            return
        self.forrageios -= 1
        voltar = partial(self.regiao, regiao)
        if self.jogo.sorteio.random() >= CHANCE_FORRAGEIO:
            self.jogo.narrar("Você procura nas imediações e volta de mãos vazias.")
            voltar()
            return
        item = self.jogo.sorteio.choice(TABELAS_FORRAGEIO[regiao])
        self.achado_vendavel(item, voltar)

    def achado_vendavel(self, item: str, continuar: Callable[[], None],
                         saque: Counter[str] | None = None) -> None:
        dados = ITENS[item]
        if (dados.categoria == "vendável" and dados.raridade in ("Comum", "Incomum")
                and self.jogo.sorteio.randrange(1000) < chance_duplicar(self.p.atributos["SOR"])):
            self.jogo.narrar("Sua sorte dobrou o achado!", "ganho")
            continuar = partial(self.oferecer_achado, item, continuar, saque)
        self.oferecer_achado(item, continuar, saque)

    def oferecer_achado(
        self, item: str, continuar: Callable[[], None],
        saque: Counter[str] | None = None
    ) -> None:
        self.ocupado = True
        raridade = dados_item(item).raridade
        self.jogo.narrar(f"Você encontra: {item} [{raridade}].", raridade)
        self.menu_achado(item, continuar, saque)

    def menu_achado(
        self, item: str, continuar: Callable[[], None], saque: Counter[str] | None
    ) -> None:
        cabe = self.p.pode_carregar(item, saque)
        raridade = dados_item(item).raridade
        opcoes = [("Pegar " + item, partial(self.pegar, item, continuar, saque), cabe,
                   raridade, raridade)]
        if not cabe:
            self.jogo.narrar("Sem espaço. Você pode liberar um espaço ou deixar o achado.")
            opcoes.extend(
                (f"Descartar {pilha.nome} ×{pilha.total}"
                 + (f" ({pilha.provisoria} provis.)" if pilha.provisoria else ""),
                 partial(self.descartar, pilha, item, continuar, saque), True,
                 dados_item(pilha.nome).raridade, dados_item(pilha.nome).raridade)
                for pilha in distribuir_pilhas(self.p.mochila, saque)
            )
        self.jogo.menu(*opcoes, ("Deixar", partial(self.finalizar_achado, continuar)))

    def descartar(
        self, pilha: Pilha, item: str, continuar: Callable[[], None],
        saque: Counter[str] | None
    ) -> None:
        confirmada = pilha.total - pilha.provisoria
        if confirmada > self.p.mochila[pilha.nome] or pilha.provisoria > (
            saque[pilha.nome] if saque is not None else 0
        ):
            self.menu_achado(item, continuar, saque)
            return
        retirar(self.p.mochila, pilha.nome, confirmada)
        if saque is not None:
            retirar(saque, pilha.nome, pilha.provisoria)
        self.jogo.narrar(f"Você deixa para trás {pilha.nome} ×{pilha.total}.")
        self.menu_achado(item, continuar, saque)

    def pegar(
        self, item: str, continuar: Callable[[], None], saque: Counter[str] | None
    ) -> None:
        if not self.p.pode_carregar(item, saque):
            self.menu_achado(item, continuar, saque)
            return
        destino = self.p.mochila if saque is None else saque
        destino[item] += 1
        self.finalizar_achado(continuar)

    def finalizar_achado(self, continuar: Callable[[], None]) -> None:
        self.ocupado = False
        continuar()

    def concluir_expedicao(self, expedicao: Expedicao) -> None:
        if self.expedicao is not expedicao:
            return
        self.expedicao = None
        p = self.p
        p.mochila.update(+expedicao.saques)
        self.jogo.narrar(f"Expedição concluída. Saque confirmado e {expedicao.xp} XP.", "ganho")
        self.jogo.ganhar_xp(expedicao.xp)
        if expedicao.contrato and expedicao.objetivo:
            self.cidade.contrato_pronto = True
            self.jogo.narrar("Objetivo cumprido. Entregue o contrato na Taverna.")
        self.jogo.som("expedicao")
        p.trofeus.add(expedicao.titulo)
        regiao = expedicao.regiao
        if self.jogo.sorteio.random() < CHANCE_MATERIAL_RARO:
            self.oferecer_achado(
                self.jogo.sorteio.choice(MATERIAIS_RAROS),
                partial(self.regiao, regiao),
            )
        else:
            self.regiao(regiao)

    def morrer(self) -> None:
        self.jogo.mortes += 1
        self.expedicao = None
        self.no_torneio = False
        self.ocupado = False
        xp, ouro = self.p.morrer()
        self.jogo.narrar(
            f"Você morreu. Perdeu {xp} XP, {ouro} ouro da bolsa e o saque provisório.", "dano"
        )
        self.esconderijo()

    def esconderijo(self) -> None:
        self.jogo.local = "Esconderijo"
        c = self.calendario
        if self.jogo.apresentar_local("Esconderijo"):
            self.jogo.narrar(
                f"{c.data} · Mantimentos {c.mantimentos}/{DESCANSOS_MENSAIS}", "local"
            )
        precisa_descanso = (
            self.p.vida < self.p.vida_maxima or self.p.estamina < self.p.estamina_maxima
            or self.p.mana < self.p.mana_maxima
        )
        self.jogo.menu(
            ("Descansar", self.descansar, bool(c.mantimentos and precisa_descanso),
             "Recupera toda a vida e estamina e até "
             f"{PERCENTUAL_MANA_DESCANSO}% da Mana máxima."),
            (f"Repor mantimentos · {PRECO_MANTIMENTOS} ouro", self.repor,
             c.pode_repor(self.p.ouro),
             "Seu abrigo precisa de suprimentos mensais para você descansar aqui."),
            ("Melhorar atributos", self.atributos, self.p.pontos > 0),
            ("Conquistas", self.conquistas, True, "Veja as missões e os feitos que já concluiu."),
            ("Músicas", self.menu_musicas, True, "Escolha uma música ambiente."),
            ("Baú", self.menu_bau, True,
             f"Ao comprar o baú, você pode guardar até {MELHORIAS_BAU[0][0]} pilhas de itens."),
        )

    def menu_bau(self) -> None:
        opcoes = []
        if self.capacidade_bau:
            ocupados = espacos_ocupados(self.bau)
            self.jogo.narrar(f"Baú · {ocupados}/{self.capacidade_bau} espaços.", "local")
            opcoes.extend((
                ("Guardar itens", partial(self.menu_transferir_bau, True), bool(+self.p.mochila)),
                ("Retirar itens", partial(self.menu_transferir_bau, False), bool(self.bau)),
            ))
        melhoria = MELHORIAS_BAU.get(self.capacidade_bau)
        if melhoria:
            capacidade, ouro, materiais = melhoria
            acao = "Comprar baú" if not self.capacidade_bau else f"Ampliar baú para {capacidade} espaços"
            custo = " + ".join([f"{ouro} ouro", *(f"{qtd} {nome}" for nome, qtd in materiais.items())])
            opcoes.append((acao, self.melhorar_bau, self.pode_melhorar_bau(ouro, materiais), custo))
        self.jogo.menu(*opcoes, ("Voltar ao Esconderijo", self.esconderijo))

    def pode_melhorar_bau(self, ouro: int, materiais: dict[str, int]) -> bool:
        return self.p.ouro >= ouro and all(
            self.p.mochila[nome] >= quantidade for nome, quantidade in materiais.items()
        )

    def melhorar_bau(self) -> None:
        melhoria = MELHORIAS_BAU.get(self.capacidade_bau)
        if not melhoria:
            return
        capacidade, ouro, materiais = melhoria
        if not self.pode_melhorar_bau(ouro, materiais):
            return
        self.p.ouro -= ouro
        self.p.mochila.subtract(materiais)
        self.p.mochila = +self.p.mochila
        self.capacidade_bau = capacidade
        self.jogo.narrar(f"Seu baú agora tem {capacidade} espaços.", "ganho")
        self.menu_bau()

    def pode_transferir_bau(self, nome: str, guardar: bool) -> bool:
        if not self.capacidade_bau:
            return False
        if not guardar:
            return self.bau[nome] > 0 and self.p.pode_carregar(nome)
        carga = self.bau.copy()
        carga[nome] += 1
        return self.p.mochila[nome] > 0 and espacos_ocupados(carga) <= self.capacidade_bau

    def menu_transferir_bau(self, guardar: bool) -> None:
        origem = self.p.mochila if guardar else self.bau
        acao = "Guardar" if guardar else "Retirar"
        opcoes = [
            (f"{acao} 1 {nome}", partial(self.transferir_bau, nome, guardar),
             self.pode_transferir_bau(nome, guardar), f"Disponível · {quantidade}",
             dados_item(nome).raridade)
            for nome, quantidade in origem.items() if quantidade > 0
        ]
        self.jogo.menu(*opcoes, ("Voltar ao baú", self.menu_bau))

    def transferir_bau(self, nome: str, guardar: bool) -> None:
        if not self.pode_transferir_bau(nome, guardar):
            return
        origem, destino = (
            (self.p.mochila, self.bau) if guardar else (self.bau, self.p.mochila)
        )
        if retirar(origem, nome):
            destino[nome] += 1
        local = "No baú" if guardar else "Na mochila"
        self.jogo.narrar(f"{local} · {nome} ×{destino[nome]}.", "ganho")
        self.menu_transferir_bau(guardar)

    def descansar(self) -> None:
        if (self.p.vida == self.p.vida_maxima and self.p.estamina == self.p.estamina_maxima
                and self.p.mana == self.p.mana_maxima):
            return
        anterior = self.calendario.ciclo
        if not self.calendario.descansar():
            return
        mana_anterior = self.p.mana
        ganho_mana = self.p.mana_maxima * PERCENTUAL_MANA_DESCANSO // 100
        self.p.descansar(ganho_mana=ganho_mana)
        self.p.furia = 0
        self.jogo.narrar(f"Vida e estamina restauradas. Mana: +{self.p.mana - mana_anterior}. "
            f"Mantimentos {self.calendario.mantimentos}/{DESCANSOS_MENSAIS}.", "ganho")
        if self.calendario.ciclo != anterior:
            self.cidade.atualizar_quadro()
            self.jogo.narrar("Começou um novo mês. O quadro da Guilda mudou.", "local")
        self.esconderijo()

    def repor(self) -> None:
        if self.calendario.pode_repor(self.p.ouro):
            self.p.ouro -= PRECO_MANTIMENTOS
            self.calendario.repor()
            self.jogo.narrar("Você repõe água, provisões e lenha.")
            self.esconderijo()

    def atributos(self) -> None:
        self.jogo.narrar(f"Pontos de atributo disponíveis: {self.p.pontos}.", "local")
        opcoes = [
            (
                f"{nome} +1 · atual {valor}",
                partial(self.melhorar, nome),
                self.p.pontos > 0,
                self.previa_atributo(nome),
            )
            for nome, valor in self.p.atributos.items()
        ]
        self.jogo.menu(*opcoes, ("Voltar", self.esconderijo))

    def previa_atributo(self, nome: str) -> str:
        atual = self.p
        valor = atual.atributos[nome]
        futuro = replace(atual, atributos={**atual.atributos, nome: valor + 1})
        futuro.recalcular_vida()

        def pct(chance: int) -> str:
            return f"{chance / 10:g}%".replace(".", ",")

        detalhes = [f"{nome}: {valor} → {valor + 1}"]
        arma = dados_arma(atual.arma)
        escala_arma = arma.atributo_ataque if arma else "FOR"

        if nome == escala_arma:
            antes = ESCALA_DANO * (valor // 2)
            depois = ESCALA_DANO * ((valor + 1) // 2)
            detalhes.append(f"Bônus de dano base físico: +{antes} → +{depois}")

        if nome == "AGI":
            bonus = bonus_equipamento(atual.armadura, "Esquiva")
            antes = pct(chance_esquiva(valor, bonus))
            depois = pct(chance_esquiva(valor + 1, bonus))
            detalhes.append(f"Esquiva: {antes} → {depois}")
        elif nome == "VIT":
            detalhes.append(f"PV máximos: {atual.vida_maxima} → {futuro.vida_maxima}")
        elif nome == "INT":
            detalhes.append(f"Mana máxima: {atual.mana_maxima} → {futuro.mana_maxima}")
            if arma and arma.escudo_por_int:
                antes = valor * arma.escudo_por_int
                depois = (valor + 1) * arma.escudo_por_int
                detalhes.append(f"Escudo arcano: {antes} → {depois}")
        elif nome == "DES":
            detalhes.append(
                f"Estamina máxima: {atual.estamina_maxima} → {futuro.estamina_maxima}"
            )
        elif nome == "SOR":
            antes = pct(atual.chance_critico)
            depois = pct(futuro.chance_critico)
            detalhes.append(f"Crítico de SOR: {antes} → {depois}")
            detalhes.append(
                f"Duplicação: {pct(chance_duplicar(valor))} → "
                f"{pct(chance_duplicar(valor + 1))}"
            )

        if len(detalhes) == 1:
            detalhes.append("Útil em provações. O golpe equipado escala com outro atributo.")

        return " · ".join(detalhes)

    def melhorar(self, atributo: str) -> None:
        if self.p.melhorar(atributo):
            self.jogo.narrar(f"{atributo} aumentou.", "ganho")
        self.atributos()

    def conquistas(self) -> None:
        nomes = sorted(self.p.trofeus | self.p.guardados)
        self.jogo.narrar("Conquistas no Esconderijo", "local")
        self.jogo.narrar("\n".join(nomes) or "Nenhuma conquista registrada.")
        self.jogo.menu(("Voltar", self.esconderijo))

    def menu_musicas(self) -> None:
        opcoes = [
            (titulo, partial(self.escolher_musica, chave),
             chave not in TRILHAS_BLOQUEADAS or chave in self.jogo.musicas,
             "Recompensa de contrato" if chave in TRILHAS_BLOQUEADAS and chave not in self.jogo.musicas else "")
            for chave, titulo in TRILHAS.items()
        ]
        self.jogo.menu(*opcoes, ("Voltar", self.esconderijo))

    def escolher_musica(self, chave: str) -> None:
        if chave in TRILHAS_BLOQUEADAS and chave not in self.jogo.musicas:
            return
        self.jogo.trilha_esconderijo = self.jogo.trilha = chave
        self.menu_musicas()

    def santuario(self) -> None:
        self.jogo.local = "Santuário"
        self.jogo.apresentar_local("Santuário")
        pode_meditar = self.p.mana < self.p.mana_maxima and self.p.mochila["Seda lunar"] > 0
        self.jogo.menu(
            ("Torneio da Centelha", self.menu_torneio, True,
             "Enfrente os guardiões para ser digno de usar seus poderes."),
            ("Meditar", self.meditar, pode_meditar, "Recupera 100% da sua Mana. Consome 1 Seda lunar."),
            ("Voltar ao Esconderijo", self.esconderijo),
        )

    def menu_torneio(self) -> None:
        self.jogo.narrar(f"Escolha um guardião. Cada desafio custa {PRECO_TORNEIO}.", "local")
        tem_material = any(
            self.p.mochila[item] >= quantidade
            for item, (quantidade, _) in PAGAMENTOS_TORNEIO.items()
        )
        opcoes = [
            (f"Enfrentar {guardiao.nome}", partial(self.menu_pagamento_torneio, magia),
             tem_material and magia not in self.p.habilidades,
             "Magia já aprendida" if magia in self.p.habilidades else magia)
            for magia, guardiao in GUARDIOES.items()
        ]
        self.jogo.menu(*opcoes, ("Voltar", self.santuario))

    def menu_pagamento_torneio(self, magia: str) -> None:
        if magia not in GUARDIOES or magia in self.p.habilidades or self.no_torneio:
            return
        guardiao = GUARDIOES[magia]
        self.jogo.narrar(guardiao.introducao, "local")
        self.jogo.narrar(
            f"Ao vencer {guardiao.nome}, você aprende {magia}. {descrever_magia(magia)}"
        )
        self.jogo.narrar(f"Como deseja desafiar o {guardiao.nome}?", "local")
        opcoes = [
            (f"Pagar {quantidade} {nome}", partial(self.torneio, magia, item),
             self.p.mochila[item] >= quantidade, f"Na mochila: {self.p.mochila[item]}")
            for item, (quantidade, nome) in PAGAMENTOS_TORNEIO.items()
        ]
        self.jogo.menu(*opcoes, ("Voltar aos guardiões", self.menu_torneio))

    def meditar(self) -> None:
        if self.p.mana < self.p.mana_maxima and self.p.mochila["Seda lunar"] > 0:
            self.p.mochila["Seda lunar"] -= 1
            self.p.restaurar_mana(self.p.mana_maxima)
            self.jogo.narrar("A seda se desfaz. Sua Mana foi restaurada.", "ganho")
            self.santuario()

    def torneio(self, magia: str, item: str) -> None:
        if (not self.pode_navegar or magia not in GUARDIOES or magia in self.p.habilidades
                or item not in PAGAMENTOS_TORNEIO):
            return
        quantidade, _ = PAGAMENTOS_TORNEIO[item]
        if self.p.mochila[item] < quantidade:
            return
        self.p.mochila[item] -= quantidade
        self.no_torneio = True
        inimigo = GUARDIOES[magia].criar(self.p.nivel)
        self.jogo.iniciar_combate(
            inimigo, partial(self.vencer_torneio, magia), self.morrer, magia_guardiao=magia
        )

    def vencer_torneio(self, magia: str) -> None:
        self.no_torneio = False
        self.p.habilidades.add(magia)
        self.p.trofeus.add(f"Torneio da Centelha · {magia}")
        self.jogo.narrar(f"Você aprende {magia}.", "ganho")
        self.santuario()
