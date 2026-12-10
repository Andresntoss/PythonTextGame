# RPG de texto — Capítulo 1

Extraia o ZIP em uma pasta nova e abra-a no VS Code. No Windows, use Python
3.10 ou superior com Tkinter. No terminal:

```powershell
python -m pip install -r requirements.txt
python janela.py
```

O jogo também abre sem Pygame, com áudio desativado. Os áudios em `sons/`
acompanham o código. O Esconderijo permite ouvir as faixas da campanha, e
duas delas são desbloqueadas na entrega dos respectivos contratos.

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

Mana máxima é 5 + INT. Centelha custa 8 de Mana. Poção de mana custa 21
de ouro, recupera metade da capacidade e pode ser usada até três vezes
por expedição. Beber em combate usa a ação do jogador. Cada descanso dá
20% da capacidade de mana, e meditar no Santuário consome uma Seda lunar
para preencher a barra.

Provações mostram o requisito e a chance antes da rolagem de d20. A janela
Características exibe os efeitos dos seis atributos, equipamentos e contratos.
O Esconderijo guarda a lista de Conquistas.

## Organização

- `capitulo_1.py`: cenas da campanha e progressão narrativa.
- `conteudo.py`, `regiao_*.py`, `origens.py`: expedições, contratos e estrofes.
- `balanceamento.py`, `combate.py`, `magias.py`: regras de jogo.
- `janela.py`, `ficha_visual.py`, `audio.py`: interface, ficha e som.
- `salvamento.py`: slots JSON e migração.

Para verificar as regras sem abrir a janela, rode:

```powershell
python -m unittest -v teste_jogo
```
