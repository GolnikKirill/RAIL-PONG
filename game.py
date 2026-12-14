import pygame
import sys
import random
import ball
import player
import enemy

from pygame import event


class Game:
    WIDTH = 1280
    HEIGHT = 720

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "MENU"  #"MENU", "PLAYING", "GAME_OVER"
        self.mode = "AI"     #"AI" или "PVP"
        self.win_score = 5

        self.ball_speed:float=300
        self.ball_speed_multiplier:float = 1.1

        self.respawn_delay = 1000
        self.respawn_time = None

        self.sprites = pygame.sprite.Group()
        self.paddles = pygame.sprite.Group()
        self.ball_group = pygame.sprite.GroupSingle()

        self.font = pygame.font.SysFont("arial", 56, bold=True)
        self.small_font = pygame.font.SysFont("arial", 28)

        self.player_score = 0
        self.enemy_score = 0

    def start_vs_ai(self):
        self.mode = "AI"
        self.reset_game()
        self.player = self.player_spawn(self.WIDTH * 0.1, pygame.K_w, pygame.K_s)
        self.player2 = None
        self.enemy = self.enemy_spawn()
        self.create_net()
        self.spawn_ball()
        self.state = "PLAYING"

    def start_vs_player(self):
        self.mode = "PVP"
        self.reset_game()
        # Левый игрок управляет W / S, правый — Стрелками
        self.player = self.player_spawn(self.WIDTH * 0.1, pygame.K_w, pygame.K_s)
        self.player2 = self.player_spawn(self.WIDTH * 0.9, pygame.K_UP, pygame.K_DOWN)
        self.create_net()
        self.spawn_ball()
        self.state = "PLAYING"

    def reset_game(self):
        self.player_score = 0
        self.enemy_score = 0
        self.respawn_time = None

        self.sprites.empty()
        self.paddles.empty()
        self.ball_group.empty()

    def game_over(self):
        self.game_running=False

    def player_spawn(self, x: float, up_key: int, down_key: int):
        _player = player.Player(x, self.HEIGHT / 2, up_key=up_key, down_key=down_key)
        self.sprites.add(_player)
        self.paddles.add(_player)
        return _player

    def enemy_spawn(self):
        _enemy = enemy.Enemy(self.WIDTH * 0.9, self.HEIGHT / 2, self.ball_group, max_speed=2000)
        self.sprites.add(_enemy)
        self.paddles.add(_enemy)
        return _enemy

    def spawn_ball(self):
        _ball = ball.Ball(self.WIDTH/2,self.HEIGHT/2,self.ball_speed)
        self.sprites.add(_ball)
        self.ball_group.add(_ball)

    def create_net(self):
        net=pygame.sprite.Sprite()
        net.image=pygame.Surface((5,self.HEIGHT))
        net.image.fill((255,255,255))
        _x=self.WIDTH/2
        _y=self.HEIGHT/2
        net.rect=net.image.get_rect(center=(_x,_y))
        net.position=pygame.math.Vector2(_x,_y)
        self.sprites.add(net)

    def run(self):
        while self.running:
            delta_time:float = min(self.clock.tick(60) / 1000.0, 0.05)
            self.handle_events()
            self.update(delta_time)
            self.draw()
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                # Выбор режима в главном меню
                elif self.state == "MENU":
                    if event.key == pygame.K_1:
                        self.start_vs_ai()
                    elif event.key == pygame.K_2:
                        self.start_vs_player()

                elif self.state == "PLAYING":
                    self.player.handle_keydown(event.key)
                    if self.player2:
                        self.player2.handle_keydown(event.key)

                elif self.state == "GAME_OVER":
                    if event.key == pygame.K_SPACE:
                        if self.mode == "AI":
                            self.start_vs_ai()
                        else:
                            self.start_vs_player()
                    elif event.key == pygame.K_m:
                        self.state = "MENU"

    def update(self, delta_time: float):
        if self.state != "PLAYING":
            return

        self.sprites.update(delta_time)
        self.check_if_ball_exists()
        self.check_paddle_collision()
        self.check_walls()

        if self.player_score >= self.win_score or self.enemy_score >= self.win_score:
            self.state = "GAME_OVER"

    def check_paddle_collision(self):
        _ball = self.ball_group.sprite
        if not _ball:
            return

        hit_paddles = pygame.sprite.spritecollide(_ball, self.paddles, False)
        if hit_paddles:
            paddle = hit_paddles[0]

            relative_y = (_ball.rect.centery - paddle.rect.centery) / (paddle.rect.height / 2)

            relative_y = max(-1.0, min(1.0, relative_y))


            max_angle = 50
            bounce_angle = relative_y * max_angle


            current_speed = _ball.velocity.length() * self.ball_speed_multiplier

            if _ball.velocity.x > 0:
                _ball.rect.right = paddle.rect.left

                _ball.velocity = pygame.math.Vector2(-1, 0).rotate(-bounce_angle) * current_speed
            else:
                _ball.rect.left = paddle.rect.right
                _ball.velocity = pygame.math.Vector2(1, 0).rotate(bounce_angle) * current_speed

            _ball.position.x = _ball.rect.centerx
            _ball.play_wall_bounce()

    def check_walls(self):
        _ball = self.ball_group.sprite
        if _ball:
            if _ball.rect.left <= 0:
                self.enemy_score += 1
                _ball.play_lose()
                _ball.kill()
            elif _ball.rect.right >= self.WIDTH:
                self.player_score += 1
                _ball.play_win()
                _ball.kill()
    def check_if_ball_exists(self):
        if not self.ball_group.sprite:
            current_time = pygame.time.get_ticks()

            if self.respawn_time is None:
                self.respawn_time = current_time

            elif current_time - self.respawn_time >= self.respawn_delay:
                self.spawn_ball()
                self.respawn_time = None

    def draw_score(self):
        player_surf = self.font.render(str(self.player_score), True, (255, 255, 255))
        enemy_surf = self.font.render(str(self.enemy_score), True, (255, 255, 255))

        player_rect = player_surf.get_rect(center=(self.WIDTH * 0.25, 50))
        enemy_rect = enemy_surf.get_rect(center=(self.WIDTH * 0.75, 50))

        self.screen.blit(player_surf, player_rect)
        self.screen.blit(enemy_surf, enemy_rect)

    def draw_menu(self):
        title = self.font.render("RAIL PONG", True, (255, 255, 255))
        opt1 = self.small_font.render("Press [1] — vs enemy (W/S)", True, (100, 220, 255))
        opt2 = self.small_font.render("Press [2] — PvP (W/S and arrows)", True, (100, 255, 150))
        controls = self.small_font.render("Double-tap up/down  —  Dash", True, (170, 170, 170))

        self.screen.blit(title, title.get_rect(center=(self.WIDTH / 2, self.HEIGHT * 0.3)))
        self.screen.blit(opt1, opt1.get_rect(center=(self.WIDTH / 2, self.HEIGHT * 0.5)))
        self.screen.blit(opt2, opt2.get_rect(center=(self.WIDTH / 2, self.HEIGHT * 0.58)))
        self.screen.blit(controls, controls.get_rect(center=(self.WIDTH / 2, self.HEIGHT * 0.75)))

    def draw_game_over(self):
        overlay = pygame.Surface((self.WIDTH, self.HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))

        if self.player_score >= self.win_score:
            title_text = "First player won!"
            title_color = (100, 255, 100)  # Зелёный
        else:
            title_text = "Second player won!"
            title_color = (255, 100, 100)  # Красный

        title_surf = self.font.render(title_text, True, title_color)
        title_rect = title_surf.get_rect(center=(self.WIDTH / 2, self.HEIGHT / 2 - 40))

        hint_surf = self.small_font.render("Press SPACE to play again", True, (220, 220, 220))
        hint_rect = hint_surf.get_rect(center=(self.WIDTH / 2, self.HEIGHT / 2 + 30))

        hint2_surf = self.small_font.render("Press [M] for menu", True, (220, 220, 220))
        hint2_rect = hint2_surf.get_rect(center=(self.WIDTH / 2, self.HEIGHT / 2 + 60))


        self.screen.blit(title_surf, title_rect)
        self.screen.blit(hint_surf, hint_rect)
        self.screen.blit(hint2_surf, hint2_rect)

    def draw(self):
        self.screen.fill((30, 30, 30))

        if self.state == "MENU":
            self.draw_menu()
        else:
            self.sprites.draw(self.screen)
            self.draw_score()
            if self.state == "GAME_OVER":
                self.draw_game_over()

        pygame.display.flip()
