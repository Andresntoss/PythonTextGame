"""Fichas de adversários para o mesmo sistema de combate do jogador."""

from personagem import Combatente


def criar_inimigo(
    nome: str, nivel: int, vida: int, forca: int,
    arma: str | None = None, armadura: str | None = None
) -> Combatente:
    inimigo = Combatente(
        nome, nivel, vida, vida, arma=arma, armadura=armadura
    )
    inimigo.atributos["FOR"] = forca
    inimigo.estamina = inimigo.estamina_maxima
    return inimigo


def adversario_regional(
    regiao: str, nome: str, nivel: int, final: bool
) -> Combatente:
    """Cria um adversário com vida e perfil próprios do encontro."""
    from balanceamento import parametros_adversario
    from conteudo import REGIOES

    vida, forca = parametros_adversario(nivel, final)
    inimigo = criar_inimigo(nome, nivel, vida, forca)
    ataque, protecao = REGIOES[regiao].PERFIS[nome]
    inimigo.tipo_ataque_natural = ataque
    inimigo.protecao_natural = protecao
    return inimigo
