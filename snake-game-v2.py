import pygame
import pygame_gui
import time
import random

# Inicializar o pygame
pygame.init()

# Definir cores
white = (255, 255, 255)
yellow = (255, 255, 102)
black = (0, 0, 0)
red = (213, 50, 80)
green = (0, 255, 0)
blue = (50, 153, 213)

# Definir dimensões da tela
dis_width = 600
dis_height = 400
header_height = 100  # Altura do cabeçalho
game_area_height = dis_height - header_height

dis = pygame.display.set_mode((dis_width, dis_height))
pygame.display.set_caption('Jogo da Cobrinha com Controle de Velocidade')

clock = pygame.time.Clock()
snake_block = 10

font_style = pygame.font.SysFont("bahnschrift", 25)
score_font = pygame.font.SysFont("comicsansms", 35)

# Configurar o pygame_gui
manager = pygame_gui.UIManager((dis_width, dis_height))

# Slider para controle de velocidade
speed_slider = pygame_gui.elements.ui_horizontal_slider.UIHorizontalSlider(
    relative_rect=pygame.Rect((150, 10), (300, 25)),
    start_value=15,
    value_range=(5, 30),
    manager=manager
)


def Your_score(score):
    value = score_font.render("Sua Pontuação: " + str(score), True, yellow)
    dis.blit(value, [0, 0])


def our_snake(snake_block, snake_list):
    for x in snake_list:
        pygame.draw.rect(dis, green, [x[0], x[1], snake_block, snake_block])


def message(msg, color):
    mesg = font_style.render(msg, True, color)
    dis.blit(mesg, [dis_width / 6, game_area_height / 3])


def gameLoop():
    game_over = False
    game_close = False

    x1 = dis_width / 2
    y1 = game_area_height / 2

    x1_change = 0
    y1_change = 0

    snake_List = []
    Length_of_snake = 1

    foodx = round(random.randrange(0, dis_width - snake_block) / 10.0) * 10.0
    foody = round(random.randrange(0, game_area_height - snake_block) / 10.0) * 10.0

    snake_speed = 15

    while not game_over:

        while game_close:
            dis.fill(blue)
            message("Você perdeu! Pressione C para jogar novamente ou Q para sair", red)
            Your_score(Length_of_snake - 1)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        game_over = True
                        game_close = False
                    if event.key == pygame.K_c:
                        gameLoop()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    x1_change = -snake_block
                    y1_change = 0
                elif event.key == pygame.K_RIGHT:
                    x1_change = snake_block
                    y1_change = 0
                elif event.key == pygame.K_UP:
                    y1_change = -snake_block
                    x1_change = 0
                elif event.key == pygame.K_DOWN:
                    y1_change = snake_block
                    x1_change = 0

            # Processar eventos do pygame_gui
            manager.process_events(event)

        if x1 >= dis_width or x1 < 0 or y1 >= game_area_height or y1 < 0:
            game_close = True
        x1 += x1_change
        y1 += y1_change

        dis.fill(black)

        # Área do jogo
        pygame.draw.rect(dis, white, [foodx, foody, snake_block, snake_block])
        snake_Head = []
        snake_Head.append(x1)
        snake_Head.append(y1)
        snake_List.append(snake_Head)
        if len(snake_List) > Length_of_snake:
            del snake_List[0]

        for x in snake_List[:-1]:
            if x == snake_Head:
                game_close = True

        our_snake(snake_block, snake_List)

        # Cabeçalho
        pygame.draw.rect(dis, black, [0, game_area_height, dis_width, header_height])
        Your_score(Length_of_snake - 1)

        # Atualizar e desenhar o pygame_gui
        manager.update(clock.get_time() / 1000.0)
        manager.draw_ui(dis)

        pygame.display.update()

        if x1 == foodx and y1 == foody:
            foodx = round(random.randrange(0, dis_width - snake_block) / 10.0) * 10.0
            foody = round(random.randrange(0, game_area_height - snake_block) / 10.0) * 10.0
            Length_of_snake += 1

        # Atualizar a velocidade da cobra conforme o slider
        snake_speed = speed_slider.get_current_value()
        clock.tick(snake_speed)

    pygame.quit()
    quit()


gameLoop()
