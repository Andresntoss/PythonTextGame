"""Painel de provações e rolagens de combate com as figuras do d20 de mmorwynn."""

import tkinter as tk
from tkinter import ttk

from valdorna.regras.balanceamento import chance_prova
from valdorna.cenas.estalo import Estalo, LIMITE_ESTALO

from valdorna.ui.recursos import ASSETS

ARTE = ASSETS / "arte_dado"
QUADROS = 12
CELULA = 192
TEMPO_QUADRO_MS = 42
INTERVALO_BANCA_MS = 1000


class PainelDado(ttk.LabelFrame):
    """Anima o dado e exibe o resultado retornado pela lógica do jogo."""

    def __init__(self, pai, jogo, atualizar, tocar) -> None:
        super().__init__(pai, text="Dado · d20", padding=9)
        self.jogo = jogo
        self.atualizar_janela = atualizar
        self.tocar = tocar
        self.animando = False
        self.timer_banca: str | None = None
        self.faces = {}
        self.quadros = []
        self.carregar_arte()

        self.imagem = ttk.Label(self, anchor="center")
        self.imagem.pack(fill="x")
        self.situacao = ttk.Label(self, anchor="center", justify="center", wraplength=195)
        self.situacao.pack(fill="x", pady=(3, 0))
        self.resultado = ttk.Label(self, anchor="center", font=("TkDefaultFont", 11, "bold"))
        self.resultado.pack(fill="x", pady=3)
        botoes = ttk.Frame(self)
        botoes.pack(fill="x")
        botoes.columnconfigure((0, 1), weight=1)
        self.rolar = ttk.Button(botoes, text="Rolar d20", command=self.iniciar)
        self.rolar.grid(row=0, column=0, sticky="ew", padx=(0, 3))
        self.voltar = ttk.Button(botoes, text="Voltar", command=self.cancelar)
        self.voltar.grid(row=0, column=1, sticky="ew")

    def carregar_arte(self) -> None:
        try:
            for valor in range(1, 21):
                figura = tk.PhotoImage(master=self, file=ARTE / f"d20_{valor}.png")
                self.faces[valor] = figura
            tira = tk.PhotoImage(master=self, file=ARTE / "d20_roll.png")
            for i in range(QUADROS):
                quadro = tk.PhotoImage(master=self, width=CELULA, height=CELULA)
                quadro.tk.call(str(quadro), "copy", str(tira),
                               "-from", i * CELULA, 0, (i + 1) * CELULA, CELULA)
                self.quadros.append(quadro)
        except tk.TclError:
            self.faces.clear()
            self.quadros.clear()

    def atualizar(self) -> None:
        if self.animando:
            return
        prova = self.jogo.prova_pendente
        estalo = self.jogo.mundo.cidade.estalo
        if estalo.visivel and prova is None:
            self.mostrar_estalo(estalo)
            return
        ultimo = self.jogo.resultado_dado
        estado = "normal" if prova else "disabled"
        self.rolar.config(state=estado)
        self.voltar.config(state=estado)
        dados_combate = self.jogo.dados_combate
        valor = dados_combate[0][1] if dados_combate else ultimo.valor if ultimo else 20
        figura = self.faces.get(valor)
        self.imagem.config(image=figura or "", text="" if figura else f"d20 · {valor}")
        if prova:
            atributo = f"{prova.atributo} {prova.valor} · " if prova.atributo else ""
            self.situacao.config(text=(
                f"{prova.acao}\n{atributo}"
                f"Alvo {prova.alvo}+ · {chance_prova(prova.alvo)}%"
            ))
            self.resultado.config(text="")
        elif dados_combate:
            nome, valor = dados_combate[0]
            linhas = [f"{nome} · d20 de ataque"]
            linhas.extend(f"{ator} · d20 {dado}" for ator, dado in dados_combate[1:])
            self.situacao.config(text="\n".join(linhas))
            cor = {1: "#ab2631", 20: "#176b37"}.get(valor, "#263238")
            self.resultado.config(text=str(valor), foreground=cor)
        elif ultimo:
            self.situacao.config(text=f"Alvo {ultimo.alvo}+")
            self.resultado.config(
                text=f"{ultimo.valor} — {ultimo.texto}",
                foreground="#176b37" if ultimo.passou else "#ab2631",
            )
        else:
            self.situacao.config(text="Nenhuma rolagem pendente")
            self.resultado.config(text="")

    def mostrar_estalo(self, estalo: Estalo) -> None:
        self.rolar.config(state="normal" if estalo.jogador_pode_rolar else "disabled")
        self.voltar.config(state="disabled")
        dado = estalo.ultimo_dado
        figura = self.faces.get(dado or 20)
        self.imagem.config(image=figura or "", text="" if figura else f"d20 · {dado or '—'}")
        if dado is None and not estalo.ativo:
            self.situacao.config(text="Estalo · Dado Torto")
        else:
            self.situacao.config(
                text=f"Estalo · Você {estalo.total}/{LIMITE_ESTALO} · Banca {estalo.total_banca}"
            )
        self.resultado.config(text=f"{estalo.lado} · {dado}" if dado else "", foreground="#263238")
        if estalo.vez_da_banca and self.timer_banca is None:
            self.timer_banca = self.after(INTERVALO_BANCA_MS, self.rolar_banca, estalo)

    def rolar_banca(self, estalo: Estalo) -> None:
        self.timer_banca = None
        estalo.rolar_banca()
        self.atualizar_janela()

    def iniciar(self) -> None:
        estalo = self.jogo.mundo.cidade.estalo
        if estalo.ativo:
            if estalo.jogador_pode_rolar and not self.animando:
                estalo.rolar()
                self.atualizar_janela()
            return
        if self.animando or self.jogo.prova_pendente is None:
            return
        self.animando = True
        self.rolar.config(state="disabled")
        self.voltar.config(state="disabled")
        self.tocar("dado")
        self.animar(0)

    def animar(self, indice: int) -> None:
        if indice < len(self.quadros):
            self.imagem.config(image=self.quadros[indice], text="")
            self.after(TEMPO_QUADRO_MS, self.animar, indice + 1)
            return
        self.animando = False
        self.jogo.rolar_dado()
        self.atualizar_janela()

    def cancelar(self) -> None:
        if not self.animando:
            self.jogo.cancelar_dado()
            self.atualizar_janela()
