"""Executa missões especiais declaradas em missoes_especiais.py."""

from collections import Counter
from functools import partial
from typing import TYPE_CHECKING

from valdorna.regras.balanceamento import alvo_prova, chance_prova
from valdorna.dados.conteudo import ACOES_ATRIBUTO, REGIOES
from valdorna.nucleo.inimigos import adversario_regional
from valdorna.dados.itens import ITENS
from valdorna.dados.missoes.catalogo import MISSOES_ESPECIAIS
from valdorna.dados.missoes.modelos import parte_anterior
from valdorna.dados.modificadores import BASES_MODIFICAVEIS, gerar_modificado
from valdorna.nucleo.rolagens import Prova

if TYPE_CHECKING:
    from valdorna.jogo import Jogo


def validar_missao(missao: dict) -> None:
    """Aponta destinos, itens e encontros inválidos antes de iniciar a história."""
    cenas = missao["cenas"]
    if missao["inicio"] not in cenas:
        raise ValueError(f'Cena inicial inexistente: {missao["inicio"]}.')
    for nome, cena in cenas.items():
        puzzle = cena.get("puzzle")
        if puzzle:
            comandos = puzzle["comandos"]
            if (
                len(comandos) < 2 or len(set(comandos)) != len(comandos)
                or Counter(comandos) != Counter(puzzle["ordem"])
                or puzzle["destino"] not in cenas or puzzle["dano"] <= 0
            ):
                raise ValueError(f'Cena "{nome}": puzzle inválido.')
        recompensa = cena.get("recompensa", {})
        base = recompensa.get("equipamento_modificado")
        if base is not None and not any(base in bases for bases in BASES_MODIFICAVEIS.values()):
            raise ValueError(f'Cena "{nome}": base de recompensa inválida.')
        for item, quantidade in recompensa.get("itens", {}).items():
            if item not in ITENS or type(quantidade) is not int or quantidade <= 0:
                raise ValueError(f'Cena "{nome}": recompensa inválida.')
        for texto, destino, *extras in cena.get("escolhas", ()):
            if destino not in cenas:
                raise ValueError(f'Cena "{nome}", escolha "{texto}": destino "{destino}" inexistente.')
            regra = extras[0] if extras else {}
            if any(pista not in cenas for pista in regra.get("exige", ())):
                raise ValueError(f'Cena "{nome}": pista inexistente.')
            if "prova" in regra:
                atributo, minimo, base = regra["prova"]
                if atributo not in ACOES_ATRIBUTO or minimo < 1 or not 5 <= base <= 20:
                    raise ValueError(f'Cena "{nome}": atributo, mínimo ou alvo de d20 inválido.')
            if "alvo_fixo" in regra:
                alvo = regra["alvo_fixo"]
                if "prova" in regra or type(alvo) is not int or not 1 <= alvo <= 20:
                    raise ValueError(f'Cena "{nome}": alvo fixo de d20 inválido.')
            if "prova" in regra or "alvo_fixo" in regra:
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
        self.pendentes: Counter[str] = Counter()
        self.visitadas: set[str] = set()
        self.sequencia: list[str] = []

    def menu_guilda(self) -> None:
        opcoes = []
        for missao in MISSOES_ESPECIAIS:
            feita = missao["id"] in self.concluidas
            nivel = missao["nivel_minimo"]
            anterior = parte_anterior(missao["id"])
            falta_anterior = anterior is not None and anterior not in self.concluidas
            liberada = not feita and not falta_anterior and self.jogo.personagem.maior_nivel >= nivel
            detalhe = f"Nível {nivel}+"
            if feita:
                detalhe = "Concluída"
            elif falta_anterior:
                detalhe = "Conclua a parte anterior"
            opcoes.append((missao["titulo"], partial(self.iniciar, missao), liberada, detalhe))
        if self.pendentes:
            opcoes.append(("Resgatar recompensas guardadas", self.resgatar))
        self.jogo.menu(*opcoes, ("Voltar à Taverna", self.jogo.mundo.cidade.taverna))

    def iniciar(self, missao: dict) -> None:
        anterior = parte_anterior(missao["id"])
        if (
            not self.jogo.pode_salvar
            or (anterior is not None and anterior not in self.concluidas) or missao["id"] in self.concluidas
            or self.jogo.personagem.maior_nivel < missao["nivel_minimo"]
        ):
            return
        try:
            validar_missao(missao)
        except (ValueError, KeyError, TypeError) as erro:
            self.jogo.narrar(f'Missão "{missao["titulo"]}" inválida. {erro}', "aviso")
            return
        self.visitadas.clear()
        self.missao = missao
        self.jogo.narrar(missao["titulo"], "local")
        self.entrar(missao["inicio"])

    def entrar(self, nome: str) -> None:
        if self.missao is None:
            return
        self.cena = nome
        self.sequencia.clear()
        cena = self.missao["cenas"][nome]
        if "ato" in cena and nome not in self.visitadas:
            self.jogo.narrar(cena["ato"], "local")
        self.visitadas.add(nome)
        self.jogo.narrar(cena["texto"])
        self.menu_cena()

    def menu_cena(self) -> None:
        if self.missao is None:
            return
        cena = self.missao["cenas"][self.cena]
        opcoes = [self.opcao(*escolha) for escolha in cena.get("escolhas", ())]
        if "puzzle" in cena:
            for comando in cena["puzzle"]["comandos"]:
                opcoes.append((comando, partial(self.escolher_comando, comando),
                               comando not in self.sequencia))
        if "recompensa" in cena:
            opcoes.append(("Concluir missão", self.concluir))
        self.jogo.menu(*opcoes, ("Abandonar missão", self.confirmar_abandono))

    def escolher_comando(self, comando: str) -> None:
        """Resolve a sequência inteira e mantém a cena em caso de erro."""
        if self.missao is None:
            return
        puzzle = self.missao["cenas"][self.cena].get("puzzle")
        if not puzzle or comando not in puzzle["comandos"] or comando in self.sequencia:
            return
        self.sequencia.append(comando)
        self.jogo.narrar(" → ".join(self.sequencia))
        if len(self.sequencia) < len(puzzle["ordem"]):
            self.menu_cena()
            return
        if tuple(self.sequencia) == puzzle["ordem"]:
            self.entrar(puzzle["destino"])
            return
        self.sequencia.clear()
        personagem = self.jogo.personagem
        dano = personagem.sofrer_dano(puzzle["dano"])
        self.jogo.narrar(f"A ordem falhou. Você perde {dano} PV. O mecanismo volta ao início.", "dano")
        if personagem.vida == 0:
            self.derrota()
        else:
            self.menu_cena()

    def opcao(self, texto: str, destino: str, regra: dict | None = None) -> tuple:
        regra = regra or {}
        personagem = self.jogo.personagem
        if not self.visitadas.issuperset(regra.get("exige", ())):
            return texto, partial(self.entrar, destino), False, "Faltam pistas"
        if "prova" in regra or "alvo_fixo" in regra:
            return self.opcao_prova(texto, destino, regra)
        if "item" in regra:
            item = regra["item"]
            return texto, partial(self.usar_item, item, destino), personagem.mochila[item] > 0, f"Consome 1 {item}"
        if "combate" in regra:
            return texto, partial(self.combater, regra["combate"], destino)
        return texto, partial(self.entrar, destino)

    def opcao_prova(self, texto: str, destino: str, regra: dict) -> tuple:
        personagem = self.jogo.personagem
        atributo, valor = None, 0
        alvo = regra.get("alvo_fixo")
        if "prova" in regra:
            atributo, minimo, base = regra["prova"]
            valor = personagem.atributos[atributo]
            alvo = alvo_prova(valor, minimo, base)
            if alvo is None:
                return texto, partial(self.entrar, destino), False, f"Requer {atributo} {minimo}"

        item = regra.get("item")
        if item and personagem.mochila[item] <= 0:
            return texto, partial(self.entrar, destino), False, f"Requer 1 {item}"
        resolver = partial(self.usar_item, item) if item else self.entrar
        prova = Prova(texto, atributo, valor, alvo, partial(resolver, destino),
                      partial(resolver, regra["falha"]))
        detalhe = f"{chance_prova(alvo)}%"
        if item:
            detalhe += f" · Consome 1 {item}"
        return texto, partial(self.jogo.solicitar_dado, prova), True, detalhe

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
        ganhos = f"+{ouro} ouro · +{xp} XP" if ouro else f"+{xp} XP"
        self.jogo.narrar(f"Missão concluída. {ganhos}.", "ganho")
        itens = Counter(recompensa.get("itens", {}))
        base = recompensa.get("equipamento_modificado")
        if base:
            itens[gerar_modificado(base, self.jogo.sorteio)] += 1
        self.pendentes.update(itens)
        for item in itens:
            self.entregar(item)
            if self.pendentes[item]:
                self.jogo.narrar(f"A Guilda guarda {item} ×{self.pendentes[item]} para você.", "aviso")
        self.menu_guilda()


    def entregar(self, item: str) -> None:
        personagem = self.jogo.personagem
        recebidos = 0
        while self.pendentes[item] > 0 and personagem.pode_carregar(item):
            personagem.mochila[item] += 1
            self.pendentes[item] -= 1
            recebidos += 1
        if not self.pendentes[item]:
            del self.pendentes[item]
        if recebidos:
            self.jogo.narrar(f"Você recebeu {item} ×{recebidos}.", "ganho")

    def resgatar(self) -> None:
        for item in list(self.pendentes):
            self.entregar(item)
        if self.pendentes:
            self.jogo.narrar("Libere espaço na mochila para levar os itens restantes.", "aviso")
        self.menu_guilda()
