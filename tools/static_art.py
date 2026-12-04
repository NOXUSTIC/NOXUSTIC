"""Build the static animated assets (run once, committed to assets/).

    python tools/static_art.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixlib import Canvas, save_gif, text_width  # noqa: E402
from sprites import ICONS, ground_strip, robot_frame, robot_bob, ROBOT_PAL  # noqa: E402

KEY = (255, 0, 255)  # transparent colour
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")


def hotbar():
    W, H = 200, 50
    frames = []
    x0 = (W - (9 * 20 + 2)) // 2
    for sel, (name, desc, _, _) in enumerate(ICONS):
        c = Canvas(W, H, KEY)
        # tooltip
        tw = max(text_width(name), text_width(desc)) + 10
        tx = (W - tw) // 2
        c.rect(tx, 0, tw, 23, (0, 229, 255))
        c.rect(tx + 1, 1, tw - 2, 21, (10, 14, 26))
        c.rect(tx + 1, 1, tw - 2, 1, (0, 120, 140))
        c.text((W - text_width(name)) // 2, 4, name, (255, 255, 255), shadow=(60, 60, 80))
        c.text((W - text_width(desc)) // 2, 13, desc, (150, 220, 235))
        # hotbar
        hy = 26
        c.rect(x0, hy, 9 * 20 + 2, 22, (24, 26, 32))
        for i, (_, _, rows, pal) in enumerate(ICONS):
            sx = x0 + 1 + i * 20
            c.rect(sx, hy + 1, 20, 20, (70, 74, 84))
            c.rect(sx + 1, hy + 2, 18, 18, (44, 47, 56))
            w = max(len(r) for r in rows)
            h = len(rows)
            c.sprite(sx + 1 + (18 - w) // 2, hy + 2 + (18 - h) // 2, rows, pal)
        sx = x0 + 1 + sel * 20
        for d, col in ((0, (255, 255, 255)), (1, (0, 229, 255))):
            c.rect(sx - 1 + d, hy - 1 + d, 22 - 2 * d, 1, col)
            c.rect(sx - 1 + d, hy + 20 - d, 22 - 2 * d, 1, col)
            c.rect(sx - 1 + d, hy - 1 + d, 1, 22 - 2 * d, col)
            c.rect(sx + 20 - d, hy - 1 + d, 1, 22 - 2 * d, col)
        frames.append(c)
    save_gif(frames, os.path.join(OUT, "hotbar.gif"), 4, [1400] * len(frames), transparent=KEY)


def divider():
    W, H = 320, 28
    ground = ground_strip(W, 1, seed=3)
    frames = []
    n = 42
    for f in range(n):
        c = Canvas(W, H, KEY)
        c.blit(ground, 0, 18)
        x = f * 8 - 16
        c.sprite(x, 1 + robot_bob(f), robot_frame(f, blink=f % 14 == 0), ROBOT_PAL)
        frames.append(c)
    save_gif(frames, os.path.join(OUT, "divider.gif"), 3, [90] * n, transparent=KEY)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hotbar()
    divider()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
