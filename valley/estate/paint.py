"""Sunlit farm scenery. Run with Python 3 + Pillow to rebuild the four native sprites."""
from pathlib import Path
from random import Random
from math import sin, cos, pi, sqrt
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
rng = Random()
rand, pick = rng.randint, rng.choice


def canvas(w, h, seed):
    global image, pen
    rng.seed(seed)
    image = Image.new('RGBA', (w, h))
    pen = ImageDraw.Draw(image)


def export(name):
    image.save(ROOT / (name + '.png'), optimize=True)


def p(c, *points):
    pen.polygon(points, fill='#' + c)


def b(c, x, y, X, Y):
    pen.rectangle((x, y, X, Y), fill='#' + c)


def l(c, *points, w=1):
    pen.line(points, fill='#' + c, width=w)


def dot(c, x, y):
    pen.point((x, y), fill='#' + c)


def mark(c, x, y, wide=2):
    l(c, x, y, x + wide - 1, y)


# Deep green/violet underside through yellow-lit tips. No interpolated hues.
FOREST = '233e4c 225452 2d7054 489051 71aa4d 9bc44b c7d857 efe784'.split()
OLIVE = '29404c 305a46 527b46 759742 92b747 b5ce52 dce369 fbed94'.split()
JADE = '223853 244755 286159 36855e 4f9c58 7fbe56 aed861 e6f38a'.split()
WOOD = '39293e 573542 7c4540 9b5743 bd744b d59660 f7bf77 ffe5a1'.split()
PINK = '6b3245 a04457 de5d63 ff8b79 ffd2a0'.split()
WHITE = '49526a 8e8090 dac7ae fff0c8 fffcdc'.split()
GOLD = '853b32 c65c2d ee8a2d ffba39 fff083'.split()


