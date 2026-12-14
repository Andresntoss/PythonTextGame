"""Perfis dos guardiões do Torneio da Centelha."""

from dataclasses import dataclass

from valdorna.nucleo.inimigos import criar_inimigo

PAGAMENTOS_TORNEIO = {
    "Seda lunar": (2, "Sedas lunares"),
    "Fragmento arcano": (1, "Fragmento arcano"),
}
PRECO_TORNEIO = " ou ".join(
    f"{quantidade} {nome}" for quantidade, nome in PAGAMENTOS_TORNEIO.values()
)


@dataclass(frozen=True)
class Guardiao:
    nome: str
    ajuste_nivel: int
    arma: str
    armadura: str
    introducao: str

    def criar(self, nivel_jogador: int):
        nivel = max(1, nivel_jogador + self.ajuste_nivel)
        return criar_inimigo(
            self.nome, nivel, 230 + 16 * nivel, 3 + nivel // 2,
            self.arma, self.armadura,
        )


GUARDIOES = {
    "Centelha": Guardiao(
        "Guardião da Centelha", 0, "Maça", "Gibão acolchoado",
        "##################################\n\n"
        "Uma faísca salta entre os dedos do guardião quando ele ergue a maça. "
        "É ele quem guarda o segredo de concentrar a Centelha em um único golpe.",
    ),
    "Véu": Guardiao(
        "Guardião do Véu", -3, "Espada simples", "Peitoral de placa",
        "##################################\n\n"
        "Um brilho tênue cobre a armadura do guardião. Ele sustenta o Véu, "
        "uma proteção arcana que amortece os golpes recebidos.",
    ),
    "Veneno": Guardiao(
        "Guardião do Veneno", 4, "Lança", "Colete de couro",
        "##################################\n\n"
        "Uma gota escura escorre da ponta da lança e sibila ao tocar a pedra. "
        "O guardião protege o segredo de conjurar Veneno, que corrói o inimigo aos poucos.",
    ),
}
