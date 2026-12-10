"""Situações e adversários desta região."""

from modelos_conteudo import Evento, Situacao

SITUACOES = (
    Situacao(
        "A cheia do riacho",
        (
            Evento("O riacho engoliu a trilha. Um tronco escuro, ainda coberto de musgo, faz as vezes de ponte.", ("Erva rara",), "AGI"),
            Evento("A margem baixa ainda oferece passagem.", ("Fibra",), "DES"),
        ),
        (
            Evento("Uma bolsa ficou presa nas raízes.", ("Erva rara",), "DES"),
            Evento("Uma corda aparece enrolada num galho.",
                   ("Erva rara",), item="Corda"),
        ),
        (
            Evento("A água fechou o caminho de volta. Um lobo encharcado guarda o único barranco seco.",
                   ("Pelagem",), inimigo="Lobo acuado"),
            Evento("A correnteza empurra um baú contra a comporta. A trilha continua atrás dela.",
                   ("Erva rara",), "FOR"),
        ),
    ),
    Situacao(
        "O acampamento abandonado",
        (
            Evento("Uma coluna de fumaça sobe atrás das árvores.",
                   ("Erva rara",), "INT"),
            Evento("Pegadas de carroça entram na mata.", ("Fibra",), "SOR"),
        ),
        (
            Evento("O diário da caravana está úmido. Na última página, alguém marcou um depósito com carvão.",
                   ("Erva rara",), "INT"),
            Evento("Um animal ronda as provisões deixadas para trás.",
                   ("Pelagem",), inimigo="Javali"),
        ),
        (
            Evento("Uma grade bloqueia a saída do depósito.",
                   ("Erva rara",), "FOR"),
            Evento("Um predador ocupa a clareira.", ("Pelagem",),
                   inimigo="Lince da clareira"),
        ),
    ),
    Situacao(
        "O rastro na mata",
        (
            Evento("Pegadas profundas cortam a trilha.", ("Erva rara",), "INT"),
            Evento("Uma árvore subida revela uma trilha lateral.",
                   ("Fibra",), "AGI"),
        ),
        (
            Evento("Um arbusto de folhas prateadas cresce na encosta.",
                   ("Erva rara",), "DES"),
            Evento("Um javali protege o caminho do vale.",
                   ("Pelagem",), inimigo="Javali do vale"),
        ),
        (
            Evento("Você precisa cruzar o território sem chamar atenção.",
                   ("Erva rara",), "AGI"),
            Evento("Uma fera vigia a saída.", ("Pelagem",),
                   inimigo="Fera da mata"),
        ),
    ),
)

PERFIS = {'Lobo acuado': ('Cortante', 'Couro'),
 'Javali': ('Perfurante', 'Couro'),
 'Lince da clareira': ('Cortante', 'Couro'),
 'Javali do vale': ('Perfurante', 'Couro'),
 'Fera da mata': ('Cortante', 'Couro')}
