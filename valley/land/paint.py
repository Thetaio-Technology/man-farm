"""Paint the summer valley directly on its native pixel grid. Run with Pillow."""
from math import cos, exp, floor, pi, sin, sqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

W, H = 640, 400
im = Image.new('RGB', (W, H))
draw = ImageDraw.Draw(im)
rng = Random(726)
rand, pick, dice = rng.uniform, rng.choice, rng.randint


def colors(s):
    return [tuple(bytes.fromhex(c)) for c in s.split()]


def mix(a, b, f):
    t = max(0, min(1, f))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def dash(x, y, length, c):
    draw.line((round(x), round(y), round(x + length - 1), round(y)), c)


def oval(x, y, w, h, c):
    draw.ellipse((round(x-w), round(y-h), round(x+w), round(y+h)), c)


def wave(x, y):
    return (sin(x * 1.43 + .13 * y) + cos(1.76 * y - .15 * x)
            + sin(.88 * x + .74 * y) + sin(.65 * x - 1.43 * y)) / 4


def ridge(points, detail=1):
    heights = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for x in range(x1, x2):
            t = (x-x1) / (x2-x1)
            noise = wave(x/6, x1) * 2.5 + wave(x/2, x1) + rand(-.45, .45)
            heights.append(round(y1 + (y2-y1) * t + noise * detail))
    return heights


