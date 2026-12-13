"""Estalo, o jogo de dados conhecido no Mercado como Dado Torto."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from valdorna.jogo import Jogo

LIMITE_ESTALO = 41
VALOR_APOSTA = 5
PREMIO_ESTALO = 2 * VALOR_APOSTA
VITORIAS_ANTES_TRAPACA = 3

REGRAS_ESTALO = (
    "O mercador afasta a balança e põe um dado de vinte faces no balcão.\n\n"
    "«Cinco moedas pra entrar. Você começa do zero e vai somando o que sair no dado. "
    "Depois de cada lance, escolhe se rola de novo ou se para. "
    "O melhor total é quarenta e um. Passou disso, a aposta é minha.»\n\n"
    "«Quando você parar, é a minha vez. Eu rolo até alcançar sua conta ou passar dela. "
    "Empatou, a banca leva. Se eu passar de quarenta e um, você leva dez moedas, "
    "contando as cinco que botou.»\n\n"
    "Um freguês no banco ao lado ergue os olhos. «Ganhei três seguidas ontem.»\n"
    "O mercador guarda o dado na palma da mão. «Pois é. Da quarta você nunca fala.»\n"
    "O freguês vira a caneca. «Por isso que a gente chama de Dado Torto.»"
)


class Estalo:
    """Controla uma aposta por vez e guarda a sequência de vitórias."""

    def __init__(self, jogo: "Jogo") -> None:
        self.jogo = jogo
        self.sequencia = 0
        self.ativo = False
        self.vez_da_banca = False
        self.visivel = False
        self.total = 0
        self.total_banca = 0
        self.ultimo_dado: int | None = None
        self.lado = ""

    def abrir(self) -> None:
        if self.ativo:
            return
        self.visivel = True
        self.ultimo_dado = None
        self.jogo.narrar("Estalo · Dado Torto", "local")
        self.jogo.narrar(REGRAS_ESTALO)
        self.menu_aposta()

    def menu_aposta(self) -> None:
        tem_ouro = self.jogo.personagem.ouro >= VALOR_APOSTA
        self.jogo.menu(
            (f"Apostar {VALOR_APOSTA} moedas", self.apostar, tem_ouro,
             "" if tem_ouro else "Ouro insuficiente"),
            ("Voltar ao Mercado", self.voltar),
        )

    def apostar(self) -> None:
        personagem = self.jogo.personagem
        if self.ativo or personagem.ouro < VALOR_APOSTA:
            return
        personagem.ouro -= VALOR_APOSTA
        self.ativo = True
        self.total = self.total_banca = 0
        self.ultimo_dado = None
        self.jogo.narrar(f"Você põe {VALOR_APOSTA} moedas no balcão. O dado é seu.", "local")
        self.menu_rodada()

    def menu_rodada(self) -> None:
        self.jogo.menu(
            ("Rolar d20", self.rolar, True, f"Seu total: {self.total}/{LIMITE_ESTALO}"),
            ("Parar", self.parar, self.total > 0),
        )

    def registrar_dado(self, lado: str, valor: int, total: int) -> None:
        self.lado, self.ultimo_dado = lado, valor
        self.jogo.narrar(f"{lado} · d20: {valor} · Total {total}/{LIMITE_ESTALO}.")

    @property
    def jogador_pode_rolar(self) -> bool:
        return self.ativo and not self.vez_da_banca

    def rolar(self) -> None:
        if not self.jogador_pode_rolar:
            return
        dado = self.jogo.sorteio.randint(1, 20)
        self.total += dado
        self.jogo.som("dado")
        self.registrar_dado("Você", dado, self.total)
        if self.total > LIMITE_ESTALO:
            self.concluir(False, "Você passou de 41.")
        else:
            self.menu_rodada()

    def parar(self) -> None:
        if not self.jogador_pode_rolar or not self.total:
            return
        self.vez_da_banca = True
        self.jogo.narrar(f"Você para com {self.total}. A banca toma o dado.", "local")
        if self.sequencia >= VITORIAS_ANTES_TRAPACA:
            self.jogo.narrar("O mercador baixa a mão atrás do balcão por um instante.", "aviso")
        self.jogo.menu()

    def rolar_banca(self) -> None:
        if not self.vez_da_banca:
            return
        dado = self.jogo.sorteio.randint(1, 20)
        if self.sequencia >= VITORIAS_ANTES_TRAPACA:
            dado = min(dado, LIMITE_ESTALO - self.total_banca)
        self.total_banca += dado
        self.jogo.som("dado")
        self.registrar_dado("Banca", dado, self.total_banca)
        if self.total_banca < self.total:
            return
        if self.total_banca > LIMITE_ESTALO:
            self.concluir(True, "A banca passou de 41.")
        elif self.total_banca == self.total:
            self.concluir(False, "Empate.")
        else:
            self.concluir(False, "A banca superou seu total.")

    def concluir(self, vitoria: bool, motivo: str) -> None:
        self.ativo = False
        self.vez_da_banca = False
        if vitoria:
            self.sequencia += 1
            self.jogo.personagem.ouro += PREMIO_ESTALO
            self.jogo.narrar(f"{motivo} Você recebe {PREMIO_ESTALO} moedas.", "ganho")
        else:
            self.sequencia = 0
            self.jogo.narrar(f"{motivo} A banca fica com a aposta.", "dano")
        self.menu_aposta()

    def voltar(self) -> None:
        if not self.ativo:
            self.visivel = False
            self.jogo.mundo.cidade.mercado()
