import pygame
import random

class TetravexGame:
    def __init__(self):
        # Initialize Pygame
        pygame.init()

        # Constants
        self.GRID_SIZE = 3  # 3x3 grid
        self.TILE_SIZE = 100
        self.MARGIN = 5
        self.WINDOW_SIZE = self.GRID_SIZE * self.TILE_SIZE + (self.GRID_SIZE + 1) * self.MARGIN
        self.WINDOW = pygame.display.set_mode((self.WINDOW_SIZE * 2, self.WINDOW_SIZE))
        pygame.display.set_caption("Tetravex")

        # Colors
        self.BG_COLOR = (30, 30, 30)
        self.GRID_COLOR = (50, 50, 50)
        self.TILE_COLOR = (200, 200, 200)
        self.HIGHLIGHT_COLOR = (255, 255, 0)

        # Number colors mapping
        self.NUMBER_COLORS = {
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
        self.FONT = pygame.font.SysFont(None, 36)

    class Tile:
        def __init__(self, numbers, game):
            self.numbers = numbers  # [top, right, bottom, left]
            self.image = pygame.Surface((game.TILE_SIZE, game.TILE_SIZE))
            self.rect = self.image.get_rect()
            self.positioned = False
            self.game = game
            self.update_image()

        def update_image(self):
            self.image.fill(self.game.TILE_COLOR)
            pygame.draw.rect(self.image, self.game.GRID_COLOR, self.image.get_rect(), 2)

            # Draw numbers with their corresponding colors
            positions = [
                (self.game.TILE_SIZE // 2, 15),                 # Top
                (self.game.TILE_SIZE - 15, self.game.TILE_SIZE // 2),     # Right
                (self.game.TILE_SIZE // 2, self.game.TILE_SIZE - 15),     # Bottom
                (15, self.game.TILE_SIZE // 2),                 # Left
            ]
            angles = [0, 270, 180, 90]  # Angles for rotation

            for i, num in enumerate(self.numbers):
                text = self.game.FONT.render(str(num), True, self.game.NUMBER_COLORS[num])
                text = pygame.transform.rotate(text, angles[i])
                text_rect = text.get_rect(center=positions[i])
                self.image.blit(text, text_rect)

    def generate_tiles(self):
        """Generate tiles ensuring matching numbers at edges when correctly placed."""
        solution = [[None for _ in range(self.GRID_SIZE)] for _ in range(self.GRID_SIZE)]
        tiles = []

        # Generate the solution grid with matching edges
        for y in range(self.GRID_SIZE):
            for x in range(self.GRID_SIZE):
                top = random.randint(1, 9) if y == 0 else solution[y - 1][x].numbers[2]
                left = random.randint(1, 9) if x == 0 else solution[y][x - 1].numbers[1]
                bottom = random.randint(1, 9)
                right = random.randint(1, 9)
                tile = self.Tile([top, right, bottom, left], self)
                solution[y][x] = tile
                tiles.append(tile)

        # Shuffle tiles for the player to arrange
        random.shuffle(tiles)
        return tiles, solution

    def draw_grid(self):
        for y in range(self.GRID_SIZE):
            for x in range(self.GRID_SIZE):
                rect = pygame.Rect(
                    x * (self.TILE_SIZE + self.MARGIN) + self.MARGIN,
                    y * (self.TILE_SIZE + self.MARGIN) + self.MARGIN,
                    self.TILE_SIZE,
                    self.TILE_SIZE,
                )
                pygame.draw.rect(self.WINDOW, self.GRID_COLOR, rect, 2)

    def check_win(self, placed_tiles, solution_positions):
        for tile, pos in placed_tiles.items():
            correct_tile = solution_positions[pos]
            if tile.numbers != correct_tile.numbers:
                return False
        return True

    def main(self):
        clock = pygame.time.Clock()
        tiles, solution = self.generate_tiles()
        selected_tile = None
        offset_x = offset_y = 0
        # Initial tile positions on the right side
        for i, tile in enumerate(tiles):
            tile.rect.topleft = (
                self.WINDOW_SIZE + self.MARGIN + (i % self.GRID_SIZE) * (self.TILE_SIZE + self.MARGIN),
                self.MARGIN + (i // self.GRID_SIZE) * (self.TILE_SIZE + self.MARGIN),
            )
        placed_tiles = {}  # {tile: (x, y)}
        solution_positions = {
            (x, y): solution[y][x] for y in range(self.GRID_SIZE) for x in range(self.GRID_SIZE)
        }
        running = True
        while running:
            self.WINDOW.fill(self.BG_COLOR)
            self.draw_grid()
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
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
                        for y in range(self.GRID_SIZE):
                            for x in range(self.GRID_SIZE):
                                grid_x = x * (self.TILE_SIZE + self.MARGIN) + self.MARGIN
                                grid_y = y * (self.TILE_SIZE + self.MARGIN) + self.MARGIN
                                grid_rect = pygame.Rect(
                                    grid_x, grid_y, self.TILE_SIZE, self.TILE_SIZE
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
                self.WINDOW.blit(tile.image, tile.rect)
            # Check for win condition
            if len(placed_tiles) == self.GRID_SIZE ** 2 and self.check_win(
                placed_tiles, solution_positions
            ):
                win_text = self.FONT.render("You Win!", True, self.HIGHLIGHT_COLOR)
                self.WINDOW.blit(
                    win_text, (self.WINDOW_SIZE // 2 - win_text.get_width() // 2, 10)
                )
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    game = TetravexGame()
    game.main()