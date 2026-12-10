# RPG de texto — Lv 1–10

Extraia todos os arquivos para a mesma pasta e abra-a no VS Code. Use Python
3.10 ou superior com Tkinter. No terminal, execute:

```powershell
python -m pip install -r requirements.txt
python janela.py
```

A dependência é opcional para jogar. Sem Pygame ou com o dispositivo de áudio
indisponível, a janela e o jogo funcionam normalmente. O botão de áudio permite
silenciar os sons. Os efeitos e as faixas do bardo foram convertidos dos WAVs
para OGG. As duas músicas de guitarra e bateria foram mixadas em pares.

## Sessões e navegação

O menu inicial oferece Novo jogo e dois slots manuais. Depois do prólogo,
salve em um local seguro pelo botão Salvar jogo. Os slots ficam em
`%USERPROFILE%\.rpg-de-texto` no Windows, ou `~/.rpg-de-texto` em outros
sistemas. Ao carregar, você volta ao menu do local salvo. O histórico visível
recomeça, mas os recursos, equipamentos, calendário e contratos são mantidos.

Ao usar o quarto descanso, o mês vira e as ofertas rotineiras da Guilda
mudam. Reponha os mantimentos no Esconderijo por 15 de ouro. O bardo toca
uma vez a cada semana por 1 ouro. Expedições livres concedem XP e itens.
O ouro vem de vendas e contratos.

## Organização

| Arquivos | Responsabilidade |
|---|---|
| `janela.py`, `audio.py` | Interface Tkinter e reprodução de som. |
| `salvamento.py`, `calendario.py` | Slots manuais e tempo do jogo. |
| `jogo.py`, `prologo.py`, `origens.py` | Ações, transições e fuga inicial. |
| `personagem.py`, `combate.py`, `inimigos.py` | Ficha e regras de combate. |
| `mundo.py`, `cidade.py`, `guilda.py` | Navegação, comércio e ofertas mensais. |
| `expedicao.py`, `regiao_*.py`, `conteudo.py` | Fluxo e conteúdo de exploração. |
| `itens.py`, `balanceamento.py` | Catálogo, pilhas e fórmulas. |

Rode `python -m unittest -v teste_jogo` para verificar regras e saves sem abrir
a interface.
