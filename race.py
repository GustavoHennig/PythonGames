import pygame
import random
import sys
import os

class RaceGame:
    def __init__(self):
        # Initialize Pygame
        pygame.init()

        # Screen dimensions
        self.SCREEN_WIDTH = 400
        self.SCREEN_HEIGHT = 600

        # Colors (RGB)
        self.WHITE = (255, 255, 255)
        self.GRAY = (119, 119, 119)
        self.BLACK = (0, 0, 0)

        # Set up the display
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("2D Race Game")

        # Clock to control the frame rate
        self.clock = pygame.time.Clock()

        # Load images (loaded in the main)
        self.player_image = None
        self.enemy_image = None

        # Font for displaying score and text
        self.font = pygame.font.SysFont(None, 36)

        # Player properties
        self.player_x = self.SCREEN_WIDTH // 2 - 25
        self.player_y = self.SCREEN_HEIGHT - 120
        self.player_speed = 5

        # Enemy properties
        self.enemy_speed = 5
        self.enemy_list = []

        # Score
        self.score = 0

        # High Scores
        self.high_scores_file = 'highscores.txt'

    def create_enemy(self):
        enemy_x = random.randint(0, self.SCREEN_WIDTH - 50)
        enemy_y = -100
        self.enemy_list.append([enemy_x, enemy_y])

    def increase_difficulty(self, score):
        if score % 10 == 0 and score != 0:
            self.enemy_speed += 1

    def create_car_image(self, filepath, expected_width=50):
        player_image = pygame.image.load(filepath)
        player_image = self.rescale_car(player_image, expected_width)
        return player_image

    def rescale_car(self, image, expected_width=50):
        original_width, original_height = image.get_size()
        aspect_ratio = original_height / original_width
        new_height = int(expected_width * aspect_ratio)
        image = pygame.transform.scale(image, (expected_width, new_height))
        return image

    def display_text(self, text, size, color, x, y):
        font = pygame.font.SysFont(None, size)
        text_surface = font.render(text, True, color)
        self.screen.blit(text_surface, (x, y))

    def get_player_name(self):
        name = ""
        active = True
        while active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    active = False
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        active = False
                        return name
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    else:
                        if len(name) < 10:
                            name += event.unicode

            self.screen.fill(self.GRAY)
            self.display_text("Game Over!", 48, self.WHITE, self.SCREEN_WIDTH // 2 - 100, self.SCREEN_HEIGHT // 2 - 100)
            self.display_text("Enter Your Name:", 36, self.WHITE, self.SCREEN_WIDTH // 2 - 120, self.SCREEN_HEIGHT // 2 - 20)
            self.display_text(name, 36, self.WHITE, self.SCREEN_WIDTH // 2 - 100, self.SCREEN_HEIGHT // 2 + 20)
            pygame.display.flip()
            self.clock.tick(60)
        return name

    def load_high_scores(self):
        high_scores = []
        if os.path.exists(self.high_scores_file):
            with open(self.high_scores_file, 'r') as file:
                for line in file:
                    name, score = line.strip().split(',')
                    high_scores.append((name, int(score)))
        return high_scores

    def save_high_scores(self, high_scores):
        with open(self.high_scores_file, 'w') as file:
            for name, score in high_scores:
                file.write(f"{name},{score}\n")

    def update_high_scores(self, name, score):
        high_scores = self.load_high_scores()
        high_scores.append((name, score))
        high_scores.sort(key=lambda x: x[1], reverse=True)
        high_scores = high_scores[:10]  # Keep only top 10 scores
        self.save_high_scores(high_scores)
        return high_scores

    def display_high_scores(self, high_scores):
        self.screen.fill(self.GRAY)
        self.display_text("High Scores", 48, self.WHITE, self.SCREEN_WIDTH // 2 - 100, 50)
        y_offset = 120
        for idx, (name, score) in enumerate(high_scores):
            self.display_text(f"{idx + 1}. {name} - {score}", 36, self.WHITE, self.SCREEN_WIDTH // 2 - 150, y_offset)
            y_offset += 40
        self.display_text("Press Enter to Play Again or Esc to Exit", 24, self.WHITE, self.SCREEN_WIDTH // 2 - 180, self.SCREEN_HEIGHT - 100)
        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        waiting = False
                        self.game_loop()
                    elif event.key == pygame.K_ESCAPE:
                        waiting = False
                        pygame.quit()
                        sys.exit()

    def draw_players_car(self):
        self.screen.blit(self.player_image, (self.player_x, self.player_y))

    def game_loop(self):
        self.score = 0
        self.enemy_speed = 5
        self.enemy_list = []
        self.player_x = self.SCREEN_WIDTH // 2 - 25
        create_enemy_event = pygame.USEREVENT + 1
        pygame.time.set_timer(create_enemy_event, 1000)
        running = True
        while running:
            self.screen.fill(self.GRAY)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    sys.exit()
                if event.type == create_enemy_event:
                    self.create_enemy()
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and self.player_x > 0:
                self.player_x -= self.player_speed
            if keys[pygame.K_RIGHT] and self.player_x < self.SCREEN_WIDTH - 50:
                self.player_x += self.player_speed
            self.draw_players_car()
            for enemy in self.enemy_list[:]:
                enemy[1] += self.enemy_speed
                self.screen.blit(self.enemy_image, (enemy[0], enemy[1]))
                if enemy[1] > self.SCREEN_HEIGHT:
                    self.enemy_list.remove(enemy)
                    self.score += 1
                    self.increase_difficulty(self.score)
                if (self.player_x < enemy[0] + 50 and
                        self.player_x + 50 > enemy[0] and
                        self.player_y < enemy[1] + 100 and
                        self.player_y + 100 > enemy[1]):
                    name = self.get_player_name()
                    high_scores = self.update_high_scores(name, int(self.score))
                    self.display_high_scores(high_scores)
                    return
            self.score += 0.05
            score_text = self.font.render(f"Score: {int(self.score)}", True, self.WHITE)
            self.screen.blit(score_text, (self.SCREEN_WIDTH - 150, 10))
            pygame.display.flip()
            self.clock.tick(60)

    def main(self):
        self.player_image = self.create_car_image("car3-removebg-preview.png")
        self.enemy_image = self.create_car_image("car1-224x455.png")
        self.game_loop()

if __name__ == "__main__":
    game = RaceGame()
    game.main()