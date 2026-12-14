"""Resolve rodadas com estamina compartilhada e Fúria exclusiva do jogador."""

from collections.abc import Generator
from math import prod
from random import Random

from valdorna.regras.balanceamento import (
    ACOES_BASICAS, ACOES_COMBATE, CHANCE_DERRUBAR, DEFESA_PERCENTUAL,
    DANO_CRITICO_PERCENTUAL, DANO_POR_REFINO, ESCALA_DANO, FURIA_MAXIMA, FURIA_POR_GOLPE,
    D20_FALHA_PERCENTUAL, D20_MARGEM_PERCENTUAL, D20_NEUTRO,
    chance_esquiva,
    RECUPERACAO_ESTAMINA, VANTAGENS,
)
from valdorna.dados.itens import bonus_equipamento, dados_arma, separar_refino
from valdorna.regras.magias import MAGIAS, REDUCAO_VEU_PERCENTUAL, dano_base_veneno
from valdorna.nucleo.inimigos import descrever_intencao
from valdorna.nucleo.personagem import Combatente, Personagem

LIMIAR_MAGIA_GUARDIAO_PERCENTUAL = 50


def calcular_dano(
    atacante: Combatente, alvo: Combatente, acao: str, defendendo: bool
) -> int:
    magia = MAGIAS.get(acao)
    base = magia.base_dano if magia else ACOES_COMBATE[acao][1]
    arma = dados_arma(atacante.arma) if not magia else None
    atributo = magia.atributo if magia else (arma.atributo_ataque if arma else "FOR")
    dano = ESCALA_DANO * (base + atacante.atributos[atributo] // 2)
    if arma and atacante.arma:
        dano += DANO_POR_REFINO * separar_refino(atacante.arma)[1]
    armadura = alvo.tipo_protecao
    tipo = atacante.tipo_ataque if not magia else "—"
    vantagem = VANTAGENS.get(tipo, {}).get(armadura, 100)
    bonus = arma.bonus if arma and arma.golpe == acao else 0
    defesa = 100 - DEFESA_PERCENTUAL if defendendo else 100
    modificador = bonus_equipamento(atacante.arma, "Dano físico") if arma else 0
    percentual = arma.percentual_dano_fisico if arma else 100
    fatores = (100 + bonus, 100 + modificador, vantagem, defesa, percentual)
    divisor = 100 ** len(fatores)
    return max(1, (dano * prod(fatores) + divisor // 2) // divisor)


class Combate:
    """Sorteia uma ação pagável e resolve primeiro a ação do jogador."""

    def __init__(
        self, jogador: Personagem, inimigo: Combatente, sorteio: Random,
        *, magia_guardiao: str | None = None,
    ) -> None:
        self.jogador = jogador
        self.inimigo = inimigo
        self.sorteio = sorteio
        self.efeitos: list[str] = []
        self.rolagens: list[tuple[str, int]] = []
        self.veu = 0
        self.veneno = 0
        self.veu_inimigo = 0
        self.veneno_jogador = 0
        self.magia_guardiao = magia_guardiao
        self.magia_guardiao_usada = False
        arma = dados_arma(jogador.arma)
        self.escudo_maximo = jogador.atributos["INT"] * arma.escudo_por_int if arma else 0
        self.escudo = self.escudo_maximo
        self.absorcao_escudo = arma.absorcao_escudo_percentual if arma else 0
        self.efeitos_encerrados: list[str] = []
        self.acao_prevista = self.escolher_inimigo()
        self.acao_jogador_pendente: str | None = None
        self.passos_adversario: Generator[tuple[str, bool], None, None] | None = None
        self.dado_inimigo_exibido = False

    @property
    def intencao(self) -> str:
        if self.acao_prevista in MAGIAS:
            return f"{self.inimigo.nome} prepara {self.acao_prevista}."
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

    def detalhe_acao(self, acao: str) -> str:
        """Descreve custo, efeito e dano de referência sem rolar o dado."""
        if acao == "Levantar":
            return "Gasta o turno para se levantar."

        magia = MAGIAS.get(acao)
        if magia:
            detalhes = [f"Custa {magia.custo_mana} Mana"]
            if self.jogador.mana < magia.custo_mana:
                detalhes.append(f"Faltam {magia.custo_mana - self.jogador.mana} Mana")
            if acao == "Véu":
                detalhes.append(f"Reduz {REDUCAO_VEU_PERCENTUAL}% do dano recebido por {magia.turnos} turnos")
            elif acao == "Veneno":
                dano = self.dano_veneno(self.jogador, self.inimigo)
                detalhes.append(f"{dano} de dano por turno, por {magia.turnos} turnos")
            base = magia.base_dano
        else:
            custo, base, recupera = ACOES_COMBATE[acao]
            detalhes = [f"Custa {custo} EST"]
            if self.jogador.estamina < custo:
                detalhes.append(f"Faltam {custo - self.jogador.estamina} EST")
            if recupera:
                detalhes.append(f"Recupera até {RECUPERACAO_ESTAMINA} EST")
            if acao == "Defender":
                detalhes.append(f"Reduz {DEFESA_PERCENTUAL}% do dano recebido do golpe")
            elif acao == "Investida":
                detalhes.append(f"{CHANCE_DERRUBAR * 100:g}% de chance de derrubar")
            elif acao == "Golpe especial":
                detalhes.append(f"Consome {FURIA_MAXIMA} de Fúria")

        if base:
            defesa = self.acao_prevista == "Defender"
            dano = calcular_dano(self.jogador, self.inimigo, acao, defesa)
            dano = self.dano_final(self.jogador, self.reduzir_por_veu(self.inimigo, dano))
            if self.veu_inimigo:
                detalhes.append("Véu do guardião ativo")
            guarda = " com o alvo em guarda" if defesa else ""
            detalhes.append(f"{dano} de dano no d20 {D20_NEUTRO}{guarda}, sem crítico")
        return " · ".join(detalhes)

    def escolher_inimigo(self) -> str:
        if self.inimigo.caido:
            return "Levantar"
        if (
            self.magia_guardiao and not self.magia_guardiao_usada
            and 0 < self.inimigo.vida * 100
            <= self.inimigo.vida_maxima * LIMIAR_MAGIA_GUARDIAO_PERCENTUAL
        ):
            return self.magia_guardiao
        pagaveis = [
            nome for nome in ACOES_BASICAS
            if self.inimigo.estamina >= ACOES_COMBATE[nome][0]
        ]
        return self.sorteio.choice(pagaveis) if pagaveis else "Recobrar o fôlego"

    def rodada(self, acao: str) -> list[str]:
        """Resolve os dois turnos sem pausas para uso fora da interface."""
        mensagens = self.vez_do_jogador(acao)
        if mensagens:
            mensagens.extend(self.vez_do_adversario())
        return mensagens

    def vez_do_jogador(self, acao: str) -> list[str]:
        if (self.acao_jogador_pendente is not None or not self.jogador.vida
                or not self.inimigo.vida or not dict(self.opcoes()).get(acao, False)):
            return []
        self.efeitos.clear()
        self.rolagens.clear()
        self.dado_inimigo_exibido = False
        mensagens = self.efeitos_encerrados.copy()
        self.efeitos_encerrados.clear()
        mensagens.extend(self.aplicar_veneno())
        if not self.inimigo.vida:
            return mensagens
        mensagens.extend(self.aplicar_veneno_do_guardiao())
        if not self.jogador.vida:
            return mensagens
        mensagens.extend(self._executar(self.jogador, self.inimigo, acao, self.acao_prevista))
        if self.veu_inimigo == 1 and self.inimigo.vida:
            mensagens.append(f"O Véu de {self.inimigo.nome} se dissipa.")
        self.veu_inimigo = max(0, self.veu_inimigo - 1)
        if self.inimigo.vida:
            if self.veu:
                turno = self.turno_efeito("Véu", self.veu)
                mensagens.append(
                    f"Véu ativo · −{REDUCAO_VEU_PERCENTUAL}% de dano recebido "
                    f"· turno {turno}."
                )
            self.acao_jogador_pendente = acao
        else:
            self.veu = max(0, self.veu - 1)
        return mensagens

    def vez_do_adversario(self) -> list[str]:
        mensagens = []
        while self.acao_jogador_pendente is not None:
            mensagens.append(self.avancar_adversario())
        return mensagens

    def avancar_adversario(self) -> str:
        """Executa uma etapa e mantém a rodada aberta até a última mensagem."""
        acao = self.acao_jogador_pendente
        if acao is None:
            return ""
        if self.passos_adversario is None:
            self.passos_adversario = self.passos_acao(
                self.inimigo, self.jogador, self.acao_prevista, acao,
            )
        passo = next(self.passos_adversario, None)
        mensagem, ultimo = passo if passo is not None else ("A resposta do adversário terminou.", True)
        if ultimo:
            self.passos_adversario.close()
            self.passos_adversario = None
            self.acao_jogador_pendente = None
            self.veu = self.consumir_turno_efeito("Véu", self.veu)
            if self.jogador.vida:
                self.acao_prevista = self.escolher_inimigo()
        return mensagem

    @staticmethod
    def turno_efeito(nome: str, restante: int) -> str:
        total = MAGIAS[nome].turnos
        return f"{total - restante + 1}/{total}"

    def consumir_turno_efeito(self, nome: str, restante: int) -> int:
        if restante == 1:
            self.efeitos_encerrados.append(f"Efeito do {nome} acabou.")
        return max(0, restante - 1)

    def dano_veneno(self, ator: Combatente, alvo: Combatente) -> int:
        dano = dano_base_veneno(ator.atributos["INT"], alvo.vida_maxima)
        return self.dano_final(ator, dano)

    def aplicar_veneno(self) -> list[str]:
        if not self.veneno:
            return []
        turno = self.turno_efeito("Veneno", self.veneno)
        self.veneno = self.consumir_turno_efeito("Veneno", self.veneno)
        dano = self.dano_veneno(self.jogador, self.inimigo)
        dano = self.inimigo.sofrer_dano(dano)
        return [f"Veneno ativo · turno {turno}. {self.inimigo.nome} perde {dano} de vida."]

    def aplicar_veneno_do_guardiao(self) -> list[str]:
        if not self.veneno_jogador:
            return []
        turno = self.turno_efeito("Veneno", self.veneno_jogador)
        self.veneno_jogador -= 1
        dano = self.dano_veneno(self.inimigo, self.jogador)
        dano = self.jogador.sofrer_dano(dano)
        return [f"Veneno do guardião · turno {turno}. {self.jogador.nome} perde {dano} de vida."]

    def reduzir_por_veu(self, alvo: Combatente, dano: int) -> int:
        restante = self.veu if alvo is self.jogador else self.veu_inimigo
        if restante:
            return max(1, dano * (100 - REDUCAO_VEU_PERCENTUAL) // 100)
        return dano

    @staticmethod
    def dano_final(ator: Combatente, dano: int) -> int:
        arma = dados_arma(ator.arma)
        percentual = arma.percentual_dano_final if arma else 100
        return max(1, (dano * percentual + 50) // 100)

    def _executar(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str
    ) -> list[str]:
        return [mensagem for mensagem, _ in self.passos_acao(ator, alvo, acao, resposta)]

    def passos_acao(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str,
    ) -> Generator[tuple[str, bool], None, None]:
        """Produz mensagens e aplica seus efeitos na ordem em que são exibidos."""
        if ator.caido:
            ator.caido = False
            yield f"{ator.nome} gasta o turno se levantando.", True
            return

        if acao in MAGIAS:
            magia = MAGIAS[acao]
            do_jogador = ator is self.jogador
            if do_jogador:
                self.jogador.mana -= magia.custo_mana
            else:
                self.magia_guardiao_usada = True
            if acao == "Véu":
                if do_jogador:
                    self.veu = magia.turnos
                else:
                    self.veu_inimigo = magia.turnos
                yield f"{ator.nome}: Véu.", True
            elif acao == "Veneno":
                if do_jogador:
                    self.veneno = magia.turnos
                else:
                    self.veneno_jogador = magia.turnos
                yield f"{alvo.nome} foi envenenado por {magia.turnos} rodadas.", True
            else:
                yield f"{ator.nome}: {acao}.", False
                yield from self.passos_ataque(ator, alvo, acao, resposta)
            return

        custo, base, recupera = ACOES_COMBATE[acao]
        ator.estamina -= custo
        if not base:
            if recupera:
                self.recuperar_folego(ator)
            yield f"{ator.nome}: {acao}.", True
            return
        yield f"{ator.nome}: {acao}.", False
        for mensagem, ultimo in self.passos_ataque(ator, alvo, acao, resposta):
            if ultimo and recupera:
                self.recuperar_folego(ator)
            yield mensagem, ultimo

    @staticmethod
    def recuperar_folego(ator: Combatente) -> None:
        ator.estamina = min(ator.estamina_maxima, ator.estamina + RECUPERACAO_ESTAMINA)

    def atacar(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str,
    ) -> list[str]:
        return [mensagem for mensagem, _ in self.passos_ataque(ator, alvo, acao, resposta)]

    def passos_ataque(
        self, ator: Combatente, alvo: Combatente, acao: str, resposta: str,
    ) -> Generator[tuple[str, bool], None, None]:
        if acao == "Golpe especial":
            self.jogador.furia = 0
        dado = self.sorteio.randint(1, 20)
        self.rolagens.append((ator.nome, dado))
        if ator is self.inimigo:
            self.dado_inimigo_exibido = True
        if dado == 20:
            fator_dado = DANO_CRITICO_PERCENTUAL
        elif dado == 1:
            fator_dado = D20_FALHA_PERCENTUAL
        else:
            fator_dado = 100 + D20_MARGEM_PERCENTUAL * (dado - D20_NEUTRO)
        ajuste = fator_dado - 100
        percentual = f"{ajuste:+d}" if ajuste else "0"
        yield f"{ator.nome} · d20 de ataque: {dado}. ({percentual}% no ataque)", False
        if dado == 1:
            ator.caido = True
            yield f"{ator.nome} perde o equilíbrio e cai.", False
        # A esquiva ocorre antes dos efeitos de acerto.
        if alvo is self.jogador and self.sorteio.randrange(1000) < chance_esquiva(
            alvo.atributos["AGI"], bonus_equipamento(alvo.armadura, "Esquiva")
        ):
            self.efeitos.append("esquiva")
            yield f"{alvo.nome} esquiva do golpe.", True
            return
        dano = calcular_dano(ator, alvo, acao, resposta == "Defender")
        critico = dado == 20 or (
            2 <= dado <= 19 and ator is self.jogador
            and self.sorteio.randrange(1000) < self.jogador.chance_critico
        )
        fator = DANO_CRITICO_PERCENTUAL if critico else fator_dado
        dano = max(1, (dano * fator + 50) // 100)
        dano = self.dano_final(ator, self.reduzir_por_veu(alvo, dano))
        absorvido = 0
        if alvo is self.jogador:
            absorvido = min(self.escudo, dano * self.absorcao_escudo // 100)
            self.escudo -= absorvido
            dano -= absorvido
        efeito = "critico" if critico else "defesa" if resposta == "Defender" else "ataque"
        self.efeitos.append(efeito)
        dano = alvo.sofrer_dano(dano)
        furia_cheia = False
        if alvo is self.jogador and dano:
            furia_anterior = self.jogador.furia
            nova_furia = min(FURIA_MAXIMA, furia_anterior + FURIA_POR_GOLPE)
            furia_cheia = furia_anterior < FURIA_MAXIMA <= nova_furia
            if not furia_cheia:
                self.jogador.furia = nova_furia
        derrubou = bool(alvo.vida and acao == "Investida" and self.sorteio.random() < CHANCE_DERRUBAR)
        prefixo = "Crítico! " if critico else ""
        mensagem = f"{prefixo}{alvo.nome} perde {dano} de vida."
        if resposta == "Defender":
            mensagem += f" {alvo.nome} estava em guarda."
        if absorvido:
            mensagem += f" O escudo arcano absorve {absorvido} ({self.escudo}/{self.escudo_maximo})."
        yield mensagem, not (furia_cheia or derrubou)
        if furia_cheia:
            self.jogador.furia = FURIA_MAXIMA
            self.efeitos.append("furia")
            yield "Fúria cheia. Golpe especial pronto!", not derrubou
        if derrubou:
            alvo.caido = True
            yield f"{alvo.nome} cai no chão.", True
