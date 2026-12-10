"""Dois slots JSON locais com gravação atômica."""

import json
import os
from collections import Counter
from dataclasses import fields
from pathlib import Path
from tempfile import NamedTemporaryFile

from balanceamento import (
    DESCANSOS_MENSAIS, ESTAMINA_MAXIMA, FURIA_MAXIMA, MAX_FORRAGEIO,
)
from calendario import Calendario
from guilda import CATALOGO
from itens import ITENS, espacos_ocupados
from jogo import Jogo
from personagem import Personagem

VERSAO = 1
SLOTS = (1, 2)
COLECOES = ("trofeus", "guardados", "habilidades")
LOCAIS = ("Cidade", "Taverna", "Floresta", "Montanha", "Caverna",
          "Esconderijo", "Santuário")


class Salvamento:
    """Serializa campanhas estáveis e valida os dados antes de carregar."""

    def __init__(self, pasta: Path | None = None) -> None:
        self.pasta = pasta if pasta is not None else Path.home() / ".rpg-de-texto"

    def caminho(self, slot: int) -> Path:
        if slot not in SLOTS:
            raise ValueError("Slot desconhecido.")
        return self.pasta / f"slot-{slot}.json"

    def ler(self, slot: int) -> dict:
        with self.caminho(slot).open(encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        if not isinstance(dados, dict) or dados.get("versao") != VERSAO:
            raise ValueError("Save em formato incompatível.")
        return dados

    def resumo(self, slot: int) -> str:
        try:
            dados = self.ler(slot)
            calendario = Calendario(dados["semanas"], dados["mantimentos"])
            return f'Nível {dados["personagem"]["nivel"]} · {dados["local"]} · {calendario.data}'
        except FileNotFoundError:
            return "Vazio"
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            return "Save inválido ou inacessível"

    def salvar(self, slot: int, jogo: Jogo) -> None:
        if not jogo.pode_salvar:
            raise ValueError("Salve depois do prólogo, fora de expedições e combates.")
        caminho = self.caminho(slot)
        dados = self.exportar(jogo)
        self.pasta.mkdir(parents=True, exist_ok=True)
        temporario = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.pasta, delete=False
            ) as arquivo:
                temporario = Path(arquivo.name)
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            temporario.replace(caminho)
        finally:
            if temporario is not None:
                temporario.unlink(missing_ok=True)

    @staticmethod
    def exportar(jogo: Jogo) -> dict:
        p, mundo = jogo.personagem, jogo.mundo
        ficha = {campo.name: getattr(p, campo.name) for campo in fields(p)}
        ficha["mochila"] = dict(+p.mochila)
        for nome in COLECOES:
            ficha[nome] = sorted(ficha[nome])
        cidade = mundo.cidade
        return {
            "versao": VERSAO, "personagem": ficha, "local": jogo.local,
            "semanas": mundo.calendario.semanas,
            "mantimentos": mundo.calendario.mantimentos,
            "forrageios": mundo.forrageios, "ultimas_situacoes": mundo.ultima_situacao,
            "contrato": cidade.contrato.nome if cidade.contrato else None,
            "contrato_pronto": cidade.contrato_pronto,
            "ciclo_aceite": cidade.ciclo_aceite,
            "entregues": sorted(cidade.entregues),
            "ultima_semana_bardo": cidade.ultima_semana_bardo,
        }

    def carregar(self, slot: int) -> Jogo:
        dados = self.ler(slot)
        jogo = Jogo()
        self.restaurar(jogo, dados)
        return jogo

    @staticmethod
    def validar_personagem(ficha: dict) -> Personagem:
        modelo = Personagem("Você")
        if set(ficha) != {campo.name for campo in fields(modelo)}:
            raise ValueError("Ficha incompleta.")
        for nome in COLECOES:
            ficha[nome] = conjunto_textos(ficha[nome])
        mochila = ficha["mochila"]
        if not isinstance(mochila, dict) or any(
            nome not in ITENS or type(n) is not int or not 0 < n <= 60
            for nome, n in mochila.items()
        ):
            raise ValueError("Mochila inválida.")
        ficha["mochila"] = Counter(mochila)
        p = Personagem(**ficha)
        if any(type(getattr(p, chave)) is not int or getattr(p, chave) < 0 for chave in (
            "vida", "vida_maxima", "estamina", "furia", "xp", "nivel",
            "maior_nivel", "pontos", "ouro", "banco", "capacidade",
        )):
            raise ValueError("Valor de ficha inválido.")
        if set(p.atributos) != set(modelo.atributos) or any(
            type(valor) is not int or valor < 0 for valor in p.atributos.values()
        ):
            raise ValueError("Atributos inválidos.")
        if (
            p.adulto is not True or not 0 < p.vida <= p.vida_maxima
            or p.estamina > ESTAMINA_MAXIMA or p.furia > FURIA_MAXIMA or not 1 <= p.nivel <= p.maior_nivel
            or p.capacidade not in (4, 8, 12) or espacos_ocupados(p.mochila) > p.capacidade
        ):
            raise ValueError("Estado do personagem inválido.")
        for item, categoria in ((p.arma, "arma"), (p.armadura, "armadura")):
            if item is not None and (item not in ITENS or ITENS[item].categoria != categoria):
                raise ValueError("Equipamento inválido.")
        return p

    def restaurar(self, jogo: Jogo, dados: dict) -> None:
        jogo.personagem = self.validar_personagem(dict(dados["personagem"]))
        local = dados["local"]
        if local not in LOCAIS:
            raise ValueError("Local desconhecido.")
        mundo = jogo.mundo
        semanas = inteiro(dados, "semanas")
        mundo.calendario = Calendario(
            semanas, inteiro(dados, "mantimentos", 0, DESCANSOS_MENSAIS)
        )
        mundo.forrageios = inteiro(dados, "forrageios", 0, MAX_FORRAGEIO)
        mundo.ultima_situacao = dict(dados["ultimas_situacoes"])
        cidade = mundo.cidade
        contrato = dados["contrato"]
        cidade.contrato = CATALOGO[contrato] if contrato is not None else None
        cidade.ciclo_aceite = inteiro(dados, "ciclo_aceite", 0, mundo.calendario.ciclo)
        cidade.ultima_semana_bardo = inteiro(dados, "ultima_semana_bardo", -1, semanas)
        cidade.entregues = conjunto_textos(dados["entregues"])
        cidade.contrato_pronto = dados["contrato_pronto"] is True and contrato is not None
        mundo.liberado = True
        jogo.historico.clear()
        jogo.cores.clear()
        jogo.narrar("Partida carregada.", "ganho")
        if local == "Taverna":
            cidade.taverna()
        else:
            mundo.viajar(local)


def inteiro(dados: dict, chave: str, minimo: int = 0, maximo: int | None = None) -> int:
    valor = dados[chave]
    if type(valor) is not int or valor < minimo or (maximo is not None and valor > maximo):
        raise ValueError(f"Valor inválido: {chave}.")
    return valor


def conjunto_textos(dados: list) -> set[str]:
    if not isinstance(dados, list) or any(not isinstance(valor, str) for valor in dados):
        raise ValueError("Lista de progresso inválida.")
    return set(dados)
