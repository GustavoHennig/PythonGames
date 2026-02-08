# Python Games

Uma coleção de jogos clássicos desenvolvidos em Python usando Pygame.

## Jogos Disponíveis

### Race
Um jogo de corrida 2D onde você deve desviar de outros carros enquanto coleta pontos.
- Use as setas **Esquerda** e **Direita** para mover o carro
- Desvie dos carros inimigos
- Quanto mais tempo jogar, maior a pontuação
- Salva os melhores high scores

### Tetravex
Um quebra-cabeça de lógica onde você deve organizar peças em uma grade 3x3.
- Os números nas bordas das peças devem corresponder
- Arraste e solte as peças com o mouse
- Ganhe quando todas as peças estiverem nas posições corretas

## Instalação

### Pré-requisitos
- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Configuração do Ambiente Virtual

#### Windows (Git Bash / MSYS)
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
source venv/Scripts/activate

# Instalar dependências
pip install -r requirements.txt
```

#### Windows (PowerShell / CMD)
```powershell
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
.\venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

#### Linux / macOS
```bash
# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente virtual
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

## Como Jogar

Após ativar o ambiente virtual, execute:

```bash
python main.py
```

Use as setas **Cima** e **Baixo** para selecionar um jogo e pressione **Enter** para começar.

## Controles

### Menu Principal
- **↑ / ↓**: Navegar entre os jogos
- **Enter**: Selecionar jogo
- **ESC**: Sair

### Race
- **← / →**: Mover o carro
- **ESC**: Sair do jogo

### Tetravex
- **Mouse**: Arrastar e soltar peças
- **X**: Fechar janela

## Estrutura do Projeto

```
PythonGames/
├── main.py          # Menu principal e seletor de jogos
├── race.py          # Jogo de corrida
├── tetravex.py      # Jogo Tetravex
├── requirements.txt # Dependências do projeto
├── README.md        # Este arquivo
└── .gitignore       # Arquivos ignorados pelo git
```

## Desenvolvimento

Este projeto usa Pygame para renderização gráfica e tratamento de eventos.

Para adicionar um novo jogo:

1. Crie uma classe para o jogo em um arquivo separado
2. Implemente o método `main()` que inicia o jogo
3. Adicione o jogo à lista em `main.py`

## Licença

Este projeto é open source e está disponível para uso educacional.

## Créditos

Desenvolvido como projeto de aprendizado em Python e desenvolvimento de jogos.