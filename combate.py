"""Resolve rodadas com estamina compartilhada e Fúria exclusiva do jogador."""

from collections.abc import Callable
from random import Random

from balanceamento import (
    ACOES_BASICAS, ACOES_COMBATE, CHANCE_DERRUBAR, DEFESA_PERCENTUAL,
    ESCALA_VIDA, ESTAMINA_MAXIMA, FURIA_MAXIMA, FURIA_POR_GOLPE,
    RECUPERACAO_ESTAMINA, VANTAGENS,
)
from itens import ITENS
from personagem import Combatente, Personagem


def calcular_dano(
    atacante: Combatente, alvo: Combatente, acao: str, defendendo: bool
) -> int:
    _, base, _ = ACOES_COMBATE[acao]
    atributo = "INT" if acao == "Centelha" else "FOR"
    dano = ESCALA_VIDA * (base + atacante.atributos[atributo] // 2)
    arma = ITENS[atacante.arma] if atacante.arma and acao != "Centelha" else None
    armadura = alvo.tipo_protecao
    tipo = atacante.tipo_ataque if acao != "Centelha" else "—"
    vantagem = VANTAGENS.get(tipo, {}).get(armadura, 100)
    bonus = arma.bonus if arma and arma.golpe == acao else 0
    defesa = 100 - DEFESA_PERCENTUAL if defendendo else 100
    return max(1, (dano * (100 + bonus) * vantagem * defesa + 500000) // 1000000)


class Combate:
    """Sorteia uma ação pagável e resolve primeiro a ação do jogador."""

    def __init__(
        self, jogador: Personagem, inimigo: Combatente, sorteio: Random
    ) -> None:
        self.jogador = jogador
        self.inimigo = inimigo
        self.sorteio = sorteio

    def opcoes(self) -> list[tuple[str, bool]]:
        if self.jogador.caido:
            return [("Levantar", True)]
        nomes = list(ACOES_BASICAS)
        if self.jogador.estamina < ACOES_COMBATE["Ataque fraco"][0]:
            nomes.append("Recobrar o fôlego")
        if self.jogador.furia >= FURIA_MAXIMA:
            nomes.append("Golpe especial")
        if "Centelha" in self.jogador.habilidades:
            nomes.append("Centelha")
        return [
            (nome, self.jogador.estamina >= ACOES_COMBATE[nome][0])
            for nome in nomes
        ]

    def escolher_inimigo(self) -> str:
        if self.inimigo.caido:
            return "Levantar"
        pagaveis = [
            nome for nome in ACOES_BASICAS
            if self.inimigo.estamina >= ACOES_COMBATE[nome][0]
        ]
        return self.sorteio.choice(pagaveis) if pagaveis else "Recobrar o fôlego"

    def rodada(self, acao: str, usar_item: Callable[[], str] | None = None) -> list[str]:
        if not self.jogador.vida or not self.inimigo.vida:
            return []
        if usar_item is None and not dict(self.opcoes()).get(acao, False):
            return []
        resposta = self.escolher_inimigo()
        mensagens = (
            [usar_item()] if usar_item
            else self.executar(self.jogador, self.inimigo, acao, resposta)
        )
        if self.inimigo.vida:
            mensagens.extend(
                self.executar(self.inimigo, self.jogador, resposta, acao)
            )
        return mensagens

    def executar(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str
    ) -> list[str]:
        if ator.caido:
            ator.caido = False
            return [f"{ator.nome} gasta o turno se levantando."]

        custo, base, recupera = ACOES_COMBATE[acao]
        ator.estamina -= custo
        mensagens = [f"{ator.nome}: {acao}."]
        if base:
            mensagens.extend(self.atacar(ator, alvo, acao, resposta))
        if recupera:
            ator.estamina = min(
                ESTAMINA_MAXIMA, ator.estamina + RECUPERACAO_ESTAMINA
            )
        return mensagens

    def atacar(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str
    ) -> list[str]:
        if acao == "Golpe especial":
            self.jogador.furia = 0
        dano = calcular_dano(ator, alvo, acao, resposta == "Defender")
        dano = alvo.sofrer_dano(dano)
        mensagens = [f"{alvo.nome} perde {dano} de vida."]
        if alvo is self.jogador and dano:
            self.jogador.furia = min(
                FURIA_MAXIMA, self.jogador.furia + FURIA_POR_GOLPE
            )
        if alvo.vida and acao == "Investida" and self.sorteio.random() < CHANCE_DERRUBAR:
            alvo.caido = True
            mensagens.append(f"{alvo.nome} cai no chão.")
        return mensagens
