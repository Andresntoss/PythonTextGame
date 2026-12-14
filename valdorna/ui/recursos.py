"""Caminho dos assets no projeto e no executável."""

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"
