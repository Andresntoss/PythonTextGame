"""Interface de texto do RPG, com mouse e entrada numerada."""

import tkinter as tk
from collections.abc import Callable
from functools import partial
from pathlib import Path
from tkinter import font as tkfont
from tkinter import messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

from valdorna.ui.audio import Audio
from valdorna.ui.dado_visual import PainelDado
from valdorna.dados.itens import dados_item
from valdorna.nucleo.inventario import distribuir_pilhas
from valdorna.nucleo.inimigos import RETRATOS
from valdorna.ui.ficha_visual import Barra, Caracteristicas, mostrar_barras
from valdorna.ui.recursos import ASSETS
from valdorna.jogo import Jogo, Opcao
from valdorna.persistencia.configuracoes import (
    FONTE_MAXIMA, FONTE_MINIMA, Configuracoes, limitar_fonte,
)
from valdorna.persistencia.salvamento import ErroDeSave, SLOTS, Salvamento


INTERVALO_CARTAS_CORVO_MS = 1000
INTERVALO_ADVERSARIO_MS = 700
DURACAO_FLASH_CRITICO_MS = 800
COR_FLASH_CRITICO = "#a65500"
CORES_RARIDADE = {
    "Comum": "#f4f1eb",
    "Incomum": "#8dbbff",
    "Raro": "#ffd85e",
}
CORES_ROTULO_RARIDADE = {
    "Comum": "#475569",
    "Incomum": "#2254a3",
    "Raro": "#765600",
}

TUTORIAL_COMBATE = (
    "O inimigo anuncia no terminal o que pretende fazer. Leia o aviso antes de escolher "
    "seu golpe. Depois da sua ação, ele responde.\n\n"
    "Ataque fraco gasta 10 de Estamina e recupera 25, deixando um ganho líquido de até 15. "
    "Defender gasta 35 e recupera 25, então você ainda perde 10.\n\n"
    "Ataque forte e Investida gastam Estamina sem recuperar. Quando tiver menos de 10, "
    "Recobrar o fôlego recupera até 25."
)


