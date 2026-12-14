"""Componentes de ficha e explicações para Tkinter."""

import tkinter as tk
from functools import partial
from tkinter import ttk

from valdorna.regras.balanceamento import ESCALA_VIDA, FURIA_MAXIMA, chance_duplicar, chance_esquiva
from valdorna.nucleo.guilda import regiao_contrato
from valdorna.dados.itens import bonus_equipamento, dados_arma, dados_item

ATRIBUTOS = {
    "FOR": ("Força", "Aumenta o dano físico e ajuda nos testes de força."),
    "AGI": ("Agilidade", "Aumenta a esquiva e ajuda em travessias rápidas ou estreitas."),
    "VIT": ("Vitalidade", "Cada ponto acrescenta 20 PV e ajuda em trechos exigentes."),
    "INT": ("Inteligência", "Aumenta o dano mágico, a Mana máxima e ajuda na investigação."),
    "DES": ("Destreza", "Aumenta a estamina máxima e ajuda em tarefas de precisão."),
    "SOR": ("Sorte", "Aumenta críticos, chance de duplicar achados vendáveis e ajuda em rotas incertas."),
}

CORES = {
    "Vida": "#b43b52", "Estamina": "#ad721b", "Mana": "#6e63bc",
    "Fúria": "#dc435e", "XP": "#357f9d",
}


def percentual(decimos: int) -> str:
    return f"{decimos / 10:g}%".replace(".", ",")


class Barra(ttk.Frame):
    """Exibe valor exato e uma proporção que acompanha a largura disponível."""

    def __init__(self, pai, rotulo: str, altura: int = 6) -> None:
        super().__init__(pai)
        self.rotulo = rotulo
        self.proporcao = 0
        self.valor = ttk.Label(self, text=rotulo)
        self.valor.pack(anchor="w")
        self.trilho = tk.Canvas(self, height=altura, background="#d6ddd7", highlightthickness=0)
        self.trilho.pack(fill="x", pady=(1, 4))
        self.trilho.bind("<Configure>", self.desenhar)

    def definir(self, atual: int, maximo: int, complemento: str = "") -> None:
        self.valor.config(text=f"{self.rotulo}  {atual}/{maximo}{complemento}")
        self.proporcao = min(1.0, max(0.0, atual / maximo)) if maximo else 0.0
        self.desenhar()

    def desenhar(self, _evento=None) -> None:
        self.trilho.delete("preenchimento")
        self.trilho.create_rectangle(
            0, 0, self.trilho.winfo_width() * self.proporcao, self.trilho.winfo_height(),
            fill=CORES[self.rotulo], width=0, tags="preenchimento",
        )


def mostrar_barras(barras, p) -> None:
    atual, total = p.progresso()
    valores = {
        "XP": (atual, total), "Vida": (p.vida, p.vida_maxima),
        "Estamina": (p.estamina, p.estamina_maxima), "Mana": (p.mana, p.mana_maxima),
        "Fúria": (p.furia, FURIA_MAXIMA),
    }
    for nome, barra in barras.items():
        pronta = " · especial pronto" if nome == "Fúria" and p.furia == FURIA_MAXIMA else ""
        barra.definir(*valores[nome], complemento=pronta)


def arma_texto(arma: str | None) -> str:
    if not arma:
        return "Desarmado"
    item = dados_item(arma)
    bonus = f" · {item.golpe} +{item.bonus}%" if item.golpe else ""
    return f"{arma} ({item.dano}){bonus}"


