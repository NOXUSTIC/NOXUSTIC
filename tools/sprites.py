"""Original pixel sprites: the NOX-1 robot, terrain blocks and hotbar icons."""
import random

from pixlib import Canvas

# ---------------------------------------------------------------- palette
GRASS = [(95, 168, 58), (78, 143, 44), (116, 192, 74), (88, 158, 52)]
DIRT = [(138, 90, 52), (111, 69, 38), (156, 106, 64), (124, 80, 46)]
STONE = [(125, 125, 125), (108, 108, 108), (140, 140, 140), (116, 116, 116)]
PCB = (34, 120, 72)
GOLD = (241, 194, 50)
LED = [(0, 229, 255), (0, 120, 140)]

# ---------------------------------------------------------------- robot
# NOX-1: boxy head + visor, orange chassis, tank treads.
ROBOT_BASE = [
    ".......r........",
    ".......k........",
    "...hhhhhhhhhh...",
    "...hvvvvvvvvh...",
    "...hveevveevh...",
    "...hvvvvvvvvh...",
    "...hhhhhhhhhh...",
    ".....kkkkkk.....",
    "..oooooooooooo..",
    ".hoOOOOOOOOOOoh.",
    ".hoOOgOOOOyOOoh.",
    ".hoOOOOOOOOOOoh.",
    ".h.oooooooooo.h.",
    "....kkkkkkkk....",
    "..tttttttttttt..",
    ".tTTTTTTTTTTTTt.",
    "..tttttttttttt..",
]
ROBOT_PAL = {
    "r": (255, 70, 70), "k": (40, 44, 52), "h": (200, 208, 220),
    "v": (22, 28, 40), "e": (0, 229, 255), "o": (196, 98, 20),
    "O": (242, 140, 40), "g": (90, 255, 120), "y": (255, 214, 0),
    "t": (55, 58, 66), "T": (90, 94, 104), "w": (160, 164, 172),
}


def robot_frame(i, blink=False):
    rows = [list(r) for r in ROBOT_BASE]
    # tread links scroll
    for x in range(2, 14):
        if (x + i) % 3 == 0:
            rows[15][x] = "w"
    # antenna light blinks
    if i % 4 >= 2:
        rows[0][7] = "k"
    if blink:
        rows[4] = list("...hvvvvvvvvh...")
        rows[4][5] = rows[4][6] = rows[4][9] = rows[4][10] = "e"
        rows[3] = list("...hvvvvvvvvh...")
    # chassis light toggles
    if i % 2:
        rows[10][5] = "O"
    return ["".join(r) for r in rows]


def robot_bob(i):
    return 1 if i % 2 else 0


# ---------------------------------------------------------------- terrain
def _noise_tile(rng, palette, w=10, h=10):
    c = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            c.px[y][x] = palette[rng.randrange(len(palette))] if rng.random() < .55 else palette[0]
    return c


def grass_tile(seed):
    rng = random.Random(seed)
    t = _noise_tile(rng, DIRT)
    for x in range(10):
        depth = 2 + (1 if rng.random() < .45 else 0) + (1 if rng.random() < .15 else 0)
        for y in range(depth):
            t.px[y][x] = GRASS[rng.randrange(4)] if y < depth - 1 else GRASS[1]
    return t


def dirt_tile(seed):
    return _noise_tile(random.Random(seed), DIRT)


def stone_tile(seed):
    return _noise_tile(random.Random(seed), STONE)


def circuit_tile(seed, lit=True):
    """Stone with PCB traces, gold pads and an LED: 'circuit ore'."""
    rng = random.Random(seed)
    t = _noise_tile(rng, STONE)
    y = rng.randrange(2, 5)
    for x in range(1, 7):
        t.px[y][x] = PCB
    for yy in range(y, y + 4):
        t.px[yy][6] = PCB
    for x in range(3, 9):
        t.px[y + 4][x] = PCB
    t.px[y][1] = GOLD
    t.px[y + 4][8] = GOLD
    t.px[y + 2][3] = GOLD
    t.px[y + 2][4] = GOLD
    t.px[8][2] = LED[0] if lit else LED[1]
    return t


