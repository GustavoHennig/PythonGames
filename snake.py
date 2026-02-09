import math
import random
from pathlib import Path

import pygame


class SnakeGame:
    """Snake com HUD profissional, tempo, recorde e visual aprimorado."""

    def __init__(self):
        pygame.init()

        self.screen_width = 960
        self.screen_height = 730
        self.header_height = 104

        self.cell_size = 24
        self.cols = 36
        self.rows = 24

        self.play_rect = pygame.Rect(
            48,
            self.header_height + 22,
            self.cols * self.cell_size,
            self.rows * self.cell_size,
        )

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Snake - Caçada de Insetos")
        self.clock = pygame.time.Clock()

        self.title_font = self._load_font(40, bold=True)
        self.hud_label_font = self._load_font(18, bold=True)
        self.hud_value_font = self._load_font(30, bold=True)
        self.body_font = self._load_font(24)
        self.small_font = self._load_font(19)

        self.base_speed = 8.0
        self.speed_step = 0.8
        self.max_speed = 20.0
        self.max_buffered_turns = 8

        self.running = True
        self.state = "start"
        self.game_over_reason = ""

        self.high_score_path = Path(__file__).with_name("snake_highscore.txt")
        self.high_score = self._load_high_score()

        self.background_surface = self._build_background_surface()
        self.playfield_surface = self._build_playfield_surface()

        self.reset_game()

    def _load_font(self, size, bold=False):
        """Prefere fontes sem serifa e cai para fallback seguro."""
        candidates = ("segoeui", "arial", "dejavusans", "liberationsans", "freesans")
        for name in candidates:
            font_path = pygame.font.match_font(name, bold=bold)
            if font_path:
                return pygame.font.Font(font_path, size)
        return pygame.font.Font(None, size)

    def _build_background_surface(self):
        surface = pygame.Surface((self.screen_width, self.screen_height))
        top = (13, 20, 36)
        bottom = (5, 9, 20)

        for y in range(self.screen_height):
            t = y / max(1, self.screen_height - 1)
            color = (
                int(top[0] + (bottom[0] - top[0]) * t),
                int(top[1] + (bottom[1] - top[1]) * t),
                int(top[2] + (bottom[2] - top[2]) * t),
            )
            pygame.draw.line(surface, color, (0, y), (self.screen_width, y))

        for i in range(18):
            radius = 30 + i * 12
            alpha = max(0, 52 - i * 3)
            ring = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(ring, (60, 105, 165, alpha), (radius, radius), radius, width=2)
            surface.blit(ring, (self.screen_width - 230 - radius, 40 - radius))

        return surface

    def _build_playfield_surface(self):
        surface = pygame.Surface(self.play_rect.size)
        top = (19, 32, 30)
        bottom = (12, 20, 19)

        for y in range(self.play_rect.height):
            t = y / max(1, self.play_rect.height - 1)
            color = (
                int(top[0] + (bottom[0] - top[0]) * t),
                int(top[1] + (bottom[1] - top[1]) * t),
                int(top[2] + (bottom[2] - top[2]) * t),
            )
            pygame.draw.line(surface, color, (0, y), (self.play_rect.width, y))

        grid_color = (255, 255, 255, 16)
        grid_surface = pygame.Surface(self.play_rect.size, pygame.SRCALPHA)
        for col in range(self.cols + 1):
            x = col * self.cell_size
            pygame.draw.line(grid_surface, grid_color, (x, 0), (x, self.play_rect.height), 1)
        for row in range(self.rows + 1):
            y = row * self.cell_size
            pygame.draw.line(grid_surface, grid_color, (0, y), (self.play_rect.width, y), 1)

        surface.blit(grid_surface, (0, 0))
        return surface

    def _load_high_score(self):
        try:
            content = self.high_score_path.read_text(encoding="utf-8").strip()
            return int(content) if content else 0
        except (OSError, ValueError):
            return 0

    def _save_high_score(self):
        try:
            self.high_score_path.write_text(str(self.high_score), encoding="utf-8")
        except OSError:
            pass

    def reset_game(self):
        mid_x = self.cols // 2
        mid_y = self.rows // 2

        self.snake = [(mid_x - 2, mid_y), (mid_x - 1, mid_y), (mid_x, mid_y)]
        self.direction = (1, 0)
        self.pending_turns = []

        self.insect_pos = self._spawn_insect()
        self.score = 0
        self.elapsed_time = 0.0
        self.move_accumulator = 0.0
        self.particles = []
        self.game_over_reason = ""

    def _spawn_insect(self):
        snake_cells = set(self.snake)
        while True:
            pos = (random.randrange(self.cols), random.randrange(self.rows))
            if pos not in snake_cells:
                return pos

    def _current_speed(self):
        return min(self.max_speed, self.base_speed + (self.score // 4) * self.speed_step)

    def _queue_direction(self, new_direction):
        reference_direction = self.pending_turns[-1] if self.pending_turns else self.direction
        curr_x, curr_y = reference_direction
        next_x, next_y = new_direction
        if len(self.snake) > 1 and curr_x == -next_x and curr_y == -next_y:
            return

        if reference_direction == new_direction:
            return

        if len(self.pending_turns) >= self.max_buffered_turns:
            return

        self.pending_turns.append(new_direction)

    def _set_game_over(self, reason):
        self.state = "game_over"
        self.game_over_reason = reason

    def _cell_rect(self, cell):
        return pygame.Rect(
            self.play_rect.x + cell[0] * self.cell_size,
            self.play_rect.y + cell[1] * self.cell_size,
            self.cell_size,
            self.cell_size,
        )

    def _cell_center(self, cell):
        rect = self._cell_rect(cell)
        return rect.centerx, rect.centery

    def _format_time(self):
        total_seconds = int(self.elapsed_time)
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes:02}:{seconds:02}"

    def _add_eat_particles(self, cell):
        cx, cy = self._cell_center(cell)
        palette = [(239, 191, 90), (240, 140, 60), (166, 220, 120)]

        for _ in range(10):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(35.0, 120.0)
            life = random.uniform(0.25, 0.55)
            color = random.choice(palette)
            self.particles.append(
                {
                    "x": float(cx),
                    "y": float(cy),
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed,
                    "life": life,
                    "max_life": life,
                    "color": color,
                    "radius": random.uniform(1.5, 3.0),
                }
            )

    def _update_particles(self, dt):
        alive = []
        for p in self.particles:
            p["life"] -= dt
            if p["life"] <= 0:
                continue

            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 70 * dt
            alive.append(p)

        self.particles = alive

    def _step_snake(self):
        if self.pending_turns:
            self.direction = self.pending_turns.pop(0)

        head_x, head_y = self.snake[-1]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        out_of_bounds = (
            new_head[0] < 0
            or new_head[0] >= self.cols
            or new_head[1] < 0
            or new_head[1] >= self.rows
        )
        if out_of_bounds:
            self._set_game_over("Você bateu na parede.")
            return

        will_grow = new_head == self.insect_pos
        body_to_check = self.snake if will_grow else self.snake[1:]
        if new_head in body_to_check:
            self._set_game_over("Você bateu no próprio corpo.")
            return

        self.snake.append(new_head)

        if will_grow:
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score
                self._save_high_score()
            self.insect_pos = self._spawn_insect()
            self._add_eat_particles(new_head)
        else:
            self.snake.pop(0)

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                self.running = False
                return

            if self.state == "start":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.state = "playing"
                elif event.key == pygame.K_r:
                    self.reset_game()
                    self.state = "playing"
                continue

            if self.state == "playing":
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    self._queue_direction((-1, 0))
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self._queue_direction((1, 0))
                elif event.key in (pygame.K_UP, pygame.K_w):
                    self._queue_direction((0, -1))
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self._queue_direction((0, 1))
                elif event.key == pygame.K_p:
                    self.state = "paused"
                elif event.key == pygame.K_r:
                    self.reset_game()
                continue

            if self.state == "paused":
                if event.key in (pygame.K_p, pygame.K_SPACE):
                    self.state = "playing"
                elif event.key == pygame.K_r:
                    self.reset_game()
                    self.state = "playing"
                continue

            if self.state == "game_over":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                    self.reset_game()
                    self.state = "playing"

    def _update(self, dt):
        self._update_particles(dt)

        if self.state != "playing":
            return

        self.elapsed_time += dt
        self.move_accumulator += dt

        step_time = 1.0 / self._current_speed()
        while self.move_accumulator >= step_time and self.state == "playing":
            self.move_accumulator -= step_time
            self._step_snake()

    def _draw_stat_card(self, x, y, label, value, accent):
        rect = pygame.Rect(x, y, 145, 64)
        pygame.draw.rect(self.screen, (11, 20, 34), rect, border_radius=10)
        pygame.draw.rect(self.screen, (34, 52, 79), rect, width=1, border_radius=10)

        accent_rect = pygame.Rect(rect.x + 8, rect.y + 8, 5, rect.height - 16)
        pygame.draw.rect(self.screen, accent, accent_rect, border_radius=3)

        label_text = self.hud_label_font.render(label, True, (178, 193, 218))
        value_text = self.hud_value_font.render(value, True, (236, 243, 255))

        self.screen.blit(label_text, (rect.x + 20, rect.y + 8))
        self.screen.blit(value_text, (rect.x + 20, rect.y + 28))

    def _draw_header(self):
        panel = pygame.Rect(20, 16, self.screen_width - 40, self.header_height)
        shadow = panel.move(0, 3)
        pygame.draw.rect(self.screen, (0, 0, 0, 80), shadow, border_radius=14)
        pygame.draw.rect(self.screen, (12, 24, 41), panel, border_radius=14)
        pygame.draw.rect(self.screen, (31, 55, 90), panel, width=2, border_radius=14)

        title = self.title_font.render("Snake: Caçada de Insetos", True, (245, 248, 255))
        subtitle = self.small_font.render(
            "Setas/WASD: mover  |  P: pausar  |  R: reiniciar  |  Esc: sair",
            True,
            (166, 186, 215),
        )

        self.screen.blit(title, (panel.x + 18, panel.y + 10))
        self.screen.blit(subtitle, (panel.x + 19, panel.y + 62))

        cards_y = panel.y + 20
        start_x = panel.right - (145 + 10) * 4 - 16

        self._draw_stat_card(start_x, cards_y, "PONTUAÇÃO", str(self.score), (96, 198, 98))
        self._draw_stat_card(start_x + 155, cards_y, "RECORDE", str(self.high_score), (85, 164, 241))
        self._draw_stat_card(start_x + 310, cards_y, "TEMPO", self._format_time(), (242, 185, 83))
        self._draw_stat_card(
            start_x + 465,
            cards_y,
            "VELOCIDADE",
            f"{self._current_speed():.1f}",
            (224, 122, 101),
        )

    def _draw_playfield(self):
        border_rect = self.play_rect.inflate(8, 8)
        pygame.draw.rect(self.screen, (6, 13, 25), border_rect, border_radius=12)
        pygame.draw.rect(self.screen, (34, 67, 66), border_rect, width=2, border_radius=12)
        self.screen.blit(self.playfield_surface, self.play_rect.topleft)

    def _draw_insect(self, elapsed_seconds):
        cx, cy = self._cell_center(self.insect_pos)

        flutter = math.sin(elapsed_seconds * 11.0)
        wing_shift = int(flutter * 3)
        wing_height = 10 + int(abs(flutter) * 2)

        shadow_rect = pygame.Rect(cx - 11, cy + 8, 22, 8)
        pygame.draw.ellipse(self.screen, (0, 0, 0, 80), shadow_rect)

        left_wing = pygame.Rect(cx - 16, cy - 10 + wing_shift, 12, wing_height)
        right_wing = pygame.Rect(cx + 4, cy - 10 - wing_shift, 12, wing_height)
        pygame.draw.ellipse(self.screen, (168, 205, 214), left_wing)
        pygame.draw.ellipse(self.screen, (168, 205, 214), right_wing)

        body_rect = pygame.Rect(cx - 5, cy - 8, 10, 17)
        pygame.draw.ellipse(self.screen, (93, 74, 48), body_rect)
        pygame.draw.ellipse(self.screen, (149, 118, 78), body_rect.inflate(-3, -2), width=2)

        head_rect = pygame.Rect(cx - 4, cy - 13, 8, 8)
        pygame.draw.ellipse(self.screen, (58, 50, 36), head_rect)

        pygame.draw.circle(self.screen, (231, 77, 68), (cx - 2, cy - 10), 1)
        pygame.draw.circle(self.screen, (231, 77, 68), (cx + 2, cy - 10), 1)

        pygame.draw.line(self.screen, (81, 68, 48), (cx - 2, cy - 13), (cx - 5, cy - 17), 1)
        pygame.draw.line(self.screen, (81, 68, 48), (cx + 2, cy - 13), (cx + 5, cy - 17), 1)

        pygame.draw.line(self.screen, (69, 57, 40), (cx - 5, cy + 5), (cx - 11, cy + 11), 1)
        pygame.draw.line(self.screen, (69, 57, 40), (cx + 5, cy + 5), (cx + 11, cy + 11), 1)

    def _draw_particles(self):
        for p in self.particles:
            life_ratio = p["life"] / p["max_life"]
            radius = max(1, int(p["radius"] * life_ratio + 0.5))
            color = (
                int(p["color"][0] * life_ratio),
                int(p["color"][1] * life_ratio),
                int(p["color"][2] * life_ratio),
            )
            pygame.draw.circle(self.screen, color, (int(p["x"]), int(p["y"])), radius)

    def _draw_snake(self):
        length = len(self.snake)

        for index, segment in enumerate(self.snake):
            t = index / max(1, length - 1)
            base_color = (
                int(33 + 80 * t),
                int(120 + 100 * t),
                int(45 + 65 * t),
            )
            rect = self._cell_rect(segment).inflate(-5, -5)
            pygame.draw.rect(self.screen, base_color, rect, border_radius=8)

            highlight = rect.inflate(-10, -10)
            if highlight.width > 0 and highlight.height > 0:
                shine = (
                    min(255, base_color[0] + 40),
                    min(255, base_color[1] + 30),
                    min(255, base_color[2] + 25),
                )
                pygame.draw.rect(self.screen, shine, highlight, border_radius=6)

        head = self.snake[-1]
        head_rect = self._cell_rect(head).inflate(-4, -4)
        pygame.draw.rect(self.screen, (127, 236, 89), head_rect, border_radius=9)

        cx, cy = head_rect.center
        dir_x, dir_y = self.direction

        if dir_x == 1:
            eye_l = (cx + 4, cy - 4)
            eye_r = (cx + 4, cy + 4)
            tongue_tip = (head_rect.right + 7, cy)
        elif dir_x == -1:
            eye_l = (cx - 4, cy - 4)
            eye_r = (cx - 4, cy + 4)
            tongue_tip = (head_rect.left - 7, cy)
        elif dir_y == -1:
            eye_l = (cx - 4, cy - 4)
            eye_r = (cx + 4, cy - 4)
            tongue_tip = (cx, head_rect.top - 7)
        else:
            eye_l = (cx - 4, cy + 4)
            eye_r = (cx + 4, cy + 4)
            tongue_tip = (cx, head_rect.bottom + 7)

        pygame.draw.circle(self.screen, (255, 255, 255), eye_l, 3)
        pygame.draw.circle(self.screen, (255, 255, 255), eye_r, 3)
        pygame.draw.circle(self.screen, (0, 0, 0), eye_l, 1)
        pygame.draw.circle(self.screen, (0, 0, 0), eye_r, 1)

        mouth = (cx + dir_x * 6, cy + dir_y * 6)
        pygame.draw.line(self.screen, (242, 83, 96), mouth, tongue_tip, 2)
        pygame.draw.line(
            self.screen,
            (242, 83, 96),
            tongue_tip,
            (tongue_tip[0] + dir_y * 4, tongue_tip[1] + dir_x * 4),
            1,
        )
        pygame.draw.line(
            self.screen,
            (242, 83, 96),
            tongue_tip,
            (tongue_tip[0] - dir_y * 4, tongue_tip[1] - dir_x * 4),
            1,
        )

    def _draw_overlay(self, title, lines):
        overlay = pygame.Surface(self.play_rect.size, pygame.SRCALPHA)
        overlay.fill((5, 10, 18, 170))
        self.screen.blit(overlay, self.play_rect.topleft)

        panel_width = 560
        panel_height = 220
        panel_rect = pygame.Rect(0, 0, panel_width, panel_height)
        panel_rect.center = self.play_rect.center

        pygame.draw.rect(self.screen, (11, 22, 40), panel_rect, border_radius=12)
        pygame.draw.rect(self.screen, (59, 94, 139), panel_rect, width=2, border_radius=12)

        title_surface = self.title_font.render(title, True, (246, 248, 255))
        self.screen.blit(
            title_surface,
            (panel_rect.centerx - title_surface.get_width() // 2, panel_rect.y + 24),
        )

        for i, text in enumerate(lines):
            text_surface = self.body_font.render(text, True, (205, 221, 245))
            self.screen.blit(
                text_surface,
                (panel_rect.centerx - text_surface.get_width() // 2, panel_rect.y + 90 + i * 34),
            )

    def _draw_state_overlays(self):
        if self.state == "start":
            self._draw_overlay(
                "Pronto para jogar",
                [
                    "Coma os insetos para crescer e pontuar.",
                    "Enter: começar  |  P: pausar  |  Esc: voltar ao menu",
                ],
            )
        elif self.state == "paused":
            self._draw_overlay(
                "Jogo pausado",
                [
                    "Pressione P ou Espaço para continuar.",
                    "R reinicia a partida atual.",
                ],
            )
        elif self.state == "game_over":
            self._draw_overlay(
                "Fim de jogo",
                [
                    self.game_over_reason,
                    f"Pontuação final: {self.score}  |  Tempo: {self._format_time()}",
                    "Enter/R para jogar novamente.",
                ],
            )

    def _draw(self):
        self.screen.blit(self.background_surface, (0, 0))
        self._draw_header()
        self._draw_playfield()
        self._draw_insect(pygame.time.get_ticks() / 1000.0)
        self._draw_snake()
        self._draw_particles()
        self._draw_state_overlays()
        pygame.display.flip()

    def game_loop(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()

    def main(self):
        self.game_loop()


if __name__ == "__main__":
    game = SnakeGame()
    game.main()
