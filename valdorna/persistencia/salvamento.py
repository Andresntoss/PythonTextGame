"""Quatro slots JSON locais com gravação atômica."""

import json
import os
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from valdorna.regras.balanceamento import (
    CAPACIDADES_BAU, CAPACIDADES_MOCHILA, DESCANSOS_MENSAIS, FURIA_MAXIMA, MAX_FORRAGEIO,
)
from valdorna.nucleo.calendario import Calendario
from valdorna.cenas.capitulo_1 import RESULTADOS_CAPITULO
from valdorna.cenas.estalo import VITORIAS_ANTES_TRAPACA
from valdorna.nucleo.guilda import CATALOGO, IDS_CONTRATOS, LIMITE_QUADRO
from valdorna.persistencia.identidade_item import codificar_carga, codificar_item, decodificar_carga, decodificar_item
from valdorna.dados.itens import dados_item
from valdorna.jogo import Jogo
from valdorna.nucleo.personagem import Personagem, validar_nome
from valdorna.nucleo.refino import validar_pedido
from valdorna.dados.trilhas import TRILHAS, TRILHAS_BLOQUEADAS

VERSAO = 3
CONTRATOS_POR_ID = {id_: nome for nome, id_ in IDS_CONTRATOS.items()}
CAMPOS_FICHA = (
    "nome", "nivel", "vida", "estamina", "arma", "armadura", "atributos",
    "mana", "origem", "furia", "xp", "maior_nivel", "pontos", "ouro",
    "banco", "capacidade", "mochila", "trofeus", "guardados", "habilidades",
)
SLOTS = (1, 2, 3, 4)
COLECOES = ("trofeus", "guardados", "habilidades")
LOCAIS = ("Cidade", "Taverna", "Floresta", "Montanha", "Caverna",
          "Esconderijo", "Santuário")


class ErroDeSave(ValueError):
    """Arquivo de save inválido ou incompatível com esta versão."""


def chave_entrega(chave: str, nomes: dict[str, str]) -> str:
    ciclo, separador, nome = chave.partition(":")
    if separador and ciclo.isdecimal():
        return f"{ciclo}:{nomes[nome]}"
    return nomes[chave]


