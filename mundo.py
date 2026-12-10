"""Navegação, serviços da cidade e retorno das expedições."""

from collections import Counter
from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from balanceamento import (
    CHANCE_FORRAGEIO, CHANCE_MATERIAL_RARO, DESCANSOS_MENSAIS, FAIXAS,
    ESTAMINA_MAXIMA, MAX_FORRAGEIO, PRECO_MANTIMENTOS,
)
from calendario import Calendario
from cidade import Cidade
from conteudo import SITUACOES, Contrato
from guilda import pertence_regiao
from expedicao import Expedicao
from inimigos import criar_inimigo
from itens import ITENS, MATERIAIS_RAROS, TABELAS_FORRAGEIO, Pilha, distribuir_pilhas
from personagem import Personagem

if TYPE_CHECKING:
    from jogo import Jogo


class Mundo:
    """Mantém contratos, destinos e transações do jogo após a fuga."""

    def __init__(self, jogo: "Jogo") -> None:
        self.jogo = jogo
        self.liberado = False
        self.expedicao: Expedicao | None = None
        self.ultima_situacao: dict[str, str] = {}
        self.forrageios = MAX_FORRAGEIO
        self.cidade = Cidade(jogo)
        self.calendario = Calendario()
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
            self.liberado and self.expedicao is None
            and not self.no_torneio and not self.ocupado
        )

    def viajar(self, destino: str) -> None:
        if self.pode_navegar and destino in self.destinos:
            self.destinos[destino]()

    def liberar(self) -> None:
        self.liberado = True
        self.jogo.narrar("O menu de navegação está disponível.")
        self.esconderijo()

    def regiao(self, nome: str) -> None:
        self.jogo.local = nome
        armadura = {"Floresta": "Couro", "Montanha": "Placa", "Caverna": "Pano"}
        self.jogo.narrar(
            f"{nome} · Proteção mais comum: {armadura[nome]}.", "local"
        )
        faixas = [
            (f"Lv {faixa}", partial(self.preparar, nome), indice == 0)
            for indice, faixa in enumerate(FAIXAS)
        ]
        self.jogo.menu(*faixas, (
            f"Forragear ({self.forrageios}/{MAX_FORRAGEIO})",
            partial(self.forragear, nome), self.forrageios > 0,
        ))

    def preparar(self, regiao: str) -> None:
        opcoes = [("Entrar em uma expedição livre", partial(self.entrar, regiao))]
        contrato = self.cidade.contrato
        if (
            contrato is not None and pertence_regiao(contrato, regiao)
            and not self.cidade.contrato_pronto
        ):
            opcoes.append((contrato.nome, partial(self.entrar, regiao, contrato)))
        self.jogo.menu(*opcoes, ("Voltar", partial(self.regiao, regiao)))

    def entrar(self, regiao: str, contrato: Contrato | None = None) -> None:
        situacoes = SITUACOES[regiao]
        if contrato:
            situacao = situacoes[contrato.situacao]
        else:
            anterior = self.ultima_situacao.get(regiao)
            candidatas = [situacao for situacao in situacoes if situacao.titulo != anterior]
            situacao = self.jogo.sorteio.choice(candidatas or situacoes)
        self.ultima_situacao[regiao] = situacao.titulo
        self.expedicao = Expedicao(self, regiao, situacao, contrato)
        self.expedicao.iniciar()

    def recarregar_forrageio(self) -> None:
        self.forrageios = MAX_FORRAGEIO

    def forragear(self, regiao: str) -> None:
        self.forrageios -= 1
        voltar = partial(self.regiao, regiao)
        if self.jogo.sorteio.random() >= CHANCE_FORRAGEIO:
            self.jogo.narrar("Você procura nas imediações e volta de mãos vazias.")
            voltar()
            return
        item = self.jogo.sorteio.choice(TABELAS_FORRAGEIO[regiao])
        self.oferecer_achado(item, voltar)

    def oferecer_achado(
        self, item: str, continuar: Callable[[], None],
        saque: Counter[str] | None = None
    ) -> None:
        self.ocupado = True
        self.jogo.narrar(f"Você encontra: {item}.", "ganho")
        self.menu_achado(item, continuar, saque)

    def menu_achado(
        self, item: str, continuar: Callable[[], None], saque: Counter[str] | None
    ) -> None:
        cabe = self.p.pode_carregar(item, saque)
        opcoes = [("Pegar " + item, partial(self.pegar, item, continuar, saque), cabe)]
        if not cabe:
            self.jogo.narrar("Sem espaço. Você pode liberar um espaço ou deixar o achado.")
            opcoes.extend(
                (f"Descartar {pilha.nome} ×{pilha.total}"
                 + (f" ({pilha.provisoria} provis.)" if pilha.provisoria else ""),
                 partial(self.descartar, pilha, item, continuar, saque))
                for pilha in distribuir_pilhas(self.p.mochila, saque)
            )
        self.jogo.menu(*opcoes, ("Deixar", partial(self.finalizar_achado, continuar)))

    def descartar(
        self, pilha: Pilha, item: str, continuar: Callable[[], None],
        saque: Counter[str] | None
    ) -> None:
        self.p.mochila[pilha.nome] -= pilha.total - pilha.provisoria
        if saque is not None:
            saque[pilha.nome] -= pilha.provisoria
        self.jogo.narrar(f"Você deixa para trás {pilha.nome} ×{pilha.total}.")
        self.menu_achado(item, continuar, saque)

    def pegar(
        self, item: str, continuar: Callable[[], None], saque: Counter[str] | None
    ) -> None:
        destino = self.p.mochila if saque is None else saque
        destino[item] += 1
        self.finalizar_achado(continuar)

    def finalizar_achado(self, continuar: Callable[[], None]) -> None:
        self.ocupado = False
        continuar()

    def concluir_expedicao(self, expedicao: Expedicao) -> None:
        p = self.p
        p.mochila.update(+expedicao.saques)
        novos = p.ganhar_xp(expedicao.xp)
        self.jogo.narrar(f"Expedição concluída. Saque confirmado e {expedicao.xp} XP.", "ganho")
        if novos:
            self.jogo.narrar(f"Você ganhou {novos} ponto(s) de atributo.")
        if expedicao.contrato and expedicao.objetivo:
            self.cidade.contrato_pronto = True
            self.jogo.narrar("Objetivo cumprido. Entregue o contrato na Taverna.")
        p.trofeus.add(expedicao.titulo)
        regiao = expedicao.regiao
        self.expedicao = None
        if self.jogo.sorteio.random() < CHANCE_MATERIAL_RARO:
            self.oferecer_achado(
                self.jogo.sorteio.choice(MATERIAIS_RAROS),
                partial(self.regiao, regiao),
            )
        else:
            self.regiao(regiao)

    def morrer(self) -> None:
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
        self.jogo.narrar(
            f"Esconderijo · {c.data} · Mantimentos {c.mantimentos}/{DESCANSOS_MENSAIS}",
            "local",
        )
        precisa_descanso = (
            self.p.vida < self.p.vida_maxima or self.p.estamina < ESTAMINA_MAXIMA
        )
        self.jogo.menu(
            ("Descansar", self.descansar, bool(c.mantimentos and precisa_descanso)),
            (f"Repor mantimentos · {PRECO_MANTIMENTOS} ouro", self.repor,
             c.pode_repor(self.p.ouro)),
            ("Melhorar atributos", self.atributos, self.p.pontos > 0),
            ("Guardar troféus", self.guardar),
        )

    def descansar(self) -> None:
        if self.p.vida == self.p.vida_maxima and self.p.estamina == ESTAMINA_MAXIMA:
            return
        anterior = self.calendario.ciclo
        if not self.calendario.descansar():
            return
        self.p.descansar()
        self.p.furia = 0
        self.jogo.narrar("Você recupera toda a vida e a estamina.", "ganho")
        if self.calendario.ciclo != anterior:
            self.jogo.narrar("Começou um novo mês. O quadro da Guilda mudou.", "local")
        self.esconderijo()

    def repor(self) -> None:
        if self.calendario.pode_repor(self.p.ouro):
            self.p.ouro -= PRECO_MANTIMENTOS
            self.calendario.repor()
            self.jogo.narrar("Você repõe água, provisões e lenha.")
            self.esconderijo()

    def atributos(self) -> None:
        opcoes = [
            (f"{nome} +1 · atual {valor}", partial(self.melhorar, nome), self.p.pontos > 0)
            for nome, valor in self.p.atributos.items()
        ]
        self.jogo.menu(*opcoes, ("Voltar", self.esconderijo))

    def melhorar(self, atributo: str) -> None:
        if self.p.melhorar(atributo):
            self.jogo.narrar(f"{atributo} aumentou. Restam {self.p.pontos} ponto(s).")
        self.atributos()

    def guardar(self) -> None:
        self.p.guardados.update(self.p.trofeus)
        self.p.trofeus.clear()
        self.jogo.narrar("Troféus guardados: " + (", ".join(sorted(self.p.guardados)) or "nenhum"))
        self.esconderijo()

    def santuario(self) -> None:
        self.jogo.local = "Santuário"
        self.jogo.narrar("Torneio da Centelha · Sacrifique um item mágico para participar.")
        opcoes = [
            (f"Sacrificar {nome} e entrar", partial(self.torneio, nome))
            for nome, quantidade in self.p.mochila.items()
            if quantidade and ITENS[nome].magico and "Centelha" not in self.p.habilidades
        ]
        if not opcoes:
            opcoes.append(("Requer um item mágico e Centelha inédita", self.santuario, False))
        self.jogo.menu(*opcoes, ("Voltar ao Esconderijo", self.esconderijo))

    def torneio(self, item: str) -> None:
        self.p.mochila[item] -= 1
        self.no_torneio = True
        inimigo = criar_inimigo("Campeão do santuário", 4, 90, 2, "Maça", "Gibão acolchoado")
        self.jogo.iniciar_combate(inimigo, self.vencer_torneio, self.morrer)

    def vencer_torneio(self) -> None:
        self.no_torneio = False
        self.p.habilidades.add("Centelha")
        self.p.trofeus.add("Torneio da Centelha")
        self.jogo.narrar("Você aprende Centelha, um golpe baseado em INT.")
        self.santuario()
