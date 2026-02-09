# Python Games

Coleção de jogos em Python com interface gráfica usando `pygame`.

## Jogos Disponíveis

### Race (Highway Rush)
Jogo de corrida 2D com progressão de dificuldade e ranking local.
- Desvie dos carros inimigos para pontuar.
- Sistema de vida com dano contínuo por contato.
- Caixas de cura aparecem ocasionalmente na pista.
- A velocidade e o ritmo de spawn aumentam com o nível.
- Ao zerar a vida, você pode salvar seu nome no ranking.
- Ranking persistido em `highscores.txt`.

### Tetravex Pro
Quebra-cabeça de encaixe numérico com múltiplas dificuldades.
- Dificuldades: Fácil (3x3), Médio (4x4), Difícil (5x5).
- Arraste peças com o mouse para montar o tabuleiro.
- Mostra tempo, movimentos e progresso de conexões corretas.
- Ranking por dificuldade em `tetravex_ranking.json`.

### Snake: Caçada de Insetos
Versão moderna de Snake com HUD, partículas e recorde local.
- Movimento por setas ou WASD.
- Pausa, reinício rápido e tela de game over.
- Recorde persistido em `snake_highscore.txt`.

### Campo Minado
Implementação clássica de Minesweeper.
- Grade 16x16 com 40 minas.
- Primeiro clique protegido (sem mina na área inicial).
- Contador de minas restantes e cronômetro.

## Screenshots

### Race (Highway Rush)
![Race](screenshots/race.png)

### Tetravex Pro
![Tetravex](screenshots/tetravex.png)

### Snake: Caçada de Insetos
![Snake](screenshots/snake.png)

### Campo Minado
![Campo Minado](screenshots/minesweeper.png)

## Requisitos

- Python 3.8+
- pip

Dependências (em `requirements.txt`):
- `pygame>=2.5.0`
- `pygame_gui>=0.6.0`

## Instalação

### Windows (PowerShell / CMD)
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Windows (Git Bash / MSYS)
```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

### Linux / macOS
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Como Executar

Com o ambiente virtual ativo:

```bash
python main.py
```

No menu principal, use **↑ / ↓** para escolher o jogo e **Enter** para iniciar.

## Controles

### Menu Principal
- **↑ / ↓**: navegar entre os jogos
- **Enter**: iniciar jogo selecionado
- **Esc**: sair

### Race
- **← / → / ↑ / ↓** (ou **WASD**): mover carro
- **Colete caixas vermelhas com cruz branca**: recuperar vida
- **P**: pausar/retomar
- **Esc**: voltar ao menu
- **Tela de game over**: digitar nome, **Enter** confirma

### Tetravex Pro
- **Mouse (arrastar e soltar)**: mover peças
- **1 / 2 / 3**: escolher dificuldade no menu
- **R**: reiniciar partida
- **N**: voltar ao menu de dificuldade
- **Esc**: sair

### Snake
- **Enter / Espaço**: iniciar (na tela inicial)
- **Setas ou WASD**: mover
- **P**: pausar/retomar
- **R**: reiniciar
- **Esc**: voltar ao menu

### Campo Minado
- **Clique esquerdo**: revelar célula
- **Clique direito**: marcar/desmarcar bandeira
- **R**: reiniciar partida
- **Esc**: voltar ao menu

## Estrutura do Projeto

```text
PythonGames/
├── assets/
│   └── race/
│       ├── enemy_car.png
│       └── player_car.png
├── main.py            # Launcher/menu principal
├── race.py            # Jogo de corrida
├── tetravex.py        # Jogo Tetravex
├── snake.py           # Jogo Snake
├── campo_minado.py    # Jogo Campo Minado
├── requirements.txt   # Dependências
└── README.md
```

Arquivos de dados gerados durante execução:
- `highscores.txt`
- `tetravex_ranking.json`
- `snake_highscore.txt`

## Desenvolvimento

Para adicionar um novo jogo ao launcher:

1. Crie uma classe de jogo em um arquivo separado.
2. Implemente o método `main()` na classe.
3. Adicione o jogo na lista `games` em `main.py`.

## Licença

Projeto open source para uso educacional.
