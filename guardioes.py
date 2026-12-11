"""Perfis dos guardiões do Torneio da Centelha."""

from dataclasses import dataclass

from inimigos import criar_inimigo

CUSTO_TORNEIO = 2


@dataclass(frozen=True)
class Guardiao:
    nome: str
    ajuste_nivel: int
    arma: str
    armadura: str

    def criar(self, nivel_jogador: int):
        nivel = max(1, nivel_jogador + self.ajuste_nivel)
        return criar_inimigo(
            self.nome, nivel, 230 + 16 * nivel, 3 + nivel // 2,
            self.arma, self.armadura,
        )


GUARDIOES = {
    "Centelha": Guardiao("Guardião da Centelha", 0, "Maça", "Gibão acolchoado"),
    "Véu": Guardiao("Guardião do Véu", -3, "Espada simples", "Peitoral de placa"),
    "Veneno": Guardiao("Guardião do Veneno", 4, "Lança", "Colete de couro"),
}
