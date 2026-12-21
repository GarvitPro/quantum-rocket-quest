import math

from .art import CARD, CYAN, DIM, GOLD, LINE, NAVY, WHITE, block, label, rocket
from .flight import C_PINK as PINK
from .flight import GAME_W, H
from .quantum import GATES

TASKS = [
    (
        "Unequal paths",
        "Give the lower path a 25% chance.",
        "Y applies a 60-degree rotation.",
        "Y",
    ),
    (
        "Phase shift",
        "Give |10> a positive imaginary amplitude of 0.707.",
        "H splits the ship. F turns its second amplitude by 90 degrees.",
        "HS",
    ),
    (
        "Interference",
        "Reach |10> using only H and Z.",
        "Split with H, flip the phase with Z, then recombine with H.",
        "HZH",
    ),
    (
        "Bell pair",
        "Create an equal superposition of |00> and |11>.",
        "H splits the ship. C flips the wing only on the lower path.",
        "HC",
    ),
]


def solved(q, index):
    a, b, c, d = q.vector.data
    return [
        abs(q.upper - 0.75) < 1e-7,
        abs(c - 1j / math.sqrt(2)) < 1e-7,
        q.probs[2] > 0.999999 and q.used <= set("HZ"),
        q.linked and abs(a - d) < 1e-7 and abs(b) + abs(c) < 1e-7,
    ][index]


def menu(s, planet, t):
    s.blit(planet, planet.get_rect(center=(878, 345)))
    rocket(s, 793, 418 + 8 * math.sin(t), PINK, 3.3, 24)
    label(s, "Q R Q    /    Q I S K I T   A R C A D E", 68, 59, 18, CYAN, True, True)
    label(s, "QUANTUM", 62, 110, 82, WHITE, True)
    label(s, "ROCKET QUEST", 62, 198, 72, CYAN, True)
    label(s, "Fly two paths. Shape the odds. Survive the collapse.", 69, 314, 21, DIM)
    for i, (key, title) in enumerate(
        [("ENTER", "Launch flight"), ("L", "Quantum lab"), ("B", "BB84 basis explorer")]
    ):
        y = 390 + i * 74
        block(s, (68, y, 400, 60), CYAN if not i else CARD)
        label(s, key, 88, y + 19, 18, NAVY if not i else CYAN, True, True)
        label(s, title, 177, y + 13, 22, NAVY if not i else WHITE, True)
    label(
        s,
        "WASD   Move      SPACE   Fire      P   Pause      ESC   Exit",
        68,
        658,
        17,
        DIM,
        False,
        True,
    )


def panel(s, q, counts=None, lab=False):
    x = GAME_W + 24
    block(s, (GAME_W, 0, 330, H), (14, 21, 42), 0)
    label(s, "STATEVECTOR", x, 24, 17, CYAN, True, True)
    label(s, "Ship + wing", x, 47, 30, WHITE, True)
    label(s, "STATE     AMPLITUDE       P", x, 108, 16, DIM, True, True)
    for i, (amp, p) in enumerate(zip(q.vector.data, q.probs)):
        y = 139 + i * 56
        color = PINK if i >= 2 else CYAN
        a, b = round(amp.real, 3) or 0.0, round(amp.imag, 3) or 0.0
        label(
            s, f"|{i:02b}>   {a:+.3f}{b:+.3f}i  {p:5.1%}", x, y, 17, WHITE, False, True
        )
        block(s, (x, y + 28, 280, 6), LINE)
        if p > 0.001:
            block(s, (x, y + 28, round(280 * p), 6), color)
    label(s, "LAST GATES", x, 372, 16, DIM, True, True)
    label(s, " ".join(q.history[-6:]) or "Ready", x, 399, 17, WHITE, True, True)
    if counts is not None:
        label(s, "256 SHOTS", x, 456, 17, GOLD, True, True)
        for i in range(4):
            label(
                s,
                f"|{i:02b}>    {counts.get(format(i, '02b'), 0):3d}",
                x,
                492 + 39 * i,
                20,
                WHITE,
                False,
                True,
            )
    elif lab:
        label(s, "SHIP BLOCH VECTOR", x, 453, 17, GOLD, True, True)
        for i, (axis, v) in enumerate(zip("XYZ", q.bloch)):
            y = 497 + 40 * i
            label(s, f"{axis}  {round(v, 2) or 0.0:+.2f}", x, y, 17, WHITE, True, True)
            block(s, (x + 97, y + 7, 180, 6), LINE)
            offset = round(v * 90)
            block(
                s,
                (x + 187 + min(0, offset), y + 5, max(2, abs(offset)), 10),
                CYAN if v >= 0 else PINK,
            )
        length = math.hypot(*q.bloch)
        label(s, f"Length   {length:.3f}", x, 627, 17, DIM, True, True)
        label(s, "Zero for a Bell pair", x, 661, 17, DIM, False, True)
    else:
        label(s, "FLIGHT MODE", x, 451, 16, DIM, True, True)
        mode = (
            "Linked cannons"
            if q.linked
            else "Twin fire"
            if q.split
            else "Plasma"
            if q.charge
            else "Pulse"
        )
        label(s, mode, x, 477, 25, GOLD, True)
        label(s, "UPPER PATH", x, 536, 16, CYAN, True, True)
        label(s, "LOWER PATH", x + 165, 536, 16, PINK, True, True)
        label(s, f"{q.upper:.1%}", x, 563, 24, WHITE, True)
        label(s, f"{1 - q.upper:.1%}", x + 165, 563, 24, WHITE, True)
        label(s, "H C   Link from |00>", x, 633, 17, DIM, False, True)
        label(s, "X     Swap ship paths", x, 662, 17, DIM, False, True)


