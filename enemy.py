import random
import pygame
from paddle import Paddle


class Enemy(Paddle):
    def __init__(
        self,
        x: float,
        y: float,
        ball_group: pygame.sprite.GroupSingle,
        **kwargs,
    ):
        super().__init__(x, y, move_sound_name="moving.wav", **kwargs)
        self.ball_group = ball_group
        self.standard_color=(255, 255, 255)
        self.charging_color=(255, 0, 0)
        self.burn_out_color=(128, 0, 0)

        self.acceleration = 130

        self.dash_delay: float = 3000
        self.error_factor = 1.0
        self.error_timer = 0.0

    def _update_error_factor(self, delta_time: float):
        self.error_timer += delta_time
        if self.error_timer >= 0.4:

            self.error_factor = random.uniform(0.9, 1.1)
            self.error_timer = 0.0

    def _try_smart_dash(self, ball, distance_y: float):
        # Реагируем на рывок только когда мяч летит в сторону врага (вправо)
        if ball.velocity.x <= 0:
            return

        dx = self.rect.left - ball.rect.right
        if dx <= 0:
            return

        time_left = dx / ball.velocity.x

        same_dir = (self.speed * distance_y) > 0
        v0 = abs(self.speed) if same_dir else 0.0
        reachable_dist = min(
            self.max_speed * time_left,
            v0 * time_left + 0.5 * self.acceleration * (time_left ** 2),
        )

        perceived_distance = abs(distance_y) * self.error_factor

        if perceived_distance - 40 > reachable_dist and 0.08 < time_left < 0.9:
            direction = 1 if distance_y > 0 else -1
            self.dash_to(direction)

    def move_ai(self, delta_time: float):
        self._update_error_factor(delta_time)
        ball = self.ball_group.sprite

        if not ball:
            self.stop_moving(delta_time)
            self.move(delta_time)
            return

        distance_y = ball.rect.centery - self.rect.centery

        self._try_smart_dash(ball, distance_y)

        braking_acceleration = self.acceleration * 2
        braking_distance = (self.speed ** 2) / (2 * braking_acceleration)

        if abs(distance_y) <= braking_distance + 10:
            if self.speed > 20:
                self.accelerate_up(delta_time)
            elif self.speed < -20:
                self.accelerate_down(delta_time)
            else:
                self.stop_moving(delta_time)
        elif distance_y > 10:
            self.accelerate_down(delta_time)
        elif distance_y < -10:
            self.accelerate_up(delta_time)
        else:
            self.stop_moving(delta_time)

        self.move(delta_time)

    def update(self, delta_time: float):
        self.move_ai(delta_time)
        self.update_visuals()
