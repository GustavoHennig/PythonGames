import random
import pygame


class CampoMinadoGame:
    def __init__(self):
        pygame.init()

        self.rows = 16
        self.cols = 16
        self.mine_count = 40
        self.cell_size = 32
        self.header_height = 120

        self.width = self.cols * self.cell_size
        self.height = self.header_height + self.rows * self.cell_size

        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Campo Minado")
        self.clock = pygame.time.Clock()

        self.bg_color = (30, 30, 30)
        self.header_color = (20, 20, 20)
        self.grid_border = (90, 90, 90)
        self.hidden_color = (75, 75, 75)
        self.revealed_color = (210, 210, 210)
        self.mine_color = (200, 60, 60)
        self.flag_color = (255, 215, 0)
        self.text_color = (240, 240, 240)

        self.number_colors = {
            1: (20, 70, 220),
            2: (30, 140, 30),
            3: (210, 40, 40),
            4: (80, 40, 170),
            5: (140, 20, 20),
            6: (10, 130, 130),
            7: (0, 0, 0),
            8: (90, 90, 90),
        }

        self.title_font = pygame.font.SysFont("consolas", 34, bold=True)
        self.info_font = pygame.font.SysFont("consolas", 24)
        self.cell_font = pygame.font.SysFont("consolas", 24, bold=True)

        self.board = []
        self.revealed = []
        self.flagged = []
        self.first_move = True
        self.game_over = False
        self.won = False
        self.start_ticks = None
        self.elapsed_seconds = 0
        self._reset()

    def _reset(self):
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.revealed = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flagged = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.first_move = True
        self.game_over = False
        self.won = False
        self.start_ticks = None
        self.elapsed_seconds = 0

    def _in_bounds(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols

    def _neighbors(self, row, col):
        for d_row in (-1, 0, 1):
            for d_col in (-1, 0, 1):
                if d_row == 0 and d_col == 0:
                    continue
                n_row = row + d_row
                n_col = col + d_col
                if self._in_bounds(n_row, n_col):
                    yield n_row, n_col

    def _place_mines(self, safe_row, safe_col):
        protected = {(safe_row, safe_col)}
        for n_row, n_col in self._neighbors(safe_row, safe_col):
            protected.add((n_row, n_col))

        candidates = [
            (row, col)
            for row in range(self.rows)
            for col in range(self.cols)
            if (row, col) not in protected
        ]

        mine_positions = random.sample(candidates, self.mine_count)
        for row, col in mine_positions:
            self.board[row][col] = -1

        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] == -1:
                    continue
                count = 0
                for n_row, n_col in self._neighbors(row, col):
                    if self.board[n_row][n_col] == -1:
                        count += 1
                self.board[row][col] = count

    def _reveal_mines(self):
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] == -1:
                    self.revealed[row][col] = True

    def _flood_reveal(self, start_row, start_col):
        stack = [(start_row, start_col)]
        while stack:
            row, col = stack.pop()
            if self.revealed[row][col] or self.flagged[row][col]:
                continue
            self.revealed[row][col] = True
            if self.board[row][col] != 0:
                continue
            for n_row, n_col in self._neighbors(row, col):
                if not self.revealed[n_row][n_col] and self.board[n_row][n_col] != -1:
                    stack.append((n_row, n_col))

    def _check_win(self):
        revealed_safe = 0
        total_safe = self.rows * self.cols - self.mine_count
        for row in range(self.rows):
            for col in range(self.cols):
                if self.revealed[row][col] and self.board[row][col] != -1:
                    revealed_safe += 1
        if revealed_safe == total_safe:
            self.won = True
            self.game_over = True
            return True
        return False

    def _reveal(self, row, col):
        if self.game_over or self.flagged[row][col] or self.revealed[row][col]:
            return

        if self.first_move:
            self._place_mines(row, col)
            self.first_move = False
            self.start_ticks = pygame.time.get_ticks()

        if self.board[row][col] == -1:
            self.revealed[row][col] = True
            self.game_over = True
            self._reveal_mines()
            return

        self._flood_reveal(row, col)
        self._check_win()

    def _toggle_flag(self, row, col):
        if self.game_over or self.revealed[row][col]:
            return
        self.flagged[row][col] = not self.flagged[row][col]

    def _draw_header(self):
        header_rect = pygame.Rect(0, 0, self.width, self.header_height)
        pygame.draw.rect(self.screen, self.header_color, header_rect)

        title = self.title_font.render("Campo Minado", True, self.text_color)
        self.screen.blit(title, (16, 10))

        flags_used = sum(sum(1 for value in line if value) for line in self.flagged)
        mines_left = self.mine_count - flags_used

        if self.start_ticks is not None and not self.game_over:
            self.elapsed_seconds = (pygame.time.get_ticks() - self.start_ticks) // 1000

        if self.won:
            status = "Voce venceu! R reinicia | ESC volta"
        elif self.game_over:
            status = "Voce perdeu! R reinicia | ESC volta"
        else:
            status = "Clique esquerdo revela | direito marca"

        info_text = f"Minas restantes: {mines_left:02d}    Tempo: {self.elapsed_seconds:03d}s"
        info_surface = self.info_font.render(info_text, True, self.text_color)
        status_surface = self.info_font.render(status, True, self.text_color)

        self.screen.blit(info_surface, (16, 52))
        self.screen.blit(status_surface, (16, 84))

    def _draw_cell(self, row, col):
        x = col * self.cell_size
        y = self.header_height + row * self.cell_size
        rect = pygame.Rect(x, y, self.cell_size, self.cell_size)

        is_mine = self.board[row][col] == -1
        revealed = self.revealed[row][col]

        if revealed:
            cell_color = self.mine_color if is_mine else self.revealed_color
            pygame.draw.rect(self.screen, cell_color, rect)
            if is_mine:
                pygame.draw.circle(self.screen, (20, 20, 20), rect.center, self.cell_size // 4)
            else:
                value = self.board[row][col]
                if value > 0:
                    color = self.number_colors.get(value, (0, 0, 0))
                    number_text = self.cell_font.render(str(value), True, color)
                    number_rect = number_text.get_rect(center=rect.center)
                    self.screen.blit(number_text, number_rect)
        else:
            pygame.draw.rect(self.screen, self.hidden_color, rect)
            if self.flagged[row][col]:
                pole_start = (x + self.cell_size // 3, y + self.cell_size // 5)
                pole_end = (x + self.cell_size // 3, y + self.cell_size - self.cell_size // 5)
                pygame.draw.line(self.screen, (20, 20, 20), pole_start, pole_end, 3)
                flag_points = [
                    (x + self.cell_size // 3, y + self.cell_size // 5),
                    (x + self.cell_size - self.cell_size // 5, y + self.cell_size // 3),
                    (x + self.cell_size // 3, y + self.cell_size // 2),
                ]
                pygame.draw.polygon(self.screen, self.flag_color, flag_points)

        pygame.draw.rect(self.screen, self.grid_border, rect, 1)

    def _draw(self):
        self.screen.fill(self.bg_color)
        self._draw_header()
        for row in range(self.rows):
            for col in range(self.cols):
                self._draw_cell(row, col)
        pygame.display.flip()

    def main(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_r:
                        self._reset()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = event.pos
                    if mouse_y < self.header_height:
                        continue

                    col = mouse_x // self.cell_size
                    row = (mouse_y - self.header_height) // self.cell_size
                    if not self._in_bounds(row, col):
                        continue

                    if event.button == 1:
                        self._reveal(row, col)
                    elif event.button == 3:
                        self._toggle_flag(row, col)

            self._draw()
            self.clock.tick(60)


if __name__ == "__main__":
    game = CampoMinadoGame()
    game.main()
