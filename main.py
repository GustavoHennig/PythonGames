import pygame
import sys
from tetravex import TetravexGame
from race import RaceGame
from snake import SnakeGame, SnakeGameV2

# Initialize Pygame
pygame.init()

# Define screen size and colors
screen_width, screen_height = 800, 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Game Selector")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
HIGHLIGHT_COLOR = (100, 100, 255)

# Define font
font = pygame.font.SysFont(None, 55)

# Define games list
# Define games list and corresponding module names
games = [
    {"name": "Race", "module": RaceGame},
    {"name": "Tetravex", "module": TetravexGame},
    {"name": "Snake", "module": SnakeGame},
    {"name": "Snake V2", "module": SnakeGameV2}
]

# Function to display game menu


def draw_menu(selected_index):
    screen.fill(WHITE)

    for index, game in enumerate(games):
        if index == selected_index:
            text = font.render(game["name"], True, HIGHLIGHT_COLOR)
        else:
            text = font.render(game["name"], True, BLACK)

        screen.blit(text, (screen_width // 2 -
                    text.get_width() // 2, 200 + index * 70))

# Main function


def main():
    selected_index = 0
    clock = pygame.time.Clock()

    while True:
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

                    game = selected_game["module"]()
                    game.main()

        # Draw menu
        draw_menu(selected_index)

        # Update display
        pygame.display.update()

        # Frame rate limit
        clock.tick(30)


if __name__ == "__main__":
    main()
