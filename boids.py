import argparse
import math
import random
from dataclasses import dataclass

import pygame

WIDTH, HEIGHT = 1000, 700
BACKGROUND = (18, 22, 30)
BOID_COLOR = (235, 240, 255)
TARGET_COLOR = (255, 120, 120)


@dataclass
class Config:
    width: int = WIDTH
    height: int = HEIGHT
    num_boids: int = 45
    neighbor_radius: float = 65.0
    separation_radius: float = 24.0
    max_speed: float = 4.0
    max_force: float = 0.09
    separation_weight: float = 1.7
    alignment_weight: float = 1.0
    cohesion_weight: float = 1.0
    target_weight: float = 0.55
    boid_size: float = 9.0


class Boid:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.position = pygame.Vector2(
            random.uniform(0, config.width), random.uniform(0, config.height)
        )
        angle = random.uniform(0, math.tau)
        speed = random.uniform(config.max_speed * 0.5, config.max_speed)
        self.velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        self.acceleration = pygame.Vector2()

    def apply_force(self, force: pygame.Vector2) -> None:
        self.acceleration += force

    def flock(self, boids: list["Boid"], target: pygame.Vector2 | None = None) -> None:
        separation = self.separation(boids) * self.config.separation_weight
        alignment = self.alignment(boids) * self.config.alignment_weight
        cohesion = self.cohesion(boids) * self.config.cohesion_weight

        self.apply_force(separation)
        self.apply_force(alignment)
        self.apply_force(cohesion)

        if target is not None:
            self.apply_force(self.seek(target) * self.config.target_weight)

    def separation(self, boids: list["Boid"]) -> pygame.Vector2:
        steer = pygame.Vector2()
        count = 0

        for other in boids:
            if other is self:
                continue
            offset = self.position - other.position
            distance = offset.length()
            if 0 < distance < self.config.separation_radius:
                steer += offset.normalize() / distance
                count += 1

        if count == 0:
            return pygame.Vector2()

        steer /= count
        return self._steer_toward(steer)

    def alignment(self, boids: list["Boid"]) -> pygame.Vector2:
        average_velocity = pygame.Vector2()
        count = 0

        for other in boids:
            if other is self:
                continue
            if self.position.distance_to(other.position) < self.config.neighbor_radius:
                average_velocity += other.velocity
                count += 1

        if count == 0:
            return pygame.Vector2()

        average_velocity /= count
        return self._steer_toward(average_velocity)

    def cohesion(self, boids: list["Boid"]) -> pygame.Vector2:
        center_of_mass = pygame.Vector2()
        count = 0

        for other in boids:
            if other is self:
                continue
            if self.position.distance_to(other.position) < self.config.neighbor_radius:
                center_of_mass += other.position
                count += 1

        if count == 0:
            return pygame.Vector2()

        center_of_mass /= count
        return self.seek(center_of_mass)

    def seek(self, target: pygame.Vector2) -> pygame.Vector2:
        desired = target - self.position
        if desired.length_squared() == 0:
            return pygame.Vector2()
        return self._steer_toward(desired)

    def _steer_toward(self, desired: pygame.Vector2) -> pygame.Vector2:
        if desired.length_squared() == 0:
            return pygame.Vector2()

        desired = desired.normalize() * self.config.max_speed
        steer = desired - self.velocity
        if steer.length() > self.config.max_force:
            steer.scale_to_length(self.config.max_force)
        return steer

    def update(self) -> None:
        self.velocity += self.acceleration
        if self.velocity.length() > self.config.max_speed:
            self.velocity.scale_to_length(self.config.max_speed)
        self.position += self.velocity
        self.acceleration.update(0, 0)
        self.wrap_around_screen()

    def wrap_around_screen(self) -> None:
        if self.position.x < 0:
            self.position.x = self.config.width
        elif self.position.x > self.config.width:
            self.position.x = 0

        if self.position.y < 0:
            self.position.y = self.config.height
        elif self.position.y > self.config.height:
            self.position.y = 0

    def draw(self, surface: pygame.Surface) -> None:
        heading = self.velocity.normalize() if self.velocity.length_squared() else pygame.Vector2(1, 0)
        perp = pygame.Vector2(-heading.y, heading.x)
        size = self.config.boid_size

        tip = self.position + heading * size
        left = self.position - heading * (size * 0.75) + perp * (size * 0.45)
        right = self.position - heading * (size * 0.75) - perp * (size * 0.45)

        pygame.draw.polygon(surface, BOID_COLOR, (tip, left, right))


def draw_hud(surface: pygame.Surface, font: pygame.font.Font, config: Config, target: pygame.Vector2 | None) -> None:
    lines = [
        f"Boids: {config.num_boids}",
        f"Neighbor radius: {int(config.neighbor_radius)}",
        f"Separation radius: {int(config.separation_radius)}",
        "Left click: place seek target",
        "Right click: clear target",
    ]

    for index, text in enumerate(lines):
        label = font.render(text, True, (220, 225, 235))
        surface.blit(label, (12, 10 + index * 22))

    if target is not None:
        pygame.draw.circle(surface, TARGET_COLOR, target, 6, width=2)


def parse_args() -> Config:
    parser = argparse.ArgumentParser(description="2D flocking simulation with boids.")
    parser.add_argument("--boids", type=int, default=45, help="Number of boids to simulate.")
    parser.add_argument("--neighbor-radius", type=float, default=65.0, help="Radius used for alignment and cohesion.")
    parser.add_argument("--separation-radius", type=float, default=24.0, help="Radius used for separation.")
    parser.add_argument("--separation-weight", type=float, default=1.7, help="Weight for separation steering.")
    parser.add_argument("--alignment-weight", type=float, default=1.0, help="Weight for alignment steering.")
    parser.add_argument("--cohesion-weight", type=float, default=1.0, help="Weight for cohesion steering.")
    args = parser.parse_args()

    return Config(
        num_boids=max(1, args.boids),
        neighbor_radius=max(1.0, args.neighbor_radius),
        separation_radius=max(1.0, args.separation_radius),
        separation_weight=max(0.0, args.separation_weight),
        alignment_weight=max(0.0, args.alignment_weight),
        cohesion_weight=max(0.0, args.cohesion_weight),
    )


def main() -> None:
    config = parse_args()
    pygame.init()
    screen = pygame.display.set_mode((config.width, config.height))
    pygame.display.set_caption("Boids Flocking Simulation")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 18)

    boids = [Boid(config) for _ in range(config.num_boids)]
    target: pygame.Vector2 | None = None

    running = True
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                target = pygame.Vector2(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                target = None

        screen.fill(BACKGROUND)

        for boid in boids:
            boid.flock(boids, target=target)
            boid.update()
            boid.draw(screen)

        draw_hud(screen, font, config, target)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
