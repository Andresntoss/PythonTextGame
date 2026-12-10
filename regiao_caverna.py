"""Situações e adversários desta região."""

from modelos_conteudo import Evento, Situacao

SITUACOES = (
    Situacao(
        "A galeria antiga",
        (
            Evento("Inscrições marcam a primeira bifurcação.",
                   ("Cristal bruto",), "INT"),
            Evento("Um túnel baixo evita os escombros.",
                   ("Cristal bruto",), "VIT"),
        ),
        (
            Evento("O encaixe de uma alavanca ainda funciona.",
                   ("Cristal bruto",), "FOR"),
            Evento("Algo se move no teto da galeria.",
                   ("Cristal bruto",), inimigo="Morcego das pedras"),
        ),
        (
            Evento(
                "A fechadura tem três discos. Na parede: "
                "‘O fogo se apaga, o rio corre, mas eu permaneço.’",
                ("Cristal bruto",), "INT",
                enigma=("Chama", "Água", "Pedra"), solucao="Pedra",
            ),
            Evento("O chão vibra. Uma sentinela de pedra desprende os pés do pedestal e se põe entre você e a saída.",
                   ("Cristal bruto",), inimigo="Sentinela de pedra"),
        ),
    ),
    Situacao(
        "A gruta dos ecos",
        (
            Evento("Uma gota cai em algum lugar abaixo. O eco volta por uma fenda estreita entre as pedras.", ("Cristal bruto",), "INT"),
            Evento("Uma rampa úmida leva à gruta.", ("Cristal bruto",), "AGI"),
        ),
        (
            Evento("Um cristal solto vibra na parede a cada passo. Uma fissura deixa espaço para extraí-lo.",
                   ("Cristal bruto",), "DES"),
            Evento("Uma criatura se esconde entre as estalactites.",
                   ("Cristal bruto",), inimigo="Rastejador"),
        ),
        (
            Evento(
                "Três passagens devolvem o mesmo som. Um marco diz: "
                "‘Siga o que cai sem se quebrar.’ "
                "Você vê uma pedra, uma brasa e uma gota caindo.",
                ("Cristal bruto",), "INT",
                enigma=("Pedra", "Brasa", "Gota"), solucao="Gota",
            ),
            Evento("Um guardião toma forma no fundo da gruta.",
                   ("Cristal bruto",), inimigo="Guardião dos ecos"),
        ),
    ),
)

PERFIS = {'Morcego das pedras': ('Perfurante', 'Pano'),
 'Sentinela de pedra': ('Contundente', 'Placa'),
 'Rastejador': ('Perfurante', 'Pano'),
 'Guardião dos ecos': ('Contundente', 'Pano'),
 'Rastejador dos ecos': ('Perfurante', 'Pano')}
