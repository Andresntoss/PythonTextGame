"""Situações e adversários desta região."""

from valdorna.dados.modelos_conteudo import Evento, Situacao

SITUACOES = (
    Situacao(
        "A galeria antiga",
        (
            Evento("Inscrições marcam a primeira bifurcação.",
                   ("Cristal bruto",), "INT"),
            Evento("Um túnel baixo evita os escombros.",
                   ("Cristal bruto", "Cogumelo raro"), "VIT"),
            Evento("Um arco rachado exige passo leve sobre as lajes soltas.",
                   ("Cristal bruto", "Cogumelo raro"), "AGI"),
        ),
        (
            Evento("O encaixe de uma alavanca ainda funciona.",
                   ("Cristal bruto", "Tocha"), "FOR"),
            Evento("Algo se move no teto da galeria.",
                   ("Cristal bruto",), inimigo="Morcego das pedras"),
            Evento("Uma fenda estreita guarda um veio exposto. A escuridão esconde os apoios.",
                   ("Cristal bruto",), "DES",
                   uso_tocha="Iluminar a fenda e seguir pelos apoios"),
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
            Evento("Uma grade enferrujada bloqueia o corredor principal.",
                   ("Cristal bruto",), "FOR"),
        ),
    ),
    Situacao(
        "A gruta dos ecos",
        (
            Evento("Uma gota cai em algum lugar abaixo. O eco volta por uma fenda estreita entre as pedras.",
                   ("Cristal bruto",), "INT"),
            Evento("Uma rampa úmida leva à gruta.",
                   ("Cristal bruto", "Cogumelo raro"), "AGI"),
            Evento("O ar frio carrega um som metálico vindo do fundo.",
                   ("Cristal bruto",), "SOR"),
        ),
        (
            Evento("Um cristal solto vibra na parede a cada passo. Uma fissura deixa espaço para extraí-lo.",
                   ("Cristal bruto",), "DES"),
            Evento("Uma criatura se esconde entre as estalactites.",
                   ("Cristal bruto",), inimigo="Rastejador"),
            Evento("Um estreitamento exige prender a respiração e avançar devagar.",
                   ("Cristal bruto",), "VIT"),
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
            Evento("Um desnível escorregadio obriga a saltar entre rochas molhadas.",
                   ("Cristal bruto", "Cogumelo raro"), "AGI"),
        ),
    ),
    Situacao(
        "A boca na pedra",
        (
            Evento("O corredor afunila diante de paredes talhadas a cinzel.",
                   ("Cristal bruto",), "INT"),
            Evento("Uma laje cede ligeiramente sob o peso das botas.",
                   ("Cristal bruto",), "AGI"),
            Evento("Um veio de cristal brilha em uma reentrância alta.",
                   ("Cristal bruto",), "FOR"),
        ),
        (
            Evento("Um vulto escamoso desliza por trás dos pilares.",
                   ("Cristal bruto",), inimigo="Rastejador dos ecos"),
            Evento("Um mecanismo emperrado exige ajuste delicado nos pinos.",
                   ("Cristal bruto",), "DES"),
            Evento("A poeira levantada no túnel torna cada respiro pesado.",
                   ("Cristal bruto",), "VIT"),
        ),
        (
            Evento(
                "Uma porta de pedra tem três símbolos: uma garganta, um sino e uma onda. "
                "Na parede oposta, você lê: 'Repito o que você diz, mas nunca falo primeiro.'",
                ("Cristal bruto",), "INT",
                enigma=("Voz", "Eco", "Sino"), solucao="Eco",
            ),
            Evento("Um vigia de carapaça espessa bloqueia o limiar da câmara.",
                   ("Cristal bruto",), inimigo="Besouro blindado"),
            Evento("Uma passagem lateral pede sorte para não despertar o cascalho solto.",
                   ("Cristal bruto",), "SOR"),
        ),
    ),
    Situacao(
        "A chama vigiada",
        (
            Evento("Braseiros apagados alinham-se até uma sala abobadada.",
                   ("Cristal bruto",), "INT"),
            Evento("O chão coberto de fuligem esconde degraus irregulares.",
                   ("Cristal bruto",), "DES"),
            Evento("Um bloqueio de pedras soltas impede o avanço direto.",
                   ("Cristal bruto",), "FOR"),
        ),
        (
            Evento("Uma criatura de carapaça escura emerge das cinzas.",
                   ("Cristal bruto",), inimigo="Escorpião das cinzas"),
            Evento("Fumaça densa desce por uma chaminé natural.",
                   ("Cristal bruto",), "VIT"),
            Evento("Um feixe de luz revela uma borda estreita sobre o fosso.",
                   ("Cristal bruto",), "AGI"),
        ),
        (
            Evento(
                "Três discos travam uma grade. Sobre eles há uma inscrição: "
                "'Nasço quando a luz encontra um corpo. No escuro completo, desapareço.'",
                ("Cristal bruto",), "INT",
                enigma=("Fumaça", "Reflexo", "Sombra"), solucao="Sombra",
            ),
            Evento("Um autômato enegrecido pela fuligem guarda a passagem.",
                   ("Cristal bruto",), inimigo="Autômato de fuligem"),
            Evento("Uma alavanca pesada libera o contrapeso da grade.",
                   ("Cristal bruto",), "FOR"),
        ),
    ),
    Situacao(
        "O tributo da cisterna",
        (
            Evento("O som de água corrente guia seus passos pela galeria úmida.",
                   ("Cristal bruto", "Cogumelo raro"), "SOR"),
            Evento("Degraus alagados exigem firmeza para não escorregar.",
                   ("Cristal bruto",), "AGI"),
            Evento("Canais escavados na rocha levam a um reservatório antigo.",
                   ("Cristal bruto",), "INT"),
        ),
        (
            Evento("Algo se agita sob a lâmina d'água rasa.",
                   ("Cristal bruto",), inimigo="Sanguessuga gigante"),
            Evento("Um registro hidráulico precisa ser girado com precisão.",
                   ("Cristal bruto",), "DES"),
            Evento("A água gelada cobra resistência até o outro lado.",
                   ("Cristal bruto", "Cogumelo raro"), "VIT"),
        ),
        (
            Evento(
                "Uma cisterna transborda por cima de uma porta fechada. "
                "Na moldura está gravado: 'Quanto mais de mim se tira, maior eu fico.'",
                ("Cristal bruto",), "DES",
                enigma=("Buraco", "Balde", "Poça"), solucao="Buraco",
            ),
            Evento("Um predador pálido salta da borda da cisterna.",
                   ("Cristal bruto",), inimigo="Salamandra pálida"),
            Evento("Uma comporta emperrada cede apenas à força bruta.",
                   ("Cristal bruto",), "FOR"),
        ),
    ),
    Situacao(
        "O relógio enterrado",
        (
            Evento("Engrenagens partidas se espalham pelo chão da câmara.",
                   ("Cristal bruto",), "INT"),
            Evento("Um trecho desmoronado obriga a escalar blocos inclinados.",
                   ("Cristal bruto",), "FOR"),
            Evento("Uma fenda ventilada indica uma passagem oculta.",
                   ("Cristal bruto",), "SOR"),
        ),
        (
            Evento("Um enxame de criaturas emerge de um duto quebrado.",
                   ("Cristal bruto",), inimigo="Aranha das fendas"),
            Evento("Fios metálicos tensionados cruzam o corredor.",
                   ("Cristal bruto",), "DES"),
            Evento("O ar abafado exige ritmo constante na subida.",
                   ("Cristal bruto",), "VIT"),
        ),
        (
            Evento(
                "Ao lado de uma comporta, há o desenho de um objeto estreito no meio. "
                "Abaixo dele: 'Carrego areia para medir o tempo. Quando me viro, começo de novo.'",
                ("Cristal bruto",), "INT",
                enigma=("Peneira", "Ampulheta", "Saco"), solucao="Ampulheta",
            ),
            Evento("Um colosso coberto de areia petrificada bloqueia a comporta.",
                   ("Cristal bruto",), inimigo="Colosso de areia"),
            Evento("Uma passagem estreita exige reflexos rápidos antes que a comporta feche.",
                   ("Cristal bruto",), "AGI"),
        ),
    ),
)

PERFIS = {
    'Morcego das pedras': ('Perfurante', 'Pano'),
    'Sentinela de pedra': ('Contundente', 'Placa'),
    'Rastejador': ('Perfurante', 'Pano'),
    'Guardião dos ecos': ('Contundente', 'Pano'),
    'Rastejador dos ecos': ('Perfurante', 'Pano'),
    'Besouro blindado': ('Contundente', 'Placa'),
    'Escorpião das cinzas': ('Perfurante', 'Couro'),
    'Autômato de fuligem': ('Contundente', 'Placa'),
    'Sanguessuga gigante': ('Perfurante', 'Pano'),
    'Salamandra pálida': ('Cortante', 'Couro'),
    'Aranha das fendas': ('Perfurante', 'Pano'),
    'Colosso de areia': ('Contundente', 'Placa'),
}