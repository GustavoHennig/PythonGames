import pygame
import random
import sys
import time
import os

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

# Colors (RGB)
WHITE = (255, 255, 255)
GRAY = (119, 119, 119)
BLACK = (0, 0, 0)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("2D Race Game")

# Clock to control the frame rate
clock = pygame.time.Clock()

# Load images (loaded in the main)
player_image = None
enemy_image = None

# Font for displaying score and text
font = pygame.font.SysFont(None, 36)

# Player properties
player_x = SCREEN_WIDTH // 2 - 25
player_y = SCREEN_HEIGHT - 120
player_speed = 5

# Enemy properties
enemy_speed = 5
enemy_list = []

# Score
score = 0

# High Scores
high_scores_file = 'highscores.txt'

# Function to create enemy cars


def create_enemy():
    enemy_x = random.randint(0, SCREEN_WIDTH - 50)
    enemy_y = -100
    enemy_list.append([enemy_x, enemy_y])

# Function to increase game difficulty


def increase_difficulty(score):
    global enemy_speed
    if score % 10 == 0 and score != 0:
        enemy_speed += 1

# Function to display text on screen

def create_car_image(filepath, expected_width = 50):
    player_image = pygame.image.load(filepath)
    player_image = rescale_car(player_image, expected_width)
    return player_image

def rescale_car(image, expected_width = 50):
    # Get the original dimensions of the image
    original_width, original_height = image.get_size()

    # Calculate the new height to maintain the aspect ratio
    aspect_ratio = original_height / original_width
    new_height = int(expected_width * aspect_ratio)

    # Scale the image to the new width and calculated height
    image = pygame.transform.scale(image, (expected_width, new_height))
    return image

def display_text(text, size, color, x, y):
    font = pygame.font.SysFont(None, size)
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))

# Function to get player's name


def get_player_name():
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

        screen.fill(GRAY)
        display_text("Game Over!", 48, WHITE, SCREEN_WIDTH //
                     2 - 100, SCREEN_HEIGHT//2 - 100)
        display_text("Enter Your Name:", 36, WHITE, SCREEN_WIDTH //
                     2 - 120, SCREEN_HEIGHT//2 - 20)
        display_text(name, 36, WHITE, SCREEN_WIDTH //
                     2 - 100, SCREEN_HEIGHT//2 + 20)
        pygame.display.flip()
        clock.tick(60)
    return name

# Function to load high scores


def load_high_scores():
    high_scores = []
    if os.path.exists(high_scores_file):
        with open(high_scores_file, 'r') as file:
            for line in file:
                name, score = line.strip().split(',')
                high_scores.append((name, int(score)))
    return high_scores

# Function to save high scores


def save_high_scores(high_scores):
    with open(high_scores_file, 'w') as file:
        for name, score in high_scores:
            file.write(f"{name},{score}\n")

# Function to update high scores


def update_high_scores(name, score):
    high_scores = load_high_scores()
    high_scores.append((name, score))
    high_scores.sort(key=lambda x: x[1], reverse=True)
    high_scores = high_scores[:10]  # Keep only top 10 scores
    save_high_scores(high_scores)
    return high_scores

# Function to display high scores


def display_high_scores(high_scores):
    screen.fill(GRAY)
    display_text("High Scores", 48, WHITE, SCREEN_WIDTH//2 - 100, 50)
    y_offset = 120
    for idx, (name, score) in enumerate(high_scores):
        display_text(f"{idx+1}. {name} - {score}", 36,
                     WHITE, SCREEN_WIDTH//2 - 150, y_offset)
        y_offset += 40
    display_text("Press Enter to Play Again or Esc to Exit", 24,
                 WHITE, SCREEN_WIDTH//2 - 180, SCREEN_HEIGHT - 100)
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
                    game_loop()
                elif event.key == pygame.K_ESCAPE:
                    waiting = False
                    pygame.quit()
                    sys.exit()


def draw_players_car(screen, player_image, player_x, player_y):
    screen.blit(player_image, (player_x, player_y))

# Main game loop


def game_loop():
    global player_x, enemy_speed, enemy_list, score
    score = 0
    enemy_speed = 5
    enemy_list = []
    player_x = SCREEN_WIDTH // 2 - 25

    # Event to create a new enemy car every 1 second
    create_enemy_event = pygame.USEREVENT + 1
    pygame.time.set_timer(create_enemy_event, 1000)

    running = True
    while running:
        screen.fill(GRAY)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
            if event.type == create_enemy_event:
                create_enemy()

        # Handle player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < SCREEN_WIDTH - 50:
            player_x += player_speed

        # Draw player's car
        draw_players_car(screen, player_image, player_x, player_y)

        # Move and draw enemy cars
        for enemy in enemy_list[:]:
            enemy[1] += enemy_speed
            screen.blit(enemy_image, (enemy[0], enemy[1]))

            # Remove enemy car if it goes off-screen
            if enemy[1] > SCREEN_HEIGHT:
                enemy_list.remove(enemy)
                score += 1
                increase_difficulty(score)

            # Collision detection
            if (player_x < enemy[0] + 50 and
                player_x + 50 > enemy[0] and
                player_y < enemy[1] + 100 and
                    player_y + 100 > enemy[1]):
                # Get player's name
                name = get_player_name()
                # Update and display high scores
                high_scores = update_high_scores(name, int(score))
                display_high_scores(high_scores)
                return  # Exit game_loop to restart or quit

        # Increase score over time (distance run)
        score += 0.05  # Adjust this value to control score rate

        # Display score
        score_text = font.render(f"Score: {int(score)}", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH - 150, 10))

        # Update the display
        pygame.display.flip()
        clock.tick(60)  # Limit the frame rate to 60 FPS

def main():
    


    game_loop()


if __name__ == "__main__":
    # Load images (you can replace these with your own images)
    player_image = create_car_image("car3-removebg-preview.png")

    enemy_image = create_car_image("car1-224x455.png")
    
    main()
