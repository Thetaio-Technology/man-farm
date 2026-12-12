"""Original pixel art for the garden. Run with Pillow to redraw at game resolution."""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CROPS = ('carrot', 'tomato', 'corn', 'strawberry', 'pumpkin')

# Staggered value ramps keep foliage cool in shadow and yellow in direct sun.
PALETTE = {
    'G': '233e32 275338 37703d 548e3b 7baa3d a4c648 cdda60 f4e987',
    'L': '203d37 27523e 2d704c 488f50 79af4d a3c656 c7db6a eae88e',
    'Y': '653a25 985226 c37c23 e99e22 f6c530 fde35a fff38f fff9c0',
    'O': '623226 963f21 bc501c e96b1e fa8d25 ffac36 ffd260 fff191',
    'R': '542728 862730 b3382e d84528 eb592c ff8442 ffb875 fff2b2',
    'B': '542532 7f2439 a9323c ce3943 ee5041 f9764d ffa678 fff1ad',
    'T': '482e27 603729 804a30 945333 a9633d bf7b48 d99755 edbc73',
    'S': '47302c 663e31 8b5a41 aa7653 c9976e e6b986 f1ce95 fff1b2',
    'W': '58472a 876e37 b78c42 d8b86e efdda0 fff0bc fff6d6 fffff0',
}
COLORS = {k + str(i): '#' + v for k, seq in PALETTE.items() for i, v in enumerate(seq.split())}


class Canvas:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h))
        self.pen = ImageDraw.Draw(self.im)

    def dot(self, color, *pts):
        self.pen.point(pts, COLORS[color])

    def line(self, color, *pts):
        self.pen.line(pts, COLORS[color])

    def span(self, color, x, y, n):
        self.line(color, (x, y), (x + n - 1, y))

    def rect(self, color, x, y, w, h):
        self.pen.rectangle((x, y, x+w-1, y+h-1), COLORS[color])

    def oval(self, color, x, y, w, h):
        self.pen.ellipse((x, y, x+w-1, y+h-1), COLORS[color])

    def poly(self, color, *pts):
        self.pen.polygon(pts, COLORS[color])

    def stamp(self, name, x, y, flip=False, ramp=None):
        rows, colors = STAMPS[name]
        for j, row in enumerate(rows):
            for i, k in enumerate(row):
                if k == '.':
                    continue
                color = colors[k]
                if ramp:
                    color = ramp.get(color[0], color[0]) + color[1]
                self.dot(color, (x + (len(rows[0])-i-1 if flip else i), y+j))

    def save(self, name):
        self.im.save(HERE / (name + '.png'), optimize=True)


STAMPS = {}


def stamp(name, palette, art):
    rows = art.split()
    assert all(len(r) == len(rows[0]) for r in rows), (name, list(map(len, rows)))
    STAMPS[name] = rows, {str(i): palette+str(i) for i in range(8)} | {
        'q': 'G0', 'a': 'G1', 's': 'G2', 'd': 'G3', 'f': 'G4',
        'g': 'G5', 'h': 'G6', 'j': 'G7', 'k': 'T1', 'l': 'T3',
        'u': 'Y4', 'i': 'Y6', 'o': 'Y7', 'p': 'O2', 'w': 'W7',
    }


