"""Arcade entities and fixed-step collision rules."""

import math
import random

import pygame

from .quantum import Register

W, H = 1200, 720
GAME_W = 870
SUPER_OFFSET = 38
C_CYAN = (83, 234, 241)
C_PINK = (255, 104, 160)
C_PURPLE = (180, 135, 255)
C_WHITE = (241, 248, 255)


class Particle:
    def __init__(self, x, y, vx, vy, color, life=40):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.life, self.max = color, life, life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.life -= 1

    def alive(self):
        return self.life > 0

    def draw(self, s):
        r = max(1, int(5 * (self.life / self.max)))
        pygame.draw.circle(s, self.color, (int(self.x), int(self.y)), r)


class Bullet:
    def __init__(self, x, y, quantum=False):
        self.x = x
        self.y = y
        self.quantum = quantum
        self.r = 5

    def update(self):
        self.x += 12

    def offscreen(self):
        return self.x > GAME_W

    def draw(self, s):
        c = C_PINK if self.quantum else C_CYAN
        pygame.draw.circle(s, c, (int(self.x), int(self.y)), self.r)
        if self.quantum:
            pygame.draw.circle(s, C_WHITE, (int(self.x), int(self.y)), self.r + 2, 1)


class Enemy:
    def __init__(self, x, y, shielded=False):
        self.x = float(x)
        self.y = float(y)
        self.vy = random.uniform(-1.2, 1.2)
        self.r = 16
        self.shielded = shielded
        self.shield_hp = 40 if shielded else 0
        self.hp = 40
        self.score = 200 if shielded else 100

    def update(self):
        self.x -= 3.5
        self.y += self.vy
        if self.y < 90 or self.y > H - 70:
            self.vy *= -1

    def offscreen(self):
        return self.x < -40

    def hit(self, dmg, quantum=False):
        if self.shielded and not quantum:
            dmg = 4
        if self.shielded:
            self.shield_hp -= dmg
            if self.shield_hp <= 0:
                self.shielded = False
            return True
        self.hp -= dmg
        return self.hp > 0

    def alive(self):
        return self.hp > 0

    def draw(self, s):
        cx, cy = int(self.x), int(self.y)
        if self.shielded:
            pygame.draw.circle(s, C_PURPLE, (cx, cy), self.r + 12, 2)
        c = C_PINK if self.shielded else (255, 155, 86)
        pts = [
            (cx - self.r, cy),
            (cx + self.r, cy - self.r),
            (cx + self.r // 2, cy),
            (cx + self.r, cy + self.r),
        ]
        pygame.draw.polygon(s, c, pts)


class Flight:
    def __init__(self):
        self.q = Register()
        self.x, self.y = 130, H // 2
        self.enemies = [Enemy(720, 260), Enemy(810, 460, True)]
        self.bullets = []
        self.particles = []
        self.score = 0
        self.lives = 3
        self.spawn = 90
        self.cooldown = self.invincible = self.timer = 0
        self.notice = ""

    @property
    def level(self):
        return 1 + self.score // 1200

    def lanes(self):
        if self.q.split:
            return [(self.y - SUPER_OFFSET, C_CYAN), (self.y + SUPER_OFFSET, C_PINK)]
        return [(self.y, C_PINK if self.q.charge else C_CYAN)]

    def burst(self, x, y, color):
        for _ in range(16):
            self.particles.append(
                Particle(x, y, random.uniform(-4, 4), random.uniform(-4, 4), color, 24)
            )

    def measure(self):
        split = self.q.split
        bits = self.q.measure()
        if split:
            self.y += SUPER_OFFSET if bits[0] == "1" else -SUPER_OFFSET
        self.notice = f"Measured |{bits}>"
        self.timer = 90
        self.burst(self.x, self.y, C_PINK if self.q.charge else C_CYAN)
        return bits

    def collide(self, enemy):
        if self.invincible:
            return
        hits = [
            math.hypot(enemy.x - self.x, enemy.y - y) < enemy.r + 13
            for y, _ in self.lanes()
        ]
        if not any(hits):
            return
        if self.q.split and not hits[int(self.measure()[0])]:
            self.notice += "   /   Dodged"
            return
        self.lives -= 1
        self.invincible = 80
        self.burst(enemy.x, enemy.y, C_PINK)
        self.enemies.remove(enemy)

    def step(self, keys):
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (
            keys[pygame.K_UP] or keys[pygame.K_w]
        )
        self.x = max(40, min(GAME_W - 40, self.x + dx * 5))
        pad = SUPER_OFFSET if self.q.split else 0
        self.y = max(90 + pad, min(H - 66 - pad, self.y + dy * 5))
        self.timer = max(0, self.timer - 1)
        self.invincible = max(0, self.invincible - 1)
        self.cooldown = max(0, self.cooldown - 1)
        if keys[pygame.K_SPACE] and not self.cooldown:
            for y, _ in self.lanes():
                self.bullets.append(
                    Bullet(self.x + 22, y, self.q.charge or self.q.linked)
                )
            self.cooldown = 11
        self.spawn -= 1
        if self.spawn <= 0:
            self.enemies.append(
                Enemy(
                    GAME_W + 10,
                    random.randint(105, H - 85),
                    random.random() < min(0.6, self.level * 0.11),
                )
            )
            self.spawn = max(32, 94 - self.level * 6)
        self.particles = [p for p in self.particles if p.alive()]
        for p in self.particles:
            p.update()
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.offscreen():
                self.enemies.remove(enemy)
            else:
                self.collide(enemy)
        for shot in self.bullets[:]:
            shot.update()
            if shot.offscreen():
                self.bullets.remove(shot)
                continue
            for enemy in self.enemies:
                if math.hypot(shot.x - enemy.x, shot.y - enemy.y) < shot.r + enemy.r:
                    if not enemy.hit(25, shot.quantum):
                        self.burst(enemy.x, enemy.y, C_CYAN)
                        self.score += enemy.score
                        self.enemies.remove(enemy)
                    self.bullets.remove(shot)
                    break
