import pygame
import sys
from tetravex import TetravexGame
from race import RaceGame
from snake import SnakeGame
from campo_minado import CampoMinadoGame

# Define screen size and colors
screen_width, screen_height = 800, 600

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
HIGHLIGHT_COLOR = (100, 100, 255)

# Define font
font = None

# Define games list
games = [
    {"name": "Race", "module": RaceGame},
    {"name": "Tetravex", "module": TetravexGame},
    {"name": "Snake", "module": SnakeGame},
    {"name": "Campo Minado", "module": CampoMinadoGame}
]


def init_display():
    """Initialize or reinitialize the display with correct dimensions."""
    global font, screen
    pygame.display.quit()
    pygame.display.init()
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Game Selector")
    if font is None:
        font = pygame.font.SysFont(None, 55)


def draw_menu(screen, selected_index):
    """Draw the game menu to the given screen."""
    screen.fill(WHITE)

    for index, game in enumerate(games):
        if index == selected_index:
            text = font.render(game["name"], True, HIGHLIGHT_COLOR)
        else:
            text = font.render(game["name"], True, BLACK)

        screen.blit(text, (screen_width // 2 -
                    text.get_width() // 2, 200 + index * 70))


def main():
    # Initialize Pygame once
    pygame.init()
    init_display()

    selected_index = 0
    clock = pygame.time.Clock()

    running = True
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(games)
                elif event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(games)
                elif event.key == pygame.K_RETURN:

                    selected_game = games[selected_index]

                    print(f"Starting {games[selected_index]}...")

                    # Launch the game
                    game = selected_game["module"]()
                    game.main()

                    # Reinitialize display after game exits
                    init_display()

        # Draw menu
        draw_menu(screen, selected_index)

        # Update display
        pygame.display.update()

        # Frame rate limit
        clock.tick(30)


if __name__ == "__main__":
    main()
