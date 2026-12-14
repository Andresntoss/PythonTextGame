"""Reproduz ambientes e efeitos sem exigir áudio para abrir o jogo."""

from random import Random
from time import monotonic

from valdorna.ui.recursos import ASSETS

SONS = ASSETS / "sons"
EFEITOS_CORVO_CONTRATOS = {
    "corvo_carta": "corvo_carta",
    "corvo_vitoria": "corvo_vitoria",
    "corvo_derrota": "corvo_derrota",
    "contrato_inicio": "contrato_inicio",
    "contrato_entrega": "contrato_entrega",
}

EFEITOS = {
    "venda": "Ding",
    "craft": "Craft_saw_and_hammer",
    "cura": "Drink_tap",
    "ataque": "Stab",
    "save": "Make_a_note",
    # Sons trocados de propósito: o impacto metálico destaca o crítico,
    # enquanto o baque abafado sinaliza a defesa. Os nomes dos .ogg foram mantidos.
    "critico": "defesa",
    "defesa": "critico",
    **{nome: nome for nome in ("dado", "esquiva", "furia", "contrato", "expedicao")},
}
APRESENTACOES = (
    "Guitarist_1", "Guitarist_2", "Rocker_melody_1", "Rocker_melody_2",
    "Drummer_1", "Drummer_2",
)


class Audio:
    """Gerencia canais independentes para ambiente, bardo e efeitos."""

    def __init__(self) -> None:
        self.mudo = False
        self.musica_muda = False
        self.volume = 100
        self.volume_musica = 100
        self.disponivel = False
        self.local = ""
        self.trilha = ""
        self.prazo_saida: float | None = None
        self.efeitos = {}
        self.sorteio = Random()
        try:
            from pygame import error, mixer
        except ImportError:
            return
        try:
            mixer.init()
            mixer.set_reserved(2)
            self.ambiente = mixer.Channel(0)
            self.bardo = mixer.Channel(1)
            self.faixa_taverna = self.carregar(mixer, "Restaurant_background")
            self.repertorio = [self.carregar(mixer, faixa) for faixa in APRESENTACOES]
            faixas = EFEITOS | EFEITOS_CORVO_CONTRATOS
            self.efeitos = {
                evento: self.carregar(mixer, faixa) for evento, faixa in faixas.items()
            }
            self.mixer = mixer
            self.disponivel = True
            self.ajustar_volume(self.volume)
        except (OSError, error):
            mixer.quit()

    def ajustar_volume(self, percentual: int) -> None:
        """Escala a mixagem de todos os canais pelo volume geral."""
        self.volume = max(0, min(100, percentual))
        if not self.disponivel:
            return
        for efeito in self.efeitos.values():
            efeito.set_volume(self._intensidade(0.24))
        self.bardo.set_volume(self._intensidade(0.42))
        self._ajustar_ambiente()
        self._aplicar_volume_musica()

    def ajustar_volume_musica(self, percentual: int) -> None:
        """Ajusta somente a trilha, dentro do volume geral."""
        self.volume_musica = max(0, min(100, percentual))
        if self.disponivel:
            self._aplicar_volume_musica()

    def _aplicar_volume_musica(self) -> None:
        self.mixer.music.set_volume(self._intensidade(0.23) * self.volume_musica / 100)

    def _intensidade(self, base: float) -> float:
        return base * self.volume / 100

    def _ajustar_ambiente(self) -> None:
        base = 0.10 if self.bardo.get_busy() else 0.22
        self.ambiente.set_volume(self._intensidade(base))

    @staticmethod
    def carregar(mixer, faixa: str):
        return mixer.Sound(str(SONS / f"{faixa}.ogg"))

    def mudar_local(self, local: str) -> None:
        if not self.disponivel or self.local == local:
            return
        self.local = local
        if local == "Taverna" and not self.mudo:
            self.prazo_saida = None
            self.ambiente.stop()
            self.ambiente.set_volume(self._intensidade(0.22))
            self.ambiente.play(self.faixa_taverna, loops=-1, fade_ms=500)
        else:
            self.ambiente.fadeout(500)
            self.bardo.fadeout(350)
            self.prazo_saida = monotonic() + 0.5

    def mudar_trilha(self, faixa: str) -> None:
        if not self.disponivel or not faixa or self.trilha == faixa:
            return
        self.trilha = faixa
        if self.musica_muda:
            self.mixer.music.stop()
            return
        caminho = SONS / f"{faixa}.ogg"
        if not caminho.is_file():
            self.mixer.music.stop()
            return
        self.mixer.music.load(str(caminho))
        self._aplicar_volume_musica()
        self.mixer.music.play(-1, fade_ms=500)

    def tocar(self, evento: str) -> None:
        if not self.disponivel or self.mudo:
            return
        if evento == "bardo" and self.local == "Taverna":
            self.ambiente.set_volume(self._intensidade(0.10))
            self.bardo.set_volume(self._intensidade(0.42))
            self.bardo.play(self.sorteio.choice(self.repertorio))
        elif evento in self.efeitos:
            self.efeitos[evento].play()

    def atualizar(self) -> None:
        if not self.disponivel:
            return
        if self.prazo_saida is not None and monotonic() >= self.prazo_saida:
            self.ambiente.stop()
            self.bardo.stop()
            self.prazo_saida = None
        if self.local == "Taverna" and not self.bardo.get_busy():
            self.ambiente.set_volume(self._intensidade(0.22))

    def alternar_mudo(self) -> None:
        if not self.disponivel:
            return
        self.mudo = not self.mudo
        if self.mudo:
            self.mixer.stop()
        else:
            local = self.local
            self.local = ""
            self.mudar_local(local)

    def alternar_musica(self) -> None:
        if not self.disponivel:
            return
        self.musica_muda = not self.musica_muda
        if self.musica_muda:
            self.mixer.music.stop()
        else:
            faixa, self.trilha = self.trilha, ""
            self.mudar_trilha(faixa)

    def fechar(self) -> None:
        if self.disponivel:
            self.mixer.quit()
