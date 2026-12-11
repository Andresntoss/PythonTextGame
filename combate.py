"""Resolve rodadas com estamina compartilhada e Fúria exclusiva do jogador."""

from random import Random

from balanceamento import (
    ACOES_BASICAS, ACOES_COMBATE, CHANCE_DERRUBAR, DEFESA_PERCENTUAL,
    DANO_CRITICO_PERCENTUAL, ESCALA_VIDA, FURIA_MAXIMA, FURIA_POR_GOLPE,
    D20_FALHA_PERCENTUAL, D20_MARGEM_PERCENTUAL, D20_NEUTRO,
    chance_critico, chance_esquiva,
    RECUPERACAO_ESTAMINA, VANTAGENS,
)
from itens import dados_item, separar_refino
from magias import MAGIAS, REDUCAO_VEU_PERCENTUAL, VENENO_BASE
from inimigos import descrever_intencao
from personagem import Combatente, Personagem


def calcular_dano(
    atacante: Combatente, alvo: Combatente, acao: str, defendendo: bool
) -> int:
    magia = MAGIAS.get(acao)
    base = magia.base_dano if magia else ACOES_COMBATE[acao][1]
    atributo = magia.atributo if magia else "FOR"
    dano = ESCALA_VIDA * (base + atacante.atributos[atributo] // 2)
    arma = dados_item(atacante.arma) if atacante.arma and not magia else None
    if arma and atacante.arma:
        dano += 2 * separar_refino(atacante.arma)[1]
    armadura = alvo.tipo_protecao
    tipo = atacante.tipo_ataque if not magia else "—"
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
        self.efeitos: list[str] = []
        self.rolagens: list[tuple[str, int]] = []
        self.veu = 0
        self.veneno = 0
        self.acao_prevista = self.escolher_inimigo()

    @property
    def intencao(self) -> str:
        return descrever_intencao(self.inimigo, self.acao_prevista)

    def opcoes(self) -> list[tuple[str, bool]]:
        if self.jogador.caido:
            return [("Levantar", True)]
        nomes = list(ACOES_BASICAS)
        if self.jogador.estamina < ACOES_COMBATE["Ataque fraco"][0]:
            nomes.append("Recobrar o fôlego")
        if self.jogador.furia >= FURIA_MAXIMA:
            nomes.append("Golpe especial")
        magias = [(nome, self.jogador.mana >= magia.custo_mana)
                  for nome, magia in MAGIAS.items() if nome in self.jogador.habilidades]
        return [
            (nome, self.jogador.estamina >= ACOES_COMBATE[nome][0])
            for nome in nomes
        ] + magias

    def escolher_inimigo(self) -> str:
        if self.inimigo.caido:
            return "Levantar"
        pagaveis = [
            nome for nome in ACOES_BASICAS
            if self.inimigo.estamina >= ACOES_COMBATE[nome][0]
        ]
        return self.sorteio.choice(pagaveis) if pagaveis else "Recobrar o fôlego"

    def rodada(self, acao: str) -> list[str]:
        self.efeitos.clear()
        self.rolagens.clear()
        if not self.jogador.vida or not self.inimigo.vida:
            return []
        if not dict(self.opcoes()).get(acao, False):
            return []
        resposta = self.acao_prevista
        mensagens = self.aplicar_veneno()
        if not self.inimigo.vida:
            return mensagens
        mensagens.extend(self.executar(self.jogador, self.inimigo, acao, resposta))
        if self.inimigo.vida:
            mensagens.extend(
                self.executar(self.inimigo, self.jogador, resposta, acao)
            )
        self.veu = max(0, self.veu - 1)
        if self.jogador.vida and self.inimigo.vida:
            self.acao_prevista = self.escolher_inimigo()
        return mensagens

    def aplicar_veneno(self) -> list[str]:
        if not self.veneno:
            return []
        self.veneno -= 1
        dano = self.inimigo.sofrer_dano(VENENO_BASE + self.jogador.atributos["INT"])
        return [f"Veneno. {self.inimigo.nome} perde {dano} de vida."]

    def executar(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str
    ) -> list[str]:
        if ator.caido:
            ator.caido = False
            return [f"{ator.nome} gasta o turno se levantando."]

        if acao in MAGIAS and isinstance(ator, Personagem):
            magia = MAGIAS[acao]
            ator.mana -= magia.custo_mana
            if acao == "Véu":
                self.veu = magia.turnos
                return ["O Véu reduz o dano recebido em 25% por três rodadas."]
            if acao == "Veneno":
                self.veneno = magia.turnos
                return [f"{alvo.nome} foi envenenado por três rodadas."]
            return [f"{ator.nome}: {acao}.", *self.atacar(ator, alvo, acao, resposta)]

        custo, base, recupera = ACOES_COMBATE[acao]
        ator.estamina -= custo
        mensagens = [f"{ator.nome}: {acao}."]
        if base:
            mensagens.extend(self.atacar(ator, alvo, acao, resposta))
        if recupera:
            ator.estamina = min(
                ator.estamina_maxima, ator.estamina + RECUPERACAO_ESTAMINA
            )
        return mensagens

    def atacar(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str
    ) -> list[str]:
        if acao == "Golpe especial":
            self.jogador.furia = 0
        dado = self.sorteio.randint(1, 20)
        self.rolagens.append((ator.nome, dado))
        mensagens = [f"{ator.nome} · d20 de ataque: {dado}."]
        if dado == 1:
            ator.caido = True
            mensagens.append(f"{ator.nome} perde o equilíbrio e cai.")
        # A esquiva ocorre antes dos efeitos de acerto.
        if alvo is self.jogador and self.sorteio.randrange(1000) < chance_esquiva(
            alvo.atributos["AGI"]
        ):
            self.efeitos.append("esquiva")
            return [*mensagens, f"{alvo.nome} esquiva do golpe."]
        dano = calcular_dano(ator, alvo, acao, resposta == "Defender")
        critico = dado == 20 or (
            2 <= dado <= 19 and ator is self.jogador
            and self.sorteio.randrange(1000) < chance_critico(ator.atributos["SOR"])
        )
        if critico:
            fator = DANO_CRITICO_PERCENTUAL
        elif dado == 1:
            fator = D20_FALHA_PERCENTUAL
        else:
            fator = 100 + D20_MARGEM_PERCENTUAL * (dado - D20_NEUTRO)
        dano = max(1, (dano * fator + 50) // 100)
        if alvo is self.jogador and self.veu:
            dano = max(1, dano * (100 - REDUCAO_VEU_PERCENTUAL) // 100)
        efeito = "critico" if critico else "defesa" if resposta == "Defender" else "ataque"
        self.efeitos.append(efeito)
        dano = alvo.sofrer_dano(dano)
        mensagens.append(f"{'Crítico! ' if critico else ''}{alvo.nome} perde {dano} de vida.")
        if alvo is self.jogador and dano:
            furia_anterior = self.jogador.furia
            self.jogador.furia = min(
                FURIA_MAXIMA, self.jogador.furia + FURIA_POR_GOLPE
            )
            if furia_anterior < FURIA_MAXIMA <= self.jogador.furia:
                self.efeitos.append("furia")
                mensagens.append("Fúria cheia. Golpe especial pronto!")
        if alvo.vida and acao == "Investida" and self.sorteio.random() < CHANCE_DERRUBAR:
            alvo.caido = True
            mensagens.append(f"{alvo.nome} cai no chão.")
        return mensagens