def flight(s, f):
    s.set_clip((0, 0, GAME_W, H))
    for obj in f.bullets + f.enemies + f.particles:
        obj.draw(s)
    if f.invincible % 10 < 6:
        for y, color in f.lanes():
            rocket(s, f.x, y, color, 0.85)
    block(s, (0, 0, GAME_W, 58), NAVY, 0)
    label(
        s,
        f"SCORE  {f.score:06}      LEVEL  {f.level:02}      HULL  {f.lives}/3",
        24,
        18,
        19,
        CYAN,
        True,
        True,
    )
    label(s, "P  Pause", 736, 18, 18, DIM, False, True)
    if f.timer:
        label(s, f.notice, 320, 77, 20, GOLD, True)
    block(s, (0, H - 44, GAME_W, 44), NAVY, 0)
    label(
        s,
        "SPACE Fire   H Split   C CNOT   Y Rotate   Z/F Phase   M Measure   R Reset   L Lab",
        14,
        H - 31,
        16,
        DIM,
        False,
        True,
    )
    s.set_clip(None)
    panel(s, f.q)


def lab(s, q, index, counts):
    name, goal, hint, _ = TASKS[index]
    label(
        s, f"FLIGHT SCHOOL     /     0{index + 1} OF 04", 46, 42, 18, CYAN, True, True
    )
    label(s, name, 44, 81, 46, WHITE, True)
    label(s, goal, 46, 164, 22, WHITE)
    label(s, hint, 46, 208, 19, DIM)
    for i, (k, name) in enumerate(GATES.items()):
        x = 46 + 260 * (i % 3)
        y = 282 + (i // 3) * 88
        block(s, (x, y, 244, 72))
        label(s, "F" if k == "S" else k, x + 18, y + 15, 28, CYAN, True)
        label(s, name, x + 65, y + 21, 19, WHITE, True)
    if solved(q, index):
        label(s, "Target reached!    N   Next challenge", 46, 482, 23, GOLD, True)
    else:
        label(s, "Try the gates above. Watch the amplitudes change.", 46, 482, 20, DIM)
    label(
        s,
        "T    Sample 256 fresh copies       M    Measure this pair",
        46,
        567,
        18,
        CYAN,
        True,
        True,
    )
    label(
        s,
        "R    Reset      N    Next challenge      ESC    Back",
        46,
        625,
        18,
        DIM,
        False,
        True,
    )
    panel(s, q, counts, lab=True)


def bases(s, rows):
    label(s, "BB84    /    BASIS EXPLORER", 65, 48, 32, CYAN, True)
    label(
        s,
        "Alice prepares each bit in Z or X. Bob chooses a basis independently.",
        65,
        115,
        21,
    )
    label(
        s,
        "Matching bases reproduce the bit. Different bases give a random result.",
        65,
        151,
        21,
        DIM,
    )
    for i, row in enumerate([("BIT", "ALICE", "BOB", "READOUT", "SIFT")] + rows):
        y = 218 + 36 * i
        if i % 2:
            block(s, (65, y, 1040, 36), CARD, 4)
        for j, value in enumerate(row):
            label(
                s,
                value,
                90 + j * 205,
                y + 7,
                18,
                DIM if not i else CYAN if row[-1] == "KEEP" else WHITE,
                True,
                True,
            )
    label(
        s,
        "SPACE    New experiment           ESC    Back",
        65,
        654,
        19,
        GOLD,
        True,
        True,
    )
