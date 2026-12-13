"""Eventos de expedição escritos por região e situação."""

from dataclasses import dataclass

from valdorna.regras.balanceamento import XP_CONTRATO_POR_NIVEL


@dataclass(frozen=True)
class Evento:
    texto: str
    saque: tuple[str, ...]
    atributo: str = "DES"
    item: str = ""
    inimigo: str = ""
    objetivo: bool = False
    enigma: tuple[str, ...] = ()
    solucao: str = ""
    dificuldade: int = 0
    uso_tocha: str = ""


@dataclass(frozen=True)
class Situacao:
    titulo: str
    chegadas: tuple[Evento, ...]
    descobertas: tuple[Evento, ...]
    finais: tuple[Evento, ...]


@dataclass(frozen=True)
class Contrato:
    nome: str
    nivel: int
    ouro: int
    situacao: int
    evento: Evento
    recompensa: str = ""
    faixa: int = 0
    musica: str = ""

    @property
    def xp(self) -> int:
        return XP_CONTRATO_POR_NIVEL * self.nivel


