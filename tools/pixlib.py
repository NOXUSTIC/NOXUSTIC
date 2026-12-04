"""Tiny pixel-art toolkit shared by the profile generators.

Everything is drawn at a small "logical" resolution and scaled up with
nearest-neighbour so the README keeps a blocky, voxel-game look.
Only Pillow is needed (and only for GIF output).
"""

# ---------------------------------------------------------------- 5x7 font
_F = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.",
    "J": "..###|...#.|...#.|...#.|#..#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.....|..#..",
    ",": ".....|.....|.....|.....|.....|..#..|.#...",
    ":": ".....|..#..|.....|.....|.....|..#..|.....",
    ";": ".....|..#..|.....|.....|.....|..#..|.#...",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    "\\": "#....|#....|.#...|..#..|...#.|....#|....#",
    "-": ".....|.....|.....|.###.|.....|.....|.....",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.###.",
    "#": ".#.#.|#####|.#.#.|.#.#.|.#.#.|#####|.#.#.",
    "%": "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    "[": ".###.|.#...|.#...|.#...|.#...|.#...|.###.",
    "]": ".###.|...#.|...#.|...#.|...#.|...#.|.###.",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "=": ".....|.....|#####|.....|#####|.....|.....",
    ">": ".#...|..#..|...#.|....#|...#.|..#..|.#...",
    "<": "...#.|..#..|.#...|#....|.#...|..#..|...#.",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "'": "..#..|..#..|.....|.....|.....|.....|.....",
    '"': ".#.#.|.#.#.|.....|.....|.....|.....|.....",
    "*": ".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
    "|": "..#..|..#..|..#..|..#..|..#..|..#..|..#..",
    "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#",
    "$": "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
    "~": ".....|.....|.#...|#.#.#|...#.|.....|.....",
    "^": "..#..|.#.#.|#...#|.....|.....|.....|.....",
    "·": ".....|.....|.....|..#..|.....|.....|.....",
    "×": ".....|#...#|.#.#.|..#..|.#.#.|#...#|.....",
    "█": "#####|#####|#####|#####|#####|#####|#####",
    "▸": ".#...|.##..|.###.|.####|.###.|.##..|.#...",
    "♥": ".....|.#.#.|#####|#####|.###.|..#..|.....",
}
FONT = {k: [row for row in v.split("|")] for k, v in _F.items()}
GW, GH, ADV = 5, 7, 6  # glyph width/height and advance (1px gap)


def text_width(text, scale=1):
    return len(text) * ADV * scale - scale if text else 0


def glyph_pixels(text):
    """Yield (x, y) of lit pixels for a text string at scale 1."""
    for i, ch in enumerate(text.upper()):
        g = FONT.get(ch, FONT["?"])
        for y, row in enumerate(g):
            for x, c in enumerate(row):
                if c == "#":
                    yield i * ADV + x, y


# ---------------------------------------------------------------- canvas
class Canvas:
    """A minimal RGB pixel canvas (list of lists) with alpha-free drawing."""

    def __init__(self, w, h, fill=(0, 0, 0)):
        self.w, self.h = w, h
        self.px = [[fill] * w for _ in range(h)]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            row = self.px[yy]
            for xx in range(max(0, x), min(self.w, x + w)):
                row[xx] = c

    def text(self, x, y, text, c, scale=1, shadow=None, grad=None):
        """grad: list of colors per glyph row (7) for a chrome effect."""
        if shadow:
            for px, py in glyph_pixels(text):
                self.rect(x + px * scale + scale, y + py * scale + scale, scale, scale, shadow)
        for px, py in glyph_pixels(text):
            col = grad[py] if grad else c
            self.rect(x + px * scale, y + py * scale, scale, scale, col)

    def sprite(self, x, y, rows, pal):
        for yy, row in enumerate(rows):
            for xx, ch in enumerate(row):
                if ch != "." and ch in pal:
                    self.put(x + xx, y + yy, pal[ch])

    def blit(self, other, x, y, key=None):
        for yy in range(other.h):
            ty = y + yy
            if not 0 <= ty < self.h:
                continue
            srow, drow = other.px[yy], self.px[ty]
            for xx in range(other.w):
                tx = x + xx
                if 0 <= tx < self.w:
                    c = srow[xx]
                    if c != key:
                        drow[tx] = c

    def copy(self):
        c = Canvas(self.w, self.h)
        c.px = [row[:] for row in self.px]
        return c

    def to_image(self, scale=1):
        from PIL import Image
        img = Image.new("RGB", (self.w, self.h))
        img.putdata([c for row in self.px for c in row])
        if scale != 1:
            img = img.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return img


def save_gif(frames, path, scale, durations, transparent=None):
    """frames: list[Canvas]. All colours across frames must be < 256."""
    from PIL import Image
    colors = []
    seen = {}
    for f in frames:
        for row in f.px:
            for c in row:
                if c not in seen:
                    seen[c] = len(colors)
                    colors.append(c)
    if len(colors) > 256:
        raise ValueError(f"{path}: {len(colors)} colours > 256")
    flat = [v for c in colors for v in c] + [0] * (768 - 3 * len(colors))
    imgs = []
    for f in frames:
        im = Image.new("P", (f.w, f.h))
        im.putpalette(flat)
        im.putdata([seen[c] for row in f.px for c in row])
        if scale != 1:
            im = im.resize((f.w * scale, f.h * scale), Image.NEAREST)
        imgs.append(im)
    kw = dict(save_all=True, append_images=imgs[1:], loop=0,
              duration=durations, optimize=False, disposal=2 if transparent else 1)
    if transparent is not None:
        kw["transparency"] = seen[transparent]
    imgs[0].save(path, **kw)


# ---------------------------------------------------------------- SVG pixels
def svg_pixel_path(pixels):
    """pixels: iterable of (x, y) unit pixels -> compact path data merging runs."""
    rows = {}
    for x, y in pixels:
        rows.setdefault(y, set()).add(x)
    out = []
    for y in sorted(rows):
        xs = sorted(rows[y])
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
                continue
            out.append(f"M{start} {y}h{prev - start + 1}v1h-{prev - start + 1}z")
            if x is not None:
                start = prev = x
    return "".join(out)


def svg_text(x, y, text, color, scale=2, extra=""):
    """Pixel-font text as one SVG path, positioned at (x, y) in user units."""
    d = svg_pixel_path(glyph_pixels(text))
    if not d:
        return ""
    return (f'<path transform="translate({x} {y}) scale({scale})" '
            f'fill="{color}" d="{d}" {extra}/>')


def hexc(c):
    return "#%02x%02x%02x" % c


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
