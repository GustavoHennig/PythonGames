import pygame
import random

# Initialize Pygame
pygame.init()

# Constants
GRID_SIZE = 3  # 3x3 grid
TILE_SIZE = 100
MARGIN = 5
WINDOW_SIZE = GRID_SIZE * TILE_SIZE + (GRID_SIZE + 1) * MARGIN
WINDOW = pygame.display.set_mode((WINDOW_SIZE * 2, WINDOW_SIZE))
pygame.display.set_caption("Tetravex")

# Colors
BG_COLOR = (30, 30, 30)
GRID_COLOR = (50, 50, 50)
TILE_COLOR = (200, 200, 200)
HIGHLIGHT_COLOR = (255, 255, 0)

# Number colors mapping
NUMBER_COLORS = {
    1: (255, 0, 0),       # Red
    2: (0, 255, 0),       # Green
    3: (0, 0, 255),       # Blue
    4: (255, 255, 0),     # Yellow
    5: (255, 165, 0),     # Orange
    6: (128, 0, 128),     # Purple
    7: (0, 255, 255),     # Cyan
    8: (255, 192, 203),   # Pink
    9: (255, 255, 255),   # White
}

# Fonts
FONT = pygame.font.SysFont(None, 36)


class Tile:
    def __init__(self, numbers):
        self.numbers = numbers  # [top, right, bottom, left]
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.rect = self.image.get_rect()
        self.positioned = False
        self.update_image()

    def update_image(self):
        self.image.fill(TILE_COLOR)
        pygame.draw.rect(self.image, GRID_COLOR, self.image.get_rect(), 2)

        # Draw numbers with their corresponding colors
        positions = [
            (TILE_SIZE // 2, 15),                 # Top
            (TILE_SIZE - 15, TILE_SIZE // 2),     # Right
            (TILE_SIZE // 2, TILE_SIZE - 15),     # Bottom
            (15, TILE_SIZE // 2),                 # Left
        ]
        angles = [0, 270, 180, 90]  # Angles for rotation

        for i, num in enumerate(self.numbers):
            text = FONT.render(str(num), True, NUMBER_COLORS[num])
            text = pygame.transform.rotate(text, angles[i])
            text_rect = text.get_rect(center=positions[i])
            self.image.blit(text, text_rect)


def generate_tiles(grid_size):
    """Generate tiles ensuring matching numbers at edges when correctly placed."""
    solution = [[None for _ in range(grid_size)] for _ in range(grid_size)]
    tiles = []

    # Generate the solution grid with matching edges
    for y in range(grid_size):
        for x in range(grid_size):
            top = random.randint(1, 9) if y == 0 else solution[y - 1][x].numbers[2]
            left = random.randint(1, 9) if x == 0 else solution[y][x - 1].numbers[1]
            bottom = random.randint(1, 9)
            right = random.randint(1, 9)
            tile = Tile([top, right, bottom, left])
            solution[y][x] = tile
            tiles.append(tile)

    # Shuffle tiles for the player to arrange
    random.shuffle(tiles)
    return tiles, solution


def draw_grid():
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            rect = pygame.Rect(
                x * (TILE_SIZE + MARGIN) + MARGIN,
                y * (TILE_SIZE + MARGIN) + MARGIN,
                TILE_SIZE,
                TILE_SIZE,
            )
            pygame.draw.rect(WINDOW, GRID_COLOR, rect, 2)


def check_win(placed_tiles, solution_positions):
    for tile, pos in placed_tiles.items():
        correct_tile = solution_positions[pos]
        if tile.numbers != correct_tile.numbers:
            return False
    return True


def main():
    clock = pygame.time.Clock()
    tiles, solution = generate_tiles(GRID_SIZE)
    selected_tile = None
    offset_x = offset_y = 0

    # Initial tile positions on the right side
    for i, tile in enumerate(tiles):
        tile.rect.topleft = (
            WINDOW_SIZE + MARGIN + (i % GRID_SIZE) * (TILE_SIZE + MARGIN),
            MARGIN + (i // GRID_SIZE) * (TILE_SIZE + MARGIN),
        )

    placed_tiles = {}  # {tile: (x, y)}
    solution_positions = {
        (x, y): solution[y][x] for y in range(GRID_SIZE) for x in range(GRID_SIZE)
    }

    running = True
    while running:
        WINDOW.fill(BG_COLOR)
        draw_grid()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    for tile in tiles:
                        if tile.rect.collidepoint(event.pos):
                            selected_tile = tile
                            offset_x = tile.rect.x - event.pos[0]
                            offset_y = tile.rect.y - event.pos[1]
                            break

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and selected_tile:
                    # Snap to grid if close enough
                    for y in range(GRID_SIZE):
                        for x in range(GRID_SIZE):
                            grid_x = x * (TILE_SIZE + MARGIN) + MARGIN
                            grid_y = y * (TILE_SIZE + MARGIN) + MARGIN
                            grid_rect = pygame.Rect(
                                grid_x, grid_y, TILE_SIZE, TILE_SIZE
                            )
                            if grid_rect.collidepoint(selected_tile.rect.center):
                                selected_tile.rect.topleft = (grid_x, grid_y)
                                placed_tiles[selected_tile] = (x, y)
                                selected_tile.positioned = True
                                break
                        else:
                            continue
                        break
                    else:
                        # Return to original position if not placed on grid
                        selected_tile.positioned = False
                    selected_tile = None

            elif event.type == pygame.MOUSEMOTION:
                if selected_tile:
                    selected_tile.rect.x = event.pos[0] + offset_x
                    selected_tile.rect.y = event.pos[1] + offset_y

        # Draw tiles
        for tile in tiles:
            WINDOW.blit(tile.image, tile.rect)

        # Check for win condition
        if len(placed_tiles) == GRID_SIZE ** 2 and check_win(
            placed_tiles, solution_positions
        ):
            win_text = FONT.render("You Win!", True, HIGHLIGHT_COLOR)
            WINDOW.blit(
                win_text, (WINDOW_SIZE // 2 - win_text.get_width() // 2, 10)
            )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
