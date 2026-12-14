"""Registro explícito de histórias disponíveis na Guilda."""

from .m01_farol_apagado import FAROL_APAGADO
from .m02_cripta_esquecida import CRIPTA_ANTIGA
from .m03_caravana_sob_a_nevoa import MARES_DE_NEVOA
from .m04_catacumbas_do_eco import CATACUMBAS_DO_ECO

# Para adicionar uma história, crie m05_nome.py, importe sua missão aqui e
# acrescente-a ao catálogo. Mantenha o ID explícito ao alterar o título.
# Confira as referências das cenas com: python -m unittest tests.test_catalogo
MISSOES_ESPECIAIS = (
    FAROL_APAGADO,
    CRIPTA_ANTIGA,
    MARES_DE_NEVOA,
    CATACUMBAS_DO_ECO,
)