class Caracteristicas:
    """Janela detalhada com leitura fixa de atributos e atualização incremental."""

    def __init__(self, raiz, jogo, fechar) -> None:
        self.jogo = jogo
        self.codigo = "FOR"
        self.janela = tk.Toplevel(raiz)
        self.janela.title("Características")
        self.janela.geometry("560x620")
        self.janela.minsize(450, 450)
        self.janela.protocol("WM_DELETE_WINDOW", fechar)
        self.janela.bind("<Escape>", lambda _evento: fechar())
        cabecalho = ttk.Frame(self.janela, padding=(14, 10, 14, 0))
        cabecalho.pack(fill="x")
        ttk.Button(cabecalho, text="Fechar", command=fechar).pack(side="left")
        base = ttk.Frame(self.janela, padding=14)
        base.pack(fill="both", expand=True)
        self.rodape = ttk.LabelFrame(base, text="Leitura do atributo", padding=9)
        self.rodape.pack(side="bottom", fill="x", pady=(10, 0))
        self.dica = tk.Message(
            self.rodape, font="TkDefaultFont", justify="left", anchor="w",
            width=398, padx=0, pady=0,
        )
        self.dica.pack(fill="x")
        self.rodape.bind("<Configure>", self.ajustar_leitura_atributo)
        self.canvas = tk.Canvas(base, highlightthickness=0, borderwidth=0)
        barra = ttk.Scrollbar(base, command=self.canvas.yview)
        barra.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=barra.set)
        corpo = ttk.Frame(self.canvas)
        janela_corpo = self.canvas.create_window(0, 0, window=corpo, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(janela_corpo, width=e.width))
        corpo.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.janela.bind("<MouseWheel>", self.rolar)
        self.janela.bind("<Button-4>", self.rolar)
        self.janela.bind("<Button-5>", self.rolar)
        self.progresso = self.bloco(corpo, "Progresso e recursos")
        atributos = ttk.LabelFrame(corpo, text="Atributos", padding=9)
        atributos.pack(fill="x", pady=4)
        self.valores = {}
        for codigo in ATRIBUTOS:
            botao = ttk.Button(atributos, command=partial(self.selecionar, codigo))
            botao.pack(fill="x", pady=1)
            botao.bind("<Enter>", partial(self.selecionar, codigo))
            botao.bind("<FocusIn>", partial(self.selecionar, codigo))
            self.valores[codigo] = botao
        self.equipamento = self.bloco(corpo, "Equipamento e combate")
        self.repertorio = self.bloco(corpo, "Repertório e Guilda")
        self.atualizar()

    def rolar(self, evento) -> None:
        subir = evento.num == 4 or evento.delta > 0
        self.canvas.yview_scroll(-1 if subir else 1, "units")

    @staticmethod
    def bloco(pai, titulo: str):
        moldura = ttk.LabelFrame(pai, text=titulo, padding=9)
        moldura.pack(fill="x", pady=4)
        rotulo = ttk.Label(moldura, justify="left", wraplength=385)
        rotulo.pack(anchor="w")
        return rotulo

    def selecionar(self, codigo: str, _evento=None) -> None:
        self.codigo = codigo
        self.atualizar_dica()

    def ajustar_leitura_atributo(self, evento: tk.Event) -> None:
        largura = max(1, evento.width - 24)
        if largura != int(self.dica.cget("width")):
            self.dica.configure(width=largura)

    def atualizar_dica(self) -> None:
        nome, resumo = ATRIBUTOS[self.codigo]
        p = self.jogo.personagem
        self.dica.config(text=f"{nome} ({self.codigo}) · {resumo}" if p.adulto
                         else "A ficha será revelada na vida adulta.")

    def impacto(self, codigo: str) -> str:
        p = self.jogo.personagem
        valor = p.atributos[codigo]
        esquiva = chance_esquiva(valor, bonus_equipamento(p.armadura, "Esquiva"))
        arma = dados_arma(p.arma)
        atributo_ataque = arma.atributo_ataque if arma else "FOR"
        dano_base = f"+{ESCALA_VIDA * (valor // 2)} no dano físico base"
        return {
            "FOR": dano_base if atributo_ataque == "FOR" else "Escala das armas de FOR",
            "AGI": f"{percentual(esquiva)} de esquiva",
            "VIT": f"{p.vida_maxima} PV máximos",
            "INT": f"{p.mana_maxima} Mana máxima" + (f" · {dano_base}" if atributo_ataque == "INT" else ""),
            "DES": f"{p.estamina_maxima} estamina máxima" + (f" · {dano_base}" if atributo_ataque == "DES" else ""),
            "SOR": f"{percentual(p.chance_critico)} crítico · {percentual(chance_duplicar(valor))} duplicação",
        }[codigo]

    def atualizar(self) -> None:
        p = self.jogo.personagem
        if not p.adulto:
            self.progresso.config(text="Ficha disponível ao chegar à vida adulta.")
            for codigo, botao in self.valores.items():
                botao.config(text=f"{ATRIBUTOS[codigo][0]} ({codigo}) · —", state="disabled")
            self.atualizar_dica()
            return
        atual, total = p.progresso()
        self.progresso.config(text=(
            f"Nível {p.nivel} · recorde {p.maior_nivel}\nXP no nível {atual}/{total} · XP total {p.xp}\n"
            f"Pontos disponíveis {p.pontos}\nOuro na bolsa {p.ouro} · Banco {p.banco}\nMochila: {p.capacidade} espaços"
        ))
        for codigo, botao in self.valores.items():
            botao.config(text=f"{ATRIBUTOS[codigo][0]} ({codigo}) {p.atributos[codigo]} · {self.impacto(codigo)}",
                         state="normal")
        self.equipamento.config(text=(
            f"Arma: {arma_texto(p.arma)}\nArmadura: {p.armadura or 'Nenhuma'} · {p.tipo_protecao}\n"
            f"Vida {p.vida}/{p.vida_maxima} · Estamina {p.estamina}/{p.estamina_maxima}\n"
            f"Mana {p.mana}/{p.mana_maxima} · Fúria {p.furia}/{FURIA_MAXIMA}"
        ))
        cidade = self.jogo.mundo.cidade
        contrato = "—"
        if cidade.contrato:
            estado = "Pronto para entregar" if cidade.contrato_pronto else "Em andamento"
            contrato = f"{cidade.contrato.nome} · {regiao_contrato(cidade.contrato)} · {estado}"
        self.repertorio.config(text=(
            "Habilidades e magias: " + (", ".join(sorted(p.habilidades)) or "—")
            + f"\nBênçãos: —\nContratos entregues: {len(cidade.entregues)}\nContrato atual: {contrato}"
        ))
        self.atualizar_dica()
