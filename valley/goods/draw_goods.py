"""Summer valley inventory. Run `python draw_goods.py` with Pillow to rebuild.

All coordinates are in native pixels. There are no interpolated edges, imported
assets or fonts. Use --proof during art direction for a dual-background sheet.
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
SIZE = 32


def ramp(hexes):
    return ['#' + h for h in hexes.split()]


# The dark end of each ramp carries local colour into the outlines.
ink = '#292029'
w = ramp('37232a 573036 794139 a55a37 c88044 e5a55a ffce7a fff1ae')
g = ramp('46242a 783832 aa5528 d98626 f5b936 ffdd5c fff49d fffde5')
l = ramp('4a3030 725044 a77752 c79563 e3b880 f0d499 ffe9be fff9dc')
r = ramp('40222e 6b2631 962c33 be3934 e3583d f47e4e ffa476 ffd89c')
f = ramp('1b2e2d 254330 35583a 4b7f3b 75a43f a4c946 d3e969 f7fa9d')
t = ramp('122b33 11423f 176450 13915b 23bd72 65e492 abffb5 efffe0')
b = ramp('192033 243552 2d4e71 376a91 4e86a8 7dafc4 a2d2d7 e5f4de')
c = ramp('171e40 253463 254fa2 257ed0 2eace9 4ad7f6 94faff e7ffff')


class Sprite:
    def __init__(self, size=SIZE):
        self.im = Image.new('RGBA', (size, size))
        self.d = ImageDraw.Draw(self.im)

    def dot(self, colour, *coords):
        self.d.point(coords, fill=colour)

    def line(self, colour, *coords):
        self.d.line(coords, fill=colour)

    def box(self, colour, x0, y0, x1, y1):
        self.d.rectangle((x0, y0, x1, y1), fill=colour)

    def oval(self, colour, x0, y0, x1, y1):
        self.d.ellipse((x0, y0, x1, y1), fill=colour)

    def poly(self, colour, *coords):
        self.d.polygon(coords, fill=colour)

    def stamp(self, x, y, palette, grid):
        for v, row in enumerate(grid.split()):
            for u, digit in enumerate(row):
                if digit != '.':
                    self.dot(palette[int(digit)], x + u, y + v)

    def outline(self, colour):
        alpha = self.im.getchannel('A')
        result = Image.new('RGBA', self.im.size)
        for p in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            result.paste(colour, p + (p[0]+self.im.width, p[1]+self.im.height), alpha)
        result.alpha_composite(self.im)
        return result

    def paste(self, piece, x, y):
        self.im.alpha_composite(piece, (x, y))


def apple(s, x, y, colours=r):
    s.stamp(x, y, colours, '''
        .00.00.
        0545440
        5675432
        4554331
        3443321
        .12321.
    ''')
    s.stamp(x + 2, y - 1, f, '2.54 243.')


def greens(s, x, y):
    s.stamp(x, y, f, '''
        ...11....
        .1154211.
        154342561
        465634442
        353545361
        .2346542.
        ..13421..
    ''')


def shop():
    s = Sprite()
    # Oak uprights and the shady interior of the stall.
    s.box(w[0], 4, 9, 27, 26)
    s.box(w[1], 5, 13, 26, 21)
    for x in [4, 24]:
        s.box(w[2], x, 12, x+3, 29)
        s.line(w[5], x, 14, x, 27)
        s.line(w[4], x+1, 14, x+1, 28)
        s.line(w[0], x+3, 14, x+3, 28)
        s.line(w[1], x, 28, x+3, 28)
    s.line(w[3], 7, 17, 10, 14, 20, 14, 23, 17)
    s.dot(w[6], 4, 15, 4, 16, 24, 15)
    # Display: bounded, separate produce clusters under the canvas.
    greens(s, 10, 14)
    apple(s, 18, 15, g)
    apple(s, 6, 16)
    apple(s, 14, 17)
    s.box(w[0], 3, 20, 28, 27)
    for y in [23, 26]:
        s.box(w[3], 4, y-1, 27, y)
        s.line(w[4], 4, y-1, 24, y-1)
        s.line(w[5], 5, y-1, 12, y-1)
        s.dot(w[2], 9, y, 21, y, 22, y)
    for x in [5, 24]:
        s.box(w[1], x, 21, x+2, 27)
        s.box(w[4], x, 22, x+1, 26)
        s.dot(w[6], x, 22, x, 25)
    s.box(w[1], 2, 19, 29, 21)
    s.line(w[6], 2, 19, 29, 19)
    s.line(w[4], 2, 20, 29, 20)
    s.dot(w[7], 3, 19, 4, 19, 8, 19, 18, 19)
    # Hanging carved sign with a sheaf of grain.
    s.box(w[0], 11, 21, 20, 27)
    s.box(f[1], 12, 22, 19, 26)
    s.line(f[3], 12, 22, 19, 22)
    s.stamp(13, 22, g, '....5. .6.65. .46564 ..55.. .4....')
    # Draped red canvas in seven strips, each casting its own shadow.
    s.box(w[1], 5, 2, 26, 5)
    s.line(r[6], 6, 2, 25, 2)
    for i in range(7):
        x = 2 + i * 4
        top = 5 + i * 3
        pal = ([r[0], r[1], r[2], r[2], r[3], r[4], r[5]] if i % 2 == 0
               else [l[1], l[2], l[3], l[4], l[6], l[7], l[7]])
        s.poly(pal[4], top, 3, top+3, 3, x+3, 10, x, 10)
        s.line(pal[6], top, 3, x, 9)
        s.line(pal[5], top+1, 3, x+1, 8)
        s.line(pal[3], top+2, 6, x+3, 9)
        s.line(pal[6], x, 9, x+2, 9)
        s.box(pal[3], x, 10, x+3, 12)
        s.line(pal[1], x+3, 10, x+3, 12)
        s.line(pal[4], x, 10, x+2, 10)
        s.line(pal[5], x, 11, x+1, 11)
        s.line(pal[2], x+1, 13, x+2, 13)
        s.line(w[0], x+1, 14, x+2, 14)
    return s.outline(ink)


def wheel():
    s = Sprite(11)
    s.oval(ink, 0, 0, 10, 10)
    s.oval(w[3], 1, 1, 9, 9)
    s.oval(w[0], 2, 2, 8, 8)
    s.line(w[4], 2, 2, 8, 8)
    s.line(w[4], 2, 8, 8, 2)
    s.line(w[3], 5, 1, 5, 9)
    s.line(w[3], 1, 5, 9, 5)
    s.line(w[5], 1, 4, 1, 3, 3, 1, 6, 1)
    s.oval(ink, 3, 3, 7, 7)
    s.oval(g[3], 4, 4, 6, 6)
    s.dot(g[6], 4, 5, 5, 4)
    return s.im


def market():
    s = Sprite()
    # Twin wooden wheels, side rails and a projecting pair of handles.
    s.line(w[2], 19, 20, 23, 20, 28, 15, 30, 15)
    s.line(w[4], 19, 19, 23, 19, 28, 14, 30, 14)
    s.box(w[1], 3, 13, 24, 22)
    s.line(w[3], 20, 19, 25, 19, 28, 16, 30, 16)
    s.line(w[6], 26, 18, 28, 16, 30, 16)
    s.line(w[2], 4, 23, 20, 23)
    # Upright leeks and two long carrots behind the apples.
    s.stamp(4, 2, f, '''
        ..3.....2
        .652..14.
        .462.34.5
        3.42.5.43
        53.34453.
        .43434...
        ..342....
        ..252....
    ''')
    s.poly(g[2], 5, 9, 8, 8, 12, 15, 8, 16)
    s.line(r[5], 5, 9, 9, 15)
    s.line(g[4], 6, 9, 9, 14)
    greens(s, 11, 6)
    greens(s, 17, 8)
    apple(s, 8, 9)
    apple(s, 14, 10, g)
    apple(s, 2, 11, g)
    apple(s, 19, 11)
    # Three angled planks with iron straps and brass nail heads.
    s.poly(w[0], 1, 14, 26, 14, 24, 22, 3, 22)
    for x, y in [(1, 14), (2, 17), (3, 20)]:
        s.box(w[3], x, y, 27-x, y+1)
        s.line(w[5], x, y, 25-x, y)
        s.line(w[4], x+5, y+1, 19, y+1)
        s.dot(w[6], x+1, y, 10, y, 11, y)
        s.dot(w[2], 16, y+1, 17, y+1, 22, y+1)
    for x in [5, 20]:
        s.box(w[1], x, 14, x+2, 21)
        s.box(w[3], x, 14, x+1, 21)
        s.line(w[5], x, 14, x, 19)
        s.dot(w[7], x, 15, x, 18)
    s.paste(wheel(), 2, 19)
    s.paste(wheel(), 15, 19)
    return s.outline(ink)


def talent():
    s = Sprite()
    # Silver-gilt compass with four chased bronze lugs.
    s.oval(g[3], 12, 1, 19, 8)
    s.oval(ink, 13, 2, 18, 7)
    s.oval((0, 0, 0, 0), 14, 3, 17, 6)
    s.line(g[7], 13, 2, 15, 1, 17, 1)
    for x, y in [(4, 6), (24, 6), (4, 24), (24, 24)]:
        s.stamp(x, y, g, '2332 4652 3542 2121')
    s.oval(g[1], 3, 4, 28, 29)
    s.oval(g[4], 3, 4, 28, 28)
    s.oval(g[6], 4, 4, 26, 25)
    s.oval(g[2], 5, 6, 26, 27)
    s.oval(g[4], 6, 7, 25, 26)
    s.oval(t[0], 7, 8, 24, 25)
    s.oval(t[1], 8, 9, 23, 24)
    s.oval(t[2], 9, 10, 22, 23)
    s.line(g[7], 4, 14, 5, 11, 9, 7)
    s.line(g[3], 24, 26, 27, 22)
    s.line(g[6], 24, 25, 27, 21)
    for x, y in [(10, 10), (21, 10), (10, 23), (21, 23)]:
        s.dot(g[5], x, y)
    for x, y in [(14, 4), (14, 26), (1, 15), (27, 15)]:
        s.stamp(x, y, g, '.44. 5763 4542 .21.')
    s.line(g[1], 7, 17, 23, 17)
    s.line(g[1], 16, 9, 16, 24)
    s.poly(g[5], 7, 16, 14, 15, 15, 9, 17, 15, 24, 16, 17, 18, 16, 24, 14, 18)
    # A faceted emerald doubles as the offset needle.
    s.poly(t[0], 9, 24, 12, 14, 22, 9, 19, 19)
    s.poly(t[4], 10, 23, 13, 14, 21, 10, 18, 19)
    s.poly(t[5], 13, 14, 21, 10, 16, 16)
    s.poly(t[2], 11, 22, 16, 16, 18, 19)
    s.line(t[6], 11, 20, 13, 14, 19, 11)
    s.line(t[1], 17, 17, 21, 10)
    s.stamp(14, 14, g, '.11. 1762 1542 .22.')
    s.dot(t[7], 14, 13, 15, 13, 13, 14)
    return s.outline(ink)


def wardrobe():
    s = Sprite()
    s.poly(b[1], 11, 4, 20, 4, 26, 7, 28, 11, 30, 22, 25, 24,
           23, 19, 24, 27, 19, 28, 16, 28, 13, 28, 7, 27, 8, 18,
           6, 24, 1, 22, 3, 11, 5, 7)
    s.poly(b[4], 10, 5, 5, 7, 3, 12, 2, 20, 6, 21, 8, 13)
    s.poly(b[3], 20, 5, 26, 7, 28, 11, 30, 21, 25, 22, 23, 14)
    s.poly(b[3], 9, 7, 22, 7, 21, 12, 23, 26, 18, 27, 15, 26, 8, 26)
    s.poly(b[4], 9, 6, 14, 11, 13, 23, 9, 24)
    s.poly(b[2], 18, 12, 21, 8, 22, 20, 23, 26, 19, 26, 18, 23)
    s.line(b[5], 2, 18, 4, 10, 6, 7, 9, 6)
    s.line(b[5], 22, 6, 25, 7, 26, 9)
    s.line(b[6], 4, 11, 5, 9, 7, 7)
    s.line(b[5], 10, 12, 10, 15)
    s.line(b[2], 5, 18, 8, 13, 7, 10)
    s.line(b[1], 23, 11, 24, 15, 27, 18)
    s.line(b[2], 26, 14, 27, 16)
    s.line(b[1], 8, 22, 12, 20)
    s.line(b[1], 19, 20, 22, 22)
    s.line(b[5], 9, 21, 12, 19)
    s.line(b[4], 19, 19, 22, 21)
    s.line(b[0], 15, 13, 15, 26)
    s.line(b[5], 14, 13, 14, 25)
    s.line(w[4], 8, 26, 13, 27, 15, 26, 18, 27, 23, 26)
    for x in [1, 25]:
        yy = 0 if x == 1 else 1
        s.poly(l[2], x, 20+yy, x+5, 21-yy, x+5, 24-yy, x, 23+yy)
        s.line(l[6], x, 20+yy, x+5, 21-yy)
        s.line(l[4], x, 21+yy, x+4, 22-yy)
        s.dot(l[7], x+1, 20+yy)
    # Stiff, turned-out linen collar with an inset doublet.
    s.poly(l[3], 10, 3, 13, 2, 18, 2, 21, 3, 18, 9, 15, 14, 12, 9)
    s.box(w[0], 12, 4, 19, 6)
    s.poly(l[5], 13, 6, 18, 6, 15, 12)
    s.line(l[2], 14, 7, 15, 10)
    s.poly(l[6], 11, 3, 9, 5, 9, 9, 12, 9, 14, 11, 13, 7)
    s.poly(l[4], 20, 3, 22, 5, 22, 9, 19, 9, 16, 12, 18, 7)
    s.line(l[7], 9, 6, 11, 3, 13, 2, 18, 2)
    s.line(l[6], 17, 10, 20, 4)
    s.line(l[2], 9, 9, 12, 9, 15, 13, 18, 9, 22, 9)
    for y in [14, 18, 22]:
        s.stamp(15, y, g, '64 31')
    s.stamp(18, 13, g, '5.6 .5. .3.')
    return s.outline(b[0])


def coin():
    s = Sprite()
    # Slightly turned brass coin. The rim and relief share the same light.
    s.oval(g[1], 2, 3, 29, 29)
    s.oval(g[3], 3, 3, 29, 28)
    for x, y in [(8, 26), (11, 27), (14, 27), (17, 27), (20, 26),
                 (23, 25), (25, 23), (27, 20), (28, 17), (28, 14)]:
        s.line(g[2], x, y-1, x+1, y+1)
    s.oval(g[4], 2, 2, 27, 27)
    s.oval(g[5], 2, 2, 26, 26)
    s.oval(g[6], 2, 2, 24, 24)
    s.oval(g[3], 4, 4, 25, 25)
    s.oval(g[1], 5, 5, 24, 24)
    s.oval(g[4], 6, 6, 24, 24)
    s.oval(g[3], 6, 6, 22, 22)
    s.line(g[7], 3, 11, 4, 8, 8, 4, 12, 3)
    s.line(g[6], 18, 26, 21, 25, 24, 22)
    s.dot(g[7], 13, 3, 7, 5, 6, 6, 5, 7, 4, 9)
    s.line(g[2], 8, 11, 11, 8, 16, 7)
    # Hand-cut sunburst mint mark.
    s.stamp(8, 7, g, '''
        ......5......
        .....561.....
        .....641.....
        ....56421....
        ....65421....
        ..567542211..
        5677654332211
        .15665432211.
        ..11644211...
        ....16421....
        ....15421....
        .....142.....
        .....141.....
        ......1......
    ''')
    s.dot(g[6], 8, 18, 11, 21, 18, 21, 21, 18, 21, 11, 18, 8)
    return s.outline(g[0])


def seedbag():
    s = Sprite()
    # Open canvas, with sunflower kernels peeking out of the rolled hem.
    s.poly(w[2], 3, 8, 8, 5, 20, 2, 23, 3, 24, 10, 28, 17, 29, 25,
           26, 27, 13, 30, 8, 29, 5, 25, 4, 21, 6, 12)
    s.poly(l[4], 5, 9, 21, 5, 23, 14, 26, 18, 27, 23, 24, 26, 14, 28,
           8, 28, 6, 24, 5, 21, 7, 15)
    s.poly(l[5], 7, 12, 17, 10, 19, 19, 10, 26, 7, 26, 6, 21, 8, 17)
    s.poly(l[3], 23, 13, 26, 17, 28, 22, 26, 26, 18, 27, 24, 23)
    s.line(l[2], 9, 25, 13, 28, 15, 28, 22, 26)
    s.line(l[6], 6, 22, 7, 17, 9, 14)
    s.line(l[2], 10, 11, 11, 15)
    s.line(l[2], 19, 9, 22, 12)
    s.dot(l[6], 9, 19, 8, 22, 11, 26, 19, 25, 23, 16, 9, 16, 7, 24)
    s.dot(l[2], 26, 20, 26, 22, 23, 24, 15, 27, 25, 18)
    for x, y in [(4, 5), (10, 4), (16, 2), (8, 6), (14, 5), (19, 3)]:
        s.stamp(x, y, w, '..3. .562 5642 3431 .21.')
    s.poly(w[0], 3, 9, 22, 4, 24, 5, 23, 8, 6, 13, 3, 12)
    s.poly(l[3], 3, 9, 22, 4, 23, 5, 23, 7, 6, 12, 3, 11)
    s.line(l[7], 3, 9, 22, 4)
    s.line(l[5], 4, 10, 22, 5)
    s.line(w[3], 8, 11, 20, 8)
    # Hand-blocked two-leaf emblem on a square patch of unbleached linen.
    s.poly(l[2], 10, 15, 21, 12, 24, 22, 13, 26)
    s.poly(l[7], 10, 15, 21, 12, 23, 21, 13, 24)
    s.stamp(12, 14, f, '''
        .......33.
        ......352.
        .....3642.
        34...542..
        2653.12...
        .24422....
        ...122....
        .....2....
        ....111...
    ''')
    s.stamp(2, 27, w, '..2. .562 5432 321.')
    s.stamp(26, 28, w, '..43. .6531 4421.')
    return s.outline(w[0])


def basket():
    s = Sprite()
    # Bent willow handle and inner edge.
    s.oval(w[2], 5, 2, 26, 26)
    s.oval(w[5], 5, 2, 25, 25)
    s.oval(w[1], 6, 3, 25, 26)
    s.oval((0, 0, 0, 0), 8, 5, 23, 25)
    s.line(w[6], 7, 7, 10, 4, 13, 3, 16, 3)
    s.dot(w[7], 9, 5, 10, 4, 12, 3)
    s.box(w[1], 3, 16, 28, 21)
    s.oval(w[2], 3, 12, 28, 20)
    greens(s, 12, 8)
    greens(s, 19, 9)
    s.stamp(1, 5, f, '''
        ..32..4..
        3.54.64.3
        542445.43
        .4323345.
        .253443..
        ...222...
    ''')
    s.poly(r[2], 4, 11, 8, 9, 12, 11, 16, 19, 10, 20, 5, 15)
    s.poly(r[5], 4, 11, 8, 10, 10, 11, 13, 18, 11, 19, 6, 15)
    s.line(g[4], 5, 11, 9, 16)
    s.line(g[6], 5, 12, 7, 11)
    s.line(r[3], 8, 14, 10, 13)
    apple(s, 22, 13, g)
    apple(s, 11, 12)
    apple(s, 17, 14)
    greens(s, 2, 14)
    # Stagger the weave instead of using a repeated flat grid.
    s.poly(w[1], 2, 18, 29, 18, 26, 26, 23, 29, 8, 29, 5, 26)
    for row in range(4):
        y = 21 + 2 * row
        for x in range(4+row, 28-row):
            offset = (x + row * 2) % 5
            light = 1 if x < 13 else -1 if x > 22 else 0
            colour = (4, 5, 4, 3, 2)[offset] + light
            s.dot(w[colour], x, y)
            s.dot(w[max(colour-2, 1)], x, y+1)
    s.box(w[0], 2, 17, 29, 20)
    for x in range(2, 30):
        s.dot(w[5 if x % 4 else 3], x, 17)
        s.dot(w[6 if x % 4 == 0 else 4], x, 18)
        s.dot(w[2 if x % 4 == 1 else 3], x, 19)
    s.line(w[7], 3, 17, 6, 17)
    s.line(w[4], 10, 29, 20, 29)
    return s.outline(ink)


def wheat():
    s = Sprite()
    # Bracts and long awns of a single, unbound golden ear.
    s.line(f[2], 3, 29, 23, 9)
    s.line(g[2], 4, 29, 24, 9)
    s.line(g[5], 3, 28, 24, 7)
    s.poly(f[2], 7, 26, 3, 22, 2, 15, 3, 11, 8, 18)
    s.poly(f[4], 6, 24, 3, 20, 3, 13, 6, 17)
    s.line(f[6], 3, 13, 5, 21, 7, 25)
    s.poly(f[2], 7, 25, 13, 23, 18, 23, 23, 20, 18, 26, 14, 27)
    s.line(f[4], 9, 25, 14, 26, 18, 25, 21, 22)
    s.line(f[6], 9, 25, 17, 24)
    for i in range(4):
        x, y = 8 + i * 3, 14 - i * 3
        s.line(g[3], x+1, y+3, x, y-3)
        s.line(g[4], x+6, y+6, min(30, x+12), y+4)
        s.stamp(x, y, g, '4... 652. 5652 4552 .432 .342 ..31')
        s.stamp(x+4, y+2, g, '...4562 .565542 465432. 43211..')
    s.line(g[5], 23, 8, 29, 2)
    s.stamp(21, 3, g, '....55 ...563 ..6763 .56642 45532. 3432.. 221...')
    s.dot(g[7], 24, 5, 23, 6, 15, 10, 19, 11, 12, 13)
    return s.outline(w[0])


def purse():
    s = Sprite()
    s.poly(g[2], 10, 10, 8, 5, 8, 3, 12, 4, 15, 2, 18, 2, 20, 4,
           24, 3, 23, 7, 20, 10, 27, 16, 29, 22, 28, 26, 24, 29, 9, 29,
           5, 27, 3, 23, 4, 19, 7, 14)
    s.poly(g[4], 9, 4, 13, 5, 16, 2, 17, 6, 22, 4, 19, 10, 25, 17,
           26, 22, 24, 26, 15, 28, 8, 27, 4, 23, 6, 18, 11, 11)
    s.poly(g[5], 12, 11, 16, 11, 12, 17, 13, 26, 8, 25, 5, 22, 7, 17)
    s.poly(g[3], 16, 10, 20, 12, 24, 17, 27, 22, 23, 26, 20, 27, 21, 20)
    s.line(g[6], 5, 21, 7, 17, 11, 13)
    s.line(g[3], 13, 13, 11, 16)
    s.line(g[6], 13, 6, 15, 3, 17, 3)
    s.line(g[1], 17, 8, 19, 5)
    s.line(g[3], 13, 8, 11, 5)
    s.line(g[1], 22, 28, 26, 24, 27, 23, 28, 19)
    s.line(g[3], 8, 23, 12, 26, 16, 27)
    s.line(g[5], 11, 28, 16, 28)
    s.box(w[0], 10, 8, 20, 11)
    s.box(r[3], 10, 8, 20, 10)
    s.line(r[5], 10, 8, 18, 8)
    s.line(r[1], 11, 10, 20, 10, 24, 13, 24, 18)
    s.line(r[4], 21, 9, 23, 13, 23, 16)
    s.stamp(18, 7, r, '...233. .454.32 632.42. 45331.. 321.4..')
    s.stamp(22, 16, g, '.55 342 .2.')
    # Embossed brass coin sewn into the pouch.
    s.stamp(10, 14, g, '''
        ...22222...
        ..4776652..
        .472222241.
        46233533241
        36234543231
        35245654231
        34234543241
        24233533241
        .242222251.
        ..2456551..
        ...11111...
    ''')
    s.stamp(1, 26, g, '.6665. 543333 234432 .1111.')
    return s.outline(g[0])


def clover():
    s = Sprite()
    s.line(f[1], 16, 14, 15, 22, 17, 27, 21, 30)
    s.line(f[4], 16, 14, 16, 22, 18, 27, 22, 30)
    s.line(f[5], 17, 16, 17, 21, 19, 26, 23, 29)
    # Four asymmetric, folded, heart-shaped leaflets.
    leaf = Sprite(14)
    leaf.stamp(0, 0, f, '''
        ......4554....
        .....577654...
        .....5665542..
        ....45665443..
        .45643555442..
        567664255432..
        566556425432..
        455556532432..
        344455543232..
        .33444444322..
        ..2333334422..
        .....2222222..
    ''')
    for i, (x, y) in enumerate([(3, 2), (15, 2), (15, 14), (3, 14)]):
        leaflet = leaf.im.rotate(-90*i)
        if i in (1, 2):
            tones = dict(zip(f, [f[0], f[1], f[2], '#427c3b', '#5e9e3a', '#87bd49', '#b3d95a', '#daec83']))
            toned = Image.new('RGBA', leaflet.size)
            for u in range(14):
                for v in range(14):
                    rgba = leaflet.getpixel((u, v))
                    if rgba[3]:
                        ImageDraw.Draw(toned).point((u, v), tones['#%02x%02x%02x' % rgba[:3]])
            leaflet = toned
        s.paste(leaflet, x, y)
    s.stamp(13, 12, f, '23322 34632 46542 33432 22222')
    s.dot(f[7], 8, 4, 5, 8, 11, 3, 21, 4, 4, 18, 15, 14)
    return s.outline(f[0])


def crown():
    s = Sprite()
    # The crimson lining is visible in the spaces between the points.
    s.poly(r[1], 4, 12, 10, 9, 20, 9, 27, 13, 23, 21, 6, 21)
    s.poly(r[3], 5, 12, 11, 9, 16, 13, 22, 10, 26, 12, 22, 18, 8, 18)
    s.poly(g[2], 3, 10, 10, 15, 15, 5, 20, 15, 28, 10, 25, 26, 6, 26)
    s.poly(g[5], 3, 10, 10, 15, 15, 5, 20, 15, 28, 10, 25, 20, 6, 20)
    s.poly(g[3], 4, 11, 11, 17, 15, 8, 21, 17, 27, 12, 24, 20, 7, 20)
    s.line(g[6], 6, 18, 25, 18)
    s.line(g[1], 6, 20, 25, 20)
    s.box(g[4], 6, 21, 25, 24)
    s.line(g[5], 6, 21, 25, 21)
    s.line(g[6], 7, 24, 25, 24)
    s.line(g[1], 6, 26, 25, 26)
    s.line(g[3], 5, 25, 26, 25)
    for x, y in [(1, 7), (13, 3), (26, 7)]:
        s.stamp(x, y, g, '.555. 57654 66543 45322 .322.')
    for x in (7, 21):
        s.stamp(x, 21, t, '152 341 121')
    s.dot(g[7], 10, 21, 11, 21, 6, 18, 7, 18, 4, 13, 13, 10)
    s.stamp(10, 11, g, '''
        .....6.....
        ....675....
        ...66254...
        ..6521254..
        .652111254.
        65211111254
        .541111124.
        ..5411124..
        ...54214...
        ....542....
        .....2.....
    ''')
    s.stamp(12, 13, r, '...5... ..764.. .66432. 5544322 .43321. ..321.. ...1...')
    s.line(g[2], 12, 23, 18, 23)
    s.dot(g[7], 12, 16, 14, 14, 14, 5, 2, 8, 8, 24, 9, 24)
    return s.outline(g[0])


def bounty():
    s = Sprite()
    # Broad fan of stems, gathered together below the ripe ears.
    s.poly(g[2], 3, 8, 13, 4, 25, 6, 28, 10, 19, 21, 23, 28,
           18, 29, 13, 29, 8, 28, 12, 20)
    for i, x in enumerate([3, 6, 10, 13, 16, 19, 22, 25, 28]):
        middle = 12 + i
        s.line(g[1], x, 10, middle, 21, x//2 + 8, 29)
        s.line(g[4 if i < 5 else 3], x-1, 10, middle-1, 21, x//2 + 7, 28)
        s.dot(g[5], x//2+7, 28)
    for i, (x, y) in enumerate([(3, 5), (10, 2), (17, 3), (24, 5), (7, 8), (14, 6), (20, 8)]):
        s.line(g[3], x+1, y+5, x+1, y)
        s.line(g[4], x-1, y+4, x-2, y+1)
        s.line(g[4], x+3, y+4, x+4, y+1)
        s.stamp(x-1, y+1, g, '''
            ..6..
            .564.
            45425
            65254
            45342
            25424
            64254
            45332
            26524
            .4542
            ..31.
        ''')
    s.line(g[5], 4, 14, 9, 18)
    s.line(g[4], 26, 15, 22, 19)
    s.line(g[6], 11, 21, 9, 26)
    s.box(w[0], 10, 19, 21, 23)
    s.box(r[3], 10, 20, 21, 22)
    s.line(r[5], 10, 20, 17, 20)
    s.line(r[4], 11, 22, 20, 22)
    s.stamp(15, 19, r, '''
        .53..453
        65423542
        .432432.
        .235321.
        .43.231.
        32...421
        3.....21
    ''')
    return s.outline(g[0])


def crystal():
    s = Sprite()
    # Back crystals and a rough bed of slate with bright mineral veins.
    s.poly(c[2], 8, 24, 2, 13, 3, 8, 9, 10, 15, 20)
    s.poly(c[5], 3, 8, 8, 11, 4, 13)
    s.line(c[4], 4, 13, 10, 22)
    s.poly(c[1], 5, 14, 9, 11, 13, 21)
    s.line(c[6], 3, 9, 3, 12, 6, 16)
    s.poly(c[1], 16, 23, 21, 11, 28, 8, 29, 15, 23, 25)
    s.poly(c[4], 20, 20, 22, 12, 28, 8, 28, 15, 23, 22)
    s.poly(c[6], 23, 13, 28, 8, 27, 14)
    s.line(c[3], 26, 15, 21, 23)
    s.line(c[5], 24, 14, 21, 18)
    # Broad central formation, high-contrast bevels.
    s.poly(c[0], 11, 25, 8, 9, 14, 1, 21, 7, 20, 25)
    s.poly(c[3], 12, 24, 9, 9, 14, 2, 20, 7, 19, 24)
    s.poly(c[5], 9, 9, 14, 2, 15, 10)
    s.poly(c[6], 9, 9, 14, 2, 12, 10)
    s.poly(c[4], 14, 2, 20, 7, 15, 10)
    s.poly(c[2], 15, 11, 20, 8, 19, 22, 16, 24)
    s.poly(c[4], 10, 10, 14, 11, 15, 23, 13, 21)
    s.line(c[6], 10, 10, 12, 19)
    s.line(c[5], 14, 11, 15, 17)
    s.line(c[7], 10, 8, 13, 4)
    s.line(c[1], 16, 22, 19, 14)
    s.line(c[5], 17, 10, 19, 9)
    s.stamp(2, 20, b, '''
        ..54..................443..
        .4332..44.......45...43221.
        .332214532.....432..442221.
        5643224311.4631321244311152
        433221221256431121232211432
        321121112532214213311113321
        .2125531133113311211543321.
        ..12342113112111112233221..
        ....221111113332111121.....
        .........11111111..........
    ''')
    s.stamp(7, 18, c, '..5.. .6.5. .5453 .4232 53121')
    s.stamp(18, 16, c, '..46. .6532 54532 4432. 3421. 21...')
    s.dot(c[7], 12, 6, 11, 7, 15, 10, 27, 10, 5, 10)
    s.dot(g[5], 13, 25, 14, 25, 24, 23, 8, 27)
    return s.outline(c[0])


def gift():
    s = Sprite()
    # Burgundy wrapping, woven yellow satin and a green enamel brooch.
    s.poly(r[2], 4, 13, 27, 13, 27, 26, 19, 29, 4, 27)
    s.poly(r[4], 4, 15, 19, 17, 19, 28, 4, 26)
    s.poly(r[3], 4, 16, 8, 17, 18, 28, 4, 26)
    s.poly(r[1], 20, 18, 27, 15, 27, 17, 20, 20)
    s.line(r[5], 4, 15, 4, 25)
    s.line(r[6], 5, 17, 5, 22)
    s.line(r[2], 6, 26, 18, 28)
    s.line(r[1], 19, 16, 19, 28)
    s.box(g[2], 9, 15, 14, 27)
    s.box(g[4], 9, 16, 13, 27)
    s.line(g[6], 10, 16, 10, 27)
    s.line(g[5], 11, 16, 11, 25)
    s.line(g[1], 14, 17, 14, 27)
    s.line(g[3], 23, 17, 23, 27)
    s.line(g[4], 24, 17, 24, 27)
    s.line(g[2], 25, 16, 25, 26)
    s.poly(w[0], 2, 11, 12, 8, 29, 10, 29, 15, 19, 19, 2, 16)
    s.poly(r[4], 2, 11, 12, 8, 29, 10, 29, 14, 19, 18, 2, 15)
    s.poly(r[5], 2, 11, 12, 8, 29, 10, 19, 14)
    s.line(r[6], 2, 11, 19, 14, 29, 10)
    s.poly(r[2], 20, 15, 29, 11, 29, 14, 20, 18)
    s.poly(r[3], 2, 13, 18, 15, 18, 17, 2, 15)
    s.poly(g[4], 8, 12, 17, 9, 21, 9, 14, 13, 14, 17, 8, 16)
    s.line(g[6], 8, 12, 13, 13)
    s.line(g[5], 9, 13, 9, 16)
    s.poly(g[3], 10, 10, 15, 9, 26, 11, 26, 15, 23, 16, 23, 13)
    s.line(g[6], 18, 10, 24, 12)
    # Folded ribbon loops with red cloth visible through the openings.
    s.stamp(4, 3, g, '''
        ..5665...........554..
        .674554........565552.
        67422354......5622342.
        552...253....563...42.
        453....452..543...451.
        .4554232453542234531..
        ..23455445644454321...
        .....22322222221......
    ''')
    s.line(g[5], 13, 10, 8, 7)
    s.line(g[4], 18, 11, 25, 9)
    s.stamp(12, 8, t, '.1132. 246542 254321 .2331. ..11..')
    s.dot(g[7], 6, 4, 7, 4, 20, 5, 8, 12, 9, 12, 10, 19)
    s.dot(r[6], 7, 19, 16, 21, 17, 24, 6, 24, 21, 22)
    return s.outline(w[0])


ART = [shop, market, talent, wardrobe, coin, seedbag, basket, wheat,
       purse, clover, crown, bounty, crystal, gift]


def export():
    pieces = []
    for draw in ART:
        im = draw()
        assert im.size == (32, 32) and im.mode == 'RGBA'
        assert {a for _, a in im.getchannel('A').getcolors()} == {0, 255}
        im.save(OUT / (draw.__name__ + '.png'), optimize=True)
        pieces.append(im)
    if '--proof' in sys.argv:
        sheet = Image.new('RGB', (7 * 36, 4 * 36), '#1d3836')
        ImageDraw.Draw(sheet).rectangle((0, 72, 251, 143), '#fff0ce')
        for i, im in enumerate(pieces):
            for y in [2, 74]:
                sheet.paste(im, (2 + i % 7 * 36, y + i // 7 * 36), im)
        sheet.resize((1260, 720), Image.Resampling.NEAREST).save(OUT / 'proof.png')
    print(f'Exported {len(pieces)} native 32 x 32 inventory sprites.')


if __name__ == '__main__':
    export()