def sky():
    blue, teal, peach, sun = colors('438bc9 8ed5e5 fce8be fff2ba')
    px = im.load()
    for y in range(86):
        base = mix(blue, teal, y/48) if y < 48 else mix(teal, peach, (y-48)/28)
        for x in range(W):
            glow = exp(-((x-50)/186)**2 - ((y-21)/74)**2)
            px[x, y] = mix(base, sun, glow*.71)
    for x, y, w in [(8, 5, 57), (103, 13, 47), (241, 7, 25), (270, 9, 12),
                    (364, 18, 24), (490, 6, 48), (541, 3, 42), (146, 27, 38)]:
        c = mix(im.getpixel((x, y)), sun, .39)
        draw.line((x, y+2, x+w//2, y, x+w, y-1), c)
        dash(x+w//3, y+1, w//2, c)


def cloud(x, base, puffs, shade):
    palette = colors(shade)
    top, bottom = {}, {}
    for dx, h, r in puffs:
        # The shadow line is scalloped independently of the sunlit rim.
        for j in range(-r, r+1):
            i = x+dx+j
            arc = (1-(j/r)**2)**.47
            step = round(wave(i*.49, h)*1.32)
            y = base - round(h*(.35+.65*arc)) + step
            top[i] = min(top.get(i, base), y)
            shadow = base - round(h*(.41+.3*arc-.31*j/r)) + step
            bottom[i] = min(bottom.get(i, base), shadow)
    for i, edge in top.items():
        for y in range(edge, base+1):
            t = y - bottom[i] + wave(i/5, y/4)*2
            k = 0 if t > 7 else 1 if t > 1 else 2 if y > edge+2 else 3
            if y > base-3 and y > edge+5:
                k = 1
            draw.point((i, y), palette[k])
    for i in range(10):
        off = pick(list(top))
        dash(off - dice(0,10), base + dice(0, 2), dice(3,19), pick(palette[:3]))


def clouds():
    warm = 'cecdda eedef0 ffefce fff9dd'
    cool = 'a7bfdd c9deec ffefd9 fffadc'
    distant = 'bad7e2 d9e5e5 fff0d2 fff6d9'
    cloud(-10, 38, [(0,19,18), (20,24,18), (38,20,15), (49,11,11), (64,6,15)], warm)
    cloud(39, 49, [(0,6,14), (11,15,12), (22,13,14), (39,23,14), (55,33,15),
                   (70,37,13), (80,29,12), (92,20,12), (108,16,13), (125,8,19)], warm)
    cloud(140, 54, [(1,7,19), (28,11,17), (42,9,17), (62,15,15), (79,21,13),
                    (94,25,13), (107,17,12), (119,10,11), (126,8,19)], distant)
    cloud(243, 21, [(0,3,9), (12,6,9), (18,7,7), (24,4,12)], cool)
    cloud(287, 52, [(0,4,10), (12,6,9), (20,9,10), (29,5,8), (44,4,13)], distant)
    cloud(357, 43, [(1,4,15), (20,9,13), (38,11,11), (50,21,14), (70,31,18),
                    (89,26,15), (102,16,12), (120,18,15), (138,10,17), (146,5,22)], cool)
    cloud(454, 46, [(1,5,14), (14,9,11), (26,7,14), (51,14,21), (67,18,13),
                    (85,21,16), (106,17,20), (127,9,23)], cool)
    cloud(561, 28, [(1,3,18), (19,5,15), (35,12,12), (49,21,14), (69,26,17), (81,31,19)], cool)
    for x,y in [(300,22), (312,26), (329,18), (337,23), (351,17)]:
        c = '#486b87'
        draw.line((x-2, y-1, x, y, x+2, y-2),c)


def mountains(points, palette, detail):
    edge = ridge(points, detail)
    pal = colors(palette)
    for x, y0 in enumerate(edge):
        for y in range(y0, 102):
            h = y-y0
            # Look uphill to find the ridge that casts the shadow at this pixel.
            i = min(W-1, x+round(h*.53))
            slope = edge[max(i-6,0)] - edge[min(i+5, W-1)]
            f = slope + wave((x+y*.37)/10, y/20)*7 + wave((x+y*.67)/2.1, y/6)*3
            k = 3 if f>6 else 2 if f>2 else 1 if f>-4 else 0
            if h > 8+wave(x/14,y/6)*2:
                k = max(0, k-1)
            if y>83 and h>17:
                k = max(k,1)
            draw.point((x,y), pal[k])


def peaks():
    mountains([(0,45), (55,38), (108,42), (134,50), (176,40), (189,42), (205,49),
               (223,51), (255,61), (270,50), (286,46), (292,46), (301,39), (313,43),
               (319,48), (339,52), (356,49), (368,45), (379,46), (401,55), (430,58),
               (462,47), (478,44), (489,46), (513,37), (540,46), (561,54), (640,41)],
              '89a5c5 93b8cc aed1d5 c5dfd6',.79)
    mountains([(0,60), (40,52), (98,64), (135,52), (163,48), (181,52), (189,49),
               (203,52), (212,59), (222,58), (235,55), (257,63), (273,62), (286,68),
               (306,71), (342,59), (358,58), (371,60), (401,47), (412,45), (425,39),
               (452,47), (472,57), (494,61), (548,55), (581,48), (640,49)],
              '5886a7 649bb7 88b9c2 a0caba',1.02)
    mountains([(0,61), (60,32), (92,39), (122,41), (152,57), (182,59), (205,66),
               (226,64), (267,71), (288,79), (319,76), (347,68), (371,60), (386,63),
               (412,56), (439,57), (459,47), (482,40), (495,39), (521,48), (548,55),
               (597,42), (640,38)],'3d7690 4b8c9a 67aa9d 83bf9d', .89)
    for i in range(45):
        x = dice(140,503)
        y = dice(76,82)
        dash(x, y, dice(3,26), mix(im.getpixel((x,y)),(195,223,186),.28))


def forest(start, end, y, height, pal):
    for x in range(start, end):
        h = round(height*(.73 + .3*wave(x/3,y) + .19*wave(x/12, y)) + rand(-1,1))
        draw.line((x, y, x, y-h), pal[0])
        draw.line((x, y-h//3, x, y-h), pal[1+(wave(x*.8,y)>.1)])
        if rng.random()<.24:
            draw.point((x, y-h), pal[-1])


def lake():
    forest(0,W,88,9,colors('467b77 5b9987 70aa83 a6c37b'))
    for x in range(133,500,dice(13,20)):
        y = dice(79,83)
        w = dice(12,29)
        draw.polygon([(x,y),(x+w,y), (x+w+6,86), (x-5,86)],pick(colors('b5c97a d3cd76 9cc371 87b87a')))
        dash(x+4,y+2,w//2,'#e9d985')
    forest(157,493,87,3,colors('508775 69966d 7aab66 b9d66d'))
    dash(161,87,321,'#f4d795')
    surface = colors('5aa9b7 6dbcc7 74d2cd 8edcd1 96e0ca')
    for y in range(88,121):
        dash(147,y,370,surface[min(4,(y-88)//5)])
    for _ in range(375):
        y = dice(88,115)
        x = dice(153,484)
        dash(x, y, dice(1,9), pick(colors('60b3bc 72c8ca 7ad3d4 9ce5d0 b6e7d4')))
    for _ in range(95):
        y = dice(88,112)
        x = int(rng.gauss(273 + (y-88)*.64, 20 + .6*(y-88)))
        dash(x, y, dice(1,6), pick(colors('fffadc e2f5d5 bcecd3 ffeebd')))
    for x,y in [(241,94), (304,100), (262,104), (279,91), (353,95), (297,108)]:
        draw.line((x,y-1,x,y+1),'#fffce5')
        dash(x-2,y,5,'#fffce5')
    for a,b,y,h in [(154,251,93,8), (368,413,90,4), (390,511,95,9),
                     (329,351,93,3), (179,213,101,8), (413,490,102,7)]:
        forest(a,b,y,h,colors('2c6870 377d6f 5c996e 91be6b'))
        dash(a-4,y+1,b-a+7,'#cdda8d')
        for i in range(a-3,b):
            dash(i+dice(-2,1), y+dice(2,4), dice(1,5), pick(colors('4e9d9b 62af9c 62bca8')))


# Overlapping fans of leaves, shaded in discrete bands from the edge inwards.
def foliage(x, ground, size, pal):
    r = size
    for v in range(-r, r+1):
        for u in range(-r-1,r+1):
            i, j = x+u, ground-r+v
            edge = sqrt((u*.92/r)**2 + (v/r)**2)
            rough = wave(i/1.8,j/1.8) + wave(i/4.8,j/3.6)*.76
            if edge + rough*.29 > 1:
                continue
            light = -(.66*u + v)/r + .48*rough + .42*wave(i*1.5,j)
            k = 0 if light < -.38 else 1 if light < .13 else 2 if light < .74 else 3
            if light > 1.04 and rng.random() > .32:
                k = 4
            draw.point((i,j),pal[k])


def pine(x,y,h,pal):
    draw.line((x,y,x,y-h), pal[0])
    for k in range(2,h-2):
        w = int((.15+.04*sin(k*1.1))*k)
        a = y-h+k
        draw.line((x, a, x-w-dice(0,1), a+dice(0,1)), pal[2 if k%3 else 1])
        draw.line((x, a, x+w, a+dice(0,1)), pick(pal[:2]))
        if w and k%2:
            dash(x-w-1,a,dice(1,2),pal[3])


def shore():
    far = colors('285e65 307369 41896b 6aad67 9cc76c')
    near = colors('224e53 286557 3e8557 67a84d a7c65d')
    x = -6
    while x < W+8:
        distance = abs(320-x)
        if distance > 90:
            h = int(min(47, (distance-90)*.24 + rand(4,20)) + wave(x/9,11)*6)
            pine(x, 112, max(7,h), far)
        x += dice(2,8)
    for x in range(-4,W+8,5):
        d = abs(x-323)
        if d > 76:
            foliage(x,114,dice(4,min(18,5+(d-76)//5)),pick([far,near]))
    for start,end in [(0,267), (359,W)]:
        forest(start,end,115,10,near)
    for x, y, n in [(244, 114, 7), (254, 116, 5), (263, 114, 5), (272, 117, 6),
                    (286, 115, 4), (353, 115, 5), (362, 116, 6), (370, 118, 9),
                    (388,113,8), (201,113,10), (403,114,10), (157,115,13), (466,116,12)]:
        foliage(x,y,n,near)


field = colors('4a4e69 416967 4b8552 67a04b 83b44b 99c251 afd052 c4d65e dadd72 ece68d')
track = colors('a57558 b9875a d3a361 e4b869 eec97a f6d889 f9e299')


def lane(y):
    r = (y-115)/285
    if y < 172:
        center = 558 - .013*(y-172)**2
    elif y <= 248:
        center = 542 + 16*cos(pi * (y-172)/76)
    else:
        center = 526 + .0071*(y-248)**2
    return center, 7 + 37*r + 4*sin(r*6)**2


def terrain():
    px = im.load()
    for y in range(102,H):
        center, half = lane(y)
        scale = .66 + (y-110)*.003
        for x in range(W):
            edge = 111 + wave(x/15,x/10)*3 + wave(x/3, 23)*1.75
            if y < edge:
                continue
            broad = wave((x+.38*y)/43,y/28)
            medium = wave((x-.6*y)/16,y/9)
            fine = wave(x/4,y/2) + wave(x,y/1.3)*.52
            scent = broad*.6 + medium*.8 + fine*.31
            # The lower right of the cottage and tree are in cool, broken shade.
            depth = (y-119)/281
            cool = max(0,(abs(x-313)-195)/120)
            sun = 6.6 - depth*1.35 - cool + scent*1.52
            pool = min(((x-60)/108)**2 + ((y-161)/44)**2,
                       ((x-589)/107)**2 + ((y-164)/49)**2,
                       ((x+18)/82)**2 + ((y-327)/106)**2,
                       ((x-588)/149)**2 + ((y-422)/74)**2)
            mottle = wave((x-.7*y)/8,y/5) + wave(x/2,y/2)*.46
            shade = max(0, min(1,1.4-pool + .35*scent + .62*mottle))
            sun -= shade*3.9
            if y < 128:
                sun -= max(0,3.7-(y-111)*.24) + medium
            k = max(1,min(9,round(sun)))
            offset = abs(x-center) - half + medium*3 + fine*1.6
            if offset < 0:
                t = 4.6 + min(0, (-offset-6)*.53) + scent + fine*.27 - 2.5*shade
                px[x,y] = track[max(0,min(6,round(t)))]
            elif offset < 1.3:
                px[x,y] = field[max(1,k-2)]
            else:
                px[x,y] = field[k]
    for _ in range(95):
        y = dice(134,375)
        center, width = lane(y)
        x = round(center+rand(-width*.84, width*.84))
        if 0<x<W and im.getpixel((x,y)) in track:
            c = track.index(im.getpixel((x,y)))
            dash(x,y,dice(1,4),track[max(0,c-1)])
            dash(x-1,y-1,dice(1,4),track[min(6,c+1)])


def grass(x,y,size=1):
    if not (0<x<W-1 and 2<y<H):
        return
    c = im.getpixel((x,y))
    if c not in field:
        return
    k = field.index(c)
    n = round(size*rand(1,2.4))
    shade = field[max(0,k-dice(1,2))]
    tip = field[min(9,k+dice(1,2))]
    for _ in range(n):
        xx = x+dice(-3,3)
        yy = y+dice(-1,1)
        h = round(size*rand(1.1,2.8))
        lean = dice(-2,1)
        dash(xx,yy,2,shade)
        draw.line((xx,yy,xx+lean,yy-h),shade)
        if rng.random()>.25:
            dash(xx+lean,yy-h,1,tip)


def flecks():
    for _ in range(730):
        cx,cy = dice(0,W-1),dice(111,H-1)
        if 150<cx<490 and 141<cy<310 and rng.random() < .8:
            continue
        for i in range(dice(2,6)):
            x = cx+dice(-8,8)
            y = cy+dice(-4,4)
            if 0<x<W-1 and 105<y<H:
                c = im.getpixel((x,y))
                if c not in field:
                    continue
                k = min(9,max(0,field.index(c)+pick([-1,-1,1,1,2])))
                dash(x,y,dice(1,4),field[k])
    for i in range(470):
        x,y = dice(0,W-1),dice(118,H-1)
        if (145<x<494 and 145<y<308) or (73<x<122 and 180<y<242):
            continue
        grass(x,y,rand(.5,.95)+.36*(y/400))
    for _ in range(118):
        y = dice(121,365)
        x, width = lane(y)
        grass(round(x+pick([-1,1])*(width+rand(1,7))),y,rand(.7,1.2))


petals = [colors('e18e45 fff6ce fffbe5'), colors('b94349 f17060 ffbb82'),
          colors('b06a32 f8ae29 ffec72'), colors('815487 af86cc e6bff0')]


def flowers(cx,y,size,c,n):
    for i in range(n):
        x = cx + round(rand(-6,6)*size)
        b = y+dice(-1,2)
        up = b-round(size*rand(2,6))
        side = dice(-2,1)
        dash(x-2,b,6,'#729438')
        draw.line((x,b,x+side,up),'#386539')
        draw.line((x,b,x+3,b-3),'#568a32')
        dash(x-2,b-3,2,'#deea65')
        dash(x+side-1,up+1,3,c[0])
        dash(x+side-1,up,3,c[1])
        dash(x+side,up-1,1,c[2])
        if size>1.22:
            dash(x+side-2,up-1,2,c[2])
            dash(x+side,up,1,'#ffcb44')


def stone(x,y,w):
    h = max(1,int(w*.52))
    oval(x+2,y,w+1,max(1,h//2),'#777d44')
    draw.polygon([(x-w,y-1),(x-w+1,y-h),(x,y-h-1),
                  (x+w-1,y-h),(x+w,y-1),(x+w-1,y),(x-w+1,y)],'#685f68')
    dash(x-w+1,y-1,2*w-1,'#a08c82')
    dash(x-w+1,y-h,w+1,'#dcc9a2')
    dash(x-w+2,y-h-1,max(1,w-1),'#f3e2b6')


def fence():
    wood = colors('4b3945 6f4840 936044 b47342 d99450 ecb461 ffd78b ffe7a7')
    for posts in [[(136,132), (166,131), (197,133), (227,131), (256,130), (286,129)],
                  [(337,129), (370,130), (398,130), (429,132), (462,130), (493,131), (518,133)]]:
        for (left,y0),(right,y1) in zip(posts, posts[1:]):
            draw.line((left+4,y0+3,right+3,y1+3),field[3],3)
            draw.line((left+1,y0+1,right+1,y1+1),field[4])
            for l in [6,13]:
                ystart,yend = y0-l+dice(-1,1),y1-l+dice(-1,1)
                for x in range(left,right+1):
                    t = (x-left)/(right-left)
                    h = round(ystart+t*(yend-ystart) + .43*sin(t*pi))
                    split = pick([2,3,3,4])
                    for i,k in enumerate([6,5,split,1,0]):
                        if x-left<6 and i:
                            k = max(0,k-2)
                        draw.point((x,h+i),wood[k])
                xx = dice(left+7,right-8)
                dash(xx, round((ystart+yend)/2)+2, dice(3,5),wood[2])
        for x, y in posts:
            h = dice(17,20)
            lean = dice(-1,1)
            draw.line((x,y,x+9,y+5),field[3],4)
            draw.line((x,y,x+6,y+3),field[2],2)
            for step in range(h):
                i = round(step*lean/h)
                for dx,k in enumerate([0,6,4,3,2,1,0]):
                    if step<4:
                        k = max(0,k-2)
                    if dx==3 and step>=h//2:
                        k+=1
                    draw.point((x-3+dx+i,y-step),wood[k])
            dash(x-3+lean,y-h,7,wood[0])
            dash(x-2+lean,y-h-1,5,wood[0])
            dash(x-2+lean,y-h,5,wood[7])
            dash(x-2+lean,y-h+1,4,wood[5])
            dash(x-2+lean,y-h+2,5,wood[2])
            for z in (4,11):
                dash(x-1,y-z,2,wood[0])
                dash(x-1,y-z-1,1,wood[7])
            grass(x-3,y+2,1.4)
            grass(x+3,y+2,1.15)


def wayside():
    for a,b in [(0,292),(338,512)]:
        for x in range(a,b,2):
            grass(x,dice(128,135),rand(.76,1.5))
    for x in [157,173,212,259,282,342,397,412,456,483]:
        flowers(x,dice(132,135),.77,pick(petals),dice(3,5))
    for x,y in [(20,208),(61,193),(111,270),(17,298),(136,328),(482,354),
                (516,200),(583,212),(565,261),(498,281),(602,317),(519,345),
                (63,371),(260,329),(204,362),(397,379),(447,334),(126,226)]:
        stone(x+6,y-3,dice(2,3))
        stone(x,y,dice(3,5))
        grass(x-5,y,1.2)
    for x,y,size,kind,n in [(32,194,1.15,0,5), (21,242,1.32,2,6), (32,245,.92,0,4),
                            (138,196,1,1,4), (61,277,1.18,2,5), (68,275,.87,0,3),
                            (126,307,1.1,0,5), (99,348,1.31,1,6), (88,345,1.25,2,3),
                            (52,317,1.1,3,4), (167,363,1.36,0,5), (221,321,1,2,4),
                            (333,350,1.14,0,4), (441,325,1.2,3,5), (421,346,1,0,3),
                            (513,184,.95,0,5), (561,201,.82,2,3), (495,223,.95,2,3),
                            (571,260,1.14,3,5), (564,263,.96,0,4), (522,301,1.22,1,4),
                            (527,306,.91,0,4), (538,346,1.32,2,6), (561,357,1.14,0,5),
                            (601,318,1.26,2,4), (195,389,1.39,3,6)]:
        grass(x-4,y+1,1.6)
        flowers(x,y,size,petals[kind],n)
    for cx,cy in [(8,220),(30,255),(94,267),(47,309),(80,342),(114,336),
                  (166,322),(203,367),(312,382),(451,324),(489,343),(514,327),
                  (503,228),(578,235),(568,281),(550,318),(592,361)]:
        for i in range(9):
            x, y = cx+dice(-7,7),cy+dice(-2,2)
            dx,h = dice(-4,2),dice(3,7)
            dash(x-2,y,5,field[3])
            draw.line((x,y,x+dx,y-h),field[2])
            draw.line((x-1,y-1,x+dx-1,y-h),field[4])
            draw.point((x+dx-1,y-h),field[9])


def paint():
    sky()
    clouds()
    peaks()
    lake()
    shore()
    terrain()
    flecks()
    fence()
    wayside()
    im.save(Path(__file__).with_name('landscape.png'), optimize=True)


if __name__ == '__main__':
    paint()
