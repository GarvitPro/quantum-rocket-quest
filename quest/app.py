"""Keyboard-driven scene controller with a fixed 60 Hz simulation."""

import random

import pygame as pg

from . import art, views
from .flight import Flight, H, W
from .quantum import GATES, Register, basis_round


class Game:
    def __init__(self):
        self.scene = "menu"
        self.back = "menu"
        self.running = True
        self.sky = art.sky()
        self.planet = art.planet()
        self.frame = 0

    def experiment(self):
        rng = random.Random()
        self.rows = []
        for _ in range(10):
            bit, a, b, result = basis_round(rng)
            self.rows.append((bit, a, b, result, "KEEP" if a == b else "DROP"))

    def key(self, k):
        if k == "s":
            return  # reserved for WASD movement
        if k == "f":
            k = "s"
        if k == "escape":
            if self.scene == "menu":
                self.running = False
            elif self.scene in ("lab", "bases"):
                self.scene = self.back
            else:
                self.scene = "menu"
        elif self.scene in ("menu", "flight", "pause") and k in ("b", "l"):
            self.back = self.scene
            if k == "l":
                self.scene = "lab"
                self.index = 0
                self.lab = Register()
                self.counts = None
            else:
                self.scene = "bases"
                self.experiment()
        elif self.scene in ("menu", "over") and k == "return":
            self.flight = Flight()
            self.scene = "flight"
        elif self.scene == "bases" and k == "space":
            self.experiment()
        elif self.scene in ("flight", "pause") and k == "p":
            self.scene = "pause" if self.scene == "flight" else "flight"
        elif self.scene == "lab":
            if k == "t":
                self.counts = self.lab.sample()
            elif k in ("n", "r"):
                if k == "n":
                    self.index = (self.index + 1) % len(views.TASKS)
                self.lab = Register()
                self.counts = None
            elif k == "m" or k.upper() in GATES:
                self.counts = None
                if k == "m":
                    self.lab.measure()
                else:
                    self.lab.apply(k.upper())
        elif self.scene == "flight":
            f = self.flight
            if k == "r":
                f.q = Register()
                f.timer = 0
            elif k == "m":
                f.measure()
            elif k == "q":
                if f.q.split:
                    f.measure()
                else:
                    f.q.apply("H")
            elif k.upper() in GATES:
                f.q.apply(k.upper())
                f.timer = 0

    def step(self, keys):
        self.frame += 1
        if self.scene == "flight":
            self.flight.step(keys)
            if not self.flight.lives:
                self.scene = "over"

    def draw(self, s):
        s.blit(self.sky, (0, 0))
        if self.scene == "menu":
            views.menu(s, self.planet, self.frame / 40)
        elif self.scene == "lab":
            views.lab(s, self.lab, self.index, self.counts)
        elif self.scene == "bases":
            views.bases(s, self.rows)
        else:
            views.flight(s, self.flight)
            if self.scene in ("pause", "over"):
                paused = self.scene == "pause"
                art.block(s, (104, 205, 655, 290), art.CARD)
                art.label(
                    s,
                    "Flight paused" if paused else "Flight complete",
                    145,
                    236,
                    39,
                    art.WHITE,
                    True,
                )
                art.label(
                    s, f"Score   {self.flight.score:06}", 145, 315, 21, art.CYAN, True
                )
                art.label(s, "X or linked cannons break shields faster.", 145, 365, 20)
                art.label(
                    s,
                    ("P   Resume    L   Lab" if paused else "ENTER   Retry")
                    + "    ESC   Menu",
                    145,
                    430,
                    19,
                    art.GOLD,
                    True,
                    True,
                )


def main():
    pg.display.init()
    pg.font.init()
    try:
        window = pg.display.set_mode((W, H), pg.SCALED)
        pg.display.set_caption("Quantum Rocket Quest")
        game = Game()
        clock = pg.time.Clock()
        elapsed = 0.0
        while game.running:
            elapsed += min(clock.tick(60), 100) * 0.06
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    game.running = False
                elif event.type == pg.KEYDOWN:
                    game.key(pg.key.name(event.key))
                elif event.type == pg.WINDOWFOCUSLOST and game.scene == "flight":
                    game.scene = "pause"
            while elapsed >= 1:
                game.step(pg.key.get_pressed())
                elapsed -= 1
            game.draw(window)
            pg.display.flip()
    finally:
        pg.quit()
