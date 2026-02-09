import json
import random
from datetime import datetime
from pathlib import Path

import pygame


class TetravexGame:
    DIFFICULTIES = {
        "facil": {"label": "Fácil", "size": 3, "number_range": 6, "hotkey": pygame.K_1},
        "medio": {"label": "Médio", "size": 4, "number_range": 8, "hotkey": pygame.K_2},
        "dificil": {"label": "Difícil", "size": 5, "number_range": 10, "hotkey": pygame.K_3},
    }

    COLOR_PALETTE = [
        (231, 76, 60),
        (46, 204, 113),
        (52, 152, 219),
        (241, 196, 15),
        (230, 126, 34),
        (155, 89, 182),
        (26, 188, 156),
        (236, 240, 241),
        (149, 165, 166),
        (241, 90, 160),
    ]

    class Tile:
        def __init__(self, numbers, index, game):
            self.numbers = numbers  # [topo, direita, baixo, esquerda]
            self.index = index
            self.game = game
            self.image = pygame.Surface((game.tile_size, game.tile_size), pygame.SRCALPHA)
            self.rect = self.image.get_rect()
            self.board_pos = None
            self.tray_slot = (0, 0)

        def draw(self, selected=False):
            border_color = self.game.accent_color if selected else self.game.slot_border
            body_color = self.game.tile_color_selected if selected else self.game.tile_color

            self.image.fill((0, 0, 0, 0))
            pygame.draw.rect(
                self.image,
                body_color,
                (0, 0, self.game.tile_size, self.game.tile_size),
                border_radius=12,
            )
            pygame.draw.rect(
                self.image,
                border_color,
                (0, 0, self.game.tile_size, self.game.tile_size),
                width=3,
                border_radius=12,
            )

            positions = [
                (self.game.tile_size // 2, 16),
                (self.game.tile_size - 16, self.game.tile_size // 2),
                (self.game.tile_size // 2, self.game.tile_size - 16),
                (16, self.game.tile_size // 2),
            ]
            for idx, number in enumerate(self.numbers):
                color = self.game.color_for_number(number)
                pygame.draw.circle(self.image, color, positions[idx], 14)
                label = self.game.number_font.render(str(number), True, self.game.bg_color)
                label_rect = label.get_rect(center=positions[idx])
                self.image.blit(label, label_rect)

            center = self.game.small_font.render(f"#{self.index + 1}", True, self.game.text_dim)
            center_rect = center.get_rect(
                center=(self.game.tile_size // 2, self.game.tile_size // 2)
            )
            self.image.blit(center, center_rect)

    def __init__(self):
        pygame.init()

        self.tile_size = 82
        self.grid_margin = 6
        self.header_height = 108
        self.footer_height = 108
        self.panel_padding = 20
        self.board_gap = 20
        self.max_grid_size = max(cfg["size"] for cfg in self.DIFFICULTIES.values())

        board_px = self.board_size_px(self.max_grid_size)
        self.left_board_rect = pygame.Rect(
            self.panel_padding,
            self.header_height,
            board_px,
            board_px,
        )
        self.right_board_rect = pygame.Rect(
            self.left_board_rect.right + self.board_gap,
            self.header_height,
            board_px,
            board_px,
        )
        self.window_width = self.right_board_rect.right + self.panel_padding
        self.window_height = (
            self.header_height + board_px + self.footer_height + self.panel_padding
        )

        self.window = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Tetravex Pro")
        self.clock = pygame.time.Clock()

        self.bg_color = (22, 26, 34)
        self.header_color = (30, 39, 50)
        self.panel_color = (36, 45, 58)
        self.slot_color = (31, 38, 50)
        self.slot_border = (90, 106, 127)
        self.tile_color = (225, 230, 240)
        self.tile_color_selected = (255, 247, 210)
        self.text_color = (235, 239, 245)
        self.text_dim = (170, 178, 194)
        self.success_color = (46, 204, 113)
        self.accent_color = (52, 152, 219)
        self.alert_color = (241, 196, 15)

        self.title_font = pygame.font.SysFont("segoeui", 44, bold=True)
        self.header_font = pygame.font.SysFont("segoeui", 24, bold=True)
        self.body_font = pygame.font.SysFont("segoeui", 20)
        self.small_font = pygame.font.SysFont("segoeui", 16)
        self.number_font = pygame.font.SysFont("segoeui", 16, bold=True)

        self.ranking_file = Path(__file__).with_name("tetravex_ranking.json")
        self.rankings = self.load_rankings()

        self.state = "menu"
        self.running = True
        self.menu_buttons = []

        self.active_difficulty_key = None
        self.grid_size = 3
        self.number_range = 6
        self.board_slots = {}
        self.tiles = []
        self.selected_tile = None
        self.drag_offset = (0, 0)
        self.drag_origin = None
        self.moves = 0
        self.start_ticks = 0
        self.end_ticks = None
        self.victory_registered = False

    def board_size_px(self, grid_size):
        return grid_size * self.tile_size + (grid_size + 1) * self.grid_margin

    def color_for_number(self, number):
        return self.COLOR_PALETTE[(number - 1) % len(self.COLOR_PALETTE)]

    def load_rankings(self):
        if not self.ranking_file.exists():
            return {}
        try:
            with self.ranking_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def save_rankings(self):
        try:
            with self.ranking_file.open("w", encoding="utf-8") as f:
                json.dump(self.rankings, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def start_level(self, difficulty_key):
        config = self.DIFFICULTIES[difficulty_key]
        self.active_difficulty_key = difficulty_key
        self.grid_size = config["size"]
        self.number_range = config["number_range"]
        self.board_slots = {}
        self.selected_tile = None
        self.drag_origin = None
        self.moves = 0
        self.start_ticks = pygame.time.get_ticks()
        self.end_ticks = None
        self.victory_registered = False

        self.tiles = self.generate_tiles()
        self.place_tiles_in_tray()
        self.state = "playing"

    def generate_tiles(self):
        solution = [[None for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        tiles = []
        index = 0

        for y in range(self.grid_size):
            for x in range(self.grid_size):
                top = (
                    random.randint(1, self.number_range)
                    if y == 0
                    else solution[y - 1][x][2]
                )
                left = (
                    random.randint(1, self.number_range)
                    if x == 0
                    else solution[y][x - 1][1]
                )
                right = random.randint(1, self.number_range)
                bottom = random.randint(1, self.number_range)
                numbers = [top, right, bottom, left]
                solution[y][x] = numbers
                tiles.append(self.Tile(numbers, index, self))
                index += 1

        random.shuffle(tiles)
        return tiles

    def cell_topleft(self, area_rect, cell):
        x, y = cell
        return (
            area_rect.x + self.grid_margin + x * (self.tile_size + self.grid_margin),
            area_rect.y + self.grid_margin + y * (self.tile_size + self.grid_margin),
        )

    def point_to_cell(self, area_rect, pos):
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                rect = pygame.Rect(
                    area_rect.x + self.grid_margin + x * (self.tile_size + self.grid_margin),
                    area_rect.y + self.grid_margin + y * (self.tile_size + self.grid_margin),
                    self.tile_size,
                    self.tile_size,
                )
                if rect.collidepoint(pos):
                    return (x, y)
        return None

    def place_tiles_in_tray(self):
        for i, tile in enumerate(self.tiles):
            x = i % self.grid_size
            y = i // self.grid_size
            tile.tray_slot = (x, y)
            tile.board_pos = None
            tile.rect.topleft = self.cell_topleft(self.right_board_rect, tile.tray_slot)

    def move_tile_to_tray(self, tile):
        tile.board_pos = None
        tile.rect.topleft = self.cell_topleft(self.right_board_rect, tile.tray_slot)

    def move_tile_to_board(self, tile, cell):
        tile.board_pos = cell
        tile.rect.topleft = self.cell_topleft(self.left_board_rect, cell)
        self.board_slots[cell] = tile

    def try_drop_selected_tile(self, mouse_pos):
        target_cell = self.point_to_cell(self.left_board_rect, mouse_pos)
        if target_cell is None:
            self.return_selected_to_origin()
            return

        occupant = self.board_slots.get(target_cell)
        if occupant is not None and occupant != self.selected_tile:
            if self.drag_origin is not None and self.drag_origin not in self.board_slots:
                self.move_tile_to_board(occupant, self.drag_origin)
            else:
                self.move_tile_to_tray(occupant)
            self.board_slots.pop(target_cell, None)

        self.move_tile_to_board(self.selected_tile, target_cell)
        self.moves += 1

    def return_selected_to_origin(self):
        if self.selected_tile is None:
            return

        if self.drag_origin is not None:
            self.move_tile_to_board(self.selected_tile, self.drag_origin)
        else:
            self.move_tile_to_tray(self.selected_tile)

    def elapsed_seconds(self):
        if self.start_ticks == 0:
            return 0
        reference = self.end_ticks if self.end_ticks is not None else pygame.time.get_ticks()
        return max(0, (reference - self.start_ticks) // 1000)

    @staticmethod
    def format_time(total_seconds):
        minutes, seconds = divmod(total_seconds, 60)
        hours, minutes = divmod(minutes, 60)
        if hours > 0:
            return f"{hours:02}:{minutes:02}:{seconds:02}"
        return f"{minutes:02}:{seconds:02}"

    def current_difficulty_label(self):
        if self.active_difficulty_key is None:
            return "-"
        return self.DIFFICULTIES[self.active_difficulty_key]["label"]

    def evaluate_connections(self):
        matched = 0
        total = (self.grid_size - 1) * self.grid_size * 2
        if total == 0:
            return 0, 0

        for y in range(self.grid_size):
            for x in range(self.grid_size):
                tile = self.board_slots.get((x, y))
                if tile is None:
                    continue
                if x + 1 < self.grid_size:
                    right_tile = self.board_slots.get((x + 1, y))
                    if right_tile is not None and tile.numbers[1] == right_tile.numbers[3]:
                        matched += 1
                if y + 1 < self.grid_size:
                    bottom_tile = self.board_slots.get((x, y + 1))
                    if bottom_tile is not None and tile.numbers[2] == bottom_tile.numbers[0]:
                        matched += 1
        return matched, total

    def check_win(self):
        if len(self.board_slots) != self.grid_size**2:
            return False
        matched, total = self.evaluate_connections()
        return matched == total

    def register_victory(self):
        if self.victory_registered or self.active_difficulty_key is None:
            return

        difficulty_label = self.current_difficulty_label()
        entry = {
            "time": self.elapsed_seconds(),
            "moves": self.moves,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

        self.rankings.setdefault(difficulty_label, []).append(entry)
        self.rankings[difficulty_label].sort(key=lambda item: (item["time"], item["moves"]))
        self.rankings[difficulty_label] = self.rankings[difficulty_label][:10]
        self.save_rankings()
        self.victory_registered = True

    def get_best_result(self):
        difficulty_label = self.current_difficulty_label()
        entries = self.rankings.get(difficulty_label, [])
        return entries[0] if entries else None

    def handle_menu_event(self, event):
        if event.type == pygame.KEYDOWN:
            for key, config in self.DIFFICULTIES.items():
                if event.key == config["hotkey"]:
                    self.start_level(key)
                    return
            if event.key == pygame.K_ESCAPE:
                self.running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button_rect, key in self.menu_buttons:
                if button_rect.collidepoint(event.pos):
                    self.start_level(key)
                    return

    def handle_game_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_n:
                self.state = "menu"
                self.selected_tile = None
            elif event.key == pygame.K_r and self.active_difficulty_key:
                self.start_level(self.active_difficulty_key)

        if self.state != "playing":
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for tile in reversed(self.tiles):
                if tile.rect.collidepoint(event.pos):
                    self.selected_tile = tile
                    self.drag_offset = (
                        tile.rect.x - event.pos[0],
                        tile.rect.y - event.pos[1],
                    )
                    self.drag_origin = tile.board_pos
                    if tile.board_pos is not None:
                        self.board_slots.pop(tile.board_pos, None)
                        tile.board_pos = None
                    self.tiles.remove(tile)
                    self.tiles.append(tile)
                    break

        elif event.type == pygame.MOUSEMOTION and self.selected_tile is not None:
            self.selected_tile.rect.x = event.pos[0] + self.drag_offset[0]
            self.selected_tile.rect.y = event.pos[1] + self.drag_offset[1]

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.selected_tile:
            self.try_drop_selected_tile(event.pos)
            self.selected_tile = None
            self.drag_origin = None

            if self.check_win():
                self.state = "won"
                self.end_ticks = pygame.time.get_ticks()
                self.register_victory()

    def draw_background(self):
        self.window.fill(self.bg_color)
        pygame.draw.rect(
            self.window,
            (28, 35, 47),
            (0, 0, self.window_width, self.header_height),
        )
        pygame.draw.rect(
            self.window,
            (26, 32, 43),
            (
                0,
                self.window_height - self.footer_height - self.panel_padding,
                self.window_width,
                self.footer_height + self.panel_padding,
            ),
        )

    def draw_header(self):
        pygame.draw.rect(
            self.window,
            self.header_color,
            (0, 0, self.window_width, self.header_height),
        )
        pygame.draw.line(
            self.window,
            self.accent_color,
            (0, self.header_height - 2),
            (self.window_width, self.header_height - 2),
            2,
        )

        title = self.header_font.render("Tetravex Pro", True, self.text_color)
        self.window.blit(title, (self.panel_padding, 14))

        status = f"Dificuldade: {self.current_difficulty_label()}"
        status_text = self.body_font.render(status, True, self.text_dim)
        self.window.blit(status_text, (self.panel_padding, 50))

        elapsed_text = self.body_font.render(
            f"Tempo: {self.format_time(self.elapsed_seconds())}", True, self.text_color
        )
        moves_text = self.body_font.render(f"Movimentos: {self.moves}", True, self.text_color)
        self.window.blit(elapsed_text, (320, 50))
        self.window.blit(moves_text, (540, 50))

        matched, total = self.evaluate_connections()
        progress_color = self.success_color if matched == total and total > 0 else self.alert_color
        progress = self.body_font.render(f"Encaixes: {matched}/{total}", True, progress_color)
        self.window.blit(progress, (740, 50))

        best = self.get_best_result()
        if best is None:
            best_text = "Melhor tempo: --"
        else:
            best_text = f"Melhor: {self.format_time(best['time'])} ({best['moves']} mov.)"
        best_label = self.small_font.render(best_text, True, self.text_dim)
        self.window.blit(best_label, (self.panel_padding, 80))

        controls = self.small_font.render(
            "Controles: arraste com mouse | R reinicia | N volta ao menu | ESC sai",
            True,
            self.text_dim,
        )
        self.window.blit(controls, (320, 80))

    def draw_board_panel(self, rect, title):
        pygame.draw.rect(self.window, self.panel_color, rect, border_radius=12)
        pygame.draw.rect(self.window, self.slot_border, rect, width=2, border_radius=12)
        label = self.body_font.render(title, True, self.text_color)
        self.window.blit(label, (rect.x + 12, rect.y - 30))

        for y in range(self.grid_size):
            for x in range(self.grid_size):
                slot_rect = pygame.Rect(
                    rect.x + self.grid_margin + x * (self.tile_size + self.grid_margin),
                    rect.y + self.grid_margin + y * (self.tile_size + self.grid_margin),
                    self.tile_size,
                    self.tile_size,
                )
                pygame.draw.rect(self.window, self.slot_color, slot_rect, border_radius=10)
                pygame.draw.rect(self.window, self.slot_border, slot_rect, width=1, border_radius=10)

    def draw_tiles(self):
        for tile in self.tiles:
            tile.draw(selected=(tile is self.selected_tile))
            self.window.blit(tile.image, tile.rect)

    def draw_footer_ranking(self):
        footer_rect = pygame.Rect(
            self.panel_padding,
            self.window_height - self.footer_height,
            self.window_width - self.panel_padding * 2,
            self.footer_height - 16,
        )
        pygame.draw.rect(self.window, self.panel_color, footer_rect, border_radius=12)
        pygame.draw.rect(self.window, self.slot_border, footer_rect, width=2, border_radius=12)

        difficulty_label = self.current_difficulty_label()
        title = self.body_font.render(f"Ranking - {difficulty_label}", True, self.text_color)
        self.window.blit(title, (footer_rect.x + 14, footer_rect.y + 10))

        entries = self.rankings.get(difficulty_label, [])
        if not entries:
            empty = self.small_font.render("Sem resultados ainda nesta dificuldade.", True, self.text_dim)
            self.window.blit(empty, (footer_rect.x + 14, footer_rect.y + 42))
            return

        x = footer_rect.x + 14
        y = footer_rect.y + 42
        for i, entry in enumerate(entries[:5], start=1):
            text = (
                f"{i}. {self.format_time(entry['time'])} | "
                f"{entry['moves']} mov. | {entry['date']}"
            )
            line = self.small_font.render(text, True, self.text_dim)
            self.window.blit(line, (x, y))
            y += 16

    def draw_victory_banner(self):
        banner = pygame.Rect(
            self.panel_padding + 200,
            self.header_height + 12,
            self.window_width - (self.panel_padding + 200) * 2,
            54,
        )
        pygame.draw.rect(self.window, self.success_color, banner, border_radius=12)
        message = (
            f"Parabéns! Puzzle concluído em {self.format_time(self.elapsed_seconds())} "
            f"com {self.moves} movimentos."
        )
        text = self.small_font.render(message, True, self.bg_color)
        text_rect = text.get_rect(center=banner.center)
        self.window.blit(text, text_rect)

    def draw_menu(self):
        self.draw_background()

        title = self.title_font.render("TETRAVEX PRO", True, self.text_color)
        subtitle = self.body_font.render(
            "Escolha um nível para começar.", True, self.text_dim
        )
        self.window.blit(
            title,
            (self.window_width // 2 - title.get_width() // 2, 90),
        )
        self.window.blit(
            subtitle,
            (self.window_width // 2 - subtitle.get_width() // 2, 150),
        )

        self.menu_buttons = []
        button_w = 300
        button_h = 72
        start_y = 230
        gap = 20
        ordered_keys = ["facil", "medio", "dificil"]

        for idx, key in enumerate(ordered_keys):
            cfg = self.DIFFICULTIES[key]
            rect = pygame.Rect(
                self.window_width // 2 - button_w // 2,
                start_y + idx * (button_h + gap),
                button_w,
                button_h,
            )
            self.menu_buttons.append((rect, key))

            mouse_over = rect.collidepoint(pygame.mouse.get_pos())
            color = (56, 70, 90) if mouse_over else self.panel_color
            border = self.accent_color if mouse_over else self.slot_border
            pygame.draw.rect(self.window, color, rect, border_radius=12)
            pygame.draw.rect(self.window, border, rect, width=2, border_radius=12)

            text = (
                f"{cfg['label']} ({cfg['size']}x{cfg['size']})  "
                f"[{pygame.key.name(cfg['hotkey'])}]"
            )
            info = self.body_font.render(text, True, self.text_color)
            self.window.blit(
                info,
                (rect.centerx - info.get_width() // 2, rect.centery - info.get_height() // 2),
            )

        hint = self.small_font.render(
            "ESC para sair.", True, self.text_dim
        )
        self.window.blit(hint, (self.window_width // 2 - hint.get_width() // 2, 490))

    def draw_game(self):
        self.draw_background()
        self.draw_header()
        self.draw_board_panel(self.left_board_rect, "Tabuleiro")
        self.draw_board_panel(self.right_board_rect, "Peças")
        self.draw_tiles()
        self.draw_footer_ranking()

        if self.state == "won":
            self.draw_victory_banner()

    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        else:
            self.draw_game()
        pygame.display.flip()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break

                if self.state == "menu":
                    self.handle_menu_event(event)
                else:
                    self.handle_game_event(event)

            self.draw()
            self.clock.tick(60)

    def main(self):
        """Compatibilidade com launcher que chama game.main()."""
        self.run()


if __name__ == "__main__":
    game = TetravexGame()
    game.run()
    pygame.quit()
