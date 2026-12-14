import pygame
from paddle import Paddle


class Player(Paddle):
    def __init__(self, x: float, y: float, up_key: int = pygame.K_w, down_key: int = pygame.K_s, **kwargs):
        super().__init__(x, y, move_sound_name="moving2.wav", **kwargs)
        self.up_key = up_key
        self.down_key = down_key
        self.last_tap_key = None
        self.last_tap_time = 0
        self.double_tap_window = 225

    def handle_keydown(self, key: int):
        if key not in (self.up_key, self.down_key):
            return

        now = pygame.time.get_ticks()
        if (
            self.last_tap_key == key
            and self.last_tap_time is not None
            and now - self.last_tap_time <= self.double_tap_window
        ):
            direction = -1 if key == self.up_key else 1
            self.dash_to(direction)
            self.last_tap_key = None
            self.last_tap_time = None
        else:
            self.last_tap_key = key
            self.last_tap_time = now

    def handle_input(self, delta_time: float):
        keys = pygame.key.get_pressed()
        if keys[self.up_key]:
            self.accelerate_up(delta_time)
        elif keys[self.down_key]:
            self.accelerate_down(delta_time)
        else:
            self.stop_moving(delta_time)

    def check_time(self):
        now=pygame.time.get_ticks()
        if self.last_tap_time is None:
            self.last_tap_time = now
        else:
            self.last_tap_time=now

    def update(self, delta_time: float):
        self.handle_input(delta_time)
        self.move(delta_time)
        self.update_visuals()
