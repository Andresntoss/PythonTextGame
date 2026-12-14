"""Histórias da Guilda. Cada história tem um ID estável no catálogo.

Uma escolha recebe rótulo, cena de destino e, se necessário, um dicionário
com item, combate, prova ou cenas que precisam ter sido visitadas em exige.
"""

import re
import unicodedata


def id_do_titulo(titulo: str) -> str:
    """Converte o título em um identificador legível para o save."""
    ascii_titulo = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_titulo.lower()).strip("_")


def parte_anterior(identificador: str) -> str | None:
    """Obtém o ID que precisa estar concluído antes desta parte."""
    base, _, parte = identificador.rpartition("_")
    if parte.isascii() and parte.isdecimal() and int(parte) >= 2:
        numero = int(parte) - 1
        return base if numero == 1 else f"{base}_{numero}"
    return None


def cena(texto: str, *escolhas: tuple, ato: str = "", puzzle: dict | None = None) -> dict:
    dados = {"texto": texto, "escolhas": escolhas}
    if ato:
        dados["ato"] = ato
    if puzzle:
        dados["puzzle"] = puzzle
    return dados


def final(rotulo: str, texto: str, xp: int, *,
          equipamento_modificado: str | None = None, **itens: int) -> dict:
    recompensa = {"xp": xp, "itens": itens}
    if equipamento_modificado is not None:
        recompensa["equipamento_modificado"] = equipamento_modificado
    return {"texto": f"{rotulo}\n\n{texto}", "recompensa": recompensa}


def missao(
    titulo: str, nivel: int, inicio: str, cenas: dict, *, parte: int = 1, id_: str | None = None
) -> dict:
    """Declara a história. Uma parte 2 herda o ID do título com o sufixo _2."""
    identificador = id_ or id_do_titulo(titulo)
    if parte > 1:
        identificador = f"{identificador}_{parte}"
        titulo = f"{titulo} · Parte {parte}"
    return {"id": identificador, "titulo": titulo, "nivel_minimo": nivel,
            "inicio": inicio, "cenas": cenas}
