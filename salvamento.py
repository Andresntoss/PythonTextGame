"""Quatro slots JSON locais com gravação atômica."""

import json
import os
from collections import Counter
from dataclasses import fields
from hashlib import blake2b
from pathlib import Path
from tempfile import NamedTemporaryFile

from balanceamento import (
    DESCANSOS_MENSAIS, FURIA_MAXIMA, MANA_BASE, MAX_FORRAGEIO,
)
from calendario import Calendario
from capitulo_1 import RESULTADOS_CAPITULO
from estalo import VITORIAS_ANTES_TRAPACA
from guilda import CATALOGO, LIMITE_QUADRO
from itens import dados_item, espacos_ocupados
from jogo import Jogo
from missoes_especiais import IDS_ANTIGOS
from personagem import Personagem, validar_nome
from refino import validar_pedido
from trilhas import TRILHAS, TRILHAS_BLOQUEADAS
from mundo import CAPACIDADES_BAU

VERSAO = 2
SLOTS = (1, 2, 3, 4)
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
        if not isinstance(dados, dict) or dados.get("versao") not in (1, VERSAO):
            raise ValueError("Save em formato incompatível.")
        if dados["versao"] == 1:
            ficha = dados.get("personagem")
            if not isinstance(ficha, dict):
                raise ValueError("Ficha antiga inválida.")
            atributos = ficha.get("atributos", {})
            inteligencia = atributos.get("INT") if isinstance(atributos, dict) else None
            if type(inteligencia) is not int:
                raise ValueError("Atributos antigos inválidos.")
            ficha.update(mana=MANA_BASE + inteligencia, origem="")
            dados.update(versao=VERSAO, capitulo=0, provas=False, musicas=[], trilha="")
        return dados

    def resumo(self, slot: int) -> str:
        try:
            dados = self.ler(slot)
            calendario = Calendario(dados["semanas"], dados["mantimentos"])
            ficha = dados["personagem"]
            return f'{ficha["nome"]} · Nível {ficha["nivel"]} · {dados["local"]} · {calendario.data}'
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
            "viu_brasao": jogo.prologo.viu_brasao,
            "capacidade_bau": mundo.capacidade_bau, "bau": dict(mundo.bau),
            "recompensas_especiais_pendentes": dict(mundo.especiais.pendentes),
            "missoes_especiais_concluidas": sorted(mundo.especiais.concluidas),
            "capitulo": jogo.capitulo.concluidos, "provas": jogo.capitulo.provas,
            "resultados_capitulo": sorted(jogo.capitulo.resultados),
            "musicas": sorted(jogo.musicas), "trilha": jogo.trilha_esconderijo,
            "semanas": mundo.calendario.semanas,
            "mantimentos": mundo.calendario.mantimentos,
            "forrageios": mundo.forrageios, "ultimas_situacoes": mundo.ultima_situacao,
            "contrato": cidade.contrato.nome if cidade.contrato else None,
            "contrato_pronto": cidade.contrato_pronto,
            "ciclo_aceite": cidade.ciclo_aceite,
            "ciclo_quadro": cidade.ciclo_quadro, "quadro": cidade.quadro.copy(),
            "entregues": sorted(cidade.entregues),
            "ultima_semana_bardo": cidade.ultima_semana_bardo,
            "pedido_refino": dict(cidade.pedido_refino),
            "mercado_negro": cidade.estoque_negro.exportar(),
            "sequencia_estalo": cidade.estalo.sequencia,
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
            type(n) is not int or not 0 < n <= 60
            for nome, n in mochila.items()
        ):
            raise ValueError("Mochila inválida.")
        mochila = Counter(mochila)
        if "Erva rara" in mochila:
            mochila["Cogumelo raro"] += mochila.pop("Erva rara")
        try:
            for nome in mochila:
                dados_item(nome)
        except KeyError as erro:
            raise ValueError("Item desconhecido na mochila.") from erro
        ficha["mochila"] = mochila
        if not isinstance(ficha.get("nome"), str):
            raise ValueError("Nome do personagem inválido.")
        ficha["nome"] = validar_nome(ficha["nome"])
        p = Personagem(**ficha)
        if any(type(getattr(p, chave)) is not int or getattr(p, chave) < 0 for chave in (
            "vida", "vida_maxima", "estamina", "furia", "xp", "nivel",
            "maior_nivel", "pontos", "ouro", "banco", "capacidade", "mana",
        )):
            raise ValueError("Valor de ficha inválido.")
        if set(p.atributos) != set(modelo.atributos) or any(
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
        if (
            p.adulto is not True or not 0 < p.vida <= p.vida_maxima
            or p.estamina > p.estamina_maxima or p.furia > FURIA_MAXIMA
            or p.mana > p.mana_maxima or not isinstance(p.origem, str) or not 1 <= p.nivel <= p.maior_nivel
            or p.capacidade not in (4, 8, 12) or espacos_ocupados(p.mochila) > p.capacidade
        ):
            raise ValueError("Estado do personagem inválido.")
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
        bau = dados.get("bau", {})
        if type(capacidade) is not int or capacidade not in CAPACIDADES_BAU:
            raise ValueError("Capacidade do baú inválida.")
        if not isinstance(bau, dict) or any(
            type(qtd) is not int or qtd <= 0 for qtd in bau.values()
        ):
            raise ValueError("Conteúdo do baú inválido.")
        try:
            carga = Counter(bau)
            if espacos_ocupados(carga) > capacidade:
                raise ValueError("O baú excede a capacidade.")
        except KeyError as erro:
            raise ValueError("Item desconhecido no baú.") from erro
        mundo.capacidade_bau = capacidade
        mundo.bau = carga
        concluidas = conjunto_textos(dados.get("missoes_especiais_concluidas", []))
        mundo.especiais.concluidas = {IDS_ANTIGOS.get(id, id) for id in concluidas}
        pendentes = dados.get("recompensas_especiais_pendentes", {})
        if not isinstance(pendentes, dict) or any(
            type(qtd) is not int or qtd <= 0
            for item, qtd in pendentes.items()
        ):
            raise ValueError("Recompensas especiais inválidas.")
        try:
            for item in pendentes:
                dados_item(item)
        except KeyError as erro:
            raise ValueError("Recompensa especial desconhecida.") from erro
        mundo.especiais.pendentes = Counter(pendentes)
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
        if "mercado_negro" in dados:
            cidade.estoque_negro.restaurar(dados["mercado_negro"], mundo.calendario.ciclo)
        else:
            # A primeira visita a partir de um save antigo também tem oferta estável.
            identidade = jogo.personagem.nome.encode("utf-8")
            cidade.estoque_negro.semente = int.from_bytes(
                blake2b(identidade, digest_size=8).digest(), "big"
            )
        if "sequencia_estalo" in dados:
            cidade.estalo.sequencia = inteiro(
                dados, "sequencia_estalo", 0, VITORIAS_ANTES_TRAPACA
            )
        cidade.pedido_refino = validar_pedido(dados.get("pedido_refino", {}))
        contrato = dados["contrato"]
        cidade.contrato = CATALOGO[contrato] if contrato is not None else None
        cidade.ciclo_aceite = inteiro(dados, "ciclo_aceite", 0, mundo.calendario.ciclo)
        if "ciclo_quadro" in dados:
            cidade.ciclo_quadro = inteiro(dados, "ciclo_quadro", -1, mundo.calendario.ciclo)
            quadro = dados["quadro"]
            nomes = conjunto_textos(quadro)
            if len(quadro) > LIMITE_QUADRO or len(nomes) != len(quadro) or not nomes <= CATALOGO.keys():
                raise ValueError("Quadro de contratos inválido.")
            cidade.quadro = quadro.copy()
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