def turf(x, y, size=7, colors=FOREST, shade=0):
    for _ in range(size):
        a = x + rand(-size, size)
        h = rand(2, size + 1)
        dx = rand(-h, h)
        cc = rand(1, 4) + shade
        l(colors[cc], a, y, a + dx // 2, y - h // 2, a + dx, y - h)
        mark(colors[cc + 1], a + dx, y - h, pick((1, 1, 2)))


def florets(x, y, width, n, palette):
    for _ in range(n):
        a, v = x + rand(-width, width), y + rand(-2, 2)
        mark(palette[0], a, v + 1, 2)
        mark(palette[2], a, v, pick((1, 2, 3)))
        dot(pick(palette[3:]), a, v - 1)


def shrub(x, y, r, colors=OLIVE):
    p(colors[1], x-r, y, x-r+2, y-r//2, x, y-r, x+r, y-r//3, x+r, y)
    for i in range(3):
        for _ in range(r * 2):
            a = rand(-r, r)
            v = y - i * r // 3 + abs(a) // 3 + rand(-3, 1) - 1
            col = i * 2 + rand(0, 2)
            mark(colors[col], x + a, v, rand(1, 4))
            if rand(0, 2):
                mark(colors[col + 1], x + a + 1, v - 1)


def ivy(x, y, n):
    for _ in range(n):
        dx = rand(-2, 2)
        l(FOREST[0], x, y, x + dx, y + 2)
        for j in range(rand(2, 4)):
            ax, ay = x + rand(-3, 3), y + rand(-1, 1)
            mark(FOREST[rand(0, 2)], ax, ay + 1, 3)
            mark(FOREST[rand(3, 6)], ax, ay)
        x += dx
        y += rand(1, 3)


def barrel(x, y):
    b(WOOD[0], x - 5, y - 11, x + 5, y - 1)
    b(WOOD[0], x - 4, y - 12, x + 4, y)
    for i, k in enumerate([4, 5, 3, 5, 4, 2, 3, 2, 1]):
        l(WOOD[k], x-4+i, y-10, x-4+i, y-1)
    for k in [-9, -3]:
        mark('39374b', x-5, y+k, 11)
        mark('9d9691', x-4, y+k, 4)
    mark('e5a966', x-4, y-11, 8)
    mark('66363b', x-3, y-11, 6)


def fence(x, y, count, step, slope):
    end, base = x + (count - 1) * step, y + slope * (count - 1)
    for v in [-9, -5]:
        l(WOOD[1], x, y + v + 1, end, base + v + 1, w=3)
        l(WOOD[4], x, y + v, end, base + v)
        l(WOOD[6], x, y + v - 1, end, base + v - 1)
    for j in range(count):
        a, v = x + step * j, y + slope * j
        b(WOOD[1], a-2, v-13, a+2, v)
        b(WOOD[4], a-1, v-14, a+1, v-1)
        l(WOOD[6], a-1, v-13, a-1, v-3)
        mark(WOOD[7], a-1, v-14, 3)
        dot(WOOD[2], a, v-10)
        turf(a, v+1, 4)


def tile_roof(x, y, length, skew, drop, dx, shade=0):
    # Broken, staggered seams keep the roofing readable at native size.
    clay = '532e40 763947 9f4143 bd5142 d96841 eb7e45 f7984f fbbf73 ffdf94'.split()
    for row in range(drop + 1):
        left = x + round(dx * row / drop)
        v = y + row
        for k in range(length + 1):
            a = left + k
            z = v + round(skew * k / length)
            tile = (k + (row // 4) % 2 * 3) % 6
            band = 4 + (row < drop * .22) - (row > drop * .78) + shade
            cc = band + [1, 0, 0, -1][row % 4] + (tile == 1) - (tile == 5)
            if tile == 0 and row % 4 == 3:
                cc -= 1
            dot(clay[max(1, min(8, cc))], a, z)
    for _ in range(length * drop // 45):
        row = rand(1, drop-2)
        k = rand(1, length-3)
        a, z = x + k + round(dx * row / drop), y + row + round(skew * k / length)
        mark(clay[rand(2, 7)], a, z, rand(1, 3))
    l(clay[2], x, y, x + dx, y + drop)
    l(clay[6], x, y, x + length, y + skew)
    l(clay[8], x, y-1, x + length, y + skew - 1)
    for i in range(0, length, 8):
        mark(clay[3], x+i, y+round(skew*i/length), 1)


def shutters(x, y, h, side):
    a = x - 5 if side < 0 else x + 1
    b('3c3440', a, y-1, a+4, y+h)
    b('32665b', a+1, y, a+3, y+h-1)
    for j in range(1, h-1, 3):
        mark('549882', a+1, y+j, 3)
    l('8ac099', a+1, y, a+1, y+h-3)
    for s in [2, h-3]:
        mark('273548', a + (side == -1), y+s)


def window(x, y, w, h, flower=True, sun=True):
    X, Y = x+w, y+h
    b('3c2a3c', x-1, y-2, X+1, Y+1)
    b(WOOD[3 if sun else 2], x, y-1, X, Y)
    b('213446', x+1, y, X-1, Y-1)
    for i in [x+2, x+w//2+1]:
        width = w//2-2
        b('37657a', i, y+1, i+width-1, Y-2)
        b('5a9fab', i, y+2, i+width-1, y+h//2)
        l('a8dae0', i, y+h//2-1, i+width-1, y+2)
        mark('ecdfb6', i, Y-3, width-1)
    l('f7d092' if sun else 'b0866b', x+w//2, y, x+w//2, Y-1)
    l('d9a975', x+1, y+h//2, X-1, y+h//2)
    l('ffc678' if sun else 'c28e62', x-1, y-2, X+1, y-2)
    l(WOOD[1], x-2, Y+2, X+2, Y+2, w=2)
    l(WOOD[6], x-2, Y+1, X+2, Y+1)
    if flower:
        b(WOOD[1], x-1, Y, X+1, Y+4)
        l(WOOD[4], x, Y+2, X, Y+2, w=2)
        for j in range(w):
            mark(FOREST[rand(1, 5)], x+j, Y+rand(-2, 1))
        florets(x+w//2, Y-1, w//2, w//2, PINK)
        florets(x+3, Y-2, 2, 2, WHITE)


def cottage():
    canvas(172, 130, 943)
    # Contact and cast shadows stay translucent so they pick up the meadow tone.
    p('20404b56', 3, 107, 22, 93, 133, 88, 169, 102, 160, 105, 170, 109,
      143, 115, 149, 119, 126, 124, 113, 121, 89, 127, 73, 120, 50, 122, 27, 116, 6, 117)
    p('24314287', 10, 102, 144, 96, 163, 110, 137, 113, 118, 120, 48, 117, 22, 113)
    for x, y, r in [(15, 91, 13), (11, 103, 11), (155, 95, 10), (147, 104, 15)]:
        shrub(x, y, r, FOREST)
    # Wood shed to the right, tucked behind the main gable.
    b(WOOD[0], 129, 58, 155, 104)
    for a in range(133, 154, 3):
        b(WOOD[pick((2, 3, 4))], a, 66, a+1, 103)
        mark(WOOD[5], a, rand(76, 96), 1)
    b(WOOD[0], 139, 76, 151, 103)
    b(WOOD[1], 140, 78, 150, 102)
    b(WOOD[0], 139, 88, 152, 89)
    for j in range(3):
        for i in range(3):
            a, v = 140+i*4+(j%2), 92+j*4
            mark(WOOD[3], a, v-1, 2)
            mark(WOOD[5], a-1, v, 3)
            mark(WOOD[2], a, v+1)
    p(WOOD[0], 132, 51, 147, 53, 161, 70, 158, 74, 132, 73)
    tile_roof(125, 51, 17, 1, 17, 15, -1)
    l(WOOD[5], 139, 70, 157, 71, w=2)
    # Limed wall, projected shadows, exposed oak frame.
    p(WOOD[0], 14, 43, 72, 53, 72, 112, 14, 101)
    p('f7d087', 16, 46, 72, 56, 72, 108, 16, 98)
    p('d28b5d', 16, 44, 74, 55, 72, 71, 16, 57)
    p('a16455', 16, 45, 74, 55, 72, 61, 16, 52)
    p('764144', 15, 92, 70, 103, 70, 111, 15, 100)
    p('f3bc78', 16, 75, 71, 85, 70, 102, 16, 92)
    for a in (16, 39, 62, 69):
        z = 45 + (a-13)//5
        l(WOOD[1], a, z, a, z+54, w=4)
        l(WOOD[4], a-1, z, a-1, z+50, w=2)
        l(WOOD[6], a-1, z+15, a-1, z+33)
    for k in (54, 74, 93):
        l(WOOD[1], 15, k, 70, k+10, w=3)
        l(WOOD[4], 15, k-1, 70, k+9)
    for a in (19, 42):
        l(WOOD[2], a, 58+(a-19)//5, a+17, 76+(a-19)//5, w=2)
    window(22, 60, 12, 11, False)
    window(45, 65, 12, 11, False)
    window(22, 79, 12, 12)
    window(45, 84, 12, 11)
    p(WOOD[0], 69, 55, 104, 13, 138, 55, 138, 110, 69, 112)
    p('eac592', 71, 53, 105, 20, 136, 53, 136, 108, 71, 108)
    p('fff0bd', 73, 54, 104, 26, 128, 55, 133, 62, 72, 62)
    p('b07a66', 71, 52, 104, 17, 136, 53, 136, 68, 128, 55, 104, 31, 79, 58, 71, 71)
    for a in (71, 83, 104, 125, 136):
        z = 22 + abs(104-a)
        l(WOOD[1], a, z, a, 65, w=3)
        l(WOOD[3], a-1, z, a-1, 62)
    for a in (1, -1):
        l(WOOD[2], 104, 46, 104+14*a, 36, w=2)
        l(WOOD[3], 104+22*a, 62, 104+32*a, 52, w=3)
    for z, x1, x2 in [(33, 92, 116), (59, 72, 136), (64, 70, 137)]:
        l(WOOD[1], x1, z, x2, z, w=3)
        l(WOOD[4], x1, z-1, x2, z-1)
    window(96, 38, 16, 17)
    shutters(95, 38, 16, -1)
    shutters(113, 38, 16, 1)
    mark(WOOD[0], 93, 59, 23)
    for a in [94, 112]:
        b(WOOD[2], a, 60, a+2, 62)
    # Main roofing and the carved ridge trim.
    p(WOOD[0], 5, 45, 49, 5, 105, 11, 146, 56, 145, 61, 140, 63,
      104, 23, 67, 64, 59, 62, 5, 52)
    p(WOOD[2], 6, 48, 65, 57, 65, 61, 6, 52)
    tile_roof(46, 7, 59, 6, 40, -39)
    l('ffd585', 6, 47, 65, 54, w=2)
    l(WOOD[1], 5, 49, 65, 56, w=2)
    l(WOOD[4], 6, 51, 61, 59)
    for i in range(9):
        x, y = 10+i*6, 51+(6*i)//8
        b(WOOD[1], x, y, x+2, y+3)
        mark(WOOD[5], x, y+2)
    for sign in (-1, 1):
        edge = 104+sign*41
        l('562e3b', 104, 15, edge, 58, w=7)
        l('a44937', 104, 14, edge, 57, w=5)
        l('ef8446' if sign<0 else 'cb5c3c', 104, 13, edge, 56, w=3)
        l('ffd480' if sign<0 else 'ffab5f', 104, 11, edge, 54)
        l('edb46e', 104, 20, edge-sign*2, 61)
        for j in range(5, 40, 6):
            x, y = 104+sign*j, 13+round(j*43/41)
            l('903b3e', x-1, y+1, x+1, y-1)
            dot('ffd184', x, y-2)
    mark('ffda96', 101, 11, 6)
    mark(WOOD[1], 102, 17, 5)
    # Offset brick chimney and projecting dormer.
    p('883e3e', 21, 26, 36, 22, 44, 25, 32, 30)
    b(WOOD[0], 20, 3, 32, 26)
    b('cc6146', 21, 4, 28, 25)
    b('844052', 29, 4, 31, 24)
    for z in (7, 11, 15, 19, 23):
        mark('f19a64', 21, z, 8)
        l('f19a64', 23+(z//4%2)*3, z, 23+(z//4%2)*3, z+3)
        mark('713344', 29, z, 3)
    p(WOOD[0], 20, 23, 32, 23, 32, 28, 20, 35)
    p('c66043', 21, 24, 28, 24, 28, 29, 21, 33)
    mark('f19a64', 21, 28, 7)
    mark('f19a64', 21, 31, 3)
    b(WOOD[0], 18, 1, 34, 5)
    b('bf5a44', 19, 2, 33, 4)
    mark('f7a863', 19, 2, 11)
    mark('ffe4a1', 19, 1, 14)
    p(WOOD[1], 25, 39, 43, 23, 57, 25, 72, 39, 51, 49, 28, 46)
    p('f1cf95', 30, 36, 42, 25, 52, 37, 51, 47, 30, 44)
    p('933e3f', 41, 22, 58, 24, 72, 38, 55, 36)
    for j in range(4):
        l('e57640', 43+j*4, 23, 56+j*4, 36)
        l('ffad5b', 43+j*4, 22, 48+j*4, 27)
    l(WOOD[0], 25, 39, 41, 22, 56, 38, w=4)
    l('e57c44', 25, 38, 41, 21, 56, 37, w=2)
    l('ffcc7b', 25, 36, 41, 20, 56, 35)
    window(35, 33, 11, 10, False)
    # Veranda: deep shade behind the porch, glazing and a brass door handle.
    b('81505a', 71, 69, 136, 107)
    b('be8260', 75, 80, 132, 103)
    b('774454', 74, 79, 135, 85)
    for x in (75, 96, 120, 133):
        b(WOOD[1], x, 75, x+2, 105)
    window(80, 85, 12, 13, True, False)
    b('392639', 99, 79, 118, 107)
    b('91513e', 101, 81, 116, 106)
    for x in range(102, 117, 3):
        l('b7744e', x, 82, x, 105)
        l('683a3e', x+1, 82, x+1, 105)
    b(WOOD[0], 103, 82, 114, 93)
    b('376575', 104, 83, 113, 92)
    l('85bcb9', 104, 88, 109, 83, w=2)
    l('ebbc7f', 109, 83, 109, 92)
    mark('ebbc7f', 104, 88, 10)
    mark(WOOD[1], 101, 102, 16)
    mark(WOOD[1], 101, 95, 16)
    mark('ffd869', 113, 97)
    dot('fff2b0', 113, 96)
    for a in (67, 96, 121, 137):
        l(WOOD[0], a, 77, a, 110, w=5)
        l(WOOD[3], a, 77, a, 109, w=3)
        l(WOOD[5], a-1, 81, a-1, 108)
        b(WOOD[1], a-2, 103, a+2, 106)
        for s in [-1, 1]:
            l(WOOD[1], a, 85, a+s*6, 78, w=2)
    b(WOOD[0], 65, 108, 142, 113)
    b(WOOD[4], 65, 108, 142, 110)
    mark(WOOD[6], 65, 108, 78)
    for j in range(3):
        x, y, width = 96-j*2, 109+j*3, 26+j*4
        b(WOOD[1], x, y, x+width, y+3)
        mark(WOOD[4], x+1, y+1, width-1)
        mark(WOOD[6], x, y, width)
        mark(WOOD[5], x+rand(4, 14), y+1, 4)
    # Porch roof; a single golden lantern hangs below it.
    p(WOOD[0], 69, 63, 139, 62, 147, 77, 145, 80, 59, 81, 58, 76)
    tile_roof(69, 64, 70, 0, 12, -9)
    p('974440', 139, 64, 145, 76, 130, 76)
    l('b5573c', 139, 64, 145, 76, w=2)
    mark('f9b960', 59, 76, 87)
    mark(WOOD[2], 59, 78, 88)
    for i in range(61, 145, 7):
        mark(WOOD[0], i, 80, 3)
        dot(WOOD[4], i, 79)
    b('40293d', 125, 82, 131, 90)
    b('e5792d', 126, 84, 130, 88)
    b('ffdc72', 127, 84, 129, 87)
    l('ffeebb', 128, 84, 128, 87)
    mark(WOOD[0], 127, 81, 3)
    mark(WOOD[0], 127, 91, 3)
    for a, v, n in [(19, 56, 9), (15, 61, 15), (59, 57, 8), (68, 61, 13),
                    (138, 63, 6), (133, 78, 9), (70, 76, 12), (78, 76, 4)]:
        ivy(a, v, n)
    for a, v, r in [(16, 105, 13), (34, 109, 9), (57, 113, 9), (150, 109, 10), (137, 111, 7)]:
        shrub(a, v, r)
        florets(a, v-r//2, r-2, r//2, pick((PINK, WHITE)))
    barrel(58, 115)
    barrel(145, 114)
    fence(5, 111, 4, 13, 2)
    fence(69, 115, 3, 11, 0)
    fence(134, 115, 3, 14, -2)
    for a, v in [(13, 117), (33, 118), (50, 120), (71, 120), (91, 118), (138, 119), (157, 116), (165, 107)]:
        turf(a, v, 6, FOREST, 1)
        florets(a, v-4, 5, 3, pick((PINK, WHITE, GOLD)))
    # Planters either side of the steps.
    for a, v in ((88, 117), (129, 116)):
        p(WOOD[0], a-4, v-7, a+5, v-7, a+3, v, a-3, v)
        b('b75a3e', a-2, v-5, a+2, v-1)
        mark('fa9654', a-4, v-6, 9)
        l('e88b51', a-2, v-4, a-2, v-2)
        turf(a, v-7, 4)
        florets(a, v-10, 4, 6, PINK)
    export('cottage')


def leaf_spray(x, y, r, colors, mid):
    # Hand-shaped leaf clusters with lit north-west edges and a split silhouette.
    def col(k):
        return colors[max(0, min(7, mid+k))]

    p(col(-2), x-r, y, x-r+2, y-3, x-2, y-r//2, x+r-2, y-r//3,
      x+r, y+1, x+2, y+4, x-2, y+3, x-3, y+4, x-r, y+2)
    p(col(0), x-r, y+1, x-r+1, y-3, x-2, y-r//2-1, x+r-2, y-3,
      x+r, y, x+3, y, x+1, y+2, x-4, y, x-r+2, y+2)
    for _ in range(r+1):
        dx = rand(-r-1, r-2)
        v = y+rand(-r//2, 2)+abs(dx)//4
        k = (dx < 0) - (v > y) + rand(-1, 0)
        mark(col(k-1), x+dx, v+1, 3)
        mark(col(k+1), x+dx, v, rand(1, 3))
        if rand(0, 1):
            dot(col(k+1), x+dx+2, v-1)
    if mid >= 3:
        for _ in range(3):
            a = x + rand(-r, 0)
            v = y - rand(2, 4)
            mark(col(2), a, v)
            dot(col(1), a+2, v-1)


def bough(x, y, w, h, light=0, colors=FOREST):
    def cloud(k):
        shape = []
        for j in range(24):
            t = 2*pi*j/24
            shape.extend((x+round(cos(t)*(w-k+rand(-2, 2)))-k//2,
                          y+round(sin(t)*(h-k+rand(-2, 2)))-k))
        return shape

    p(colors[max(0, light)], *cloud(0))
    p(colors[2+light], *cloud(2))
    for j in range(round(w*h/20)):
        t = 2*pi*j/17 + rng.random()
        f = sqrt(rng.random())
        a, v = round((w-2)*cos(t)*f), round((h-1)*sin(t)*f)
        k = round(2.7 - v/h*1.75 - a/w*.85) + light
        leaf_spray(x+a, y+v, rand(4, 7), colors, k)
    for j in range(w//4):
        t = 3.14 + rng.random() * 2
        a, v = round((w-3)*cos(t)), round((h-2)*sin(t))
        leaf_spray(x+a, y+v, rand(4, 8), colors, 4+light)


def apple(x, y, shaded=False, small=False):
    cols = ('3b2136 80213f b12b42 df493b ff8050 ffe68a' if shaded else
            '542539 962039 d83038 f64a2c ff9350 fff39f').split()
    rows = (' .0  ', '13231', '25432', '24321', '12210', ' 010 ') if small else (
        '   0   ', ' 11.11 ', '1343431', '2543332', '2433321', '1233220', ' 12110 ', '  0 0  ')
    for j, row in enumerate(rows):
        for i, k in enumerate(row):
            if k.isdigit():
                dot(cols[int(k)], x + i-len(row)//2, y + j-len(rows)//2)
    if not small:
        l('542539', x, y-3, x+1, y-5)
        l('508038', x+1, y-4, x+4, y-5, w=2)
        mark('b5d955', x+3, y-6)


def apple_box(x, y):
    p(WOOD[0], x, y-16, x+8, y-21, x+35, y-20, x+35, y-4,
      x+28, y+1, x, y+1)
    for k in (0, 1):
        for i in (0, 1, 2, 3, 4):
            apple(x+6+i*6-k*2, y-20+k*4+rand(-1, 1), bool(k), True)
    for j in (0, 1, 2):
        v = y-15+j*5
        b(WOOD[3], x+1, v, x+27, v+3)
        mark(WOOD[6], x+1, v, 27)
        mark(WOOD[4], x+1, v+1, 27)
        mark(WOOD[5], x+rand(4, 15), v+2, rand(4, 8))
        p(WOOD[2], x+28, v, x+34, v-4, x+34, v-1, x+28, v+3)
        l(WOOD[4], x+28, v, x+34, v-4)
    for a in (x+2, x+24):
        b(WOOD[1], a, y-16, a+2, y)
        b(WOOD[5], a, y-16, a+1, y-1)
        dot(WOOD[0], a+1, y-14)
        dot(WOOD[1], a+1, y-3)


def orchard():
    canvas(170, 165, 1907)
    p('1e45494c', 10, 142, 37, 136, 62, 132, 102, 129, 137, 132, 156, 131, 149, 135,
      167, 142, 153, 149, 146, 147, 118, 154, 106, 151, 84, 156, 69, 152, 47, 162,
      25, 158, 9, 151, 20, 149)
    p('2a315483', 25, 144, 73, 135, 119, 137, 140, 143, 106, 149, 77, 146,
      49, 158, 25, 154)
    for a, v in [(61, 141), (80, 140), (117, 140), (131, 143)]:
        shrub(a, v, rand(7, 12), JADE)
    # The fork and roots deliberately lean away from the weight of the lower bough.
    p('302638', 50, 148, 69, 138, 77, 126, 76, 117, 71, 108, 59, 101,
      36, 94, 23, 72, 29, 66, 45, 86, 65, 90, 76, 96, 67, 74, 69, 51,
      84, 37, 92, 78, 92, 88, 101, 92, 112, 85, 120, 68, 145, 56, 139, 74,
      130, 86, 120, 99, 103, 109, 98, 119, 103, 132, 114, 139, 130, 145,
      111, 145, 102, 142, 106, 149, 95, 148, 89, 143, 82, 151, 73, 151,
      76, 142, 62, 148)
    p('633844', 56, 145, 73, 136, 80, 123, 75, 109, 63, 99, 43, 92,
      34, 78, 61, 90, 83, 98, 74, 72, 89, 70, 95, 98, 113, 90, 128, 71,
      136, 73, 120, 95, 101, 108, 95, 117, 101, 135, 121, 144, 101, 140,
      101, 147, 90, 140, 80, 149, 81, 139, 70, 144)
    p('935344', 65, 143, 77, 134, 81, 122, 78, 106, 64, 98, 78, 101,
      88, 108, 85, 120, 84, 133, 79, 139)
    p('ac6143', 81, 146, 85, 138, 87, 119, 96, 102, 113, 98, 94, 111,
      92, 126, 95, 136, 101, 146, 90, 138)
    p('744146', 82, 116, 79, 104, 64, 95, 78, 100, 78, 85, 91, 91,
      91, 99, 109, 96, 89, 104)
    for c, pts in [('e29251', (62, 145, 76, 137, 82, 126, 81, 116)),
                   ('7d4542', (75, 144, 83, 132, 85, 121)),
                   ('e29251', (86, 137, 87, 126, 91, 116)),
                   ('c77842', (97, 130, 103, 138, 112, 141)),
                   ('925347', (97, 119, 101, 107, 115, 100)),
                   ('d68749', (59, 98, 75, 106, 80, 114)),
                   ('e9a45d', (70, 141, 79, 136)),
                   ('67404a', (89, 131, 89, 124, 91, 121)),
                   ('502d40', (94, 137, 92, 129, 94, 121))]:
        l(c, *pts)
    for x, y in [(81, 118), (77, 110), (92, 109), (96, 106), (87, 138), (93, 134)]:
        mark('de8c45', x, y)
        mark('f5b565', x, y+1, 3)
    for x, y, w, h, s in [(35, 76, 18, 14, -1), (54, 75, 15, 15, -1), (85, 66, 27, 18, -1),
                           (121, 64, 19, 18, -1), (136, 80, 20, 14, -1)]:
        bough(x, y, w, h, s, JADE)
    l('3e2c3b', 40, 91, 32, 79, 17, 75, w=2)
    l('433040', 60, 98, 53, 85, 49, 65, w=3)
    l('36283b', 113, 98, 127, 91, 143, 81, w=3)
    for x, y, w, h, s in [(27, 52, 15, 12, 0), (50, 37, 22, 17, 1), (109, 33, 22, 16, 0),
                           (132, 46, 20, 13, 0), (149, 64, 13, 12, -1), (46, 57, 23, 14, 0),
                           (72, 30, 24, 15, 1), (94, 21, 19, 15, 1), (122, 51, 24, 18, 0),
                           (85, 49, 28, 15, 1), (22, 66, 13, 13, 0), (37, 73, 21, 11, 0),
                           (61, 61, 22, 16, 1), (100, 70, 22, 12, 0), (136, 76, 22, 12, 0),
                           (72, 86, 19, 11, -1), (91, 82, 17, 13, 0)]:
        bough(x, y, w, h, s)
    for a, v, r in [(36, 89, 5), (7, 72, 4), (116, 88, 6), (135, 98, 4), (143, 91, 5),
                    (156, 81, 5), (106, 91, 7), (56, 90, 5), (22, 80, 6)]:
        leaf_spray(a, v, r, JADE, 3)
    for j, (x, y) in enumerate([(17, 72), (26, 77), (30, 51), (39, 81), (51, 42), (63, 32),
                                 (85, 21), (93, 30), (58, 63), (67, 74), (83, 52), (101, 60),
                                 (116, 41), (138, 51), (111, 62), (83, 92), (97, 86), (129, 83),
                                 (143, 74), (149, 83), (147, 94), (37, 60)]):
        apple(x, y, x > 120 or y > 85, j % 4 == 1)
    for a, v in [(110, 145), (123, 146), (132, 148), (94, 151), (71, 151), (15, 151), (55, 144)]:
        turf(a, v, rand(6, 11), JADE, 1)
        florets(a, v-5, 5, 3, pick((PINK, WHITE, GOLD)))
    ivy(79, 111, 5)
    ivy(80, 123, 5)
    apple_box(25, 154)
    apple(68, 153)
    apple(111, 149, True)
    for a, v in ((21, 155), (34, 158), (60, 158), (86, 154), (131, 149)):
        turf(a, v, 5, OLIVE, 1)
    # A small trailing branch breaks the straight underside of the silhouette.
    l('382f41', 101, 105, 114, 98, 133, 101, 140, 99, w=3)
    l('9c5f44', 110, 102, 116, 100, 129, 101)
    l('39293e', 66, 101, 51, 98, 35, 93, w=2)
    leaf_spray(50, 97, 7, JADE, 3)
    leaf_spray(40, 94, 7, FOREST, 3)
    leaf_spray(57, 91, 7, JADE, 3)
    for a, v, r, k in ((133, 98, 8, 2), (142, 103, 5, 2), (132, 106, 6, 2),
                       (137, 100, 7, 4), (129, 101, 6, 3), (144, 93, 6, 4)):
        leaf_spray(a, v, r, FOREST, k)
    apple(139, 104, True, True)
    apple(43, 98, True, True)
    export('orchard')


def rock(x, y, w, h):
    def patch(c, *points):
        poly = []
        for i in range(0, len(points), 2):
            poly.extend((x+round(w*points[i]/24), y+round(h*points[i+1]/14)))
        p(c, *poly)
    patch('2c374c', 0, 0, 1, -7, 8, -14, 17, -13, 23, -6, 24, -2, 21, 1, 4, 1)
    patch('4a5362', 3, -1, 2, -6, 9, -13, 17, -12, 21, -7, 14, -3, 13, 0)
    patch('78777b', 1, -4, 6, -10, 12, -13, 18, -12, 20, -9, 11, -6, 8, -2)
    patch('b8a88c', 3, -7, 9, -14, 17, -13, 19, -11, 13, -10, 8, -7)
    patch('e3ca95', 5, -10, 10, -14, 14, -13, 10, -12, 8, -10)
    patch('4b5e60', 20, -9, 21, -6, 18, -4, 19, -7)
    patch('384257', 12, -10, 11, -8, 16, -7, 11, -6)
    for _ in range(w//3):
        a, v = x+rand(w//4, w//2), y-h+rand(0, 3)
        mark(OLIVE[rand(2, 4)], a, v, 3)
        mark(OLIVE[rand(4, 6)], a-1, v-1)


def longleaf(x, y, dx, dy, width, pal, shade=0):
    # A curved blade with a creased, sun-facing plane.
    t = 1 if dx > 0 else -1
    X, Y = x+dx, y+dy
    a, v = x+dx//3, y+dy*2//3
    p(pal[1+shade], x, y, a-width, v+2*t, X, Y, a+width, v-2*t)
    p(pal[3+shade], x, y, a-width//2+1, v, X, Y, a+width-1, v-t)
    l(pal[4+shade], x+dx//6, y+dy//3, a-1, v, X, Y)
    l(pal[5+shade], a-width+1, v+t, X, Y)
    mark(pal[6+shade], X, Y)


def tuft(x, y, h, n, pal, shade=0):
    for j in range(n):
        dx, dy = rand(-h, h), -rand(h//2+1, h)
        wide = rand(1, max(1, h//6))
        longleaf(x+rand(-4, 4), y, dx, dy, wide, pal, shade)


def wild(x, y, dx, dy, pal, size):
    X, Y = x+dx, y+dy
    l(JADE[1], x, y, x+dx//3, y+dy//2, X, Y, w=2)
    l(OLIVE[4], x-1, y, x+dx//3-1, y+dy//2, X-1, Y)
    for k in (1, -1):
        longleaf(x+dx//3, y+dy//2-k*2, k*rand(5, 8), -rand(4, 8), 2, FOREST)
    for j in range(7):
        t = 2*pi*j/7
        a, v = X+round(size*cos(t)), Y+round(size*sin(t)*.82)
        l(pal[0], X, Y+1, a, v+1, w=2)
        l(pal[2 if j < 3 else 3], X, Y, a, v, w=2)
        mark(pal[4], a-1, v-1)
    mark(GOLD[1], X-1, Y+1, 3)
    mark(GOLD[3], X-1, Y, 3)
    mark(GOLD[4], X-1, Y-1)


def sunflower(x, y, radius, lean):
    l(JADE[0], x+lean, 105, x+lean*2//3, 72, x, y, w=5)
    l(FOREST[3], x+lean-1, 105, x+lean*2//3-1, 72, x-1, y, w=3)
    l(OLIVE[5], x+lean-2, 105, x+lean*2//3-2, 72, x-2, y)
    for j, t in enumerate((-1, 1, -1, 1)):
        a = x + round(lean*(j+1)/5)
        v = y + radius + 10 + 9*j
        l(JADE[0], a, v+4, a+t*13, v-8, w=2)
        p(JADE[1], a+t*5, v-3, a+t*9, v-10, a+t*14, v-12, a+t*23, v-10,
          a+t*29, v-2, a+t*22, v-3, a+t*13, v, a+t*8, v-1)
        p(FOREST[3], a+t*6, v-3, a+t*9, v-9, a+t*15, v-11,
          a+t*23, v-9, a+t*28, v-3, a+t*18, v-6)
        l(OLIVE[5], a+t*7, v-5, a+t*12, v-10, a+t*18, v-10, a+t*22, v-8)
        l(FOREST[4], a+t*5, v-3, a+t*15, v-7, a+t*25, v-5)
    def at(t, r):
        return x+round(cos(t)*r*.91), y+round(sin(t)*r)
    for layer in (0, 1):
        for j in range(16):
            t = pi*j/8+.19*layer+.08
            length = radius - rand(0, 3) - layer
            tip, a, b1 = at(t, length), at(t-.18, length*.73), at(t+.18, length*.78)
            p(GOLD[layer], x, y, *a, *tip, *b1)
            p(GOLD[2+layer], *at(t, length*.39), *a, *tip, *at(t+.085, length*.76))
            l(GOLD[3+layer], *at(t, length*.68), *tip)
    for j in range(radius):
        v = j-radius//2
        w = round(sqrt(max(0, (radius/2)**2-v*v))*.9)
        mark('53243a', x-w, y+v, w*2+1)
        for i in range(1-w, w):
            k = pick((1, 1, 1, 2, 2, 3))
            if i*i+v*v < (radius*.24)**2 or i+v > 3:
                k -= 1
            dot(('482239', '76322b', 'a24a26', 'db782c')[k], x+i, y+v)
    for j in range(10):
        t = pi*1.06+pi*j/20
        dot('ffb538', *at(t, radius*.43))


def border(right):
    canvas(165, 100, 139 if right else 157)
    def X(i):
        return 164-i if right else i
    def floor(i):
        return 59+round(.34*i)
    for i in range(3, 149, 12):
        x, y = X(i), floor(i)
        shrub(x, y+4, rand(11, 19), JADE)
        turf(x, y+3, 11, FOREST, 1)
    for i in range(-4, 120, 11):
        x, y = X(i), floor(i)
        for j in range(y+5, 124, 12):
            leaf_spray(x, j, rand(9, 14), JADE, rand(1, 3))
        tuft(x, y+3, rand(13, 21), 6, pick((FOREST, OLIVE)))
    if right:
        rock(101, 71, 40, 34)
        rock(76, 83, 32, 22)
        rock(126, 78, 33, 22)
        tuft(152, 57, 36, 10, JADE, 1)
        for x, y, u, v, s in [(140, 48, -10, -30, 5), (142, 59, 8, -34, 4),
                              (119, 61, -18, -27, 4), (92, 85, -11, -32, 5),
                              (73, 92, -16, -29, 4), (95, 97, 12, -34, 3)]:
            wild(x, y, u, v, WHITE, s)
    else:
        rock(70, 93, 33, 27)
        rock(87, 99, 30, 19)
        sunflower(23, 24, 19, 8)
        sunflower(65, 46, 14, -11)
        wild(101, 92, 14, -29, PINK, 5)
        wild(91, 97, 10, -40, WHITE, 4)
    for i in range(0, 138, 13):
        x, y = X(i), floor(i)+19
        tuft(x, y, rand(15, 26), 8, pick((JADE, FOREST)))
        tuft(x, y+17, rand(16, 30), 7, pick((JADE, FOREST)), -1)
    for i in range(2, 150, 15):
        x, y = X(i), floor(i)+19
        wild(x, y, rand(-8, 8), -rand(22, 32), pick((PINK, WHITE, GOLD)), rand(2, 4))
    for i in range(-3, 145, 10):
        leaf_spray(X(i), 102, rand(8, 11), JADE, rand(1, 3))
        turf(X(i), 105, rand(10, 18), JADE)
        if i < 115:
            florets(X(i), rand(82, 96), 5, 2, pick((PINK, WHITE, GOLD)))
    for i in range(-12, 118, 18):
        tuft(X(i), 113, rand(23, 35), 6, JADE, -1)
    export('right' if right else 'left')


if __name__ == '__main__':
    cottage()
    orchard()
    border(False)
    border(True)
