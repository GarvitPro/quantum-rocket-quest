import math
import os
import random
from collections import defaultdict
from unittest import TestCase
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_RENDER_DRIVER"] = "software"

import pygame as pg

from quest.app import Game, main
from quest.flight import SUPER_OFFSET, Enemy, Flight
from quest.quantum import Register, basis_round
from quest.views import TASKS, solved


class Physics(TestCase):
    def test_bell(self):
        q = Register()
        q.apply("H")
        q.apply("C")
        self.assertTrue(q.linked)
        self.assertAlmostEqual(math.hypot(*q.bloch), 0)
        counts = q.sample()
        self.assertEqual(sum(counts.values()), 256)
        self.assertTrue(set(counts) <= {"00", "11"})
        self.assertTrue(q.split)
        bits = q.measure(10)
        self.assertEqual(q.measure(), bits)
        self.assertFalse(q.linked)

    def test_phase(self):
        q = Register()
        q.apply("H")
        q.apply("S")
        self.assertAlmostEqual(q.bloch[1], 1)
        q.apply("S")
        self.assertAlmostEqual(q.upper, 0.5)
        q.apply("H")
        self.assertAlmostEqual(q.probs[2], 1)

    def test_rotation(self):
        q = Register()
        q.apply("Y")
        self.assertAlmostEqual(q.upper, 0.75)
        q.apply("X")
        self.assertAlmostEqual(q.upper, 0.25)

    def test_basis_match(self):
        rng = random.Random(24)
        matched = set()
        for _ in range(64):
            bit, a, b, result = basis_round(rng)
            if a == b:
                matched.add(a)
                self.assertEqual(bit, result)
        self.assertEqual(matched, {"X", "Z"})


class Arcade(TestCase):
    def setUp(self):
        pg.font.init()
        self.surface = pg.Surface((1200, 720))
        self.game = Game()
        self.keys = defaultdict(bool)

    def test_lab(self):
        g = self.game
        g.key("return")
        g.key("s")
        self.assertFalse(g.flight.q.history)
        g.key("l")
        for i, task in enumerate(TASKS):
            self.assertFalse(solved(g.lab, i))
            for gate in task[-1]:
                g.key("f" if gate == "S" else gate.lower())
            self.assertTrue(solved(g.lab, i))
            g.draw(self.surface)
            g.key("t")
            g.draw(self.surface)
            g.key("n")
        g.key("escape")
        self.assertEqual(g.scene, "flight")
        self.assertFalse(g.flight.q.history)

    def test_collision_outcomes(self):
        outcomes = set()
        for seed in range(16):
            f = Flight()
            f.q.apply("H")
            e = Enemy(f.x, f.y - SUPER_OFFSET)
            f.enemies = [e]
            with patch.object(
                f.q, "measure", wraps=lambda q=f.q, n=seed: Register.measure(q, n)
            ):
                f.collide(e)
            self.assertFalse(f.q.split)
            self.assertEqual(f.lives, 3 if f.q.charge else 2)
            outcomes.add(f.lives)
        self.assertEqual(outcomes, {2, 3})

    def test_linked_fire(self):
        g = self.game
        for k in ["return", "h", "c"]:
            g.key(k)
        self.keys[pg.K_SPACE] = True
        g.step(self.keys)
        self.assertEqual(len(g.flight.bullets), 2)
        self.assertTrue(all(b.quantum for b in g.flight.bullets))

    def test_pause_and_retry(self):
        g = self.game
        g.key("return")
        g.key("p")
        g.step(self.keys)
        self.assertEqual(g.flight.spawn, 90)
        g.key("b")
        g.draw(self.surface)
        g.key("escape")
        g.key("p")
        f = g.flight
        f.lives = 1
        f.enemies = [Enemy(f.x, f.y)]
        g.step(self.keys)
        self.assertEqual(g.scene, "over")
        g.draw(self.surface)
        g.key("return")
        self.assertEqual(g.flight.lives, 3)

    def test_window_loop(self):
        with patch("pygame.event.get", return_value=[pg.event.Event(pg.QUIT)]):
            main()