# Compact hand-pixelled shapes are reused at 1:1 only. No vector rasterization,
# filtering or subpixel transforms, including the contact shadows.
stamp('tip', 'G', '''
....0....
...050.00
..0640050
..0530520
.06434410
.0433230.
..02210..
...010...
....0....
''')
stamp('leaf', 'G', '''
......00000
....0066650
..005554320
.065544320.
.05443210..
04332100...
022100.....
000........
''')
stamp('tuft', 'G', '''
....0..00....
...0600540...
.004504430.00
0644354300530
.043343105320
..0224304210.
....0232100..
.....0110....
......00.....
''')
stamp('crown', 'G', '''
....00....00...
...0640..0550..
..06430.0640.00
..0532005420050
00.043054405530
05002305305420.
0644030334320..
.05332232310.00
..0422332100440
...01232104320.
.000032214210..
064432331210...
.0022112110....
....001110.....
......000......
''')
stamp('frond', 'G', '''
.......000.....
....00066500...
...0655554430..
..064344433300.
..054324333210.
.00543313322100
065544320121110
05443333201210.
.043321122010..
.02211002210...
..000...010....
.........0.....
''')
stamp('broad', 'L', '''
......00.......
...000660......
..06566650000..
..055545445430.
.0644435423220.
06543324433210.
05443221432110.
.03422221221200
..0211021133220
..010..0012210.
...0.....0100..
..........0....
''')
stamp('daisy', 'W', '''
..36...
.35736.
267u762
.3uu55.
.76575.
.5..3..
''')
stamp('bloom', 'Y', '''
...3...
..353..
.356553
343234.
.45443.
..3.2..
''')
stamp('carrot', 'O', '''
..00aaq00...
.055fd3430..
06655544320.
06764443320.
05543321220.
.043333320..
.055443210..
..0333220...
...02210....
....001.....
''')
stamp('tomato', 'R', '''
.....q.....
..00afsq0..
.045fas320.
05654433320
06754333320
05543333210
04433332210
.032222210.
.012211110.
..0000000..
''')
stamp('green', 'G', '''
..0000..
.055230.
06654420
05544320
04333210
.022210.
..0000..
''')
stamp('berry', 'B', '''
..qfqa...
.0gdsdsq.
0564a4300
065443320
05i34i320
.044i3210
.03i3320.
..032i20.
...0210..
....00...
''')
stamp('ear', 'Y', '''
..21.....
..04.3...
.016520..
.065540..
.0746530.
.0554430.
06656530.
05445320.
06565420.
04434220.
0655442f0
.043224d0
.0443fa0.
.0sfgda0.
.0fgdsa0.
..dsaa0..
...qqq...
''')
stamp('squash', 'O', '''
.......qa.......
......qfdq......
...000qsdqq00...
..05554aa34540..
.06544654354320.
0575456543443200
0654367543544230
0543345433433220
0543245432433220
0433244332432210
.03223332233210.
.02212332122210.
..001122211100..
....00000000....
''')


def base(c, x, y, radius, seed):
    rng = Random(seed)
    for off in range(-3, 3):
        n = radius - off*off//2 + rng.randint(-2, 0) - 1
        if n > 0:
            c.span('T1' if off >= 1 else 'T0', x + 3 - n, y+off, n*2)
    c.span('T2', x+radius+1, y, 3)
    c.dot('T0', (x-4, y+2), (x+radius+3, y-1))
    c.dot('T5', (x-2, y+2), (x+radius, y+2))


