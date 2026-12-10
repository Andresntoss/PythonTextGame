"""Situações e adversários desta região."""

from modelos_conteudo import Evento, Situacao

SITUACOES = (
    Situacao(
        "O posto de pedra",
        (
            Evento("A trilha antiga atravessa uma encosta solta.",
                   ("Minério",), "AGI"),
            Evento("Uma ponte perdeu parte do piso.", ("Fibra",), "DES"),
        ),
        (
            Evento("O pátio está vazio, mas sulcos recentes na poeira denunciam uma patrulha.", ("Minério",), "INT"),
            Evento("Um carneiro defende o posto.", ("Pelagem",),
                   inimigo="Carneiro selvagem"),
            Evento("Um guarda de placas patrulha a muralha do posto.",
                   ("Minério",), inimigo="Guarda da muralha"),
        ),
        (
            Evento("Um contrapeso emperrado tranca o portão.", ("Minério",), "FOR"),
            Evento("Um saqueador espera no portão.", ("Minério",),
                   inimigo="Saqueador da serra"),
        ),
    ),
    Situacao(
        "O desfiladeiro",
        (
            Evento("A neblina cobre o desfiladeiro. O vento devolve o som de seus passos por dois caminhos.", ("Minério",), "SOR"),
            Evento("Marcas na pedra indicam um atalho.", ("Minério",), "INT"),
        ),
        (
            Evento("Uma jazida aflora perto do precipício.", ("Minério",), "DES"),
            Evento("Uma fera vigia uma passagem estreita.",
                   ("Pelagem",), inimigo="Lince da serra"),
        ),
        (
            Evento("A última subida atravessa pedras instáveis.", ("Minério",), "VIT"),
            Evento("O guardião do cume fecha a passagem. O vento faz ranger as placas de sua couraça.", ("Minério",),
                   inimigo="Guardião do cume"),
        ),
    ),
)

PERFIS = {'Carneiro selvagem': ('Contundente', 'Couro'),
 'Guarda da muralha': ('Perfurante', 'Placa'),
 'Saqueador da serra': ('Cortante', 'Placa'),
 'Lince da serra': ('Cortante', 'Couro'),
 'Guardião do cume': ('Contundente', 'Placa')}
