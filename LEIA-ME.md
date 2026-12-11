# RPG de texto — Versão 4

Extraia o ZIP em uma pasta nova e abra-a no VS Code. No Windows, use Python
3.10 ou superior com Tkinter. No terminal:

```powershell
python -m pip install -r requirements.txt
python RPG.py
```

O jogo também abre sem Pygame, com áudio desativado. Os áudios em `sons/`
acompanham o código. O Esconderijo permite escolher a trilha que toca enquanto você navega.
Duas faixas são desbloqueadas na entrega dos contratos. Use os botões
separados para silenciar música ou áudio de ambiente e efeitos.

## Campanha e saves

Os dois slots continuam manuais. O diretório de saves é
`%USERPROFILE%\.rpg-de-texto` no Windows e `~/.rpg-de-texto` em outros
sistemas. Um slot da v2 pode ser carregado nesta versão. Ao salvá-lo aqui,
o slot passa ao formato novo. Se você usa as duas versões, copie o save
antigo para outro lugar antes de sobrescrevê-lo.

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
combate. O descanso restaura 20% da Mana máxima e a meditação restaura
tudo em troca de uma Seda lunar.

No Santuário, cada guardião do Torneio da Centelha cobra duas Sedas lunares.
A vitória ensina Centelha (8 de Mana), Véu (7, reduz 25% do dano por três
rodadas, incluindo a conjuração) ou Veneno (6, causa 15 + INT de dano no
início de cada uma das próximas três rodadas).

Provações mostram o requisito e a chance antes da rolagem de d20. A janela
Características exibe os efeitos dos seis atributos, equipamentos e contratos.
O Esconderijo guarda a lista de Conquistas.

## Organização

- `capitulo_1.py`: cenas da campanha e progressão narrativa.
- `conteudo.py`, `regiao_*.py`, `origens.py`: expedições, contratos e estrofes.
- `balanceamento.py`, `combate.py`, `magias.py`: regras de jogo.
- `RPG.py`, `ficha_visual.py`, `audio.py`: interface, ficha e som.
- `salvamento.py`: slots JSON e migração.

Para verificar as regras sem abrir a janela, rode:

```powershell
python -m unittest -v teste_jogo
```


## Executável no Windows

```powershell
python -m pip install -r requirements.txt pyinstaller
.\Gerar-executavel.ps1
```

Por padrão, o script gera build e dist na pasta irmã RPG-v4-executavel.
Para distribuir, compacte a pasta dist/RPGDeTexto inteira.
