import os
import random

import pygame


class RaceGame:
    def __init__(self):
        pygame.init()

        self.SCREEN_WIDTH = 480
        self.SCREEN_HEIGHT = 720
        self.FPS = 60
        self.LANE_COUNT = 3

        self.WHITE = (245, 245, 245)
        self.BLACK = (18, 18, 18)
        self.GRASS_DARK = (37, 110, 48)
        self.GRASS_LIGHT = (44, 138, 60)
        self.ASPHALT = (58, 58, 63)
        self.ASPHALT_SHADE = (52, 52, 57)
        self.LANE_MARK = (240, 240, 240)
        self.RUMBLE_RED = (200, 42, 42)
        self.RUMBLE_WHITE = (240, 240, 240)
        self.PANEL_BG = (12, 18, 28)
        self.PANEL_BORDER = (66, 132, 226)
        self.ACCENT = (92, 180, 255)
        self.WARNING = (255, 123, 102)

        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Highway Rush")
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("segoeui", 58, bold=True)
        self.hud_font = pygame.font.SysFont("segoeui", 30, bold=True)
        self.medium_font = pygame.font.SysFont("segoeui", 25)
        self.small_font = pygame.font.SysFont("segoeui", 18)
        self.rank_font = pygame.font.SysFont("consolas", 24, bold=True)

        self.road_margin = 62
        self.road_left = self.road_margin
        self.road_right = self.SCREEN_WIDTH - self.road_margin
        self.road_width = self.road_right - self.road_left
        self.lane_width = self.road_width / self.LANE_COUNT

        self.player_image = None
        self.enemy_image = None
        self.player_mask = None
        self.enemy_mask = None
        self.player_rect = pygame.Rect(0, 0, 50, 90)
        self.player_pos_x = 0.0
        self.player_pos_y = 0.0
        self.player_speed_x = 360
        self.player_speed_y = 340
        self.player_side_padding = 8
        self.player_bottom_margin = 22
        self.player_top_limit = 98
        self.collision_alpha_threshold = 180

        self.enemy_list = []
        self.base_enemy_speed = 235
        self.enemy_speed = self.base_enemy_speed
        self.enemy_spawn_interval = 1000
        self.create_enemy_event = pygame.USEREVENT + 1
        self.create_health_pickup_event = pygame.USEREVENT + 2

        self.score = 0.0
        self.level = 1
        self.road_scroll = 0.0
        self.max_health = 100
        self.health = float(self.max_health)
        self.collision_damage_interval_ms = 100
        self.collision_damage_base_per_tick = 5.0
        self.collision_damage_min_multiplier = 0.9
        self.collision_damage_max_multiplier = 2.8
        self.collision_damage_accumulator_ms = 0.0
        self.contact_with_enemy_this_frame = False
        self.contact_speed_factor_this_frame = 0.0

        self.health_pickup_spawn_interval = 4200
        self.health_pickup_spawn_chance = 0.26
        self.health_pickup_heal_amount = 22
        self.max_health_pickups_on_screen = 2
        self.health_pickups = []
        self.health_pickup_image = self.create_health_pickup_image(34)
        self.health_pickup_mask = pygame.mask.from_surface(self.health_pickup_image, 50)

        self.high_scores_file = "highscores.txt"
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.background_surface = self.build_background()

    def build_background(self):
        background = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        for y in range(self.SCREEN_HEIGHT):
            blend = y / self.SCREEN_HEIGHT
            r = int(16 + (26 - 16) * blend)
            g = int(34 + (46 - 34) * blend)
            b = int(54 + (68 - 54) * blend)
            pygame.draw.line(background, (r, g, b), (0, y), (self.SCREEN_WIDTH, y))
        return background

    def create_placeholder_car(self, expected_width, body_color):
        expected_height = int(expected_width * 1.85)
        image = pygame.Surface((expected_width, expected_height), pygame.SRCALPHA)

        body_rect = pygame.Rect(0, 0, expected_width, expected_height)
        pygame.draw.rect(image, body_color, body_rect, border_radius=12)
        pygame.draw.rect(image, (25, 25, 30), body_rect, 3, border_radius=12)

        glass_rect = pygame.Rect(expected_width // 5, expected_height // 5, expected_width * 3 // 5, expected_height // 4)
        pygame.draw.rect(image, (150, 210, 240), glass_rect, border_radius=6)

        light_w = max(6, expected_width // 7)
        pygame.draw.rect(image, (240, 245, 150), (5, 4, light_w, 8), border_radius=2)
        pygame.draw.rect(image, (240, 245, 150), (expected_width - light_w - 5, 4, light_w, 8), border_radius=2)
        return image

    def create_health_pickup_image(self, size):
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        outer = pygame.Rect(0, 0, size, size)
        inner = outer.inflate(-6, -6)
        cross_thickness = max(4, size // 6)

        pygame.draw.rect(image, (220, 58, 68), outer, border_radius=8)
        pygame.draw.rect(image, (250, 230, 230), outer, width=2, border_radius=8)
        pygame.draw.rect(image, (186, 36, 52), inner, border_radius=6)

        cx, cy = size // 2, size // 2
        pygame.draw.rect(
            image,
            (245, 245, 245),
            (cx - cross_thickness // 2, 8, cross_thickness, size - 16),
            border_radius=3,
        )
        pygame.draw.rect(
            image,
            (245, 245, 245),
            (8, cy - cross_thickness // 2, size - 16, cross_thickness),
            border_radius=3,
        )
        return image

    def create_car_image(self, filename, expected_width=56, fallback_color=(48, 170, 255)):
        filepath = os.path.join(self.base_path, filename)
        try:
            image = pygame.image.load(filepath).convert_alpha()
            return self.rescale_car(image, expected_width)
        except Exception:
            return self.create_placeholder_car(expected_width, fallback_color)

    def rescale_car(self, image, expected_width=56):
        original_width, original_height = image.get_size()
        if original_width == 0:
            return self.create_placeholder_car(expected_width, (48, 170, 255))
        aspect_ratio = original_height / original_width
        new_height = int(expected_width * aspect_ratio)
        return pygame.transform.smoothscale(image, (expected_width, new_height))

    def lane_to_x(self, lane_index, car_width):
        lane_left = self.road_left + lane_index * self.lane_width
        return int(lane_left + (self.lane_width - car_width) / 2)

    def reset_round(self):
        self.score = 0.0
        self.level = 1
        self.road_scroll = 0.0
        self.enemy_speed = self.base_enemy_speed
        self.enemy_spawn_interval = 1000
        self.health = float(self.max_health)
        self.collision_damage_accumulator_ms = 0.0
        self.contact_with_enemy_this_frame = False
        self.contact_speed_factor_this_frame = 0.0
        self.enemy_list = []
        self.health_pickups = []

        self.player_rect = pygame.Rect(0, 0, self.player_image.get_width(), self.player_image.get_height())
        self.player_rect.y = self.SCREEN_HEIGHT - self.player_rect.height - self.player_bottom_margin
        self.player_rect.x = self.lane_to_x(1, self.player_rect.width)
        self.player_pos_x = float(self.player_rect.x)
        self.player_pos_y = float(self.player_rect.y)

    def create_enemy(self):
        car_w = self.enemy_image.get_width()
        car_h = self.enemy_image.get_height()
        lanes = list(range(self.LANE_COUNT))
        random.shuffle(lanes)

        for lane in lanes:
            blocked = any(
                enemy["lane"] == lane and enemy["rect"].y < int(car_h * 1.8)
                for enemy in self.enemy_list
            )
            if blocked:
                continue

            enemy_x = self.lane_to_x(lane, car_w)
            enemy_y = -car_h - random.randint(20, 180)
            enemy_rect = pygame.Rect(enemy_x, enemy_y, car_w, car_h)
            self.enemy_list.append(
                {
                    "rect": enemy_rect,
                    "y": float(enemy_y),
                    "lane": lane,
                    "speed_factor": random.uniform(0.92, 1.2),
                }
            )
            break

    def create_health_pickup(self):
        if len(self.health_pickups) >= self.max_health_pickups_on_screen:
            return

        pickup_w = self.health_pickup_image.get_width()
        pickup_h = self.health_pickup_image.get_height()
        lanes = list(range(self.LANE_COUNT))
        random.shuffle(lanes)

        for lane in lanes:
            blocked = any(
                pickup["lane"] == lane and pickup["rect"].y < int(pickup_h * 2.3)
                for pickup in self.health_pickups
            )
            if blocked:
                continue

            pickup_x = self.lane_to_x(lane, pickup_w)
            pickup_y = -pickup_h - random.randint(20, 120)
            pickup_rect = pygame.Rect(pickup_x, pickup_y, pickup_w, pickup_h)
            self.health_pickups.append(
                {
                    "rect": pickup_rect,
                    "y": float(pickup_y),
                    "lane": lane,
                    "speed_factor": random.uniform(0.94, 1.08),
                }
            )
            return

    def increase_difficulty(self):
        self.level = 1 + int(self.score // 28)
        self.enemy_speed = self.base_enemy_speed + (self.level - 1) * 26

        new_interval = max(360, 1000 - (self.level - 1) * 55)
        if new_interval != self.enemy_spawn_interval:
            self.enemy_spawn_interval = new_interval
            pygame.time.set_timer(self.create_enemy_event, self.enemy_spawn_interval)

    def load_high_scores(self):
        high_scores = []
        filepath = os.path.join(self.base_path, self.high_scores_file)
        if not os.path.exists(filepath):
            return high_scores

        with open(filepath, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line or "," not in line:
                    continue
                name, raw_score = line.rsplit(",", 1)
                name = name.strip() or "Piloto"
                try:
                    high_scores.append((name[:12], int(raw_score)))
                except ValueError:
                    continue
        high_scores.sort(key=lambda item: item[1], reverse=True)
        return high_scores[:10]

    def save_high_scores(self, high_scores):
        filepath = os.path.join(self.base_path, self.high_scores_file)
        with open(filepath, "w", encoding="utf-8", newline="\n") as file:
            for name, score in high_scores[:10]:
                clean_name = name.replace(",", " ").strip() or "Piloto"
                file.write(f"{clean_name[:12]},{int(score)}\n")

    def update_high_scores(self, name, score):
        clean_name = (name or "Piloto").replace(",", " ").strip()[:12]
        if not clean_name:
            clean_name = "Piloto"

        high_scores = self.load_high_scores()
        high_scores.append((clean_name, int(score)))
        high_scores.sort(key=lambda item: item[1], reverse=True)
        high_scores = high_scores[:10]
        self.save_high_scores(high_scores)
        return high_scores

    def draw_track(self):
        self.screen.blit(self.background_surface, (0, 0))

        left_grass_rect = pygame.Rect(0, 0, self.road_left, self.SCREEN_HEIGHT)
        right_grass_rect = pygame.Rect(self.road_right, 0, self.SCREEN_WIDTH - self.road_right, self.SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, self.GRASS_DARK, left_grass_rect)
        pygame.draw.rect(self.screen, self.GRASS_DARK, right_grass_rect)

        stripe_offset = int(self.road_scroll * 0.65) % 40
        for y in range(-40, self.SCREEN_HEIGHT + 40, 40):
            y_pos = y + stripe_offset
            pygame.draw.rect(self.screen, self.GRASS_LIGHT, (0, y_pos, self.road_left, 20))
            pygame.draw.rect(
                self.screen,
                self.GRASS_LIGHT,
                (self.road_right, y_pos, self.SCREEN_WIDTH - self.road_right, 20),
            )

        road_rect = pygame.Rect(self.road_left, 0, self.road_width, self.SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, self.ASPHALT, road_rect)
        pygame.draw.rect(self.screen, self.ASPHALT_SHADE, road_rect, 3)

        rumble_offset = int(self.road_scroll) % 56
        for y in range(-56, self.SCREEN_HEIGHT + 56, 56):
            y_pos = y + rumble_offset
            color = self.RUMBLE_RED if (y // 56) % 2 == 0 else self.RUMBLE_WHITE
            pygame.draw.rect(self.screen, color, (self.road_left - 10, y_pos, 10, 32))
            pygame.draw.rect(self.screen, color, (self.road_right, y_pos, 10, 32))

        dash_height = 44
        dash_period = 84
        lane_offset = int(self.road_scroll * 1.25) % dash_period
        for lane_mark in range(1, self.LANE_COUNT):
            x = int(self.road_left + lane_mark * self.lane_width - 4)
            for y in range(-dash_period, self.SCREEN_HEIGHT + dash_period, dash_period):
                y_pos = y + lane_offset
                pygame.draw.rect(self.screen, self.LANE_MARK, (x, y_pos, 8, dash_height), border_radius=3)

    def draw_shadowed_car(self, image, rect):
        shadow = pygame.Surface((rect.width + 12, max(10, rect.height // 3 + 8)), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 110), shadow.get_rect())
        self.screen.blit(shadow, (rect.x - 6, rect.bottom - 14))
        self.screen.blit(image, rect.topleft)

    def draw_hud(self, paused=False):
        panel = pygame.Surface((self.SCREEN_WIDTH - 20, 84), pygame.SRCALPHA)
        panel.fill((*self.PANEL_BG, 210))
        pygame.draw.rect(panel, (*self.PANEL_BORDER, 235), panel.get_rect(), 2, border_radius=12)
        self.screen.blit(panel, (10, 10))

        score_surf = self.hud_font.render(f"Score {int(self.score):04d}", True, self.WHITE)
        speed_kmh = int(72 + (self.enemy_speed - self.base_enemy_speed) * 0.24)
        speed_surf = self.medium_font.render(f"Velocidade {speed_kmh} km/h", True, self.ACCENT)
        level_surf = self.medium_font.render(f"Nivel {self.level}", True, self.WHITE)
        help_surf = self.small_font.render("Mover: Setas/WASD   P: pause   ESC: sair", True, (220, 230, 240))

        self.screen.blit(score_surf, (22, 16))
        self.screen.blit(level_surf, (22, 49))
        self.screen.blit(speed_surf, (self.SCREEN_WIDTH - speed_surf.get_width() - 24, 20))
        self.screen.blit(help_surf, (self.SCREEN_WIDTH - help_surf.get_width() - 24, 51))

        health_ratio = max(0.0, min(1.0, self.health / self.max_health))
        bar_x = 22
        bar_y = 78
        bar_w = 128
        bar_h = 10
        pygame.draw.rect(self.screen, (31, 42, 60), (bar_x, bar_y, bar_w, bar_h), border_radius=6)

        fill_w = int(bar_w * health_ratio)
        if fill_w > 0:
            if health_ratio > 0.55:
                bar_color = (77, 210, 109)
            elif health_ratio > 0.28:
                bar_color = (241, 201, 80)
            else:
                bar_color = (235, 89, 89)
            pygame.draw.rect(self.screen, bar_color, (bar_x, bar_y, fill_w, bar_h), border_radius=6)
        pygame.draw.rect(self.screen, (150, 170, 205), (bar_x, bar_y, bar_w, bar_h), width=1, border_radius=6)

        health_text = self.small_font.render(f"VIDA {int(self.health):03d}", True, self.WHITE)
        self.screen.blit(health_text, (bar_x, bar_y - 20))

        if paused:
            overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            self.screen.blit(overlay, (0, 0))
            pause_text = self.title_font.render("PAUSADO", True, self.WHITE)
            self.screen.blit(
                pause_text,
                (self.SCREEN_WIDTH // 2 - pause_text.get_width() // 2, self.SCREEN_HEIGHT // 2 - 42),
            )

    def draw_centered(self, text, font, color, y):
        text_surface = font.render(text, True, color)
        x = self.SCREEN_WIDTH // 2 - text_surface.get_width() // 2
        self.screen.blit(text_surface, (x, y))

    def update_player(self, delta_time):
        keys = pygame.key.get_pressed()
        direction_x = 0
        direction_y = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction_x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction_x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction_y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction_y += 1

        # Normaliza a diagonal para não mover mais rápido em 2 eixos.
        if direction_x != 0 and direction_y != 0:
            diagonal_factor = 0.70710678118
        else:
            diagonal_factor = 1.0

        target_x = self.player_pos_x + direction_x * self.player_speed_x * diagonal_factor * delta_time
        target_y = self.player_pos_y + direction_y * self.player_speed_y * diagonal_factor * delta_time

        min_x = self.road_left + self.player_side_padding
        max_x = self.road_right - self.player_rect.width - self.player_side_padding
        min_y = self.player_top_limit
        max_y = self.SCREEN_HEIGHT - self.player_rect.height - self.player_bottom_margin

        target_x = max(min_x, min(max_x, target_x))
        target_y = max(min_y, min(max_y, target_y))

        old_x = self.player_rect.x
        old_y = self.player_rect.y

        # Resolve por eixo para manter contato na borda sem sobrepor sprites.
        self.player_rect.x = int(target_x)
        self.player_rect.y = old_y
        touch_factor_x = self.get_touching_enemy_speed_factor()
        if touch_factor_x > 0.0:
            self.player_rect.x = old_x
            self.contact_with_enemy_this_frame = True
            self.contact_speed_factor_this_frame = max(self.contact_speed_factor_this_frame, touch_factor_x)

        self.player_rect.y = int(target_y)
        touch_factor_y = self.get_touching_enemy_speed_factor()
        if touch_factor_y > 0.0:
            self.player_rect.y = old_y
            self.contact_with_enemy_this_frame = True
            self.contact_speed_factor_this_frame = max(self.contact_speed_factor_this_frame, touch_factor_y)

        self.player_pos_x = float(self.player_rect.x)
        self.player_pos_y = float(self.player_rect.y)

    def has_precise_collision(self, enemy_rect):
        if not self.player_rect.colliderect(enemy_rect):
            return False
        if self.player_mask is None or self.enemy_mask is None:
            return True

        offset = (
            enemy_rect.x - self.player_rect.x,
            enemy_rect.y - self.player_rect.y,
        )
        return self.player_mask.overlap(self.enemy_mask, offset) is not None

    def get_touching_enemy_speed_factor(self):
        max_speed_factor = 0.0
        for enemy in self.enemy_list:
            if self.has_precise_collision(enemy["rect"]):
                max_speed_factor = max(max_speed_factor, float(enemy.get("speed_factor", 1.0)))
        return max_speed_factor

    def resolve_enemy_border_contact(self, enemy):
        if not self.player_rect.colliderect(enemy["rect"]):
            return

        self.contact_with_enemy_this_frame = True
        self.contact_speed_factor_this_frame = max(
            self.contact_speed_factor_this_frame,
            float(enemy.get("speed_factor", 1.0)),
        )
        overlap = self.player_rect.clip(enemy["rect"])
        if overlap.width <= 0 or overlap.height <= 0:
            return

        if overlap.width < overlap.height:
            if enemy["rect"].centerx < self.player_rect.centerx:
                enemy["rect"].x -= overlap.width
            else:
                enemy["rect"].x += overlap.width
            min_x = self.road_left + self.player_side_padding
            max_x = self.road_right - enemy["rect"].width - self.player_side_padding
            enemy["rect"].x = max(min_x, min(max_x, enemy["rect"].x))
        else:
            if enemy["rect"].centery < self.player_rect.centery:
                enemy["rect"].y -= overlap.height
            else:
                enemy["rect"].y += overlap.height

        enemy["y"] = float(enemy["rect"].y)

    def has_health_pickup_collision(self, pickup_rect):
        if not self.player_rect.colliderect(pickup_rect):
            return False
        if self.player_mask is None or self.health_pickup_mask is None:
            return True

        offset = (
            pickup_rect.x - self.player_rect.x,
            pickup_rect.y - self.player_rect.y,
        )
        return self.player_mask.overlap(self.health_pickup_mask, offset) is not None

    def apply_collision_damage(self, touching_enemy, contact_speed_factor, delta_time):
        if not touching_enemy:
            self.collision_damage_accumulator_ms = 0.0
            return False

        effective_speed_factor = max(0.75, contact_speed_factor)
        relative_speed = (self.enemy_speed * effective_speed_factor) / self.base_enemy_speed
        speed_multiplier = max(
            self.collision_damage_min_multiplier,
            min(self.collision_damage_max_multiplier, relative_speed),
        )
        damage_per_tick = self.collision_damage_base_per_tick * speed_multiplier

        self.collision_damage_accumulator_ms += delta_time * 1000.0
        while self.collision_damage_accumulator_ms >= self.collision_damage_interval_ms:
            self.collision_damage_accumulator_ms -= self.collision_damage_interval_ms
            self.health = max(0.0, self.health - damage_per_tick)

        return self.health <= 0

    def update_enemies(self, delta_time):
        touching_enemy = self.contact_with_enemy_this_frame
        contact_speed_factor = self.contact_speed_factor_this_frame

        for enemy in self.enemy_list[:]:
            enemy["y"] += self.enemy_speed * enemy["speed_factor"] * delta_time
            enemy["rect"].y = int(enemy["y"])

            if enemy["rect"].top > self.SCREEN_HEIGHT:
                self.enemy_list.remove(enemy)
                self.score += 1.4
                continue

            if self.has_precise_collision(enemy["rect"]):
                touching_enemy = True
                contact_speed_factor = max(contact_speed_factor, float(enemy.get("speed_factor", 1.0)))
                self.resolve_enemy_border_contact(enemy)
        is_dead = self.apply_collision_damage(touching_enemy, contact_speed_factor, delta_time)
        self.contact_with_enemy_this_frame = False
        self.contact_speed_factor_this_frame = 0.0
        return is_dead

    def update_health_pickups(self, delta_time):
        pickup_base_speed = self.enemy_speed * 0.58 + 70

        for pickup in self.health_pickups[:]:
            pickup["y"] += pickup_base_speed * pickup["speed_factor"] * delta_time
            pickup["rect"].y = int(pickup["y"])

            if pickup["rect"].top > self.SCREEN_HEIGHT:
                self.health_pickups.remove(pickup)
                continue

            if self.has_health_pickup_collision(pickup["rect"]):
                self.health = min(self.max_health, self.health + self.health_pickup_heal_amount)
                self.health_pickups.remove(pickup)

    def draw_health_pickup(self, rect):
        shadow = pygame.Surface((rect.width + 10, rect.height // 2 + 8), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 110), shadow.get_rect())
        self.screen.blit(shadow, (rect.x - 5, rect.bottom - 10))
        self.screen.blit(self.health_pickup_image, rect.topleft)

    def get_player_name(self, final_score):
        name = ""
        active = True
        blink = 0.0

        while active:
            delta_time = self.clock.tick(self.FPS) / 1000.0
            blink += delta_time

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                    if event.key == pygame.K_RETURN:
                        return name.strip() or "Piloto"
                    if event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    elif event.unicode.isprintable() and len(name) < 12:
                        name += event.unicode

            self.screen.fill((24, 28, 38))
            panel_rect = pygame.Rect(34, 150, self.SCREEN_WIDTH - 68, 360)
            pygame.draw.rect(self.screen, (14, 20, 30), panel_rect, border_radius=14)
            pygame.draw.rect(self.screen, self.WARNING, panel_rect, 2, border_radius=14)

            self.draw_centered("GAME OVER", self.title_font, self.WARNING, 185)
            self.draw_centered(f"Pontuacao final: {final_score}", self.medium_font, self.WHITE, 280)
            self.draw_centered("Digite seu nome", self.medium_font, self.WHITE, 335)

            input_rect = pygame.Rect(90, 380, self.SCREEN_WIDTH - 180, 52)
            pygame.draw.rect(self.screen, (32, 42, 60), input_rect, border_radius=8)
            pygame.draw.rect(self.screen, self.ACCENT, input_rect, 2, border_radius=8)

            cursor = "|" if blink % 1.0 < 0.5 else ""
            input_text = self.hud_font.render(f"{name}{cursor}", True, self.WHITE)
            self.screen.blit(input_text, (input_rect.x + 12, input_rect.y + 10))

            self.draw_centered("Enter confirma    Esc sai", self.small_font, (200, 210, 220), 455)
            pygame.display.flip()

        return name.strip() or "Piloto"

    def display_high_scores(self, high_scores, final_score, player_name):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        return True
                    if event.key == pygame.K_ESCAPE:
                        return False

            self.screen.fill((18, 23, 34))
            title_panel = pygame.Rect(24, 32, self.SCREEN_WIDTH - 48, 88)
            pygame.draw.rect(self.screen, (12, 18, 28), title_panel, border_radius=12)
            pygame.draw.rect(self.screen, self.PANEL_BORDER, title_panel, 2, border_radius=12)

            self.draw_centered("RANKING", self.title_font, self.WHITE, 45)
            self.draw_centered(f"{player_name}: {final_score} pontos", self.medium_font, self.ACCENT, 120)

            table_rect = pygame.Rect(48, 170, self.SCREEN_WIDTH - 96, 400)
            pygame.draw.rect(self.screen, (15, 20, 32), table_rect, border_radius=12)
            pygame.draw.rect(self.screen, (68, 86, 120), table_rect, 2, border_radius=12)

            y = 196
            for index in range(10):
                if index < len(high_scores):
                    name, score = high_scores[index]
                    row_color = self.WHITE
                    if name == player_name and score == final_score:
                        row_color = (255, 220, 130)
                    row_text = f"{index + 1:>2}. {name:<12} {score:>5}"
                else:
                    row_color = (120, 130, 145)
                    row_text = f"{index + 1:>2}. {'-':<12} {'-':>5}"

                rank_surface = self.rank_font.render(row_text, True, row_color)
                self.screen.blit(rank_surface, (65, y))
                y += 36

            self.draw_centered("Enter jogar novamente", self.medium_font, self.WHITE, 600)
            self.draw_centered("Esc voltar ao menu", self.medium_font, (180, 190, 208), 634)
            pygame.display.flip()
            self.clock.tick(self.FPS)

    def run_round(self):
        pygame.time.set_timer(self.create_enemy_event, self.enemy_spawn_interval)
        pygame.time.set_timer(self.create_health_pickup_event, self.health_pickup_spawn_interval)
        paused = False

        while True:
            delta_time = self.clock.tick(self.FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.time.set_timer(self.create_enemy_event, 0)
                    pygame.time.set_timer(self.create_health_pickup_event, 0)
                    return "exit"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.time.set_timer(self.create_enemy_event, 0)
                        pygame.time.set_timer(self.create_health_pickup_event, 0)
                        return "exit"
                    if event.key == pygame.K_p:
                        paused = not paused

                if event.type == self.create_enemy_event and not paused:
                    self.create_enemy()
                if event.type == self.create_health_pickup_event and not paused:
                    if random.random() < self.health_pickup_spawn_chance:
                        self.create_health_pickup()

            if not paused:
                self.update_player(delta_time)
                self.road_scroll += self.enemy_speed * delta_time * 0.8 + 80 * delta_time
                self.score += 3.6 * delta_time
                self.increase_difficulty()
                self.update_health_pickups(delta_time)
                if self.update_enemies(delta_time):
                    pygame.time.set_timer(self.create_enemy_event, 0)
                    pygame.time.set_timer(self.create_health_pickup_event, 0)
                    return "crash"

            self.draw_track()
            for enemy in self.enemy_list:
                self.draw_shadowed_car(self.enemy_image, enemy["rect"])
            for pickup in self.health_pickups:
                self.draw_health_pickup(pickup["rect"])
            self.draw_shadowed_car(self.player_image, self.player_rect)
            self.draw_hud(paused=paused)
            pygame.display.flip()

    def game_loop(self):
        while True:
            self.reset_round()
            round_result = self.run_round()
            if round_result == "exit":
                return

            final_score = int(self.score)
            name = self.get_player_name(final_score)
            if name is None:
                return

            high_scores = self.update_high_scores(name, final_score)
            if not self.display_high_scores(high_scores, final_score, name):
                return

    def main(self):
        self.player_image = self.create_car_image(os.path.join("assets", "race", "player_car.png"), expected_width=62, fallback_color=(66, 178, 255))
        self.enemy_image = self.create_car_image(os.path.join("assets", "race", "enemy_car.png"), expected_width=58, fallback_color=(255, 110, 94))
        self.player_mask = pygame.mask.from_surface(self.player_image, self.collision_alpha_threshold)
        self.enemy_mask = pygame.mask.from_surface(self.enemy_image, self.collision_alpha_threshold)
        self.game_loop()

if __name__ == "__main__":
    game = RaceGame()
    game.main()
