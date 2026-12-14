"""Preferências locais da interface, compartilhadas por todos os slots."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

FONTE_MINIMA = 8
FONTE_MAXIMA = 28


def limitar_fonte(tamanho: int) -> int:
    return max(FONTE_MINIMA, min(FONTE_MAXIMA, tamanho))


@dataclass(frozen=True)
class Configuracoes:
    tamanho_fonte: int
    volume: int = 100
    volume_musica: int = 100
    mudo: bool = False
    musica_muda: bool = False

    @classmethod
    def carregar(cls, caminho: Path, fonte_padrao: int) -> "Configuracoes":
        padrao = cls(limitar_fonte(fonte_padrao))
        try:
            dados = json.loads(caminho.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            return padrao
        if not isinstance(dados, dict):
            return padrao

        def inteiro(chave: str, inicial: int, minimo: int, maximo: int) -> int:
            valor = dados.get(chave)
            return max(minimo, min(maximo, valor)) if type(valor) is int else inicial

        return cls(
            tamanho_fonte=inteiro("tamanho_fonte", padrao.tamanho_fonte, FONTE_MINIMA, FONTE_MAXIMA),
            volume=inteiro("volume", padrao.volume, 0, 100),
            volume_musica=inteiro("volume_musica", padrao.volume_musica, 0, 100),
            mudo=dados.get("mudo") is True,
            musica_muda=dados.get("musica_muda") is True,
        )

    def salvar(self, caminho: Path) -> None:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        temporario = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=caminho.parent, delete=False
            ) as arquivo:
                temporario = Path(arquivo.name)
                json.dump(asdict(self), arquivo, indent=2)
            temporario.replace(caminho)
        finally:
            if temporario is not None:
                temporario.unlink(missing_ok=True)