class Salvamento:
    """Serializa campanhas estáveis e valida os dados antes de carregar."""

    def __init__(self, pasta: Path | None = None) -> None:
        self.pasta = pasta if pasta is not None else Path.home() / ".valdorna-v6"

    def caminho(self, slot: int) -> Path:
        if slot not in SLOTS:
            raise ValueError("Slot desconhecido.")
        return self.pasta / f"slot-{slot}.json"

    def ler(self, slot: int) -> dict:
        try:
            with self.caminho(slot).open(encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as erro:
            raise ErroDeSave("O arquivo de save não contém JSON válido.") from erro
        if not isinstance(dados, dict) or dados.get("versao") != VERSAO:
            raise ErroDeSave("Save em formato incompatível com o Valdorna V6.")
        return dados

    def resumo(self, slot: int) -> str:
        try:
            jogo = self.carregar(slot)
        except FileNotFoundError:
            return "Vazio"
        except (ErroDeSave, OSError):
            return "Save inválido ou inacessível"
        return (
            f"{jogo.personagem.nome} · Nível {jogo.personagem.nivel} · "
            f"{jogo.local} · {jogo.mundo.calendario.data}"
        )

    def salvar(self, slot: int, jogo: Jogo) -> None:
        if not jogo.pode_salvar:
            raise ErroDeSave("Salve depois do prólogo, fora de expedições e combates.")
        caminho = self.caminho(slot)
        try:
            dados = self.exportar(jogo)
        except (ValueError, KeyError) as erro:
            raise ErroDeSave(f"Estado inválido para salvar: {erro}") from erro
        self._validar(dados)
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
        ficha = {campo: getattr(p, campo) for campo in CAMPOS_FICHA}
        ficha["atributos"] = p.atributos.copy()
        ficha["capacidade"] = CAPACIDADES_MOCHILA.index(p.capacidade)
        ficha["mochila"] = codificar_carga(p.mochila)
        for campo in ("arma", "armadura"):
            if ficha[campo] is not None:
                ficha[campo] = codificar_item(ficha[campo])
        for nome in COLECOES:
            ficha[nome] = sorted(ficha[nome])
        cidade = mundo.cidade
        caravana = cidade.estoque_caravana.exportar()
        caravana["ofertas"] = [
            codificar_item(nome) if nome is not None else None for nome in caravana["ofertas"]
        ]
        return {
            "versao": VERSAO, "personagem": ficha, "local": jogo.local,
            "viu_brasao": jogo.prologo.viu_brasao,
            "capacidade_bau": mundo.capacidade_bau, "bau": codificar_carga(mundo.bau),
            "recompensas_especiais_pendentes": codificar_carga(mundo.especiais.pendentes),
            "missoes_especiais_concluidas": sorted(mundo.especiais.concluidas),
            "capitulo": jogo.capitulo.concluidos, "provas": jogo.capitulo.provas,
            "resultados_capitulo": sorted(jogo.capitulo.resultados),
            "musicas": sorted(jogo.musicas), "trilha": jogo.trilha_esconderijo,
            "semanas": mundo.calendario.semanas,
            "mantimentos": mundo.calendario.mantimentos,
            "forrageios": mundo.forrageios, "ultimas_situacoes": mundo.ultima_situacao,
            "contrato": IDS_CONTRATOS[cidade.contrato.nome] if cidade.contrato else None,
            "contrato_pronto": cidade.contrato_pronto,
            "ciclo_aceite": cidade.ciclo_aceite,
            "ciclo_quadro": cidade.ciclo_quadro, "quadro": [IDS_CONTRATOS[nome] for nome in cidade.quadro],
            "entregues": sorted(chave_entrega(chave, IDS_CONTRATOS) for chave in cidade.entregues),
            "ultima_semana_bardo": cidade.ultima_semana_bardo,
            "pedido_refino": codificar_carga(cidade.pedido_refino),
            "caravana": caravana,
            "sequencia_estalo": cidade.estalo.sequencia,
        }

    def carregar(self, slot: int) -> Jogo:
        return self._validar(self.ler(slot))

    def _validar(self, dados: dict) -> Jogo:
        jogo = Jogo()
        try:
            self.restaurar(jogo, dados)
        except (ValueError, KeyError, TypeError) as erro:
            raise ErroDeSave(f"Dados de save inválidos: {erro}") from erro
        return jogo

    @staticmethod
    def validar_personagem(ficha: dict) -> Personagem:
        ficha = {campo: ficha[campo] for campo in CAMPOS_FICHA}
        for nome in COLECOES:
            ficha[nome] = conjunto_textos(ficha[nome])
        ficha["mochila"] = decodificar_carga(ficha["mochila"])
        melhoria = inteiro(ficha, "capacidade", 0, len(CAPACIDADES_MOCHILA) - 1)
        ficha["capacidade"] = CAPACIDADES_MOCHILA[melhoria]
        for campo in ("arma", "armadura"):
            if ficha[campo] is not None:
                ficha[campo] = decodificar_item(ficha[campo])
        if not isinstance(ficha.get("nome"), str):
            raise ValueError("Nome do personagem inválido.")
        ficha["nome"] = validar_nome(ficha["nome"])
        p = Personagem(**ficha, adulto=True)
        if any(type(getattr(p, chave)) is not int or getattr(p, chave) < 0 for chave in (
            "vida", "estamina", "furia", "xp", "nivel",
            "maior_nivel", "pontos", "ouro", "banco", "capacidade", "mana",
        )):
            raise ValueError("Valor de ficha inválido.")
        if not isinstance(p.atributos, dict) or set(p.atributos) != {"FOR", "AGI", "VIT", "INT", "DES", "SOR"} or any(
            type(valor) is not int or valor < 0 for valor in p.atributos.values()
        ):
            raise ValueError("Atributos inválidos.")
        try:
            for item, categoria in ((p.arma, "arma"), (p.armadura, "armadura")):
                if item is not None and dados_item(item).categoria != categoria:
                    raise ValueError("Equipamento inválido.")
        except (KeyError, AttributeError) as erro:
            raise ValueError("Equipamento desconhecido.") from erro
        p.recalcular_vida()
        if (not p.vida or not isinstance(p.origem, str) or not 1 <= p.nivel <= p.maior_nivel):
            raise ValueError("Estado do personagem inválido.")
        p.vida = min(p.vida, p.vida_maxima)
        p.estamina = min(p.estamina, p.estamina_maxima)
        p.furia = min(p.furia, FURIA_MAXIMA)
        p.mana = min(p.mana, p.mana_maxima)
        return p

    def restaurar(self, jogo: Jogo, dados: dict) -> None:
        viu_brasao = dados.get("viu_brasao", False)
        if type(viu_brasao) is not bool:
            raise ValueError("Descoberta do brasão inválida.")
        jogo.prologo.viu_brasao = viu_brasao
        jogo.personagem = self.validar_personagem(dict(dados["personagem"]))
        local = dados["local"]
        if local not in LOCAIS:
            raise ValueError("Local desconhecido.")
        mundo = jogo.mundo
        capacidade = dados.get("capacidade_bau", 0)
        if type(capacidade) is not int or capacidade not in CAPACIDADES_BAU:
            raise ValueError("Capacidade do baú inválida.")
        mundo.capacidade_bau = capacidade
        mundo.bau = decodificar_carga(dados.get("bau", []))
        mundo.especiais.concluidas = conjunto_textos(dados.get("missoes_especiais_concluidas", []))
        mundo.especiais.pendentes = decodificar_carga(dados.get("recompensas_especiais_pendentes", []))
        jogo.capitulo.concluidos = inteiro(dados, "capitulo", 0, 3)
        provas = dados["provas"]
        if type(provas) is not bool or (provas and jogo.capitulo.concluidos != 2):
            raise ValueError("Progresso do capítulo inválido.")
        jogo.capitulo.provas = provas
        resultados = conjunto_textos(dados.get("resultados_capitulo", []))
        if not resultados <= RESULTADOS_CAPITULO:
            raise ValueError("Resultados do capítulo inválidos.")
        jogo.capitulo.resultados = resultados
        jogo.musicas = conjunto_textos(dados["musicas"])
        trilha = dados["trilha"]
        if (
            not jogo.musicas <= TRILHAS_BLOQUEADAS
            or (trilha != "" and trilha not in TRILHAS)
            or (trilha in TRILHAS_BLOQUEADAS and trilha not in jogo.musicas)
        ):
            raise ValueError("Trilha inválida.")
        jogo.trilha_esconderijo = trilha
        jogo.trilha = trilha or "final"
        semanas = inteiro(dados, "semanas")
        mundo.calendario = Calendario(
            semanas, inteiro(dados, "mantimentos", 0, DESCANSOS_MENSAIS)
        )
        mundo.forrageios = inteiro(dados, "forrageios", 0, MAX_FORRAGEIO)
        mundo.ultima_situacao = dict(dados["ultimas_situacoes"])
        cidade = mundo.cidade
        caravana = dados["caravana"]
        if not isinstance(caravana, dict) or not isinstance(caravana.get("ofertas"), list):
            raise ValueError("Estoque da Caravana inválido.")
        ofertas = [decodificar_item(item) if item is not None else None for item in caravana["ofertas"]]
        cidade.estoque_caravana.restaurar({**caravana, "ofertas": ofertas}, mundo.calendario.ciclo)
        if "sequencia_estalo" in dados:
            cidade.estalo.sequencia = inteiro(
                dados, "sequencia_estalo", 0, VITORIAS_ANTES_TRAPACA
            )
        cidade.pedido_refino = validar_pedido(dict(decodificar_carga(dados.get("pedido_refino", []))))
        contrato = dados["contrato"]
        cidade.contrato = CATALOGO[CONTRATOS_POR_ID[contrato]] if contrato is not None else None
        cidade.ciclo_aceite = inteiro(dados, "ciclo_aceite", 0, mundo.calendario.ciclo)
        if "ciclo_quadro" in dados:
            cidade.ciclo_quadro = inteiro(dados, "ciclo_quadro", -1, mundo.calendario.ciclo)
            quadro = dados["quadro"]
            nomes = conjunto_textos(quadro)
            if len(quadro) > LIMITE_QUADRO or len(nomes) != len(quadro) or not nomes <= CONTRATOS_POR_ID.keys():
                raise ValueError("Quadro de contratos inválido.")
            cidade.quadro = [CONTRATOS_POR_ID[id_] for id_ in quadro]
        cidade.ultima_semana_bardo = inteiro(dados, "ultima_semana_bardo", -1, semanas)
        cidade.entregues = {chave_entrega(chave, CONTRATOS_POR_ID) for chave in conjunto_textos(dados["entregues"])}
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
