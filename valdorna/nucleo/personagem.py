"""Ficha, equipamento e recursos do personagem."""

from collections import Counter
from dataclasses import dataclass, field

from valdorna.regras.balanceamento import (
    CAPACIDADE_MOCHILA_INICIAL, ESTAMINA_MAXIMA, MANA_BASE, RECUPERACAO_MORTE_PERCENTUAL,
    VIDA_BASE, VIDA_POR_VIT,
    MANA_POR_DESCANSO, chance_critico, estamina_maxima, perda_xp, xp_proximo,
)
from valdorna.dados.itens import bonus_equipamento, dados_arma, dados_item
from valdorna.nucleo.inventario import espacos_ocupados


def validar_nome(nome: str) -> str:
    nome = nome.strip()
    if not 1 <= len(nome) <= 30 or not nome.isprintable():
        raise ValueError("Escolha um nome de 1 a 30 caracteres.")
    return nome


@dataclass
class Combatente:
    nome: str
    nivel: int = 1
    vida_maxima: int = 0
    vida: int = 0
    estamina: int = ESTAMINA_MAXIMA
    arma: str | None = None
    armadura: str | None = None
    caido: bool = False
    atributos: dict[str, int] = field(
        default_factory=lambda: dict.fromkeys(
            ("FOR", "AGI", "VIT", "INT", "DES", "SOR"), 2
        )
    )

    tipo_ataque_natural: str = "—"
    protecao_natural: str = "Sem armadura"

    @property
    def estamina_maxima(self) -> int:
        return estamina_maxima(self.atributos["DES"]) + bonus_equipamento(
            self.armadura, "Estamina máxima"
        )

    @property
    def tipo_ataque(self) -> str:
        return dados_item(self.arma).dano if self.arma else self.tipo_ataque_natural

    @property
    def tipo_protecao(self) -> str:
        return dados_item(self.armadura).armadura if self.armadura else self.protecao_natural

    def sofrer_dano(self, quantidade: int) -> int:
        dano = min(self.vida, quantidade)
        self.vida -= dano
        return dano


@dataclass
class Personagem(Combatente):
    """Mantém a progressão durável e a mochila do jogador."""

    adulto: bool = False
    mana: int = 0
    origem: str = ""
    furia: int = 0
    xp: int = 0
    maior_nivel: int = 1
    pontos: int = 0
    ouro: int = 0
    banco: int = 0
    capacidade: int = CAPACIDADE_MOCHILA_INICIAL
    mochila: Counter[str] = field(default_factory=Counter)
    trofeus: set[str] = field(default_factory=set)
    guardados: set[str] = field(default_factory=set)
    habilidades: set[str] = field(default_factory=set)

    def aplicar_atributos(self, mudancas: dict[str, int]) -> None:
        for nome, pontos in mudancas.items():
            self.atributos[nome] += pontos

    def tornar_adulto(self) -> None:
        self.adulto = True
        self.recalcular_vida()
        self.descansar()
        self.mana = self.mana_maxima

    @property
    def chance_critico(self) -> int:
        arma = dados_arma(self.arma)
        return chance_critico(
            self.atributos["SOR"], bonus_equipamento(self.arma, "Crítico"),
            arma.multiplicador_critico if arma else 1,
        )

    @property
    def mana_maxima(self) -> int:
        if not self.adulto:
            return 0
        arma = dados_arma(self.arma)
        base = MANA_BASE + self.atributos["INT"] + bonus_equipamento(self.armadura, "Mana máxima")
        return base * (arma.multiplicador_mana if arma else 1) + bonus_equipamento(
            self.arma, "Mana máxima"
        )

    def restaurar_mana(self, quantidade: int) -> int:
        ganho = min(quantidade, self.mana_maxima - self.mana)
        self.mana += ganho
        return ganho

    def recalcular_vida(self) -> None:
        self.vida_maxima = (
            VIDA_BASE + self.atributos["VIT"] * VIDA_POR_VIT
            + bonus_equipamento(self.armadura, "Vida máxima")
        )

    def descansar(self, *, ganho_mana: int = MANA_POR_DESCANSO) -> None:
        self.vida = self.vida_maxima
        self.estamina = self.estamina_maxima
        self.caido = False
        self.restaurar_mana(ganho_mana)

    def progresso(self) -> tuple[int, int]:
        """Retorna o XP dentro do nível e o custo do próximo."""
        inicio = sum(xp_proximo(nivel) for nivel in range(1, self.nivel))
        return self.xp - inicio, xp_proximo(self.nivel)

    def atualizar_nivel(self) -> None:
        nivel, restante = 1, self.xp
        while restante >= xp_proximo(nivel):
            restante -= xp_proximo(nivel)
            nivel += 1
        self.nivel = nivel

    def ganhar_xp(self, quantidade: int) -> int:
        self.xp += quantidade
        self.atualizar_nivel()
        novos = max(0, self.nivel - self.maior_nivel)
        self.pontos += novos
        self.maior_nivel = max(self.maior_nivel, self.nivel)
        return novos

    def morrer(self) -> tuple[int, int]:
        perda = min(self.xp, perda_xp(self.nivel))
        ouro = self.ouro
        self.xp -= perda
        self.ouro = 0
        self.furia = 0
        self.atualizar_nivel()
        self.vida = max(1, self.vida_maxima * RECUPERACAO_MORTE_PERCENTUAL // 100)
        self.estamina = self.estamina_maxima * RECUPERACAO_MORTE_PERCENTUAL // 100
        self.caido = False
        return perda, ouro

    def curar(self, quantidade: int) -> int:
        recuperou = min(quantidade, self.vida_maxima - self.vida)
        self.vida += recuperou
        return recuperou

    def melhorar(self, atributo: str) -> bool:
        if not self.pontos or atributo not in self.atributos:
            return False
        self.pontos -= 1
        self.atributos[atributo] += 1
        self.recalcular_vida()
        return True

    def pode_carregar(
        self, nome: str, provisoria: Counter[str] | None = None
    ) -> bool:
        carga = self.mochila + (provisoria or Counter())
        carga[nome] += 1
        return espacos_ocupados(carga) <= self.capacidade

    def equipar(self, nome: str) -> bool:
        """Troca equipamento somente se a peça antiga couber na bolsa."""
        campo = dados_item(nome).categoria
        if campo not in ("arma", "armadura") or self.mochila[nome] <= 0:
            return False
        carga = self.mochila.copy()
        carga[nome] -= 1
        anterior = getattr(self, campo)
        if anterior:
            carga[anterior] += 1
        if espacos_ocupados(carga) > self.capacidade:
            return False
        self.mochila = +carga
        setattr(self, campo, nome)
        if campo == "armadura":
            self.recalcular_vida()
            self.vida = min(self.vida, self.vida_maxima)
            self.estamina = min(self.estamina, self.estamina_maxima)
        self.mana = min(self.mana, self.mana_maxima)
        return True
