import array
import random
import wave
import sys
from pathlib import Path
import pygame

def get_base_dir() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent

def create_pitched_sounds(
    wav_path: Path, count: int = 6, min_rate: float = 0.88, max_rate: float = 1.15
) -> list[pygame.mixer.Sound]:
    with wave.open(str(wav_path), "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        raw_data = wf.readframes(wf.getnframes())

    typecode = "h" if sampwidth == 2 else "b"
    samples = array.array(typecode, raw_data)
    total_frames = len(samples) // channels

    sounds = []
    for i in range(count):
        rate = min_rate + (max_rate - min_rate) * (i / max(1, count - 1))
        new_frames = int(total_frames / rate)
        out = array.array(typecode)

        for f in range(new_frames):
            src_idx = int(f * rate) * channels
            for c in range(channels):
                out.append(samples[src_idx + c])

        snd = pygame.mixer.Sound(buffer=out)
        snd.set_volume(0.15)
        sounds.append(snd)

    return sounds


class Paddle(pygame.sprite.Sprite):
    DEFAULT_MAX_SPEED:float = 2500.0
    DEFAULT_ACCELERATION:float = 100.0
    DEFAULT_RESTITUTION:float = -0.5
    DEFAULT_BOUNCE_THRESHOLD:float = 150.0

    def __init__(
        self,
        x: float,
        y: float,
        max_speed: float = DEFAULT_MAX_SPEED,
        acceleration: float = DEFAULT_ACCELERATION,
        restitution: float = DEFAULT_RESTITUTION,
        bounce_threshold: float = DEFAULT_BOUNCE_THRESHOLD,
        move_sound_name: str = "moving.wav",
    ):
        super().__init__()
        self.image = pygame.Surface((10, 100))
        self.standard_color=(255, 255, 255)
        self.charging_color=(100, 200, 255)
        self.burn_out_color=(0, 86, 118)
        self.image.fill((255, 255, 255))
        self.rect = self.image.get_rect(center=(x, y))

        self.speed: float = 0.0
        self.max_speed = max_speed
        self.acceleration = acceleration
        self.restitution = restitution
        self.bounce_threshold = bounce_threshold

        self.dash_speed:float=450
        self.dash_delay: float = 5000
        self.dash_timer= None

        screen_rect = pygame.display.get_surface().get_rect()
        self.screen_width = screen_rect.width
        self.screen_height = screen_rect.height

        self.position = pygame.math.Vector2(x, y)

        base_dir = get_base_dir()
        self.move_sounds = create_pitched_sounds(base_dir / "sounds" / move_sound_name)
        self.sound_timer = 0.0

        self.hit_sound = pygame.mixer.Sound(base_dir / "sounds" / "hit.wav")
        self.hit_sound.set_volume(0.3)

    def change_color_to(self,color):
        self.image.fill(color)

    def accelerate_up(self, delta_time: float):
        self.speed = self.limit_speed(-self.max_speed, self.speed, delta_time)

    def accelerate_down(self, delta_time: float):
        self.speed = self.limit_speed(self.max_speed, self.speed, delta_time)

    def stop_moving(self, delta_time: float):
        self.speed = self.limit_speed(0.0, self.speed, delta_time)

    def move(self, delta_time: float):
        self.position.y += self.speed * delta_time
        self.rect.centery = round(self.position.y)

        if self.rect.top < 0:
            self.rect.top = 0
            self.position.y = float(self.rect.centery)
            self.bounce()
        elif self.rect.bottom > self.screen_height:
            self.rect.bottom = self.screen_height
            self.position.y = float(self.rect.centery)
            self.bounce()

        self._update_move_sound(delta_time)

    def _update_move_sound(self, delta_time: float):
        current_speed = abs(self.speed)
        if current_speed > 20:
            interval = max(0.06, 0.35 - (current_speed / 1000.0))
            self.sound_timer += delta_time
            if self.sound_timer >= interval:
                random.choice(self.move_sounds).play()
                self.sound_timer = 0.0
        else:
            self.sound_timer = 0.0

    def bounce(self):
        if abs(self.speed) > self.bounce_threshold:
            self.speed = self.speed * self.restitution
            self.hit_sound.play()
        else:
            self.speed = 0.0

    def dash_to(self,direction:int):
        current_time=pygame.time.get_ticks()
        if self.dash_timer is None or current_time - self.dash_timer >= self.dash_delay:
            if direction != 0:
                self.speed = self.dash_speed * direction
                self.dash_timer = current_time

    def update_visuals(self):
        if self.dash_timer is None:
            progress = 1.0
        else:
            elapsed = pygame.time.get_ticks() - self.dash_timer
            progress = min(1.0, elapsed / self.dash_delay)

        width, height = self.image.get_size()

        self.image.fill(self.burn_out_color)

        fill_height = round(height * progress)
        if fill_height > 0:

            bar_color = self.standard_color if progress >= 1.0 else self.charging_color

            fill_rect = pygame.Rect(0, height - fill_height, width, fill_height)
            pygame.draw.rect(self.image, bar_color, fill_rect)


    def limit_speed(self,target_speed: float,current_speed: float,delta_time: float):
        friction=1
        if abs(current_speed) > self.max_speed:
            friction=4
        elif ((current_speed<0 and target_speed>0 )
              or (current_speed>0 and target_speed<0)):
            friction=2
        step=self.acceleration * delta_time * friction
        if abs(target_speed-current_speed) < step:
            current_speed = target_speed
        elif current_speed > target_speed:
            current_speed-=step
        elif current_speed < target_speed:
            current_speed+=step
        return current_speed