def ground_strip(width, rows, seed=7, lit=True):
    """Ground made of 10px blocks. rows = number of block rows."""
    c = Canvas(width, rows * 10)
    rng = random.Random(seed)
    for bx in range(width // 10):
        c.blit(grass_tile(seed * 100 + bx % 16), bx * 10, 0)
        for r in range(1, rows):
            roll = rng.random()
            if r == 1:
                t = circuit_tile(bx * 7 + r, lit) if roll < .16 else dirt_tile(bx * 13 + r)
            else:
                t = circuit_tile(bx * 7 + r, lit) if roll < .22 else stone_tile(bx * 11 + r)
            c.blit(t, bx * 10, r * 10)
    return c


# ---------------------------------------------------------------- hotbar icons
ICONS = [
    ("MICROCONTROLLERS", "ESP32 · STM32 · ARDUINO", [
        "..s.s.s.s.s...",
        "..s.s.s.s.s...",
        "ssKKKKKKKKKss.",
        "..KwKKKKKKK...",
        "ssKKKKKKKKKss.",
        "..KKKcccKKK...",
        "ssKKKcccKKKss.",
        "..KKKcccKKK...",
        "ssKKKKKKKKKss.",
        "..KKKKKKKKK...",
        "ssKKKKKKKKKss.",
        "..s.s.s.s.s...",
        "..s.s.s.s.s...",
    ], {"s": (190, 196, 204), "K": (36, 38, 46), "w": (230, 230, 230), "c": (0, 200, 230)}),
    ("C / C++", "FIRMWARE · DRIVERS · LIBRARIES", [
        "..BBBBBBBBBB..",
        ".BbbbbbbbbbbB.",
        "BbbbbbbbbbbbbB",
        "BbbWWWbbbbbbbB",
        "BbWbbbbbbbbbbB",
        "BbWbbbWbbbWbbB",
        "BbWbbWWWbWWWbB",
        "BbWbbbWbbbWbbB",
        "BbWbbbbbbbbbbB",
        "BbbWWWbbbbbbbB",
        "BbbbbbbbbbbbbB",
        ".BbbbbbbbbbbB.",
        "..BBBBBBBBBB..",
    ], {"B": (28, 60, 130), "b": (60, 110, 200), "W": (240, 244, 255)}),
    ("PYTHON", "TOOLING · SIMULATION · CADQUERY", [
        "....BBBBB.....",
        "...BBwBBBB....",
        "...BBBBBBB....",
        ".......BBB....",
        "..BBBBBBBB.YY.",
        ".BBBBBBBBB.YYY",
        ".BBB......YYYY",
        ".BBB.YYYYYYYY.",
        "..BB.YYYYYYYY.",
        "......YYY.....",
        ".....YYYYYYY..",
        ".....YYYYwYY..",
        "......YYYYY...",
    ], {"B": (55, 110, 180), "Y": (255, 205, 60), "w": (255, 255, 255)}),
    ("PCB DESIGN", "KICAD · 6-LAYER · CHIP-LEVEL", [
        "GGGGGGGGGGGGGG",
        "GoggggggggggoG",
        "GgyyyyyggKKKgG",
        "GggggggyyKKKgG",
        "GgKKKgggyKKKgG",
        "GgKKKyyyyggggG",
        "GgKKKggggggggG",
        "GggyggggyyyygG",
        "GggyggggygggrG",
        "GggyyyyyyggggG",
        "GgggggggggggyG",
        "GoggggggggggoG",
        "GGGGGGGGGGGGGG",
    ], {"G": (20, 80, 45), "g": (40, 140, 80), "y": (241, 194, 50),
        "K": (30, 30, 36), "o": (12, 30, 20), "r": (255, 60, 60)}),
    ("ROBOTICS", "ARMS · ROVERS · DESK ROBOTS", [
        ".........kk.k.",
        "........k..k..",
        ".......jOO....",
        "......OOO.....",
        ".....OOO......",
        "....jOO.......",
        "....OO........",
        "....OO........",
        "....jO........",
        "....OO........",
        "...ssss.......",
        "..ssssss......",
        ".ssssssss.....",
    ], {"O": (242, 140, 40), "j": (40, 44, 52), "k": (180, 186, 196), "s": (90, 94, 104)}),
    ("CAD + 3D PRINTING", "CADQUERY · BAMBU P2S", [
        "......TT......",
        "....TTTTTT....",
        "..TTTTTTTTTT..",
        "TTTTTTTTTTTTTT",
        "LLTTTTTTTTTTRR",
        "LLLLTTTTTTRRRR",
        "LLLLLLTTRRRRRR",
        "LLLLLLLRRRRRRR",
        "LLLLLLLRRRRRRR",
        "LLLLLLLRRRRRRR",
        "..LLLLLRRRRR..",
        "....LLLRRR....",
        "......LR......",
    ], {"T": (255, 170, 80), "L": (230, 120, 30), "R": (170, 80, 15)}),
    ("WEB + APPS", "TYPESCRIPT · NODE · ANDROID", [
        "SSSSSSSSSSSSSS",
        "SrSySgSSSSSSSS",
        "SSSSSSSSSSSSSS",
        "DDDDDDDDDDDDDD",
        "DDDDDDDDDcDDDD",
        "DDDcDDDDcDcDDD",
        "DDcDDDDDcDDcDD",
        "DcDDDDDcDDDDcD",
        "DDcDDDcDDDDcDD",
        "DDDcDDcDDDcDDD",
        "DDDDDcDDDDDDDD",
        "DDDDDDDDDDDDDD",
    ], {"S": (150, 156, 170), "r": (255, 90, 90), "y": (255, 210, 60),
        "g": (90, 220, 110), "D": (24, 28, 40), "c": (0, 229, 255)}),
    ("GAME DEV", "GODOT · GDSCRIPT · MULTIPLAYER", [
        "..GGGGGGGGGG..",
        ".GGGGGGGGGGGG.",
        "GGGwGGGGGGrGGG",
        "GGwwwGGGGbGyGG",
        "GGGwGGGGGGgGGG",
        "GGGGGGGGGGGGGG",
        "GGGGG....GGGGG",
        ".GGG......GGG.",
    ], {"G": (110, 100, 170), "w": (240, 240, 250), "r": (255, 80, 80),
        "b": (80, 160, 255), "y": (255, 210, 60), "g": (90, 220, 110)}),
    ("ML + AI", "COMPUTER VISION · LLM AGENTS", [
        "....PPPPPP....",
        "..PPpPPPPpPP..",
        ".PPPPpPPpPPPP.",
        "PPpPPPpPPPPpPP",
        "PPPpPPPpPPpPPP",
        "PpPPPpPPpPPPpP",
        "PPPpPPPpPPPpPP",
        ".PPPPpPPPpPPP.",
        "..PPPPPpPPPP..",
        "....PPPPPPP...",
        "........cc....",
        "........cc....",
    ], {"P": (255, 150, 190), "p": (200, 80, 130), "c": (0, 229, 255)}),
]
