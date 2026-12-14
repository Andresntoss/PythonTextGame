# Valdorna — Versão 6

Extraia o ZIP em uma pasta nova e abra-a no VS Code. No Windows, use Python
3.10 ou superior com Tkinter. No terminal:

```powershell
python -m pip install -r requirements.txt
python RPG.py
```

O jogo também abre sem Pygame, com áudio desativado. Os áudios em `assets/sons/`
acompanham o código. O Esconderijo permite escolher a trilha que toca enquanto você navega.
Duas faixas são desbloqueadas na entrega dos contratos. Use os botões
separados para silenciar música ou áudio de ambiente e efeitos.

## Caravana Mercante

Na semana 4, procure a Caravana Mercante no menu de Valdorna. São cinco ofertas
mensais, com uma unidade por vaga e estoque persistente no save. Cada vaga
tem 50% de chance de oferecer mercadoria incomum com desconto,
20% de oferecer material raro e 30% de oferecer equipamento modificado.
As duas últimas categorias custam três vezes o valor base.

Armas podem receber crítico, dano físico, XP de combate em expedições ou mana máxima.
Armaduras podem receber esquiva, Vida, Mana ou Estamina máximas.
As peças têm um modificador, com intensidade fraca, média ou forte.
Equipar uma armadura aumenta o limite do recurso sem recuperar o valor atual.

## Campanha e saves

Os quatro slots são manuais e usam o formato v3. A V6 grava em
`%USERPROFILE%\.valdorna-v6` no Windows e `~/.valdorna-v6` em outros sistemas.
Os saves da V5 ficam na pasta da versão anterior. Inicie uma campanha nova na V6.

A Guilda oferece os marcos de história nos níveis recordes 10, 20 e 30.
Concluir o primeiro libera expedições Lv 11–30, com cinco etapas.
Expedições Lv 1–10 continuam com três etapas. As demais faixas aparecem
desativadas. Fugir ou morrer numa missão de história permite tentar novamente.
As provas finais devem ser apresentadas à Guilda.

## Mana e combate

Os ataques rolam d20 automaticamente. O adversário anuncia a próxima ação
antes de você escolher a sua. No 1 natural o atacante aplica 75% do dano
e cai. No 20 natural ou crítico de Sorte, aplica 150% do dano calculado
para o golpe, com a proteção e as vantagens do equipamento.

Bandagem cura 45 PV e a Poção de cura cura 65 PV. Elas compartilham três
usos por incursão. A Poção de mana custa 21 de ouro, restaura até 10 de Mana
e tem seu próprio limite de três usos. Consumíveis não gastam a ação no
combate. O descanso restaura até 5 de Mana e a meditação restaura
tudo em troca de uma Seda lunar.

No Santuário, cada guardião do Torneio da Centelha cobra duas Sedas lunares
ou um Fragmento arcano.
A vitória ensina Centelha (8 de Mana), Véu (7, reduz 25% do dano por três
rodadas, incluindo a conjuração) ou Veneno (6 de Mana). Em cada uma das
três rodadas seguintes, o Veneno causa 7 de dano mais 2% da vida máxima
do alvo, com mais 0,2% da vida máxima por ponto de INT. A fração de PV
é arredondada para baixo.

Provações mostram o requisito e a chance antes da rolagem de d20. A janela
Características exibe os efeitos dos seis atributos, equipamentos e contratos.
O Esconderijo guarda a lista de Conquistas.

## Provações e refino

Em expedições, você pode tentar uma provação com um ponto abaixo do atributo
de referência. Nesse caso, a chance é de 35% na comum e 15% na difícil ou
final. O desvio mostra uma perda garantida de 4% a 9% dos PV máximos, sorteada uma vez
por etapa. Falhar na provação custa 11% dos PV máximos. Alguns obstáculos permitem gastar uma Tocha para passar sem
rolagem. Tochas e Bandagens podem aparecer como saque provisório.

No Armeiro, equipe a arma que deseja refinar. Cada tentativa consome cinco
unidades de materiais comuns sorteadas com repetição. O pedido só muda depois
da tentativa. Uma falha reduz o refino da peça em um nível. O refino vale até
+10 e acrescenta dois pontos de dano físico por nível antes dos modificadores.

## Organização

- `RPG.py` abre o jogo. Também é possível usar `python -m valdorna`.
- `valdorna/regras/balanceamento.py` reúne os ajustes globais de combate, economia e progressão.
- `valdorna/dados/itens.py` define as peças. As Adagas duplas escalam com DES,
  e o Cajado Arcano escala com INT, aumenta a mana máxima e concede escudo de combate.
- `valdorna/dados/missoes/` tem uma história por arquivo numerado. O catálogo
  explica como registrar outra missão, e o executor é compartilhado.
- `valdorna/nucleo/` reúne combate, personagem, inventário, refino e Caravana.
- `valdorna/cenas/` coordena os fluxos de campanha, menus, viagens e expedições.
- `valdorna/persistencia/` grava e valida os saves. `valdorna/ui/` contém a interface.

## Testes

Na raiz do projeto, execute:

```powershell
python -m unittest discover
```

## Executável no Windows

```powershell
python -m pip install -r requirements.txt pyinstaller
.\Gerar-executavel.ps1
```

Por padrão, o script gera build e dist na pasta irmã Valdorna-V6-executavel.
Para distribuir, compacte a pasta dist/RPGDeTexto inteira.
