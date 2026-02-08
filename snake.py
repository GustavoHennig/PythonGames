import pygame
import random


class SnakeGame:
    """Classic Snake Game"""

    def __init__(self):
        pygame.init()
        self.white = (255, 255, 255)
        self.yellow = (255, 255, 102)
        self.black = (0, 0, 0)
        self.red = (213, 50, 80)
        self.green = (0, 255, 0)
        self.blue = (50, 153, 213)

        self.dis_width = 600
        self.dis_height = 400
        self.dis = pygame.display.set_mode((self.dis_width, self.dis_height))
        pygame.display.set_caption('Jogo da Cobrinha')

        self.clock = pygame.time.Clock()
        self.snake_block = 10
        self.snake_speed = 15

        self.font_style = pygame.font.SysFont("bahnschrift", 25)
        self.score_font = pygame.font.SysFont("comicsansms", 35)

    def your_score(self, score):
        value = self.score_font.render("Sua Pontuação: " + str(score), True, self.yellow)
        self.dis.blit(value, [0, 0])

    def our_snake(self, snake_list):
        for x in snake_list:
            pygame.draw.rect(self.dis, self.green, [x[0], x[1], self.snake_block, self.snake_block])

    def message(self, msg, color):
        mesg = self.font_style.render(msg, True, color)
        self.dis.blit(mesg, [self.dis_width / 6, self.dis_height / 3])

    def game_loop(self):
        game_over = False
        game_close = False

        x1 = self.dis_width / 2
        y1 = self.dis_height / 2

        x1_change = 0
        y1_change = 0

        snake_list = []
        length_of_snake = 1

        foodx = round(random.randrange(0, self.dis_width - self.snake_block) / 10.0) * 10.0
        foody = round(random.randrange(0, self.dis_height - self.snake_block) / 10.0) * 10.0

        while not game_over:
            while game_close:
                self.dis.fill(self.blue)
                self.message("Você perdeu! Pressione C para jogar novamente ou Q para sair", self.red)
                self.your_score(length_of_snake - 1)
                pygame.display.update()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_q:
                            return
                        if event.key == pygame.K_c:
                            self.game_loop()
                            return

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        x1_change = -self.snake_block
                        y1_change = 0
                    elif event.key == pygame.K_RIGHT:
                        x1_change = self.snake_block
                        y1_change = 0
                    elif event.key == pygame.K_UP:
                        y1_change = -self.snake_block
                        x1_change = 0
                    elif event.key == pygame.K_DOWN:
                        y1_change = self.snake_block
                        x1_change = 0

            if x1 >= self.dis_width or x1 < 0 or y1 >= self.dis_height or y1 < 0:
                game_close = True
            x1 += x1_change
            y1 += y1_change
            self.dis.fill(self.black)
            pygame.draw.rect(self.dis, self.white, [foodx, foody, self.snake_block, self.snake_block])
            snake_head = []
            snake_head.append(x1)
            snake_head.append(y1)
            snake_list.append(snake_head)
            if len(snake_list) > length_of_snake:
                del snake_list[0]

            for x in snake_list[:-1]:
                if x == snake_head:
                    game_close = True

            self.our_snake(snake_list)
            self.your_score(length_of_snake - 1)

            pygame.display.update()

            if x1 == foodx and y1 == foody:
                foodx = round(random.randrange(0, self.dis_width - self.snake_block) / 10.0) * 10.0
                foody = round(random.randrange(0, self.dis_height - self.snake_block) / 10.0) * 10.0
                length_of_snake += 1

            self.clock.tick(self.snake_speed)

    def main(self):
        self.game_loop()