class Janela:
    """Exibe o estado e encaminha ações ao jogo."""

    def __init__(self, raiz: tk.Tk, jogo: Jogo, saves: Salvamento | None = None) -> None:
        self.raiz = raiz
        self.jogo = jogo
        self.mensagens = 0
        self.mortes_exibidas = jogo.mortes
        self.timer_flash: str | None = None
        self.timer_critico: str | None = None
        self.criticos_exibidos = jogo.criticos_do_jogador
        self.timer_adversario: str | None = None
        self.timer_corvo: str | None = None
        self.saves = saves or Salvamento()
        self.audio = Audio()
        self.janela_configuracoes: tk.Toplevel | None = None
        self.fonte_terminal = tkfont.nametofont("TkFixedFont", root=raiz).copy()
        self.caminho_configuracoes = self.saves.pasta / "configuracoes.json"
        fonte = int(self.fonte_terminal.cget("size"))
        config = Configuracoes.carregar(self.caminho_configuracoes, abs(fonte))
        self.configuracoes_salvas = config
        self.audio.ajustar_volume(config.volume)
        self.audio.ajustar_volume_musica(config.volume_musica)
        self.audio.mudo = config.mudo
        self.audio.musica_muda = config.musica_muda
        self.fonte_terminal.configure(
            size=-config.tamanho_fonte if fonte < 0 else config.tamanho_fonte
        )
        self.retratos: dict[int, tk.PhotoImage] = {}
        self.imagens_corvo: dict[Path, tk.PhotoImage | None] = {}
        self.detalhes: Caracteristicas | None = None
        raiz.title("Valdorna · V6")
        raiz.geometry("1180x720")
        raiz.minsize(860, 550)
        raiz.protocol("WM_DELETE_WINDOW", self.fechar)

        self.moldura = tk.Frame(raiz, highlightthickness=0)
        self.moldura.pack(fill="both", expand=True)
        self.texto_critico = tk.Label(
            self.moldura,
            text="CRÍTICO!",
            font=("Segoe UI", 40, "bold"),
            foreground="#ff4545",
            background="#172120",
            padx=24,
            pady=8,
        )
        base = ttk.Frame(self.moldura, padding=12)
        base.pack(fill="both", expand=True)
        base.columnconfigure(0, weight=5, minsize=310)
        base.columnconfigure(1, weight=2, minsize=185)
        base.columnconfigure(2, weight=2, minsize=235)
        base.rowconfigure(0, weight=1)

        terminal = ttk.LabelFrame(base, text="Terminal", padding=8)
        terminal.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        meio = ttk.Frame(base)
        meio.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        painel = ttk.Frame(base)
        painel.grid(row=0, column=2, sticky="nsew")

        self.montar_terminal(terminal)
        self.montar_navegacao(meio)
        self.montar_personagem(painel)
        self.atualizar()
        self.entrada.focus_set()
        self.monitorar_audio()

    def montar_terminal(self, terminal: ttk.LabelFrame) -> None:
        self.historico = ScrolledText(
            terminal, wrap="word", height=10, width=30, state="disabled",
            font=self.fonte_terminal, bg="#172120", fg="#e9f2ed",
            padx=12, pady=10, relief="flat",
        )
        self.historico.pack(fill="both", expand=True)
        for tag, cor in {
            "local": "#a7d4ff", "ganho": "#a6e4aa", "dano": "#ff9a83",
            "aviso": "#f5d38c", "poema": "#d6c7f1",
            **CORES_RARIDADE,
        }.items():
            self.historico.tag_configure(tag, foreground=cor)
        quadro_acoes = ttk.Frame(terminal)
        quadro_acoes.pack(fill="x", pady=(8, 4))
        terminal.bind("<Configure>", self.ajustar_altura_acoes)
        self.rolagem_acoes = tk.Canvas(quadro_acoes, height=240, highlightthickness=0)
        barra = ttk.Scrollbar(
            quadro_acoes, orient="vertical", command=self.rolagem_acoes.yview
        )
        self.rolagem_acoes.config(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.rolagem_acoes.pack(side="left", fill="x", expand=True)
        self.acoes = ttk.Frame(self.rolagem_acoes)
        janela_acoes = self.rolagem_acoes.create_window(
            (0, 0), window=self.acoes, anchor="nw"
        )
        self.rolagem_acoes.bind(
            "<Configure>",
            lambda evento: self.rolagem_acoes.itemconfig(janela_acoes, width=evento.width),
        )
        self.acoes.bind("<Configure>", self.ajustar_rolagem)
        for evento in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.raiz.bind(evento, self.rolar_opcoes, add="+")
        caixa_detalhe = ttk.LabelFrame(terminal, text="Detalhes da opção", height=94)
        caixa_detalhe.pack(fill="x", pady=(4, 6))
        caixa_detalhe.pack_propagate(False)
        self.detalhe_opcao = ttk.Label(caixa_detalhe, anchor="nw", justify="left", padding=(6, 2))
        self.detalhe_opcao.pack(fill="both", expand=True)
        caixa_detalhe.bind("<Configure>", self.ajustar_detalhe_opcao)
        ttk.Label(terminal, text="Clique ou digite o número e pressione Enter").pack(
            anchor="w"
        )
        self.numero_opcao = tk.StringVar(master=self.raiz)
        self.entrada = ttk.Entry(terminal, textvariable=self.numero_opcao)
        self.numero_opcao.trace_add("write", self.mostrar_detalhe_digitado)
        self.entrada.pack(fill="x")
        self.entrada.bind("<Return>", self.enviar)
        self.aviso = ttk.Label(terminal)
        self.aviso.pack(anchor="w")

    def montar_navegacao(self, painel: ttk.Frame) -> None:
        self.moldura_inimigo = tk.Frame(painel, highlightthickness=2, borderwidth=0)
        self.cor_moldura_inimigo = self.moldura_inimigo.cget("background")
        self.moldura_inimigo.config(
            highlightbackground=self.cor_moldura_inimigo, highlightcolor=self.cor_moldura_inimigo,
        )
        self.moldura_inimigo.pack(fill="x")
        self.painel_inimigo = ttk.LabelFrame(self.moldura_inimigo, text="Inimigo", padding=10)
        self.painel_inimigo.pack(fill="x")
        inimigo = self.painel_inimigo
        self.retrato = ttk.Label(inimigo)
        ficha_inimigo = ttk.Frame(inimigo)
        ficha_inimigo.pack(side="left", fill="both", expand=True)
        self.inimigo = ttk.Label(ficha_inimigo, justify="left", wraplength=165)
        self.inimigo.pack(anchor="w")
        self.vida_inimigo = Barra(ficha_inimigo, "Vida")
        navegacao = ttk.LabelFrame(painel, text="Menu de navegação", padding=10)
        navegacao.pack(fill="x", pady=(12, 0))
        self.destinos = {}
        for nome in self.jogo.mundo.destinos:
            botao = ttk.Button(navegacao, text=nome, command=partial(self.viajar, nome))
            botao.pack(fill="x", pady=3)
            self.destinos[nome] = botao
        self.botao_salvar = ttk.Button(painel, text="Salvar jogo", command=self.abrir_salvar)
        self.botao_salvar.pack(fill="x", pady=(12, 4))
        ttk.Button(
            painel, text="Configurações", command=self.abrir_configuracoes,
        ).pack(fill="x")
        rodape = ttk.Frame(painel)
        rodape.pack(side="bottom", fill="x", pady=(10, 0))
        contrato = ttk.LabelFrame(rodape, text="Contrato ativo", padding=(8, 5))
        contrato.pack(fill="x", pady=(0, 6))
        self.resumo_contrato = ttk.Label(contrato, justify="left", wraplength=170)
        self.resumo_contrato.pack(anchor="w")
        self.painel_dado = PainelDado(rodape, self.jogo, self.atualizar, self.audio.tocar)
        self.painel_dado.pack(fill="x")

    def montar_personagem(self, painel: ttk.Frame) -> None:
        ficha = ttk.LabelFrame(painel, text="Personagem", padding=10)
        ficha.pack(fill="x")
        self.titulo_ficha = ttk.Label(ficha, font=("TkDefaultFont", 10, "bold"))
        self.titulo_ficha.pack(anchor="w")
        self.status_ficha = ttk.Frame(ficha)
        self.status_ficha.pack(fill="x")
        self.barras = {}
        for nome in ("XP", "Vida", "Estamina", "Mana", "Fúria"):
            barra = Barra(self.status_ficha, nome, 4 if nome == "XP" else 6)
            barra.pack(fill="x")
            self.barras[nome] = barra
        ttk.Separator(self.status_ficha).pack(fill="x", pady=4)
        self.atributos_ficha = ttk.Label(self.status_ficha, justify="left")
        self.atributos_ficha.pack(anchor="w")
        ttk.Separator(self.status_ficha).pack(fill="x", pady=4)
        self.equipamento_ficha = ttk.Label(self.status_ficha, justify="left", wraplength=210)
        self.equipamento_ficha.pack(anchor="w")
        self.recursos_ficha = ttk.Label(self.status_ficha, justify="left")
        self.recursos_ficha.pack(anchor="w", pady=(5, 0))
        self.botao_detalhes = ttk.Button(ficha, text="Características", command=self.abrir_detalhes)
        self.botao_detalhes.pack(fill="x", pady=(8, 0))

        self.botao_pocao = ttk.Button(ficha, text="Beber Poção de mana", command=self.pocao_segura)
        self.botao_pocao.pack(fill="x")
        self.botao_cura = ttk.Button(ficha, text="Usar cura", command=self.abrir_curas)
        self.botao_cura.pack(fill="x")

        mochila = ttk.LabelFrame(painel, text="Mochila", padding=8)
        mochila.pack(fill="both", expand=True, pady=(12, 0))
        self.carga = ttk.Label(mochila)
        self.carga.pack(anchor="w")
        self.itens = ScrolledText(mochila, height=5, width=18, state="disabled")
        self.itens.pack(fill="both", expand=True)
        saque = ttk.LabelFrame(painel, text="Saque provisório", padding=8)
        saque.pack(fill="both", expand=True, pady=(12, 0))
        self.saque = ScrolledText(saque, height=4, width=18, state="disabled")
        self.saque.pack(fill="both", expand=True)
        for campo in (self.itens, self.saque):
            campo.config(background="#172120", foreground=CORES_RARIDADE["Comum"])
            for raridade, cor in CORES_RARIDADE.items():
                campo.tag_configure(raridade, foreground=cor)

    def pocao_segura(self) -> None:
        self.jogo.usar_pocao_segura()
        self.atualizar()

    def abrir_curas(self) -> None:
        opcoes_anteriores = self.jogo.opcoes
        menu = tk.Menu(self.raiz, tearoff=False)
        for nome, acao, habilitada, detalhe in self.jogo.opcoes_cura(
            lambda: setattr(self.jogo, "opcoes", opcoes_anteriores)
        ):
            menu.add_command(
                label=f"{nome} · {detalhe}", state="normal" if habilitada else "disabled",
                command=lambda acao=acao: (acao(), self.atualizar()),
            )
        menu.tk_popup(self.botao_cura.winfo_rootx(),
                      self.botao_cura.winfo_rooty() + self.botao_cura.winfo_height())

    def ajustar_altura_acoes(self, evento: tk.Event) -> None:
        self.rolagem_acoes.config(height=max(128, min(380, evento.height * 2 // 5 - 48)))

    def ajustar_rolagem(self, _evento: tk.Event) -> None:
        self.rolagem_acoes.config(scrollregion=self.rolagem_acoes.bbox("all"))

    def rolar_opcoes(self, evento: tk.Event) -> str | None:
        alvo = self.raiz.winfo_containing(evento.x_root, evento.y_root)
        while alvo is not None and alvo is not self.rolagem_acoes:
            alvo = alvo.master
        if alvo is None:
            return None
        if evento.num in (4, 5):
            passos = -1 if evento.num == 4 else 1
        elif evento.delta:
            passos = max(1, abs(evento.delta) // 120)
            if evento.delta > 0:
                passos = -passos
        else:
            return None
        self.rolagem_acoes.yview_scroll(passos, "units")
        return "break"

    def ajustar_detalhe_opcao(self, evento: tk.Event) -> None:
        self.detalhe_opcao.config(wraplength=max(1, evento.width - 20))

    def mostrar_detalhe_opcao(self, opcao: Opcao | None, _evento: tk.Event | None = None) -> None:
        texto = "Passe o mouse sobre uma opção ou digite seu número."
        cor = "#475569"
        if opcao is not None:
            texto = opcao.texto
            if opcao.detalhe:
                texto += f"\n{opcao.detalhe}"
            cor = CORES_ROTULO_RARIDADE.get(opcao.raridade, cor)
        self.detalhe_opcao.config(text=texto, foreground=cor)

    def mostrar_detalhe_digitado(self, *_args: str) -> None:
        numero = self.numero_opcao.get().strip()
        opcao = next(
            (opcao for indice, opcao in enumerate(self.jogo.opcoes, 1) if str(indice) == numero),
            None,
        )
        self.mostrar_detalhe_opcao(opcao)

    def enviar(self, _evento: tk.Event) -> None:
        self.escolher(self.entrada.get().strip())

    def escolher(self, numero: str) -> None:
        self.entrada.delete(0, "end")
        aceitou = self.jogo.escolher(numero)
        self.aviso.config(text="" if aceitou else "Escolha uma opção disponível.")
        self.atualizar()
        self.entrada.focus_set()

    def viajar(self, nome: str) -> None:
        self.jogo.mundo.viajar(nome)
        self.aviso.config(text="")
        self.atualizar()
        self.entrada.focus_set()

    @staticmethod
    def preencher(campo: ScrolledText, texto: str, acrescentar: bool = False) -> None:
        campo.config(state="normal")
        if not acrescentar:
            campo.delete("1.0", "end")
        campo.insert("end", texto)
        if acrescentar:
            campo.see("end")
        campo.config(state="disabled")

    def atualizar(self) -> None:
        if self.jogo.mortes != self.mortes_exibidas:
            self.mortes_exibidas = self.jogo.mortes
            self.flash_morte()
        novas = self.jogo.historico[self.mensagens:]
        if novas:
            self.historico.config(state="normal")
            for indice, mensagem in enumerate(novas, self.mensagens):
                self.historico.insert("end", mensagem + "\n\n", self.jogo.cores[indice])
            self.historico.see("end")
            self.historico.config(state="disabled")
            self.mensagens = len(self.jogo.historico)

        for botao in self.acoes.winfo_children():
            botao.destroy()
        self.mostrar_cartas_corvo()
        if self.jogo.vez_do_adversario:
            ttk.Label(self.acoes, text="Vez do adversário…").pack(anchor="w")
        for numero, opcao in enumerate(self.jogo.opcoes, 1):
            estado = "normal" if opcao.habilitada and not self.jogo.prova_pendente else "disabled"
            botao = ttk.Button(
                self.acoes, text=f"{numero}. {opcao.texto}", state=estado,
                command=partial(self.escolher, str(numero)),
            )
            botao.pack(fill="x", pady=1)
            mostrar = partial(self.mostrar_detalhe_opcao, opcao)
            botao.bind("<Enter>", mostrar)
            botao.bind("<FocusIn>", mostrar)
        self.rolagem_acoes.yview_moveto(0)
        self.mostrar_detalhe_digitado()

        estado = "normal" if self.jogo.mundo.pode_navegar else "disabled"
        for botao in self.destinos.values():
            botao.config(state=estado)

        self.botao_salvar.config(state="normal" if self.jogo.pode_salvar else "disabled")
        self.audio.mudar_local(self.jogo.local)
        self.audio.mudar_trilha(self.jogo.trilha_atual)
        for evento in self.jogo.sons:
            self.audio.tocar(evento)
        self.jogo.sons.clear()
        self.atualizar_inimigo()
        if self.criticos_exibidos != self.jogo.criticos_do_jogador:
            self.criticos_exibidos = self.jogo.criticos_do_jogador
            self.flash_critico()
        self.atualizar_personagem()
        self.resumo_contrato.config(text=self.jogo.mundo.cidade.resumo_contrato())
        self.painel_dado.atualizar()
        if self.jogo.tutorial_combate_pendente:
            self.mostrar_tutorial_combate()
        if self.jogo.vez_do_adversario and self.timer_adversario is None:
            self.timer_adversario = self.raiz.after(INTERVALO_ADVERSARIO_MS, self.responder_adversario)

        if self.jogo.mundo.cidade.corvo.revelando and self.timer_corvo is None:
            self.timer_corvo = self.raiz.after(INTERVALO_CARTAS_CORVO_MS, self.revelar_carta_corvo)

    def revelar_carta_corvo(self) -> None:
        self.timer_corvo = None
        self.jogo.mundo.cidade.corvo.avancar_revelacao()
        self.atualizar()

    def mostrar_cartas_corvo(self) -> None:
        corvo = self.jogo.mundo.cidade.corvo
        if not corvo.visivel or not corvo.partida.hand:
            return

        mesa = ttk.Frame(self.acoes)
        mesa.pack(pady=3)
        visiveis = corvo.cartas_visiveis
        escolhendo = corvo.ativo and not corvo.revelando
        for i, (carta, mantida) in enumerate(
            zip(corvo.partida.hand[:visiveis], corvo.partida.held[:visiveis], strict=True)
        ):
            caminho = ASSETS / "cartas_corvo" / f"{carta.rank}_{carta.suit}.png"
            imagem = self.imagem_carta_corvo(caminho)
            if escolhendo:
                texto = f"{i + 1}. {'Mantida' if mantida else 'Trocar'}"
            else:
                texto = str(carta)
            if imagem is None and escolhendo:
                texto = f"{carta} · {texto}"
            botao = ttk.Button(
                mesa, image=imagem, compound="top", text=texto,
                command=partial(self.escolher, str(i + 1)),
                state="normal" if escolhendo else "disabled",
            )
            botao.pack(side="left", padx=2)

    def imagem_carta_corvo(self, caminho: Path) -> tk.PhotoImage | None:
        if caminho not in self.imagens_corvo:
            imagem = None
            if caminho.is_file():
                try:
                    imagem = tk.PhotoImage(master=self.raiz, file=str(caminho)).subsample(2, 2)
                except tk.TclError:
                    pass
            self.imagens_corvo[caminho] = imagem
        return self.imagens_corvo[caminho]

    def mostrar_tutorial_combate(self) -> None:
        self.jogo.tutorial_combate_pendente = False
        self.jogo.tutorial_combate_exibido = True
        janela = tk.Toplevel(self.raiz)
        janela.title("Antes do primeiro golpe")
        janela.transient(self.raiz)
        janela.resizable(False, False)
        painel = ttk.Frame(janela, padding=18)
        painel.pack(fill="both", expand=True)
        ttk.Label(painel, text=TUTORIAL_COMBATE, wraplength=390,
                  justify="left").pack(anchor="w")
        botao = ttk.Button(painel, text="Entendi", command=janela.destroy)
        botao.pack(anchor="e", pady=(12, 0))
        janela.bind("<Return>", lambda _evento: janela.destroy())
        janela.wait_visibility()
        janela.grab_set()
        botao.focus_set()
        self.raiz.wait_window(janela)

    def responder_adversario(self) -> None:
        self.timer_adversario = None
        self.jogo.avancar_resposta_adversario()
        self.atualizar()

    def flash_critico(self) -> None:
        if self.timer_critico is not None:
            self.raiz.after_cancel(self.timer_critico)
        self.moldura_inimigo.config(
            highlightbackground=COR_FLASH_CRITICO, highlightcolor=COR_FLASH_CRITICO,
        )
        self.texto_critico.place(relx=0.5, rely=0.5, anchor="center")
        self.texto_critico.lift()
        self.timer_critico = self.raiz.after(DURACAO_FLASH_CRITICO_MS, self.encerrar_flash_critico)

    def encerrar_flash_critico(self) -> None:
        self.timer_critico = None
        self.texto_critico.place_forget()
        self.moldura_inimigo.config(
            highlightbackground=self.cor_moldura_inimigo, highlightcolor=self.cor_moldura_inimigo,
        )

    def flash_morte(self) -> None:
        if self.timer_flash is not None:
            self.raiz.after_cancel(self.timer_flash)
        self.moldura.config(highlightthickness=5, highlightbackground="#a32636",
                            highlightcolor="#a32636")
        self.historico.config(background="#501c26")
        self.timer_flash = self.raiz.after(1000, self.encerrar_flash)

    def encerrar_flash(self) -> None:
        self.timer_flash = None
        self.moldura.config(highlightthickness=0)
        self.historico.config(background="#172120")

    def atualizar_inimigo(self) -> None:
        combate = self.jogo.combate
        self.atualizar_retrato(combate.inimigo.nome if combate else "")
        if not combate:
            self.inimigo.config(text="Sem combate ativo")
            self.vida_inimigo.pack_forget()
            return

        alvo = combate.inimigo
        arma = alvo.tipo_ataque
        armadura = alvo.tipo_protecao
        texto = (
            f"{alvo.nome} · Nível {alvo.nivel}\n"
            f"Estamina {alvo.estamina}\nAtaque: {arma}\nProteção: {armadura}"
        )
        self.inimigo.config(text=texto)
        self.vida_inimigo.pack(fill="x", pady=(5, 0))
        self.vida_inimigo.definir(alvo.vida, alvo.vida_maxima)

    def atualizar_retrato(self, nome: str) -> None:
        numero = RETRATOS.get(nome)
        if numero is None:
            self.retrato.pack_forget()
            return
        if numero not in self.retratos:
            arquivo = ASSETS / "retratos" / f"Icons_{numero:02}.png"
            try:
                self.retratos[numero] = tk.PhotoImage(file=str(arquivo))
            except tk.TclError:
                self.retrato.pack_forget()
                return
        self.retrato.config(image=self.retratos[numero])
        self.retrato.pack(side="left", before=self.inimigo.master, padx=(0, 8))

    def atualizar_personagem(self) -> None:
        p = self.jogo.personagem
        expedicao = self.jogo.mundo.expedicao
        pilhas = distribuir_pilhas(p.mochila, expedicao.saques if expedicao else None)
        fase = f"Nível {p.nivel}" if p.adulto else "Origens em andamento"
        self.titulo_ficha.config(text=f"{p.nome} · {fase}")
        if p.adulto:
            if not self.status_ficha.winfo_manager():
                self.status_ficha.pack(fill="x", before=self.botao_detalhes)
            mostrar_barras(self.barras, p)
            atributos = [f"{sigla} {valor}" for sigla, valor in p.atributos.items()]
            self.atributos_ficha.config(text="   ".join(atributos[:3]) + "\n" + "   ".join(atributos[3:]))
            equipamento = f"Arma · {p.arma or 'Desarmado'}\nArmadura · {p.armadura or 'Nenhuma'}"
            combate = self.jogo.combate
            if combate and combate.escudo_maximo:
                equipamento += f"\nEscudo arcano · {combate.escudo}/{combate.escudo_maximo}"
            self.equipamento_ficha.config(text=equipamento)
            self.recursos_ficha.config(text=f"Ouro {p.ouro} · Banco {p.banco}\n{self.jogo.mundo.calendario.data}")
        else:
            self.status_ficha.pack_forget()
        self.botao_cura.config(state="normal" if self.jogo.pode_usar_cura_segura else "disabled")
        self.botao_pocao.config(state="normal" if self.jogo.pode_usar_pocao_segura else "disabled")
        self.carga.config(text=f"{len(pilhas)}/{p.capacidade} espaços")
        linhas = [
            (pilha.nome, f" ×{pilha.total}/{pilha.limite}"
             + (f" · {pilha.provisoria} provis." if pilha.provisoria else ""))
            for pilha in pilhas
        ]
        self.preencher_inventario(self.itens, linhas)
        linhas_saque = [
            (nome, f" ×{quantidade}") for nome, quantidade in expedicao.saques.items()
            if quantidade > 0
        ] if expedicao else []
        cabecalho = (
            f"Etapa {expedicao.etapa + 1}/{len(expedicao.eventos)} · {expedicao.xp} XP\n"
            if expedicao else ""
        )
        self.preencher_inventario(self.saque, linhas_saque, cabecalho)
        if self.detalhes is not None:
            self.atualizar_detalhes()

    @staticmethod
    def preencher_inventario(
        campo: ScrolledText, linhas: list[tuple[str, str]], cabecalho: str = ""
    ) -> None:
        campo.config(state="normal")
        campo.delete("1.0", "end")
        campo.insert("end", cabecalho)
        if not linhas:
            campo.insert("end", "Vazia")
        for nome, quantidade in linhas:
            raridade = dados_item(nome).raridade
            campo.insert("end", f"{nome}{quantidade} [{raridade}]\n", raridade)
        campo.config(state="disabled")

    def abrir_salvar(self) -> None:
        if not self.jogo.pode_salvar:
            return
        janela = tk.Toplevel(self.raiz)
        janela.title("Salvar jogo")
        janela.transient(self.raiz)
        janela.grab_set()
        for slot in SLOTS:
            ttk.Button(
                janela, text=f"Slot {slot} · {self.saves.resumo(slot)}",
                command=partial(self.salvar_slot, janela, slot),
            ).pack(fill="x", padx=12, pady=6)
        ttk.Button(janela, text="Cancelar", command=janela.destroy).pack(pady=6)

    def salvar_slot(self, janela: tk.Toplevel, slot: int) -> None:
        if self.saves.caminho(slot).exists() and not messagebox.askyesno(
            "Sobrescrever", f"Sobrescrever o Slot {slot}?", parent=janela
        ):
            return
        try:
            self.saves.salvar(slot, self.jogo)
        except (OSError, ErroDeSave) as erro:
            messagebox.showerror("Falha ao salvar", str(erro), parent=janela)
            return
        janela.destroy()
        self.salvar_configuracoes()
        self.jogo.narrar(f"Partida salva no Slot {slot}.", "ganho")
        self.jogo.som("save")
        self.atualizar()

    def abrir_configuracoes(self) -> None:
        if self.janela_configuracoes is not None and self.janela_configuracoes.winfo_exists():
            self.janela_configuracoes.lift()
            return

        janela = tk.Toplevel(self.raiz)
        self.janela_configuracoes = janela
        def fechar_configuracoes() -> None:
            self.salvar_configuracoes()
            janela.destroy()

        janela.title("Configurações")
        janela.protocol("WM_DELETE_WINDOW", fechar_configuracoes)
        janela.transient(self.raiz)
        janela.resizable(False, False)
        painel = ttk.Frame(janela, padding=16)
        painel.pack(fill="both", expand=True)
        audio = ttk.LabelFrame(painel, text="Áudio", padding=8)
        audio.pack(fill="x")
        estado = "normal" if self.audio.disponivel else "disabled"

        def botao_mudo(
            ligado: str, desligado: str, esta_mudo: Callable[[], bool],
            alternar: Callable[[], None],
        ) -> None:
            def acao() -> None:
                alternar()
                botao.config(text=desligado if esta_mudo() else ligado)

            botao = ttk.Button(
                audio, text=desligado if esta_mudo() else ligado, command=acao, state=estado,
            )
            botao.pack(fill="x", pady=2)

        botao_mudo("Silenciar áudio", "Ativar áudio", lambda: self.audio.mudo,
                   self.audio.alternar_mudo)
        botao_mudo("Silenciar música", "Ativar música", lambda: self.audio.musica_muda,
                   self.audio.alternar_musica)

        self.barra_volume(audio, "Volume da música", self.audio.volume_musica,
                          self.audio.ajustar_volume_musica)
        self.barra_volume(audio, "Volume geral", self.audio.volume, self.audio.ajustar_volume)
        if not self.audio.disponivel:
            ttk.Label(audio, text="Áudio indisponível").pack(anchor="w")

        letras = ttk.LabelFrame(painel, text="Letras do terminal", padding=8)
        letras.pack(fill="x", pady=(8, 0))
        tamanho = ttk.Label(letras, width=6, anchor="center")
        diminuir = ttk.Button(letras, text="A−", width=5)
        aumentar = ttk.Button(letras, text="A+", width=5)

        def atualizar_fonte(delta: int = 0) -> None:
            tamanho.config(text=str(self.ajustar_fonte_terminal(delta)))
            atual = abs(int(self.fonte_terminal.cget("size")))
            diminuir.state(["disabled" if atual == FONTE_MINIMA else "!disabled"])
            aumentar.state(["disabled" if atual == FONTE_MAXIMA else "!disabled"])

        diminuir.config(command=partial(atualizar_fonte, -1))
        aumentar.config(command=partial(atualizar_fonte, 1))
        diminuir.pack(side="left")
        tamanho.pack(side="left")
        aumentar.pack(side="left")
        atualizar_fonte()

        ttk.Button(painel, text="Fechar", command=fechar_configuracoes).pack(anchor="e", pady=(8, 0))

    def barra_volume(
        self, painel: ttk.LabelFrame, titulo: str, inicial: int, ajustar: Callable[[int], None],
    ) -> None:
        linha = ttk.LabelFrame(painel, text=titulo, padding=(6, 3))
        linha.pack(fill="x", pady=3)
        rotulo = ttk.Label(linha, text=f"{inicial}%", width=5)
        rotulo.pack(side="right")

        def atualizar(valor: str) -> None:
            percentual = round(float(valor))
            ajustar(percentual)
            rotulo.config(text=f"{percentual}%")

        barra = ttk.Scale(linha, from_=0, to=100, orient="horizontal", length=200, command=atualizar)
        barra.set(inicial)
        barra.pack(side="left", fill="x", expand=True)
        if not self.audio.disponivel:
            barra.state(["disabled"])

    def ajustar_fonte_terminal(self, delta: int) -> int:
        atual = int(self.fonte_terminal.cget("size"))
        tamanho = limitar_fonte(abs(atual) + delta)
        self.fonte_terminal.configure(size=-tamanho if atual < 0 else tamanho)
        return tamanho

    def salvar_configuracoes(self) -> None:
        config = Configuracoes(
            tamanho_fonte=abs(int(self.fonte_terminal.cget("size"))),
            volume=self.audio.volume,
            volume_musica=self.audio.volume_musica,
            mudo=self.audio.mudo,
            musica_muda=self.audio.musica_muda,
        )
        if config == self.configuracoes_salvas:
            return
        try:
            config.salvar(self.caminho_configuracoes)
        except OSError as erro:
            messagebox.showwarning("Falha ao salvar configurações", str(erro), parent=self.raiz)
        else:
            self.configuracoes_salvas = config

    def monitorar_audio(self) -> None:
        self.audio.atualizar()
        self.raiz.after(250, self.monitorar_audio)

    def fechar(self) -> None:
        if self.timer_adversario is not None:
            self.raiz.after_cancel(self.timer_adversario)
        if self.timer_critico is not None:
            self.raiz.after_cancel(self.timer_critico)
        if self.timer_corvo is not None:
            self.raiz.after_cancel(self.timer_corvo)
        self.salvar_configuracoes()
        self.audio.fechar()
        self.raiz.destroy()

    def abrir_detalhes(self) -> None:
        if self.detalhes is not None:
            self.detalhes.janela.lift()
            return
        self.detalhes = Caracteristicas(self.raiz, self.jogo, self.fechar_detalhes)

    def fechar_detalhes(self) -> None:
        if self.detalhes is not None:
            self.detalhes.janela.destroy()
            self.detalhes = None

    def atualizar_detalhes(self) -> None:
        if self.detalhes is not None:
            self.detalhes.atualizar()


def abrir_menu_inicial(raiz: tk.Tk, saves: Salvamento) -> None:
    """Exibe os saves antes de iniciar uma campanha."""
    raiz.title("Valdorna · V6")
    raiz.geometry("650x420")
    painel = ttk.Frame(raiz, padding=25)
    painel.pack(fill="both", expand=True)
    ttk.Label(painel, text="RPG de texto", font=("TkDefaultFont", 20)).pack(pady=15)

    def iniciar(slot: int | None = None) -> None:
        try:
            if slot is None:
                nome = simpledialog.askstring("Novo jogo", "Nome do personagem", parent=raiz)
                if nome is None:
                    return
                jogo = Jogo(nome=nome)
            else:
                jogo = saves.carregar(slot)
        except (OSError, ValueError) as erro:
            titulo = "Nome inválido" if slot is None else "Falha ao carregar"
            messagebox.showerror(titulo, str(erro), parent=raiz)
            return
        painel.destroy()
        Janela(raiz, jogo, saves)

    ttk.Button(painel, text="Novo jogo", command=iniciar).pack(fill="x", pady=6)
    for slot in SLOTS:
        resumo = saves.resumo(slot)
        estado = "disabled" if resumo == "Vazio" or resumo.startswith("Save inválido") else "normal"
        ttk.Button(
            painel, text=f"Carregar Slot {slot} · {resumo}",
            command=partial(iniciar, slot), state=estado,
        ).pack(fill="x", pady=6)


def main() -> None:
    """Abre a interface do Valdorna."""
    raiz = tk.Tk()
    abrir_menu_inicial(raiz, Salvamento())
    raiz.mainloop()
