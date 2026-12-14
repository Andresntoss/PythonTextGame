"""Semanas inteiras, quatro por mês e doze meses por ano."""

from dataclasses import dataclass

from valdorna.regras.balanceamento import DESCANSOS_MENSAIS, PRECO_MANTIMENTOS


@dataclass
class Calendario:
    semanas: int = 0
    mantimentos: int = DESCANSOS_MENSAIS

    @property
    def ciclo(self) -> int:
        return self.semanas // DESCANSOS_MENSAIS

    @property
    def ultima_semana(self) -> bool:
        return self.semanas % DESCANSOS_MENSAIS == DESCANSOS_MENSAIS - 1

    @property
    def data(self) -> str:
        return (
            f"Semana {self.semanas % DESCANSOS_MENSAIS + 1} · "
            f"Mês {self.ciclo % 12 + 1} · Ano {self.ciclo // 12 + 1}"
        )

    def descansar(self) -> bool:
        if not self.mantimentos:
            return False
        self.mantimentos -= 1
        self.semanas += 1
        return True

    def pode_repor(self, ouro: int) -> bool:
        return not self.mantimentos and ouro >= PRECO_MANTIMENTOS

    def repor(self) -> None:
        self.mantimentos = DESCANSOS_MENSAIS