class SnakeGameV2:
    """Snake Game with Speed Control"""

    def __init__(self):
        try:
            import pygame_gui
            self.has_gui = True
        except ImportError:
            self.has_gui = False

        pygame.init()
        self.white = (255, 255, 255)
        self.yellow = (255, 255, 102)
        self.black = (0, 0, 0)
        self.red = (213, 50, 80)
        self.green = (0, 255, 0)
        self.blue = (50, 153, 213)

        self.dis_width = 600
        self.dis_height = 400
        self.header_height = 100
        self.game_area_height = self.dis_height - self.header_height

        self.dis = pygame.display.set_mode((self.dis_width, self.dis_height))
        pygame.display.set_caption('Jogo da Cobrinha com Controle de Velocidade')

        self.clock = pygame.time.Clock()
        self.snake_block = 10

        self.font_style = pygame.font.SysFont("bahnschrift", 25)
        self.score_font = pygame.font.SysFont("comicsansms", 35)

        self.manager = None
        self.speed_slider = None

        if self.has_gui:
            import pygame_gui
            self.manager = pygame_gui.UIManager((self.dis_width, self.dis_height))
            self.speed_slider = pygame_gui.elements.ui_horizontal_slider.UIHorizontalSlider(
                relative_rect=pygame.Rect((150, 10), (300, 25)),
                start_value=15,
                value_range=(5, 30),
                manager=self.manager
            )

    def your_score(self, score):
        value = self.score_font.render("Sua Pontuação: " + str(score), True, self.yellow)
        self.dis.blit(value, [0, 0])

    def our_snake(self, snake_list):
        for x in snake_list:
            pygame.draw.rect(self.dis, self.green, [x[0], x[1], self.snake_block, self.snake_block])

    def message(self, msg, color):
        mesg = self.font_style.render(msg, True, color)
        self.dis.blit(mesg, [self.dis_width / 6, self.game_area_height / 3])

    def game_loop(self):
        game_over = False
        game_close = False

        x1 = self.dis_width / 2
        y1 = self.game_area_height / 2

        x1_change = 0
        y1_change = 0

        snake_list = []
        length_of_snake = 1

        foodx = round(random.randrange(0, self.dis_width - self.snake_block) / 10.0) * 10.0
        foody = round(random.randrange(0, self.game_area_height - self.snake_block) / 10.0) * 10.0

        snake_speed = 15

        while not game_over:
            while game_close:
                self.dis.fill(self.blue)
                self.message("Você perdeu! Pressione C para jogar novamente ou Q para sair", self.red)
                self.your_score(length_of_snake - 1)
                pygame.display.update()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_q:
                            return
                        if event.key == pygame.K_c:
                            self.game_loop()
                            return

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        x1_change = -self.snake_block
                        y1_change = 0
                    elif event.key == pygame.K_RIGHT:
                        x1_change = self.snake_block
                        y1_change = 0
                    elif event.key == pygame.K_UP:
                        y1_change = -self.snake_block
                        x1_change = 0
                    elif event.key == pygame.K_DOWN:
                        y1_change = self.snake_block
                        x1_change = 0

                if self.manager:
                    self.manager.process_events(event)

            if x1 >= self.dis_width or x1 < 0 or y1 >= self.game_area_height or y1 < 0:
                game_close = True
            x1 += x1_change
            y1 += y1_change

            self.dis.fill(self.black)

            pygame.draw.rect(self.dis, self.white, [foodx, foody, self.snake_block, self.snake_block])
            snake_head = []
            snake_head.append(x1)
            snake_head.append(y1)
            snake_list.append(snake_head)
            if len(snake_list) > length_of_snake:
                del snake_list[0]

            for x in snake_list[:-1]:
                if x == snake_head:
                    game_close = True

            self.our_snake(snake_list)

            pygame.draw.rect(self.dis, self.black, [0, self.game_area_height, self.dis_width, self.header_height])
            self.your_score(length_of_snake - 1)

            if self.manager:
                self.manager.update(self.clock.get_time() / 1000.0)
                self.manager.draw_ui(self.dis)

            pygame.display.update()

            if x1 == foodx and y1 == foody:
                foodx = round(random.randrange(0, self.dis_width - self.snake_block) / 10.0) * 10.0
                foody = round(random.randrange(0, self.game_area_height - self.snake_block) / 10.0) * 10.0
                length_of_snake += 1

            if self.speed_slider:
                snake_speed = self.speed_slider.get_current_value()
            self.clock.tick(snake_speed)

    def main(self):
        if not self.has_gui:
            print("pygame_gui not installed. Install with: pip install pygame_gui")
            print("Falling back to basic snake game...")
            basic_game = SnakeGame()
            basic_game.main()
        else:
            self.game_loop()


if __name__ == "__main__":
    game = SnakeGame()
    game.main()
