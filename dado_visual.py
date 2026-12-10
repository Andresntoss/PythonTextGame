"""Painel de provações manuais com as figuras do d20 de mmorwynn."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from balanceamento import chance_prova

ARTE = Path(__file__).resolve().parent / "arte_dado"
QUADROS = 12
CELULA = 192
TEMPO_QUADRO_MS = 42


class PainelDado(ttk.LabelFrame):
    """Anima o dado e exibe o resultado retornado pela lógica do jogo."""

    def __init__(self, pai, jogo, atualizar, tocar) -> None:
        super().__init__(pai, text="Provação · d20", padding=9)
        self.jogo = jogo
        self.atualizar_janela = atualizar
        self.tocar = tocar
        self.animando = False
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
                self.faces[valor] = figura.zoom(3, 3).subsample(2, 2)
            tira = tk.PhotoImage(master=self, file=ARTE / "d20_roll.png")
            for i in range(QUADROS):
                quadro = tk.PhotoImage(master=self, width=CELULA, height=CELULA)
                quadro.tk.call(str(quadro), "copy", str(tira),
                               "-from", i * CELULA, 0, (i + 1) * CELULA, CELULA)
                self.quadros.append(quadro.zoom(3, 3).subsample(2, 2))
        except tk.TclError:
            self.faces.clear()
            self.quadros.clear()

    def atualizar(self) -> None:
        if self.animando:
            return
        prova = self.jogo.prova_pendente
        ultimo = self.jogo.resultado_dado
        estado = "normal" if prova else "disabled"
        self.rolar.config(state=estado)
        self.voltar.config(state=estado)
        figura = self.faces.get(ultimo.valor if ultimo else 20)
        self.imagem.config(image=figura or "", text="" if figura else "d20")
        if prova:
            self.situacao.config(text=(
                f"{prova.acao}\n{prova.atributo} {prova.valor} · "
                f"Alvo {prova.alvo}+ · {chance_prova(prova.alvo)}%"
            ))
            self.resultado.config(text="")
        elif ultimo:
            self.situacao.config(text=f"Alvo {ultimo.alvo}+")
            self.resultado.config(
                text=f"{ultimo.valor} — {ultimo.texto}",
                foreground="#176b37" if ultimo.passou else "#ab2631",
            )
        else:
            self.situacao.config(text="Nenhuma rolagem pendente")
            self.resultado.config(text="")

    def iniciar(self) -> None:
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