def stem(c, x, y, h, lean):
    joint = (x+lean, y-h)
    c.line('G0', (x-1, y), (x-1, y-h//2), joint)
    c.line('G1', (x+1, y), (x+1, y-h//2), joint)
    c.line('G4', (x, y), (x, y-h//2), joint)


def sprout(c, x, y, i):
    base(c, x, y, 5, i)
    stem(c, x, y-1, 5, 1)
    c.stamp('tip', x-4, y-12, i % 2)
    c.line('G0', (x-2, y-5), (x-6, y-8), (x-8, y-8))
    c.line('G6', (x-2, y-6), (x-5, y-9), (x-7, y-9))
    c.line('G3', (x-2, y-5), (x-5, y-7))


def carrot(c, x, y, i, ripe):
    base(c, x, y, 8 if ripe else 6, x)
    c.stamp('tuft', x-9, y-11, i % 2, {'G': 'L'})
    if ripe:
        c.stamp('crown', x-8, y-24-(i%3), i % 2)
        c.stamp('tip', x-12, y-18, True, {'G': 'L'})
        c.stamp('tuft', x-2, y-17, i % 2)
        stem(c, x-1, y-8, 6, -1)
        c.stamp('carrot', x-6, y-10, i == 3)
        c.span('T1', x-4, y, 4)
        c.span('T4', x, y-1, 3)
        c.dot('T6', (x+3, y-2), (x-5, y-1))
    else:
        c.stamp('crown', x-7, y-19-(i%2), i % 2)
        c.stamp('tuft', x-3, y-12)
        c.span('O1', x-3, y-2, 6)
        c.span('O4', x-2, y-3, 4)
        c.dot('O6', (x-2, y-3))


def tomato(c, x, y, i, ripe):
    base(c, x, y, 10 if ripe else 7, x)
    h = 21 + i%3 if ripe else 14
    stem(c, x, y, h, 1)
    c.stamp('tuft', x-10, y-10, False, {'G': 'L'})
    c.stamp('frond', x-12, y-h+2, i % 2)
    c.stamp('frond', x-2, y-h, True, {'G': 'L'})
    c.stamp('tip', x-5, y-h-5, not i % 2)
    if ripe:
        c.stamp('frond', x-6, y-h+3, i % 2)
        c.stamp('leaf', x+2, y-11, False, {'G': 'L'})
        c.stamp('bloom', x+5, y-h-1)
        c.stamp('tomato', x-11, y-18+(i%3))
        c.stamp('tomato', x, y-13-(i%3))
    else:
        c.stamp('bloom', x-9, y-16, i%2)
        c.stamp('green', x, y-10)


def corn(c, x, y, i, ripe):
    base(c, x, y, 8, x)
    h = 31 + i%3 if ripe else 17+i%3
    stem(c, x, y, h, -1)
    if ripe:
        c.line('Y2', (x-1,y-h+3), (x-3,y-h-2))
        c.line('Y3', (x,y-h+2), (x+2,y-h-1))
        c.line('Y5', (x-1,y-h), (x-1,y-h-4))
        c.dot('Y4', (x+1,y-h-1), (x-4,y-h-3), (x-2,y-h-2))
    for j, side in enumerate((1,-1,-1,1,1,-1)):
        yy = y-h + [5,7,16,18,25,27][j]*(h-4)//30
        n = (8, 9, 12, 11, 12, 10)[j] - (not ripe)*2
        def pts(*p):
            return [(x+a*side, yy+b) for a,b in p]
        c.poly('G0', *pts((0, 3), (3,-3), (n-3,-5), (n,-5), (n+1,-3), (n-4,-1), (0,5)))
        c.poly('G2', *pts((0, 3), (3,-2), (n-2,-4), (n,-4), (n-4,-2), (1,4)))
        c.line('G5' if side < 0 else 'G4', *pts((1,2), (4,-2), (n-3,-4), (n-1,-4)))
        if j==2 and ripe:
            c.stamp('ear', x-8 if i%2 else x, y-27, not i%2)
        if j==4 and ripe and i%3==0:
            c.stamp('ear', x if i%2 else x-8, y-20, i%2)


def strawberry(c, x, y, i, ripe):
    base(c, x, y, 11 if ripe else 7, x)
    c.stamp('broad', x-11, y-17, False)
    c.stamp('frond', x-2, y-16, True)
    c.stamp('leaf', x-8, y-9, True)
    if ripe:
        c.stamp('frond', x-9, y-22-(i%3), i%2)
        c.stamp('daisy', x-6 if i%2 else x, y-21-(i%3))
        c.stamp('leaf', x-2, y-11)
        c.stamp('berry', x-10, y-12-(i%3))
        c.stamp('berry', x, y-11+(i%3))
        if i%2:
            c.stamp('berry', x+4, y-18)
    else:
        c.stamp('daisy', x-7, y-17)
        c.stamp('daisy', x+2, y-13)
        c.stamp('green', x-3, y-8)


def pumpkin(c, x, y, i, ripe):
    base(c, x, y, 11 if ripe else 7, x)
    c.stamp('broad', x-11, y-16, False)
    c.stamp('broad', x-2, y-17, True, {'L':'G'})
    if ripe:
        c.stamp('broad', x-7, y-23-(i%2), i%2, {'L':'G'})
        c.stamp('leaf', x+4, y-9, False, {'G':'L'})
        c.stamp('bloom', x+5 if i%2 else x-10, y-20)
        c.stamp('squash', x-8, y-15)
    else:
        c.stamp('bloom', x+4, y-16, True)
        c.stamp('green', x-5, y-9)
        c.line('G3', (x-3,y-7), (x-3,y-5), (x-2,y-4))
        c.line('G5', (x,y-7), (x+1,y-5))
        c.stamp('bloom', x-9, y-14, False)


def plants():
    small = ((27,25), (51,24), (16,42), (40,44), (62,41))
    c = Canvas(82,51)
    for i, (x,y) in enumerate(small):
        sprout(c,x,y,i)
    c.save('sprout')
    for draw in (carrot, tomato, corn, strawberry, pumpkin):
        for ripe in (False, True):
            c = Canvas(82,51)
            points = small
            if ripe and draw == corn:
                points = ((26,36), (52,37), (15,45), (40,47), (65,44))
            elif ripe:
                points = ((27,29), (52,28), (15,43), (40,46), (64,43))
            for i,(x,y) in enumerate(points):
                draw(c, x, y, i, ripe)
            c.save(draw.__name__ + ('-ripe' if ripe else '-young'))


def grass(c, x, y, rng):
    c.line('G1', (x-2,y), (x+4,y))
    c.line('G2', (x-1,y), (x-3, y-2))
    c.dot('G5', (x-3,y-3), (x-2,y-2))
    for a in (-1, 1, 3):
        h = rng.randrange(2,5)
        c.line('G'+str(rng.randrange(2,5)), (x+a-1,y), (x+a+1,y-h))
        c.dot('G6', (x+a+1,y-h))
    c.span('G4', x-1, y, 3)


def pebbles(c, rng, x, y, size, family='T'):
    c.span(family+'2', x, y, size)
    c.span(family+'1', x+1, y+1, size-1)
    c.span(family+'5', x, y-1, size-1)
    c.dot(family+'6', (x, y-1))
    if size > 3:
        c.dot(family+'4', (x+1,y), (x+2, y-2), (x-2,y+1))


def bed(c, ox, oy, rng):
    # Two slight banks and a step down into each furrow catch the late sun.
    left = [rng.choices((0,1,-1), (6,2,1))[0] for _ in range(19)]
    right = [rng.choices((0,1,-1), (6,1,2))[0] for _ in range(19)]
    top = [rng.choices((0,1,-1), (6,2,1))[0] for _ in range(21)]
    bottom = [rng.choices((0,1,-1), (6,1,2))[0] for _ in range(21)]
    for yy in range(1,57):
        for xx in range(2,85):
            l = xx-3-left[yy//3]
            r = 83-xx+right[yy//3]
            t = yy-2-top[xx//5]
            b = 55-yy+bottom[xx//5]
            edge = min(l,r,t,b)
            if edge < 0 or min(l,r)+min(t,b)<3:
                continue
            if b < 2 or r < 1:
                tone = 'T1'
            elif b < 4 or r < 2:
                tone = 'T2'
            elif l == 0 or t == 0:
                tone = 'T3'
            elif l == 1 or t == 1 or b==4:
                tone = 'T6'
            elif l < 4 or t < 4:
                tone = 'T5'
            else:
                tone = 'T4'
            c.dot(tone, (ox+xx, oy+yy))
    for i in range(95):
        x,y = rng.randint(7,77),rng.randint(6,49)
        c.span(rng.choice(('T5','T3','T5','T4','T3')), ox+x,oy+y,rng.randint(1,5))
    for row in range(3):
        start = rng.randint(7,11)
        stop = rng.randint(75,80)
        y0 = oy+14+row*14+rng.choice((-1,0,1))
        offsets = [rng.choice((0,0,0,0,1,-1)) for _ in range(20)]
        for x in range(start,stop):
            y = y0 + offsets[x//5]-(x+8)//35
            taper = min(3,x-start,stop-x-1)
            c.span('T3', ox+x, y, 1)
            if taper<1:
                continue
            c.dot('T2', (ox+x,y+1), (ox+x,y+2))
            c.dot('T3', (ox+x,y+3))
            if taper>=2:
                c.dot('T5', (ox+x,y+4), (ox+x,y+5))
                c.dot('T6' if (x//4+row)%3==0 else 'T5', (ox+x,y+5))
            if taper>=3 and (x//5+row)%4:
                c.dot('T1', (ox+x,y+1))
        for _ in range(7):
            x = rng.randint(12,71)
            c.span(rng.choice(('T3','T2','T4')), ox+x,y0+rng.choice((-2,-1,1,2)),rng.randint(1,4))
    for i in range(14):
        x,y = rng.randint(8,77),rng.randint(6,50)
        pebbles(c, rng, ox+x, oy+y, rng.randint(2,4), 'S' if i==0 else 'T')
    for i in range(36):
        x,y = rng.randint(7,80),rng.randint(6,49)
        c.dot(rng.choice(('T2','T3','T6','T5')), (ox+x,oy+y))
    for _ in range(15):
        x = rng.randint(8,76)
        y = rng.choice((3,51,53,54))
        c.span(rng.choice(('T3','T5','T4')),ox+x,oy+y,rng.randint(1,4))
    for i in range(3):
        x = rng.choice((4,81))
        y = rng.randint(8,51)
        pebbles(c,rng,ox+x,oy+y,3)


def beds():
    c = Canvas(348,174)
    rng = Random(72483)
    for x in (87,174,261):
        c.rect('G3',x-4,2,8,170)
        c.rect('G4',x-1,2,4,170)
    for y in (58,116):
        c.rect('G3',2,y-4,344,8)
        c.rect('G4',2,y,344,4)
    for y in range(174):
        for x in range(348):
            if x%87 in (0,1,2,3,84,85,86) or y%58 in (0,1,2,55,56,57):
                if rng.randrange(8)==0 and 4<x<344 and 4<y<170:
                    c.span(rng.choice(('G2','G3','G5','G6')),x,y,rng.randrange(1,4))
    for j in range(3):
        for i in range(4):
            bed(c, i*87, j*58, rng)
    for j in range(3):
        for i in range(5):
            for k in range(3):
                x = min(343,max(3,i*87+rng.randint(-2,2)))
                y = j*58 + 9+k*16+rng.randrange(10)
                grass(c,x,y,rng)
    for j in range(1,4):
        for i in range(4):
            for k in range(4):
                x = i*87+6+k*20+rng.randrange(13)
                y = min(173,j*58+rng.randint(-2,2))
                grass(c,x,y,rng)
    c.save('beds')


def carrot_icon():
    c = Canvas(32,32)
    c.stamp('leaf', 19, 3)
    c.stamp('leaf', 13, 1, True, {'G':'L'})
    c.stamp('tip', 15, 1)
    c.stamp('leaf', 20, 7, False, {'G':'L'})
    c.line('G1', (18,11), (22,8), (26,7))
    c.line('G5', (19,9), (21,8), (22,6))
    c.poly('O0', (1,29), (3,26), (5,20), (9,13), (13,9), (17,8), (21,9), (24,12), (24,17), (21,21), (13,26), (8,28), (4,30), (1,30))
    c.poly('O2', (2,29), (6,21), (12,12), (15,10), (20,10), (23,13), (23,17), (19,21), (12,25))
    c.poly('O3', (3,28), (8,17), (12,12), (16,10), (19,10), (22,13), (21,17), (17,21), (10,25))
    c.poly('O4', (4,27), (6,21), (10,14), (14,10), (18,9), (20,12), (16,18), (9,24))
    c.poly('O5', (6,23), (9,16), (14,11), (17,10), (18,12), (14,16))
    c.line('O6', (8,20), (11,15), (13,13), (16,12))
    c.line('O7', (11,15), (14,12), (16,12))
    c.line('O1', (19,19), (20,20), (21,20))
    c.line('O2', (11,13), (13,15), (14,15))
    c.line('O2', (7,20), (10,22))
    c.line('O1', (11,24), (12,25))
    c.dot('O6', (7,22), (11,17), (16,13), (19,11))
    c.save('carrot')


def tomato_icon():
    c = Canvas(32,32)
    c.oval('R0', 2,6,28,24)
    c.oval('R1', 3,7,26,22)
    c.oval('R2', 4,7,24,21)
    c.oval('R3', 3,7,24,19)
    c.oval('R4', 4,8,19,15)
    c.oval('R5', 5,10,13,10)
    c.oval('R4', 9,14,10,8)
    c.line('R6', (6,16), (7,13), (10,11), (11,11))
    c.line('R7', (7,15), (9,12), (11,12))
    c.dot('R6', (6,19), (8,16), (14,12), (19,14))
    c.span('R2', 10,27,5)
    c.line('R4', (24,23), (21,25), (17,26))
    c.line('R5', (9,21), (11,22))
    c.poly('G0', (7,7), (10,5), (15,5), (15,3), (17,1), (20,2), (18,4), (18,6), (23,5), (26,7), (22,8), (25,12), (20,11), (17,9), (14,13), (14,10), (9,10), (12,8))
    c.poly('G2', (9,7), (13,6), (16,7), (17,3), (18,3), (17,7), (22,6), (24,7), (20,8), (23,11), (17,8), (15,11), (15,9), (12,9), (14,8))
    c.line('G5', (10,7), (13,6), (16,7), (17,3))
    c.line('G4', (16,8), (19,7), (21,7))
    c.dot('G6', (12,6), (17,3), (17,7))
    c.save('tomato')


def corn_icon():
    c = Canvas(32,32)
    c.poly('Y0', (5,24), (6,15), (13,7), (19,3), (23,2), (27,4), (29,8), (27,14), (19,23), (10,26))
    c.poly('Y2', (6,23), (7,15), (14,7), (20,4), (23,3), (27,5), (28,8), (26,14), (18,22), (10,25))
    for i in range(5):
        for j in range(7):
            x,y = 18+i*2-j*2, 2+i*2+j*2
            if j==0 and i in (0,3,4) or j==1 and i==4:
                continue
            c.rect('Y2',x,y+1,3,3)
            c.rect('Y3' if i>2 else 'Y4',x,y+1,3,2)
            c.span('Y4' if i>2 else 'Y5',x,y,2)
            c.dot('Y5' if i>2 else 'Y6',(x,y+1))
            if i==1:
                c.dot('Y7',(x,y))
    c.poly('G0', (2,28), (4,24), (3,19), (5,14), (9,10), (12,9), (10,14), (10,20), (8,28), (5,30))
    c.poly('G3', (3,28), (5,23), (4,19), (6,14), (10,11), (8,16), (9,22), (6,28))
    c.line('G6', (5,22), (5,18), (7,14), (9,12))
    c.poly('G0', (4,26), (9,20), (14,17), (22,17), (26,15), (28,15), (25,20), (20,25), (14,28), (7,28), (5,30), (2,29))
    c.poly('G2', (5,27), (10,21), (15,18), (23,18), (26,16), (24,20), (19,24), (14,27), (8,27), (4,29))
    c.poly('G4', (5,26), (11,20), (16,18), (22,18), (25,17), (20,21), (12,23))
    c.line('G6', (8,23), (12,20), (16,19), (20,19))
    c.line('G3', (11,25), (17,23), (20,22))
    c.line('Y5', (3,28), (4,27))
    c.save('corn')


def strawberry_icon():
    c = Canvas(32,32)
    c.poly('B0', (4,13), (6,9), (10,7), (16,6), (22,8), (26,12), (28,16), (27,21), (22,26), (15,29), (10,30), (7,28), (5,22))
    c.poly('B1', (5,13), (7,9), (12,7), (20,8), (26,13), (27,17), (26,21), (21,25), (14,28), (10,29), (8,27), (6,22))
    c.poly('B3', (5,13), (8,9), (13,7), (19,8), (24,12), (26,16), (24,21), (19,25), (12,28), (9,27), (6,20))
    c.oval('B4', 5,8,18,16)
    c.oval('B5', 6,9,12,10)
    c.oval('B4', 11,14,10,7)
    c.line('B6', (7,16), (8,13), (10,11), (12,11))
    c.line('B7', (8,15), (8,13), (10,12))
    for x,y in [(8,18),(12,15),(16,15),(21,15),(10,22),(14,19),(19,19),(23,18),(12,25),(16,23),(20,22)]:
        c.line('B2', (x,y-1), (x+1,y-1), (x+1,y+1), (x,y+2))
        c.dot('Y4', (x,y+1))
        c.dot('Y6', (x,y))
    c.poly('G0', (11,4), (17,4), (20,6), (23,1), (26,2), (23,6), (29,7), (26,9), (28,12), (23,12), (20,10), (17,13), (15,10), (10,9), (15,7))
    c.poly('G3', (13,5), (17,5), (20,7), (24,2), (22,7), (27,7), (24,9), (26,11), (21,10), (20,9), (17,11), (16,9), (13,9), (17,7))
    c.line('G5', (14,5), (17,6), (19,8), (23,7))
    c.dot('G6', (17,6), (18,7), (15,9), (22,5))
    c.save('strawberry')


def pumpkin_icon():
    c = Canvas(32,32)
    for x,y,w,h in ((1,9,14,18), (17,7,14,18), (5,7,14,21), (13,6,14,21), (10,8,14,21)):
        c.oval('O0', x,y,w,h)
        c.oval('O2', x+1,y+1,w-2,h-2)
        c.oval('O3', x+1,y+1,w-3,h-4)
        c.oval('O4', x+1,y+2,w-4,h-7)
        c.oval('O5', x+1,y+2,w-6,h-11)
        c.line('O6', (x+2,y+8), (x+3,y+5), (x+5,y+4))
        c.dot('O7', (x+3,y+5), (x+4,y+4))
    c.line('O5', (12,20), (13,23), (15,25))
    c.line('O4', (24,17), (24,20))
    c.poly('G0', (8,10), (11,7), (12,6), (10,3), (11,2), (15,2), (16,6), (19,6), (23,8), (19,9), (17,8), (15,11), (13,10))
    c.poly('G2', (10,9), (13,7), (12,3), (14,3), (16,7), (19,7), (21,8), (17,7), (15,9), (14,8))
    c.line('G5', (12,4), (14,6), (14,8))
    c.span('G6', 12,3,3)
    c.line('G4', (11,8), (13,7))
    c.save('pumpkin')


if __name__ == '__main__':
    beds()
    plants()
    for draw in (carrot_icon, tomato_icon, corn_icon, strawberry_icon, pumpkin_icon):
        draw()
