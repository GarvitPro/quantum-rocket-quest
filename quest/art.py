"""Procedural artwork, shared across the hangar and flight deck."""

import random
from functools import lru_cache

import pygame as pg

from .flight import C_CYAN as CYAN
from .flight import C_WHITE as WHITE
from .flight import H, W

NAVY = (8, 13, 31)
CARD = (19, 29, 55)
LINE = (47, 65, 98)
DIM = (161, 180, 210)
GOLD = (255, 192, 101)


@lru_cache(None)
def font(size, bold, mono):
    return pg.font.SysFont(
        "consolas,dejavusansmono,monospace" if mono else "segoeui,dejavusans,arial",
        size,
        bold,
    )


def label(s, msg, x, y, size=18, color=WHITE, bold=False, mono=False):
    t = font(size, bold, mono).render(str(msg), True, color)
    s.blit(t, (x, y))


def block(s, rect, color=CARD, r=10):
    pg.draw.rect(s, color, rect, border_radius=r)


def sky():
    s = pg.Surface((W, H))
    rng = random.Random(66)
    for y in range(H):
        pg.draw.line(s, (7 + y // 85, 12 + y // 100, 29 + y // 35), (0, y), (W, y))
    for _ in range(490):
        x, y = rng.randrange(W), rng.randrange(H)
        c = rng.choice([LINE, LINE, (86, 114, 161), DIM])
        pg.draw.circle(s, c, (x, y), rng.choice([1, 1, 1, 2]))
        if rng.random() < 0.035:
            pg.draw.line(s, c, (x - 4, y), (x + 4, y))
            pg.draw.line(s, c, (x, y - 4), (x, y + 4))
    return s


def planet():
    s = pg.Surface((640, 400), pg.SRCALPHA)

    def rings(front):
        for radius, color, width in [
            (298, (90, 86, 163), 3),
            (278, (161, 142, 237), 11),
            (263, (100, 87, 195), 6),
            (251, (239, 172, 212), 3),
        ]:
            s.set_clip((0, 200 if front else 0, 640, 200))
            pg.draw.ellipse(
                s,
                color,
                (320 - radius, 200 - radius // 4, 2 * radius, radius // 2),
                width,
            )
            s.set_clip(None)

    rings(False)
    for i in range(151):
        t = i / 150
        color = (int(102 + 95 * t), int(84 + 71 * t), int(194 + 59 * t))
        pg.draw.circle(s, color, (320 - i // 4, 200 - i // 4), 158 - i // 2)
    pg.draw.circle(s, (57, 49, 129), (347, 220), 123)
    pg.draw.circle(s, (44, 38, 106), (364, 228), 103)
    rings(True)
    return pg.transform.rotozoom(s, 19, 1)


def rocket(s, x, y, color, scale=1, angle=0):
    sprite = pg.Surface((80, 48), pg.SRCALPHA)

    def poly(c, *pts):
        pg.draw.polygon(sprite, c, pts)

    poly(GOLD, (0, 24), (27, 17), (27, 31))
    poly(WHITE, (10, 24), (26, 21), (26, 27))
    for v in [1, -1]:
        poly(color, (23, 24), (19, 24 + v * 21), (31, 24 + v * 19), (50, 24))
    poly((119, 142, 189), (24, 14), (52, 14), (75, 24), (52, 34), (24, 34))
    poly(WHITE, (24, 14), (52, 14), (75, 24), (24, 25))
    poly(color, (55, 15), (75, 24), (55, 33))
    pg.draw.circle(sprite, NAVY, (44, 23), 8)
    pg.draw.circle(sprite, CYAN, (44, 23), 5)
    pg.draw.circle(sprite, WHITE, (42, 21), 2)
    pg.draw.rect(sprite, LINE, (21, 14, 6, 20))
    sprite = pg.transform.rotozoom(sprite, angle, scale)
    s.blit(sprite, sprite.get_rect(center=(x, y)))
