"""Coordena cenas, opções e encontros sem depender de Tkinter."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeAlias
from functools import partial
from random import Random

from valdorna.regras.balanceamento import ACOES_COMBATE, FURIA_MAXIMA, LIMITE_BANDAGENS, LIMITE_POCOES_MANA, RECUPERACAO_POCAO_MANA
from valdorna.cenas.capitulo_1 import CapituloUm
from valdorna.nucleo.consumiveis import CURAS, POCAO, Curas, PocoesMana, beber, pode_beber
from valdorna.regras.magias import MAGIAS
from valdorna.dados.locais import LOCAIS
from valdorna.nucleo.combate import Combate
from valdorna.nucleo.rolagens import Prova, ResultadoDado
from valdorna.cenas.mundo import Mundo
from valdorna.nucleo.personagem import Combatente, Personagem, validar_nome
from valdorna.cenas.prologo import Prologo


@dataclass(frozen=True)
class Opcao:
    texto: str
    executar: Callable[[], None]
    habilitada: bool = True
    detalhe: str = ""
    raridade: str = ""


Acao: TypeAlias = Callable[[], None]
OpcaoMenu: TypeAlias = (
    Opcao | tuple[str, Acao] | tuple[str, Acao, bool]
    | tuple[str, Acao, bool, str] | tuple[str, Acao, bool, str, str]
)


class Jogo:
    """Ponto de entrada das ações compartilhado por mouse e teclado."""

    def __init__(self, sorteio: Random | None = None, *, nome: str = "Você") -> None:
        self.sorteio = sorteio if sorteio is not None else Random()
        self.personagem = Personagem(validar_nome(nome))
        self.mortes = 0
        self.historico: list[str] = []
        self.cores: list[str] = []
        self.sons: list[str] = []
        self.criticos_do_jogador = 0
        self.local = "Prólogo"
        self.local_apresentado = ""
        self.trilha = "journey"
        self.trilha_combate = ""
        self.trilha_esconderijo = ""
        self.musicas: set[str] = set()
        self.pocoes_encontro = PocoesMana()
        self.curas_encontro = Curas()
        self.rodada = 0
        self.prova_pendente: Prova | None = None
        self.resultado_dado: ResultadoDado | None = None
        self.dados_combate: tuple[tuple[str, int], ...] = ()
        self.opcoes: list[Opcao] = []
        self.combate: Combate | None = None
        self.tutorial_combate_pendente = False
        self.tutorial_combate_exibido = False
        self.ao_vencer: Callable[[], None] | None = None
        self.ao_morrer: Callable[[], None] | None = None
        self.ao_fugir: Callable[[], None] | None = None
        self.mundo = Mundo(self)
        self.capitulo = CapituloUm(self)
        self.prologo = Prologo(self)
        self.prologo.iniciar()

    def narrar(self, texto: str, cor: str = "") -> None:
        self.historico.append(texto)
        self.cores.append(cor)

    def ganhar_xp(self, quantidade: int) -> None:
        nivel_anterior = self.personagem.nivel
        novos = self.personagem.ganhar_xp(quantidade)
        if novos:
            self.narrar(f"Você ganhou {novos} ponto(s) de atributo.", "ganho")
        elif self.personagem.nivel > nivel_anterior:
            nivel = self.personagem.nivel
            proximo = self.personagem.maior_nivel + 1
            self.narrar(
                f"Nível {nivel} recuperado. O próximo ponto de atributo vem no nível {proximo}.",
                "aviso",
            )

    def som(self, evento: str) -> None:
        self.sons.append(evento)

    @property
    def pode_salvar(self) -> bool:
        return self.mundo.pode_navegar and self.combate is None

    def menu(self, *opcoes: OpcaoMenu) -> None:
        self.opcoes = [opcao if isinstance(opcao, Opcao) else Opcao(*opcao) for opcao in opcoes]

    def escolher(self, numero: str) -> bool:
        if self.prova_pendente is not None:
            return False
        for indice, opcao in enumerate(self.opcoes, 1):
            if numero == str(indice) and opcao.habilitada:
                opcao.executar()
                return True
        return False

    def solicitar_dado(self, prova: Prova) -> None:
        if self.prova_pendente is None:
            self.prova_pendente = prova
            self.resultado_dado = None
            self.dados_combate = ()
            self.narrar(f"Provação: {prova.acao}. Role o d20 no painel.", "aviso")

    def cancelar_dado(self) -> None:
        if self.prova_pendente is not None:
            self.prova_pendente = None
            self.narrar("Você reconsidera a abordagem.")

    def rolar_dado(self) -> ResultadoDado | None:
        prova = self.prova_pendente
        if prova is None:
            return None
        self.prova_pendente = None
        resultado = ResultadoDado(self.sorteio.randint(1, 20), prova.alvo)
        self.resultado_dado = resultado
        cor = "ganho" if resultado.passou else "dano"
        self.narrar(f"d20: {resultado.valor} · Alvo: {resultado.alvo} — {resultado.texto}", cor)
        (prova.sucesso if resultado.passou else prova.falha)()
        return resultado

    @property
    def trilha_atual(self) -> str:
        return self.trilha_combate or self.trilha_esconderijo or self.trilha

    def iniciar_combate(
        self, inimigo: Combatente, vencer: Callable[[], None],
        morrer: Callable[[], None], fugir: Callable[[], None] | None = None,
        *, trilha: str = "",
    ) -> None:
        self.combate = Combate(self.personagem, inimigo, self.sorteio)
        self.trilha_combate = trilha
        self.pocoes_encontro = PocoesMana()
        self.curas_encontro = Curas()
        self.rodada = 0
        self.dados_combate = ()
        self.ao_vencer, self.ao_morrer, self.ao_fugir = vencer, morrer, fugir
        if not self.mundo.liberado and not self.tutorial_combate_exibido:
            self.tutorial_combate_pendente = True
        self.narrar(f"Combate contra {inimigo.nome}.", "local")
        self.anunciar_intencao()
        self.menu_combate()

    def anunciar_intencao(self) -> None:
        if self.combate:
            self.narrar(self.combate.intencao, "aviso")

    def menu_combate(self) -> None:
        if self.combate is None or self.vez_do_adversario:
            return
        opcoes = []
        for nome, habilitada in self.combate.opcoes():
            detalhe = ""
            if nome in MAGIAS:
                custo = MAGIAS[nome].custo_mana
                detalhe = f"{custo} Mana" if habilitada else f"Requer {custo} Mana"
            elif nome in ACOES_COMBATE and ACOES_COMBATE[nome][0]:
                custo = ACOES_COMBATE[nome][0]
                detalhe = f"{custo} EST" if habilitada else f"Faltam {custo - self.personagem.estamina} EST"
            opcoes.append((nome, partial(self.turno, nome), habilitada, detalhe))
        _, saque = self.reserva_pocoes()
        if self.personagem.mochila[POCAO] or (saque and saque[POCAO]):
            opcoes.append(self.opcao_pocao())
        opcoes.extend(self.opcoes_cura(self.menu_combate))
        if self.ao_fugir:
            opcoes.append(("Fugir", self.confirmar_fuga))
        self.menu(*opcoes)

    def confirmar_fuga(self) -> None:
        self.narrar("Fugir descarta o progresso e o saque provisório da incursão.", "aviso")
        self.menu(("Confirmar fuga", self.fugir), ("Voltar", self.menu_combate))

    def fugir(self) -> None:
        fuga = self.ao_fugir
        self.encerrar_combate()
        if fuga:
            fuga()

    def encerrar_combate(self) -> None:
        self.trilha_combate = ""
        self.combate = None
        self.personagem.caido = False
        self.ao_vencer = self.ao_morrer = self.ao_fugir = None

    def reserva_curas(self):
        if self.mundo.expedicao:
            return self.mundo.expedicao.curas, self.mundo.expedicao.saques
        if self.capitulo.ativo:
            return self.capitulo.curas, None
        return (self.curas_encontro if self.combate else Curas()), None

    def opcoes_cura(self, voltar: Callable[[], None]) -> list[tuple]:
        reserva, saque = self.reserva_curas()
        restantes = LIMITE_BANDAGENS - reserva.usadas
        return [
            (f"Usar {nome}", partial(self.usar_cura, nome, voltar),
             reserva.disponivel(self.personagem, nome, saque),
             f"+{cura} PV · {restantes} usos de cura")
            for nome, cura in CURAS.items()
        ]

    def aplicar_cura(self, nome: str, reserva: Curas, saque=None) -> str:
        ganho = reserva.usar(self.personagem, nome, saque)
        if not ganho:
            return ""
        self.som("cura")
        return f"{nome} recupera {ganho} de vida."

    def usar_cura(self, nome: str, voltar: Callable[[], None]) -> None:
        if self.vez_do_adversario:
            return
        reserva, saque = self.reserva_curas()
        mensagem = self.aplicar_cura(nome, reserva, saque)
        if mensagem:
            self.narrar(mensagem, "ganho")
            voltar()

    @property
    def pode_usar_cura_segura(self) -> bool:
        return self.pode_salvar and any(
            Curas().disponivel(self.personagem, nome) for nome in CURAS
        )

    @property
    def vez_do_adversario(self) -> bool:
        return self.combate is not None and self.combate.acao_jogador_pendente is not None

    def turno(self, nome: str) -> None:
        combate = self.combate
        if combate is None:
            return
        vida_inimigo = combate.inimigo.vida
        estamina = self.personagem.estamina
        mensagens = combate.vez_do_jogador(nome)
        if not mensagens:
            return
        self.rodada += 1
        self.narrar(f"Rodada {self.rodada}", "local")
        self.narrar_turno(combate, mensagens)
        self.prologo.dica_combate(nome, combate.inimigo, vida_inimigo - combate.inimigo.vida, estamina)
        if self.vez_do_adversario:
            self.menu()
        else:
            self.finalizar_combate()

    def responder_adversario(self) -> None:
        """Resolve a resposta sem esperar, para quem chama o jogo fora da janela."""
        while self.vez_do_adversario:
            self.avancar_resposta_adversario()

    def avancar_resposta_adversario(self) -> None:
        combate = self.combate
        if combate is None or not self.vez_do_adversario:
            return
        efeitos_anteriores = len(combate.efeitos)
        rolagens_anteriores = len(combate.rolagens)
        mensagem = combate.avancar_adversario()
        if len(combate.rolagens) > rolagens_anteriores:
            self.som("dado")
        self.narrar_turno(combate, [mensagem], efeitos_anteriores)
        if self.vez_do_adversario:
            return
        if not self.personagem.vida:
            self.finalizar_combate()
            return
        self.anunciar_intencao()
        self.menu_combate()

    def narrar_turno(
        self, combate: Combate, mensagens: list[str], inicio_efeitos: int = 0,
    ) -> None:
        self.resultado_dado = None
        rolagens = reversed(combate.rolagens) if combate.dado_inimigo_exibido else combate.rolagens
        self.dados_combate = tuple(rolagens)
        for mensagem in mensagens:
            cor = "dano" if " de vida." in mensagem and " perde " in mensagem else ""
            self.narrar(mensagem, cor)
        for efeito in combate.efeitos[inicio_efeitos:]:
            self.som(efeito)
            if efeito == "critico" and not combate.dado_inimigo_exibido:
                self.criticos_do_jogador += 1

    def finalizar_combate(self) -> None:
        destino = self.ao_vencer if self.personagem.vida else self.ao_morrer
        self.encerrar_combate()
        if destino:
            destino()

    def reserva_pocoes(self):
        if self.mundo.expedicao:
            return self.mundo.expedicao.pocoes, self.mundo.expedicao.saques
        if self.capitulo.ativo:
            return self.capitulo.pocoes, None
        return self.pocoes_encontro, None

    def opcao_pocao(self, voltar=None) -> tuple:
        reserva, saque = self.reserva_pocoes()
        detalhe = f"+{RECUPERACAO_POCAO_MANA} Mana · {LIMITE_POCOES_MANA - reserva.usadas} usos"
        return (
            "Beber Poção de mana", partial(self.usar_pocao, voltar),
            reserva.disponivel(self.personagem, saque), detalhe,
        )

    def usar_pocao(self, voltar=None) -> None:
        if self.vez_do_adversario:
            return
        reserva, saque = self.reserva_pocoes()
        if not reserva.disponivel(self.personagem, saque):
            return

        def beber_na_incursao() -> str:
            ganho = reserva.usar(self.personagem, saque)
            self.som("cura")
            return f"A poção recupera {ganho} de Mana."

        self.narrar(beber_na_incursao(), "ganho")
        if self.combate:
            self.menu_combate()
        elif voltar:
            voltar()
        else:
            self.opcoes = [
                Opcao(*self.opcao_pocao()) if o.texto == "Beber Poção de mana" else o
                for o in self.opcoes
            ]

    @property
    def pode_usar_pocao_segura(self) -> bool:
        return self.pode_salvar and bool(self.personagem.mochila[POCAO]) and pode_beber(self.personagem)

    def usar_pocao_segura(self) -> None:
        if self.pode_usar_pocao_segura:
            ganho = beber(self.personagem, self.personagem.mochila)
            self.som("cura")
            self.narrar(f"A poção recupera {ganho} de Mana.", "ganho")

    def apresentar_local(self, nome: str) -> bool:
        """Narra o local quando há uma mudança de cenário."""
        if self.local_apresentado == nome:
            return False
        self.local_apresentado = nome
        titulo, descricao = LOCAIS[nome]
        self.narrar(titulo, "local")
        self.narrar(descricao)
        return True

    def ficha(self) -> list[str]:
        p = self.personagem
        if not p.adulto:
            return ["Atributos revelados na vida adulta"]
        xp, proximo = p.progresso()
        return [
            f"Nível {p.nivel} · XP {xp}/{proximo}",
            f"Vida {p.vida}/{p.vida_maxima}",
            f"Estamina {p.estamina}/{p.estamina_maxima} · Fúria {p.furia}/{FURIA_MAXIMA}",
            f"Mana {p.mana}/{p.mana_maxima}",
            "  ".join(f"{nome} {valor}" for nome, valor in p.atributos.items()),
            f"Arma · {p.arma or 'Desarmado'}",
            f"Armadura · {p.armadura or 'Nenhuma'}",
            f"Ouro · {p.ouro}   Banco · {p.banco}",
            self.mundo.calendario.data,
        ]
