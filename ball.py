import pygame
import random
import array

class Ball(pygame.sprite.Sprite):
    def __init__(self,x,y,speed):
        super().__init__()
        self.image=pygame.Surface((10,10))
        self.image.fill((255,255,255))

        self.rect=self.image.get_rect(center=(x,y))

        screen_rect=pygame.display.get_surface().get_rect()
        self.screen_width=screen_rect.width
        self.screen_height=screen_rect.height

        self.bounce_sounds = [
            self.create_8bit_sound(frequency=freq, duration_ms=100, volume=0.05)
            for freq in range(150, 250, 20)
        ]
        self.lose_sounds = [self.create_8bit_sound(frequency=freq, duration_ms=100, volume=0.05)
            for freq in range(10, 100, 20)]
        self.win_sounds = [self.create_8bit_sound(frequency=freq, duration_ms=100, volume=0.05)
            for freq in range(400, 500, 20)]

        self.position=pygame.math.Vector2(x,y)
        self.velocity=speed*self.create_ball_direction()

    def create_ball_direction(self):
        angle=random.uniform(-60,60)
        if random.choice([True,False]):
            angle+=180
        direction=pygame.math.Vector2(1,0).rotate(angle)
        return direction

    def update(self,delta_time:float):
        self.position.x+=self.velocity.x*delta_time
        self.rect.centerx=round(self.position.x)

        self.position.y+=self.velocity.y*delta_time
        self.rect.centery=round(self.position.y)

        self.check_collision()

    def check_collision(self):
        if self.rect.top <= 0 and self.velocity.y < 0:
            self.rect.top = 0
            self.position.y = float(self.rect.centery)
            self.velocity.y *= -1
            self.ensure_min_vertical_speed()
            self.play_wall_bounce()

        elif self.rect.bottom >= self.screen_height and self.velocity.y > 0:
            self.rect.bottom = self.screen_height
            self.position.y = float(self.rect.centery)
            self.velocity.y *= -1
            self.ensure_min_vertical_speed()
            self.play_wall_bounce()

    def ensure_min_vertical_speed(self):
        min_vy = 80.0
        if abs(self.velocity.y) < min_vy:
            sign = 1 if self.velocity.y >= 0 else -1
            self.velocity.y = sign * min_vy

    def play_wall_bounce(self):
        random.choice(self.bounce_sounds).play()
    def play_lose(self):
        random.choice(self.lose_sounds).play()
    def play_win(self):
        random.choice(self.win_sounds).play()

    def create_8bit_sound(self,frequency=440, duration_ms=60, volume=0.2):
        sample_rate = 44100
        n_samples = int(sample_rate * duration_ms / 1000)
        buf = array.array("h")

        amplitude = int(32767 * volume)
        period = sample_rate // frequency

        for i in range(n_samples):
            val = amplitude if (i % period) < (period // 2) else -amplitude
            buf.append(val)

        return pygame.mixer.Sound(buffer=buf)
