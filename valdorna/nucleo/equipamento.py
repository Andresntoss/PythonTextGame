"""Descrição mecânica das armas a partir das definições usadas no combate."""

from valdorna.dados.itens import dados_arma
from valdorna.regras.balanceamento import TETO_CRITICO, VANTAGENS


def detalhes_arma(nome: str) -> str:
    arma = dados_arma(nome)
    if arma is None:
        raise ValueError(f"Arma inválida: {nome}")
    linhas = [f"{nome} · {arma.dano}. Escala física com {arma.atributo_ataque}."]
    for protecao, percentual in VANTAGENS.get(arma.dano, {}).items():
        if percentual != 100:
            linhas.append(f"Contra {protecao.lower()}: {percentual - 100:+d}% de dano físico.")
    if arma.bonus:
        linhas.append(f"{arma.golpe}: +{arma.bonus}% de dano.")
    if arma.percentual_dano_fisico != 100:
        linhas.append(
            f"Golpes físicos: {arma.percentual_dano_fisico - 100:+d}% de dano. "
            "Magias mantêm seu poder."
        )
    if arma.percentual_dano_final != 100:
        linhas.append(
            f"Dano final: {arma.percentual_dano_final - 100:+d}% enquanto equipada, "
            "inclusive magias e críticos."
        )
    if arma.multiplicador_critico != 1:
        teto = TETO_CRITICO * arma.multiplicador_critico / 10
        linhas.append(
            f"Chance de crítico de SOR ×{arma.multiplicador_critico}. "
            f"O bônus do equipamento é somado depois e o teto é {teto:g}%. "
            "O 20 natural continua sendo crítico."
        )
    if arma.multiplicador_mana != 1:
        linhas.append(
            f"Mana máxima ×{arma.multiplicador_mana} antes do bônus da própria arma. "
            "Equipar o cajado não recupera mana."
        )
    if arma.escudo_por_int:
        linhas.append(
            f"Escudo arcano: {arma.escudo_por_int} pontos por INT. "
            f"Absorve até {arma.absorcao_escudo_percentual}% de cada golpe após defesa e Véu. "
            "O escudo recarrega no início da luta."
        )
    if nome == "Tocha":
        linhas.append("Ilumina certas travessias. O ferreiro não refina tochas.")
    return "\n".join(linhas)
