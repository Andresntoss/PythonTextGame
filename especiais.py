"""Executa missões especiais declaradas em missoes_especiais.py."""

from functools import partial
from typing import TYPE_CHECKING

from balanceamento import alvo_prova, chance_prova
from conteudo import ACOES_ATRIBUTO, REGIOES
from inimigos import adversario_regional
from itens import ITENS
from missoes_especiais import MISSOES_ESPECIAIS
from rolagens import Prova

if TYPE_CHECKING:
    from jogo import Jogo


def validar_missao(missao: dict) -> None:
    """Aponta destinos, itens e encontros inválidos antes de iniciar a história."""
    cenas = missao["cenas"]
    if missao["inicio"] not in cenas:
        raise ValueError(f'Cena inicial inexistente: {missao["inicio"]}.')
    for nome, cena in cenas.items():
        for texto, destino, *extras in cena.get("escolhas", ()):
            if destino not in cenas:
                raise ValueError(f'Cena "{nome}", escolha "{texto}": destino "{destino}" inexistente.')
            regra = extras[0] if extras else {}
            if "prova" in regra:
                atributo, minimo, base = regra["prova"]
                if atributo not in ACOES_ATRIBUTO or minimo < 1 or not 5 <= base <= 20:
                    raise ValueError(f'Cena "{nome}": atributo, mínimo ou alvo de d20 inválido.')
                if regra.get("falha") not in cenas:
                    raise ValueError(f'Cena "{nome}": a prova precisa de um destino de falha válido.')
            if "item" in regra and regra["item"] not in ITENS:
                raise ValueError(f'Cena "{nome}": item "{regra["item"]}" inexistente.')
            if "combate" in regra:
                regiao, inimigo, nivel = regra["combate"]
                if nivel < 1 or regiao not in REGIOES or inimigo not in REGIOES[regiao].PERFIS:
                    raise ValueError(f'Cena "{nome}": inimigo "{inimigo}" inexistente em "{regiao}".')


class Especiais:
    """Mantém uma história ativa e impede recompensas repetidas."""

    def __init__(self, jogo: "Jogo") -> None:
        self.jogo = jogo
        self.missao: dict | None = None
        self.cena = ""
        self.concluidas: set[str] = set()

    def menu_guilda(self) -> None:
        opcoes = []
        for missao in MISSOES_ESPECIAIS:
            feita = missao["id"] in self.concluidas
            nivel = missao["nivel_minimo"]
            liberada = not feita and self.jogo.personagem.maior_nivel >= nivel
            detalhe = "Concluída" if feita else f"Nível {nivel}+"
            opcoes.append((missao["titulo"], partial(self.iniciar, missao), liberada, detalhe))
        self.jogo.menu(*opcoes, ("Voltar à Taverna", self.jogo.mundo.cidade.taverna))

    def iniciar(self, missao: dict) -> None:
        if (
            not self.jogo.pode_salvar or missao["id"] in self.concluidas
            or self.jogo.personagem.maior_nivel < missao["nivel_minimo"]
        ):
            return
        try:
            validar_missao(missao)
        except (ValueError, KeyError, TypeError) as erro:
            self.jogo.narrar(f'Missão "{missao["titulo"]}" inválida. {erro}', "aviso")
            return
        self.missao = missao
        self.jogo.narrar(missao["titulo"], "local")
        self.entrar(missao["inicio"])

    def entrar(self, nome: str) -> None:
        if self.missao is None:
            return
        self.cena = nome
        self.jogo.narrar(self.missao["cenas"][nome]["texto"])
        self.menu_cena()

    def menu_cena(self) -> None:
        if self.missao is None:
            return
        cena = self.missao["cenas"][self.cena]
        opcoes = [self.opcao(*escolha) for escolha in cena.get("escolhas", ())]
        if "recompensa" in cena:
            opcoes.append(("Concluir missão", self.concluir))
        self.jogo.menu(*opcoes, ("Abandonar missão", self.confirmar_abandono))

    def opcao(self, texto: str, destino: str, regra: dict | None = None) -> tuple:
        regra = regra or {}
        personagem = self.jogo.personagem
        if "prova" in regra:
            atributo, minimo, base = regra["prova"]
            valor = personagem.atributos[atributo]
            alvo = alvo_prova(valor, minimo, base)
            detalhe = f"{chance_prova(alvo)}%" if alvo is not None else f"Requer {atributo} {minimo}"
            if alvo is not None:
                prova = Prova(texto, atributo, valor, alvo, partial(self.entrar, destino),
                              partial(self.entrar, regra["falha"]))
                return texto, partial(self.jogo.solicitar_dado, prova), True, detalhe
            return texto, partial(self.entrar, destino), False, detalhe
        if "item" in regra:
            item = regra["item"]
            return texto, partial(self.usar_item, item, destino), personagem.mochila[item] > 0, f"Consome 1 {item}"
        if "combate" in regra:
            return texto, partial(self.combater, regra["combate"], destino)
        return texto, partial(self.entrar, destino)

    def usar_item(self, item: str, destino: str) -> None:
        mochila = self.jogo.personagem.mochila
        if self.missao is not None and mochila[item] > 0:
            mochila[item] -= 1
            self.entrar(destino)

    def combater(self, encontro: tuple[str, str, int], destino: str) -> None:
        inimigo = adversario_regional(*encontro, final=False)
        self.jogo.iniciar_combate(inimigo, partial(self.entrar, destino), self.derrota, self.abandonar)

    def derrota(self) -> None:
        self.missao = None
        self.jogo.mundo.morrer()

    def confirmar_abandono(self) -> None:
        self.jogo.menu(("Confirmar abandono", self.abandonar), ("Voltar à cena", self.menu_cena))

    def abandonar(self) -> None:
        self.missao = None
        self.jogo.narrar("Você abandonou a missão. Pode tentá-la novamente na Guilda.", "aviso")
        self.menu_guilda()

    def concluir(self) -> None:
        if self.missao is None or self.missao["id"] in self.concluidas:
            return
        recompensa = self.missao["cenas"][self.cena].get("recompensa")
        if recompensa is None:
            return
        ouro, xp = recompensa.get("ouro", 0), recompensa.get("xp", 0)
        self.concluidas.add(self.missao["id"])
        self.missao = None
        self.jogo.personagem.ouro += ouro
        self.jogo.ganhar_xp(xp)
        self.jogo.narrar(f"Missão concluída. +{ouro} ouro · +{xp} XP.", "ganho")
        self.menu_guilda()
