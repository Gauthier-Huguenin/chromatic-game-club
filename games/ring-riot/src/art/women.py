"""Hand-drawn, tile-conscious boxing cels for Roxy, Onyx, Luna, and Sol.

Integer canvas coordinates, no antialiasing. Each fighter has four GBC ramps.
The two halves of the face, arms, and gloves share a local coordinate system.
"""
from PIL import Image, ImageDraw
from math import cos, sin, radians, hypot

def _palette(onyx):
    common = dict(k='100e28', w='fff8ed')
    if onyx == 2:
        colors = dict(d='933557', s='ed807a', h='ffe1be',
                      b='7c163c', y='ef2946', c='ff884e',
                      r='55219a', p='a663ff')
    elif onyx == 3:
        colors = dict(d='611a3b', s='a0422c', h='ea773a',
                      b='a9202a', y='ff6c15', c='ffe54d',
                      r='cd4115', p='ffb422')
    elif onyx:
        colors = dict(d='6c213b', s='c25239', h='ff9f5e',
                      b='3c2362', y='7047a0', c='bd8cea',
                      r='117844', p='acfc38')
    else:
        colors = dict(d='b33852', s='f98964', h='ffe1ab',
                      b='b84b24', y='ffb91c', c='fff39a',
                      r='b21157', p='ff4688')
    colors.update(common)
    colors = {k:tuple(bytes.fromhex(v)) for k, v in colors.items()}
    return colors, [[colors[c] for c in codes] for codes in
                    ('kdsh','kshw','kbyc','krpw')]

class _Pen:
    def __init__(self, image, colors, x=0, y=0, flip=False, scale=1):
        self.image = image
        self.d = ImageDraw.Draw(image)
        self.colors, self.x, self.y = colors, x, y
        self.sx, self.sy = (-1 if flip else 1)*scale, scale

    def xy(self, x, y):
        return self.x + round(self.sx*x), self.y + round(self.sy*y)

    def part(self, x=0, y=0, flip=False, scale=1):
        return _Pen(self.image, self.colors, *self.xy(x,y), flip, scale)

    def points(self, coords):
        return [self.xy(x,y) for x,y in zip(coords[::2],coords[1::2])]

    def p(self, color, *coords):
        self.d.polygon(self.points(coords), self.colors[color[0]],
                       self.colors[color[1]] if len(color)>1 else None)

    def l(self, color, *coords):
        points = self.points(coords)
        if len(points)==1:
            self.d.point(points, self.colors[color])
        else:
            self.d.line(points, self.colors[color])

    def e(self, color, x, y, w, h):
        x1, y1 = self.xy(x,y)
        x2, y2 = self.xy(x+w-1,y+h-1)
        rect = (min(x1,x2), min(y1,y2), max(x1,x2), max(y1,y2))
        self.d.ellipse(rect, self.colors[color[0]],
                       self.colors[color[1]] if len(color)>1 else None)

def _pony(a):
    # High ponytail, two flipped-up ends with a split of negative space.
    a.p('yk',45,15, 47,8, 51,4, 56,2, 69,2, 76,5, 81,10, 84,17,
        86,27, 90,30, 93,29, 90,34, 86,36, 80,35, 78,32, 79,38, 83,42,
        88,43, 84,46, 74,46, 69,43, 65,37, 63,27, 61,23, 56,20)
    a.p('b',49,14, 55,9, 63,10, 69,16, 73,30, 77,39, 81,43, 86,44, 83,45,
        75,45, 70,42, 66,36, 64,26, 61,21)
    a.p('b',71,12, 75,17, 79,28, 83,33, 89,33, 86,35, 81,34, 77,29)
    a.p('c',53,6, 59,3, 68,3, 74,5, 79,10, 81,15, 76,10, 71,8, 72,11,
        66,7, 61,6, 64,8, 59,7)
    a.l('c',82,17, 85,28, 89,31)
    a.l('y',68,28, 70,38, 75,43)
    a.e('pk',44,5,14,14)
    a.e('w',49,6,5,3)

def _puffs(a):
    # Double puffs with a violet rim and lime elastic bands.
    for side in (0,1):
        g = a.part(95*side,0,side)
        lobes = [(17,10,8),(22,7,7),(27,9,6),(32,12,7),
                 (33,18,6),(28,22,8),(21,21,7),(16,17,8)]
        for x,y,r in lobes:
            g.e('k',x-r,y-r+2,2*r+1,2*r+1)
        for x,y,r in lobes:
            g.e('b',x-r+1,y-r+3,2*r-1,2*r-1)
        for x,y,r in lobes[:4]:
            g.e('y',x-r+1,y-r+3,2*r-1,r+1)
            g.l('c',x-r+3,y-r+5, x-1,y-r+4, x+1,y-r+4)
            g.e('b',x-r+3,y-r+7,r,r)
        g.p('k',13,17, 16,20, 19,20, 21,18, 23,20, 22,22, 27,21,
            29,18, 33,18, 35,23, 31,28, 24,29, 21,27, 17,27, 14,23)
        g.l('y',11,18, 12,16, 15,16)
        g.l('y',17,23, 18,22, 20,22)
        g.p('pk',24,28, 25,20, 29,14, 35,11, 38,13, 36,24, 28,30)
        g.l('w',27,20, 30,15, 34,13)
        g.l('r',26,25, 30,20, 34,17)
        g.p('bk',27,25, 31,16, 38,13, 39,37, 35,44, 31,46, 33,39, 27,42,
            29,35)
        g.l('y',31,32, 32,36, 30,40)

def _hair(a, onyx):
    if not onyx:
        a.p('yk',34,31, 30,27, 29,21, 31,14, 36,9, 43,7, 50,7, 57,10,
            62,10, 67,13, 69,18, 68,25, 65,30, 61,36, 61,26, 58,23,
            55,17, 51,20, 43,23, 37,23, 36,26, 35,35, 33,32)
        a.p('b',31,25, 34,21, 42,18, 37,21, 47,19, 54,15, 51,19, 43,22,
            36,22, 35,26, 35,30)
        a.p('b',56,16, 61,21, 63,25, 66,25, 62,32, 62,26, 59,22)
        a.p('c',31,20, 34,14, 40,10, 44,9, 49,9, 44,11, 39,15, 40,12, 35,16, 36,14)
        a.p('c',37,18, 45,12, 51,11, 46,13, 41,17, 43,14)
        a.l('c',57,12, 62,12, 65,15, 67,20)
        a.l('c',59,14, 63,17, 64,19)
        a.l('b',54,11, 51,15, 46,17)
        a.l('b',53,14, 55,16)
        a.l('k',31,19, 33,16)
        a.l('y',30,24, 30,30, 28,32)
    else:
        a.p('bk',33,33, 28,26, 28,18, 32,12, 38,9, 46,7,
            56,8, 63,11, 67,17, 67,24, 64,32, 61,35, 61,26, 57,21,
            54,18, 51,21, 45,22, 39,21, 36,24, 35,32, 34,35)
        a.p('k',33,22, 40,18, 48,18, 54,16, 51,20, 45,21, 39,20, 35,25, 35,30)
        a.p('k',55,15, 58,19, 64,23, 62,28, 60,23)
        a.p('y',30,20, 32,15, 39,11, 46,9, 53,9, 48,11, 43,14,
            44,12, 38,17, 39,14, 34,18, 35,15)
        a.l('c',38,12, 41,11, 44,11)
        a.l('y',56,10, 61,12, 65,16, 66,21)
        a.l('y',56,12, 59,16, 63,18)
        a.l('c',60,13, 63,15)
        a.l('p',29,22, 33,19)
        a.l('p',30,25, 34,22)
        a.l('p',62,20, 66,23)
        a.l('p',62,23, 65,26)
        a.l('y',32,28, 34,31, 34,36, 32,40)
        a.l('y',64,28, 63,32, 64,37)

def _face(a, onyx, expression):
    # Face planes and ears. Brows narrow by one pixel during the wind-up.
    a.p('sk',32,24, 36,16, 47,13, 59,15, 64,24, 62,35,
        59,39, 52,45, 49,46, 46,46, 41,43, 35,37)
    a.p('h',36,23, 51,16, 58,20, 61,25, 60,35,
        56,40, 49,45, 46,44, 39,37, 37,33)
    for side in (0,1):
        g = a.part(side*95,0,side)
        g.p('sk',34,29, 32,27, 30,28, 30,32, 33,36, 36,36)
        g.l('d',32,30, 34,33)
        g.e('pk',31,34,5,6)
        g.l('w',32,36, 33,35)
        g.p('s',36,23, 42,23, 46,26, 45,31, 37,31)
        g.l('s',37,33, 40,33)
        g.l('s',39,34, 41,34)
        if expression == 'hurt':
            g.l('k',37,26, 41,28, 45,29, 38,31)
            g.l('k',39,27, 43,29, 39,30)
            g.l('k',37,29, 40,29)
            g.l('k',37,24, 41,24, 45,26)
        elif expression == 'ko':
            g.l('k',37,28, 39,29, 44,29, 45,28)
            g.l('k',39,30, 43,30)
            g.l('k',37,30, 39,29)
            g.l('k',37,26, 41,24, 44,24, 46,22)
        else:
            f = 1 if expression in ('swing','wind') else 0
            g.p('k',36,25, 40,23, 44,24+f, 46,26+f, 44,26+f,
                40,24, 38,24)
            g.p('w',37,27, 41,26, 45,28+f, 45,31, 40,31, 38,30)
            g.p('k',36,26, 39,27, 41,26, 45,28+f, 45,29+f,
                40,28, 38,29, 37,28)
            g.l('k',37,29, 39,29)
            g.p('k',40,28, 44,28, 44,30, 43,31, 41,31, 40,30)
            g.l('w',41,28+f)
            g.l('w',42,28+f)
            g.l('s',42,31, 43,31)
            g.l('s',41,32, 43,32)
    a.p('s',47,30, 45,34, 48,36, 50,34, 49,34)
    a.l('d',46,34, 47,35)
    a.l('d',47,35, 48,35)
    a.l('w',47,34)
    if expression in ('swing','hurt'):
        a.p('k',44,40, 45,38, 49,37, 51,38, 52,41, 50,42, 46,42)
        a.l('w',46,39, 50,39)
        a.l('d',47,41, 50,41)
    elif expression in ('ko','wind'):
        a.l('k',44,39, 46,38, 50,38, 52,39)
        a.l('d',47,40, 49,40)
    elif onyx:
        a.p('d',42,37, 46,38, 49,37, 53,38, 51,40, 48,41, 45,40)
        a.l('k',42,37, 45,39, 51,39, 53,38)
        a.l('w',46,38, 49,38)
        a.l('h',47,40, 49,40)
        a.l('d',44,35, 46,35)
        a.l('d',50,35)
        a.l('k',55,33)
    else:
        a.p('d',43,38, 47,37, 49,38, 54,36, 51,40, 48,41, 45,40)
        a.l('k',43,38, 47,39, 50,39, 54,36)
        a.l('w',46,38, 50,38)
        a.l('h',48,40, 49,40)
    _hair(a,onyx)

def _body(a, onyx):
    # Shoulders and neck.
    a.p('sk',40,36, 55,36, 57,43, 65,46, 70,46, 76,51,
        74,65, 67,69, 64,79, 70,95, 24,95, 30,80, 25,67,
        19,58, 22,49, 28,46, 35,45, 39,43)
    a.p('d',37,44, 40,41, 56,41, 58,45, 50,49, 49,52, 46,50)
    a.p('h',33,48, 42,49, 48,53, 54,50, 62,47, 63,57,
        45,66, 31,58)
    a.p('h',33,72, 62,72, 59,78, 61,87, 36,87)
    # Serratus and oblique highlights narrow into the waistband.
    a.p('d',27,72, 37,75, 34,79, 36,83, 30,83)
    a.p('d',68,72, 58,75, 61,79, 59,83, 65,83)
    a.p('s',34,74, 41,76, 39,78, 42,82, 36,82)
    a.p('s',61,74, 54,76, 56,78, 53,82, 59,82)
    a.l('s',40,78, 45,79)
    a.l('s',47,77, 47,81)
    a.l('s',52,79, 56,78)
    a.l('d',47,82, 48,82)
    for side in (0,1):
        g=a.part(95*side,0,side)
        g.l('d',38,46, 43,48, 45,50)
        g.l('d',35,49, 39,50, 42,50)
        g.p('rk',25,57, 29,52, 31,46, 36,45, 40,55, 49,60, 49,74,
            31,74, 26,67)
        g.p('p',28,58, 33,47, 35,47, 38,56, 46,60,
            44,65, 40,67, 32,66, 28,63)
        g.l('w',35,47, 39,56, 46,59)
        g.p('w',29,59, 31,55, 34,54, 33,57)
        g.l('r',31,57, 36,52)
        g.l('w',32,70, 38,71, 45,71)
        g.l('p',28,62, 31,65, 34,66)
        g.l('k',29,66, 33,69, 41,69, 44,68)
        g.l('p',31,71, 40,72, 47,72)
    a.p('r',45,60, 48,61, 50,60, 51,70, 44,70)
    a.p('k',31,73, 64,73, 63,75, 32,75)
    if onyx:
        # High collar, angular diagonal seam and electric bolt.
        a.p('rk',35,46, 42,51, 53,51, 60,46, 65,59,
            49,73, 32,68, 29,58)
        a.p('p',36,48, 42,52, 53,52, 59,48, 63,58, 53,68, 37,66, 31,60)
        a.l('w',36,48, 41,52, 54,52, 59,48)
        a.p('k',50,54, 40,65, 45,65, 41,74, 57,60, 51,60, 56,54)
        a.p('w',51,55, 43,63, 48,63, 44,71, 54,61, 49,61, 54,55)
    else:
        a.p('w',47,57, 49,61, 53,61, 50,64, 51,68,
            47,66, 44,68, 45,64, 42,61, 46,61)
    # High trunks and belt.
    a.p('rk',30,82, 40,84, 54,84, 65,82, 74,97, 21,97)
    a.p('k',30,83, 39,85, 55,85, 65,83, 68,89, 55,92, 40,92, 27,89)
    a.l('w',30,85, 39,87, 55,87, 65,85)
    a.l('p',29,87, 39,89, 55,89, 66,87)
    a.p('wk',41,84, 54,84, 54,92, 41,92)
    a.p('p',44,85, 51,85, 48,88, 51,91, 44,91, 47,88)
    for side in (0,1):
        g=a.part(95*side,0,side)
        g.p('p',28,90, 37,92, 33,97, 24,97)
        g.l('w',32,91, 29,96)

def _glove(a,onyx):
    # Folded leather, attached thumb, bright wrist tape, two specular gleams.
    a.p('wk',-9,4, 8,4, 9,16, 5,19, -4,19, -9,17)
    a.p('k',-8,11, 7,11, 7,16, 5,17, -2,17, -8,15)
    a.p('p',-8,12, 1,13, 1,16, -4,16, -8,14)
    a.l('w',4,13, 5,15)
    a.p('rk',-10,9, -13,4, -13,-5, -11,-10, -7,-13, 2,-14, 7,-12,
        10,-9, 11,-3, 14,-1, 14,5, 11,10, 6,12, -3,12)
    a.p('p',-12,-5, -10,-10, -6,-12, 1,-13, 6,-11, 9,-8,
        9,-4, 5,-2, 4,1, 5,5, 1,7, -5,7, -10,4, -12,0)
    a.p('w',-11,-5, -9,-9, -6,-11, -2,-11, -5,-9, -7,-6)
    a.l('w',-10,-2, -9,-3)
    a.l('k',10,-3, 7,-2, 5,1, 6,5, 8,7)
    a.p('p',7,1, 10,-2, 13,0, 13,3, 10,6, 8,5)
    a.l('w',9,0, 10,-1, 12,0)
    a.l('k',-7,9, -2,10, 4,9)
    a.l('r',-11,3, -8,4)
    a.l('w',3,-9, 5,-8)
    a.l('k',-11,4, -9,6, -7,7)
    a.l('r',-9,-9, -6,-10)
    a.l('w',-8,-9, -5,-10)
    a.l('w',7,-7, 8,-5)
    a.l('r',0,-11, 3,-10)
    a.l('p',-6,11, 0,11)
    a.l('r',-11,-1, -9,2, -5,4)
    a.l('r',-6,2, -3,5)
    if onyx == 2:
        a.p('r',1,-9, -4,-8, -7,-4, -7,1, -4,4, 1,5, 5,1, 0,-1, -1,-4)
        a.p('w',0,-8, -4,-7, -6,-4, -6,0, -4,3, 0,4, 4,1,
            0,1, -2,-1, -3,-4)
        a.l('w',2,-6,2,-3)
        a.l('w',1,-5,3,-5)
    elif onyx == 3:
        a.p('r',-2,-10, 0,-6, 4,-7, 2,-3, 5,-1, 1,0, 2,4, -2,2,
            -5,5, -5,1, -9,1, -7,-3, -9,-7, -5,-6)
        a.p('w',-2,-8, 0,-5, 2,-5, 1,-3, 3,-2, 0,-1, 0,2, -2,1,
            -4,3, -4,0, -7,0, -6,-3, -7,-5, -4,-5)
        a.p('p',-3,-4, -1,-4, 0,-3, -1,-1, -3,-1, -4,-3)
    elif onyx:
        a.p('r',-1,-8, -7,0, -3,0, -6,6, 4,-3, 0,-3, 4,-8)
        a.p('w',0,-7, -5,-1, -1,-1, -3,2, 2,-2, -1,-2, 2,-7)
    else:
        a.p('r',-7,-3, -5,-5, -3,-5, -1,-3, 1,-5, 3,-5, 5,-3,
            5,0, -1,6, -7,0)
        a.p('w',-6,-3, -5,-4, -3,-4, -1,-2, 1,-4, 3,-4, 4,-3,
            4,-1, -1,4, -6,-1)

def _moon(a,x,y,scale=1):
    q=a.part(x,y,scale=scale)
    q.p('wk',2,-7, -3,-6, -6,-3, -6,2, -3,5, 2,6, 6,2, 1,2,
        -2,-1, -2,-4)
    q.l('p',-4,0, -2,3, 1,4)

def _twinkle(a,x,y,shade='w',s=3):
    a.l(shade,x-s,y,x+s,y)
    a.l(shade,x,y-s-1,x,y+s+1)
    a.l('w',x-1,y,x+1,y)

def _mane(a,sol):
    if sol:
        # Swept feather fan. Each leaf has an inset spine and forked split.
        for side in (0,1):
            g=a.part(95*side,0,side)
            g.p('bk',9,15, 25,23, 27,8, 34,17, 37,6, 45,16, 41,34,
                22,32, 13,26, 21,26)
            for x,y,ex,ey,curve in [(7,36,34,42,5),(1,21,32,34,6),
                                   (8,8,34,27,8),(22,2,40,24,6),
                                   (34,1,46,19,3)]:
                g.p('yk',x,y, x+curve,y, ex-2,ey-10, ex+1,ey-3, ex,ey,
                    x+curve+2,y+10, x+curve+4,y+10, x+4,y+7)
                g.p('b',x+3,y+3, ex,ey-2, ex,ey-1, x+curve+4,y+9,
                    x+curve+6,y+10, x+5,y+7)
                g.l('c',x+2,y+1,x+curve,y+1,ex-5,ey-9)
                g.l('c',x+4,y+3, ex-1,ey-3)
            g.p('dk',21,23, 24,18, 34,14, 43,10, 44,30, 38,44,
                27,48, 19,43, 23,39, 18,34, 23,34, 20,29)
            for x,y in [(24,27),(28,20),(24,38),(30,43)]:
                g.l('s',x-1,y+2, x,y, x+3,y-1, x+4,y+1)
                g.l('k',x,y+4, x+4,y+5, x+6,y+2)
        a.p('ck',39,15, 43,7, 47,2, 52,9, 54,14)
        a.p('y',44,14, 47,6, 50,14)
    else:
        # Long scarlet hair curls across the shoulders in two ribbons.
        for side in (0,1):
            g=a.part(95*side,0,side)
            g.p('bk',47,6, 35,6, 25,14, 20,25, 16,29, 12,31, 15,32, 11,37,
                10,44, 13,50, 7,56, 6,65, 1,69, 10,68, 16,64, 19,72,
                26,77, 24,70, 35,65, 44,54)
            g.p('y',35,9, 28,14, 22,25, 16,31, 21,29, 13,38, 13,44, 16,48,
                13,55, 9,58, 8,64, 6,67, 12,64, 20,55, 22,47, 21,41, 27,34)
            g.p('c',25,22, 22,28, 17,32, 21,31, 15,37, 14,43, 18,37, 24,31)
            g.l('k',27,27, 25,33, 19,40, 21,47)
            g.l('y',26,37, 24,43, 25,50, 20,59, 19,65)
            g.l('c',15,56, 12,59, 10,64)

def _crown(a,sol):
    if sol:
        a.p('dk',31,31, 26,23, 27,18, 32,12, 38,10, 45,11, 48,9,
            52,11, 59,10, 66,16, 68,22, 63,31, 60,23, 55,21, 49,22,
            43,20, 36,22, 34,29)
        for side in (0,1):
            g=a.part(95*side,0,side)
            g.l('s',30,22, 31,18, 37,14, 40,14)
            g.l('k',31,25, 34,20, 36,20, 40,17, 42,18)
            g.p('yk',24,14, 35,17, 46,14, 48,18, 40,19, 32,21, 28,19)
            g.l('c',28,16, 34,18, 43,16)
            g.l('c',31,19, 32,19)
            g.l('k',30,25, 27,31, 31,37)
            g.l('s',28,27, 28,30)
        a.p('ck',47,6, 50,11, 56,10, 54,15, 58,19, 52,19,
            51,24, 47,21, 43,24, 42,19, 37,19, 41,15, 39,11, 44,12)
        a.e('yb',43,11,9,9)
        a.e('c',44,12,6,6)
        a.l('w',45,13, 47,13)
    else:
        # Side part, asymmetrical fringe and midnight crescent diadem.
        a.p('yk',33,32, 27,36, 30,27, 25,31, 26,22, 23,23, 26,14, 32,8,
            40,4, 49,5, 56,3, 64,6, 70,14, 71,21, 74,25, 68,23, 71,35, 66,31,
            66,40, 60,31, 59,23, 54,16, 52,20, 47,24, 47,20, 39,23, 35,29)
        a.p('b',28,26, 31,20, 39,15, 34,20, 43,15, 50,10, 52,11,
            44,19, 38,22, 31,30, 33,22)
        a.p('b',56,11, 63,14, 67,20, 65,21, 68,29, 63,26, 65,36,
            61,30, 60,23)
        a.p('c',27,19, 29,14, 36,9, 41,7, 48,7, 43,10, 36,13, 39,10, 31,15, 31,14)
        a.l('c',54,6, 60,6, 65,10, 68,15)
        a.l('c',58,8, 62,10, 64,13)
        a.l('k',49,12, 46,16, 42,18)
        a.l('k',53,13, 55,16)
        a.p('rk',54,9, 57,4, 62,0, 63,6, 68,4, 67,11, 75,9,
            72,16, 67,20, 60,18)
        a.l('p',62,9, 66,6, 65,12, 71,11)
        _moon(a,60,11)
        _twinkle(a,68,15,'p',2)

def _newface(a,sol,expression):
    # Luna's little heart-shaped chin and elongated eyes. Sol has a broader
    # cheek and rounder jaw with a broad white grin.
    if sol:
        a.p('sk',32,18, 44,12, 60,16, 63,22, 63,34, 59,41, 53,45, 43,45,
            37,41, 32,34)
        a.p('h',35,24, 44,18, 56,18, 61,25, 60,35, 54,42, 44,43, 37,36)
    else:
        a.p('sk',31,21, 38,14, 54,12, 65,19, 60,36, 53,43, 49,46, 46,46,
            36,38)
        a.p('h',36,25, 53,15, 59,21, 59,33, 55,40, 49,45, 45,43, 37,35)
    for side in (0,1):
        g=a.part(side*95,0,side)
        g.e('sk',29,28,6,9)
        g.l('d',31,30,33,34)
        if sol:
            g.e('ck',27,33,10,12)
            g.e('d',29,35,6,8)
            g.l('w',28,37,30,34)
        else:
            g.p('wk',32,33, 34,37, 32,43, 29,37)
            g.l('p',31,38, 32,40)
        g.p('s',35,26, 38,22, 45,25, 46,29, 44,30, 39,30)
        g.l('s',38,33, 43,32)
        if expression in ('ko','hurt','closed') or (expression=='wink' and side):
            g.l('k',36,28, 40,30, 44,30, 45,29)
            g.l('k',36,30, 40,29, 44,29)
            g.l('k',38,25, 43,24, 45,22)
            if expression=='hurt':
                g.l('k',38,27, 44,29, 40,31)
        else:
            fierce=1 if expression in ('wind','swing','charge') else 0
            g.p('k',35,25, 40,22, 45,24+fierce, 46,26+fierce, 40,24)
            if sol:
                g.p('w',36,28, 40,27, 44,27, 45,30, 44,31, 38,31)
                g.p('k',34,26, 37,27, 40,26, 45,28+fierce, 45,29+fierce,
                    40,28, 37,29)
                g.p('k',40,28, 43,28, 44,30, 43,31, 41,31, 40,30)
                g.l('w',41,28+fierce,42,28+fierce)
                g.l('d',38,32, 41,33)
                g.l('c',35,31, 36,32)
                g.l('c',37,34)
            else:
                g.p('w',36,27, 40,27, 44,28+fierce, 45,31, 39,31)
                g.p('k',34,25, 37,26, 40,26, 45,28+fierce, 45,29+fierce, 39,28, 38,29)
                g.l('k',35,28, 38,28)
                g.p('k',40,27, 43,28, 43,30, 41,31, 40,30)
                g.l('w',41,28+fierce,42,28+fierce)
                g.l('d',39,31, 42,32)
                g.l('s',39,34, 42,34)
    a.p('s',47,30, 45,34, 48,35, 50,34, 48,34)
    a.l('d',46,34, 47,35)
    a.l('d',45 if sol else 47,35, 49 if sol else 48,35)
    a.l('w',47,34)
    if expression in ('swing','hurt'):
        a.p('k',42,39, 45,37, 51,37, 53,39, 50,42, 46,42)
        a.l('w',45,38, 50,38)
        a.l('s',46,41, 50,41)
    elif expression in ('ko','wind','charge','closed'):
        a.l('k',43,39, 46,38, 50,38, 52,39)
        a.l('d',46,40,49,40)
    elif sol:
        a.p('k',40,36, 46,37, 54,36, 53,39, 50,41, 45,41)
        a.p('w',42,37, 48,38, 53,37, 50,39, 46,39)
        a.l('d',46,42,49,42)
    else:
        a.p('d',43,37, 46,37, 48,38, 51,37, 54,36, 50,40, 46,41)
        a.l('k',43,37, 46,39, 50,39, 53,37)
        a.l('w',46,38, 49,38)
        a.l('k',55,33)
    _crown(a,sol)

def _uniform(a,sol):
    _body(a,False)
    if sol:
        # Gold collar and short sun rays at the seams.
        a.p('bk',34,46, 46,51, 60,46, 63,51, 56,61, 47,67, 39,61, 31,51)
        for i in (0,1):
            g=a.part(95*i,0,i)
            g.p('y',34,47, 44,51, 47,53, 47,64, 38,59, 33,52)
            g.l('c',34,48, 39,52, 46,54)
            g.p('c',32,48, 37,58, 44,63, 36,61, 29,58, 33,58)
            g.l('w',31,61, 39,66, 45,67)
            g.l('b',28,63, 36,68, 44,69)
        a.e('ck',42,54,12,12)
        a.e('y',44,56,8,8)
        a.e('c',45,57,5,5)
        a.l('w',46,57, 48,57)
        a.p('ck',42,85,47,81,53,85,49,91,45,91)
    else:
        # Midnight bolero and silver crescent clasp.
        a.p('rk',38,41, 43,45, 53,45, 56,41, 60,47, 68,49, 71,57,
            63,56, 53,60, 48,67, 43,60, 34,56, 24,57, 26,48, 35,46)
        a.p('k',38,43, 45,47, 52,47, 57,43, 55,49, 49,54, 44,54, 39,50)
        a.l('p',38,47, 47,53, 56,47)
        a.p('r',41,59, 55,59, 53,69, 42,69)
        for i in (0,1):
            g=a.part(95*i,0,i)
            g.l('w',30,48, 36,47, 42,51)
            g.l('p',29,51, 36,50, 43,54)
            g.p('k',28,61, 39,66, 46,66, 44,70, 37,70, 32,67)
        _moon(a,47,60,1.2)
        _twinkle(a,53,56,'p',2)
        _twinkle(a,38,63,'w',1)

class _Turn(_Pen):
    """Draw the glove's individual panels at the wrist angle."""
    def __init__(self,a,x,y,flip,scale,angle):
        super().__init__(a.image,a.colors,x,y,flip,scale)
        self.cx,self.cy=cos(radians(angle)),sin(radians(angle))

    def xy(self,x,y):
        u,v=x*self.sx,y*self.sy
        return self.x+round(self.cx*u-self.cy*v), self.y+round(self.cy*u+self.cx*v)

def _limb(a,start,end,wide,narrow):
    # Tapered segment between two joints with the lit ridge on the upper left.
    x,y=start
    u,v=end
    length=max(1,hypot(u-x,v-y))
    dx,dy=(v-y)/length,(x-u)/length
    if dx+dy<0:
        dx,dy=-dx,-dy
    def point(t,m):
        width=wide+(narrow-wide)*t
        return round(x+t*(u-x)+dx*width*m),round(y+t*(v-y)+dy*width*m)
    a.p('s',*point(0,-1),*point(1,-1),*point(1,1),*point(0,1))
    a.l('k',*point(0,-1),*point(1,-1))
    a.l('k',*point(0,1),*point(1,1))
    a.p('d',*point(.02,.2),*point(1,.45),*point(1,.9),*point(.04,.9))
    a.p('h',*point(.06,-.7),*point(.75,-.8),*point(1,-.2),*point(.3,-.2))

def _joint(a,x,y,r):
    a.e('sk',x-r,y-r,2*r+1,2*r+1)
    a.p('d',x-2,y+r-1, x+r-1,y, x+r-2,y+r//2, x+2,y+r-1)
    a.p('h',x-r+2,y, x-r//2,y-r+2, x+1,y-r+2, x-2,y-2)

def _reach(a,shoulder,elbow,glove,index):
    x,y=shoulder
    u,v=elbow
    cuff=glove.xy(0,13)
    _joint(a,x,y,9)
    _joint(a,u,v,8)
    _limb(a,shoulder,elbow,8,7)
    a.p('h',x-7,y-1, x-5,y-5, x-2,y-7, x+2,y-7, x+4,y-5,
        x-2,y-3)
    a.l('d',x-6,y+2,x-3,y-1,x+1,y-2)
    a.l('h',x-6,y-3,x-2,y-6,x+2,y-6)
    a.l('k',x-5,y+3,x-1,y,x+2,y)
    if index==3:
        a.l('c',x-5,y+4,x,y+2,x+5,y+4)
    if index==2:
        a.l('r',x-5,y-4,x,y-6,x+5,y-4)
    if index==1:
        a.l('k',x-6,y+5,x-1,y+3,x+5,y+4)
        a.l('p',x-6,y+6,x-1,y+4,x+5,y+5)
    a.l('d',x+2,y+1,x+5,y+3,x+6,y+6)
    if glove.sy>1.6:
        return
    _limb(a,elbow,cuff,7,7)
    a.l('d',u-4,v+3,u-1,v+5,u+2,v+5)
    a.l('s',u-4,v+2,u-1,v+4,u+1,v+4)
    a.l('k',u-4,v+7,u-1,v+8,u+2,v+8)
    a.l('h',u-5,v+1,u-4,v+3,u-2,v+4)

# Each beat records torso translation, head translation, expression and the
# independently drawn left and right arms (elbow x/y, fist x/y, size, angle).
_MOVES = (
    { # HEART BEAT. Touch thumbs, cock the back hand and snap it downstage.
    'tell':  (0,0,0,0,'wink',(17,74,35,54,1,12),(78,74,60,54,1,-12)),
    'load':  (6,6,9,8,'wind',(28,79,42,55,.95,27),(84,59,81,32,.9,0)),
    'launch':(1,1,0,1,'swing',(20,78,25,52,1,8),(87,59,72,38,1.48,-28)),
    'smash': (-6,0,-10,0,'swing',(17,79,13,50,.9,-5),(79,69,60,46,2.32,-42)),
    'follow':(-9,7,-13,9,'wind',(13,70,14,41,.88,-1),(77,65,47,57,1.56,-67)),
    'taunt': (-3,2,-6,2,'wink',(12,72,26,78,.8,125),(71,57,54,44,.87,-58)),
    },
    { # BOLT STEP. A cross guard opens into a sharp low weave and rising left.
    'tell':  (2,2,3,4,'wind',(18,73,65,46,.9,60),(77,73,30,46,.9,-60)),
    'load':  (-11,14,-16,18,'charge',(9,80,16,65,1.04,25),(74,72,54,43,.95,-42)),
    'launch':(-4,6,-6,9,'swing',(9,78,19,51,1.32,20),(78,79,68,46,.95,-16)),
    'smash': (8,2,11,1,'swing',(14,75,32,42,2.16,21),(86,74,81,54,.9,-4)),
    'follow':(11,0,14,0,'wind',(20,60,42,28,1.68,51),(87,79,78,48,.95,-19)),
    'taunt': (4,3,7,3,'wink',(12,50,17,24,.93,15),(87,49,79,23,.93,-15)),
    },
    { # MOON ARC. Trace the high edge of the moon, then hook across the jaw.
    'tell':  (0,12,0,15,'closed',(12,50,25,20,.87,33),(83,50,70,20,.87,-33)),
    'load':  (7,10,10,13,'charge',(25,79,41,55,.92,29),(87,42,73,16,.95,-28)),
    'launch':(-2,5,-6,8,'wind',(12,79,18,54,.88,13),(87,50,69,21,1.31,-52)),
    'smash': (-7,1,-12,0,'swing',(13,76,14,53,.87,-3),(88,62,55,45,2.08,-68)),
    'follow':(-6,5,-8,6,'swing',(16,82,16,67,.80,12),(72,66,29,56,1.59,-83)),
    'taunt': (4,1,8,1,'wink',(10,75,23,76,.86,105),(83,55,75,34,.81,-23)),
    },
    { # SUN FLARE. Wide V, compress elbows, then drive both gloves forward.
    'tell':  (0,1,0,0,'idle',(11,45,14,15,.86,8),(84,45,81,15,.86,-8)),
    'load':  (0,12,0,14,'charge',(11,78,34,59,1.06,39),(84,78,61,59,1.06,-39)),
    'launch':(0,4,0,4,'swing',(12,66,19,44,1.25,12),(83,66,76,44,1.25,-12)),
    'smash': (0,0,0,0,'swing',(15,72,24,46,1.74,9),(80,72,71,46,1.74,-9)),
    'follow':(0,6,0,6,'wind',(12,77,18,60,1.35,-14),(83,77,77,60,1.35,14)),
    'taunt': (0,1,0,1,'wink',(10,58,24,71,.82,131),(85,58,71,71,.82,-131)),
    })

def _heart(a,x,y,s):
    g=a.part(x,y,scale=s)
    g.p('pr',-8,-3, -6,-6, -2,-6, 0,-4, 2,-6, 6,-6, 8,-3,
        8,0, 0,8, -8,0)
    g.l('w',-6,-2, -5,-4, -3,-4)

def _spark(a,x,y,run,rise):
    # A jagged electric spark with an off-centre hot core.
    m,n=x+run//2,y+rise//2
    a.p('p',x,y, m+4,n-4, m+1,n+1, x+run,y+rise,
        m-4,n+3, m-1,n-1)
    a.l('w',x,y,m+2,n-2,m-2,n+2,x+run,y+rise)

def _comet(a,xy,c):
    a.p(c,*xy)
    a.l('w',*xy[:6])

def _accent(a,index,pose):
    # Most trails sit behind the glove and in front of the bicep.
    if index==0:
        if pose=='tell':
            _heart(a,14,30,.6)
            _heart(a,83,28,.74)
            _twinkle(a,22,19,'w',2)
        elif pose=='load':
            _heart(a,75,9,.7)
            _heart(a,89,15,.45)
            _twinkle(a,90,44,'p',3)
        elif pose=='launch':
            _comet(a,(94,6,88,29,76,40,78,24),'p')
            a.l('w',86,5,79,23,71,31)
        elif pose=='smash':
            _comet(a,(94,6,88,29,76,40,77,28),'p')
            _comet(a,(94,17,94,34,77,53,81,38),'w')
            _heart(a,13,13,.98)
            _twinkle(a,22,5,'p',2)
        elif pose=='follow':
            _comet(a,(93,16,84,37,60,48,74,36),'p')
            a.l('w',91,31,82,41,66,48)
        elif pose=='taunt':
            _heart(a,14,25,.96)
            _heart(a,24,13,.61)
            _twinkle(a,11,11,'p',2)
    elif index==1:
        if pose=='tell':
            _spark(a,8,29,20,26)
            _spark(a,82,26,-14,27)
            _spark(a,49,37,-8,18)
        elif pose=='load':
            _spark(a,10,19,12,29)
            _spark(a,3,32,8,26)
            _twinkle(a,25,53,'p',3)
        elif pose=='launch':
            _spark(a,8,86,12,-34)
            _spark(a,2,26,13,13)
            _spark(a,30,72,11,-17)
        elif pose=='smash':
            _spark(a,2,5,22,26)
            _spark(a,10,12,25,12)
            _spark(a,55,45,7,31)
        elif pose=='follow':
            _spark(a,7,76,20,-36)
            _spark(a,21,77,24,-29)
            _spark(a,42,66,16,-21)
        elif pose=='taunt':
            _twinkle(a,14,6,'p',2)
            _twinkle(a,82,6,'p',2)
            _spark(a,4,39,9,17)
            _spark(a,87,35,5,16)
    elif index==2:
        if pose=='tell':
            for x,y in [(9,11),(35,5),(84,9),(89,32),(5,32)]:
                _twinkle(a,x,y,'p',2)
        elif pose=='load':
            a.p('p',94,45, 92,29, 86,17, 79,10, 66,5, 81,7, 91,16, 95,26)
            a.l('w',94,27,89,17,80,11)
            _twinkle(a,60,6,'w',3)
        elif pose=='launch':
            a.p('p',94,50, 92,38, 84,24, 72,17, 55,11,
                65,7, 79,10, 90,19, 95,29)
            a.l('w',94,35,90,23,84,17,78,14)
            _twinkle(a,88,9,'p',2)
        elif pose=='smash':
            a.p('p',57,1, 79,3, 90,10, 95,21, 95,36,
                90,48, 72,59, 44,65, 67,49, 77,37, 80,24, 76,11)
            a.p('w',73,3, 86,7, 92,13, 95,20, 95,29, 90,37, 91,25,
                88,15, 82,9)
            _twinkle(a,89,5,'p',3)
        elif pose=='follow':
            a.p('p',82,5, 92,12, 95,26, 94,39, 84,53, 60,63, 29,64,
                21,53, 55,48, 77,40, 86,28, 87,17)
            a.p('w',87,9, 94,18, 95,29, 92,39, 84,49,
                66,56, 42,58, 65,52, 82,45, 90,34, 92,22)
            _twinkle(a,77,53,'p',2)
        elif pose=='taunt':
            _moon(a,15,18,1.5)
            _twinkle(a,24,11,'p',3)
            _twinkle(a,10,34,'w',2)
    elif index==3:
        for i in (0,1):
            g=a.part(95*i,0,i)
            if pose=='tell':
                g.p('c',8,35, 3,30, 2,21, 7,23, 12,31)
                _twinkle(g,25,5,'w',3)
            elif pose=='load':
                g.p('c',2,44, 12,47, 32,60, 14,54)
                g.p('y',6,57, 14,61, 22,61, 14,58)
            elif pose=='launch':
                g.p('c',1,6, 9,13, 19,29, 13,27)
                g.p('w',1,16, 10,26, 2,22)
                g.l('w',14,10,21,29)
            elif pose=='smash':
                g.p('c',1,0, 18,16, 27,38, 12,27)
                g.p('w',3,5, 12,17, 20,31, 11,22)
                g.p('c',18,4, 31,19, 37,32, 27,22)
                g.p('c',0,16, 9,28, 6,36, 1,31)
            elif pose=='follow':
                g.p('c',5,12, 16,34, 15,54, 8,34)
                g.l('w',8,11,20,30,24,47)
            elif pose=='taunt':
                _twinkle(g,13,37,'c',3)
                _twinkle(g,5,44,'w',2)

def _together(a,index,pose):
    if index==0 and pose=='tell':
        # An oversized heart spans the joined gloves.
        a.p('p',23,51, 28,45, 39,43, 48,54, 57,43, 69,47, 72,55,
            61,61, 49,65, 35,61, 29,58)
        a.p('r',30,49, 34,45, 42,45, 48,51, 54,45, 62,45, 66,49,
            66,54, 48,69, 30,54)
        a.p('w',32,50, 36,47, 42,47, 48,53, 54,47, 60,47, 64,50,
            64,54, 48,67, 32,54)
        a.p('p',41,53, 44,53, 48,57, 52,53, 55,53, 55,56, 48,62, 41,56)
        _twinkle(a,34,49,'w',4)
    elif index==1 and pose=='tell':
        _spark(a,54,43,-12,23)
    elif index==2 and pose=='tell':
        _moon(a,48,11,1.55)
        _twinkle(a,54,8,'w',2)
    elif index==3 and pose=='load':
        _twinkle(a,48,52,'c',7)
        _twinkle(a,48,52,'w',4)


class _Tilt(_Pen):
    """Rounded pen coordinates about the neck, before filling each polygon."""
    def __init__(self, a, x, y, angle, mirror=False, ox=0, oy=0):
        super().__init__(a.image,a.colors,x,y,mirror)
        self.ox,self.oy=ox,oy
        self.angle=angle
        self.cx,self.cy=cos(radians(angle)),sin(radians(angle))
    def xy(self,x,y):
        u=self.ox + self.sx*x-48
        v=self.oy + y-33
        return self.x+48+round(u*self.cx-v*self.cy),self.y+33+round(u*self.cy+v*self.cx)
    def part(self,x=0,y=0,flip=False,scale=1):
        if scale!=1:
            return _Turn(self,*self.xy(x,y),flip,scale,self.angle)
        return _Tilt(self,self.x,self.y,self.angle,flip,x,y)

def _expression(a,index,face):
    if face in ('wink','blink','laugh','kiss','closed'):
        for side in (0,1):
            if face=='wink' and side==0:continue
            g=a.part(95*side,0,side)
            g.p('s',36,26, 41,25, 46,27, 46,31, 42,32, 36,31)
            if face in ('laugh','wink'):
                g.l('k',36,27, 38,29, 42,27, 45,29)
                g.l('k',36,30, 40,28, 43,28, 45,30)
                g.l('h',40,30, 43,30)
            else:
                g.l('k',36,28, 39,30, 43,30, 45,28)
                g.l('k',37,30, 39,29, 44,29)
    if face in ('laugh','grin'):
        a.p('h',41,36, 54,36, 50,42, 45,42)
        a.p('k',41,36, 46,37, 50,37, 54,36, 52,40, 49,42, 46,42, 43,40)
        a.p('w',43,37, 47,38, 52,37, 50,39, 45,39)
        if face=='laugh':a.l('d',46,41,49,41)
        else:a.l('w',46,40,49,40)
    if face in ('kiss','stun'):
        a.p('h',40,36, 55,36, 52,42, 44,42)
        if face=='kiss':
            a.p('d',44,38, 46,37, 48,38, 50,37, 51,39, 48,41, 45,40)
            a.l('k',46,39,49,39)
        else:
            a.e('k',45,37,6,5)
            a.l('w',46,38,49,38)
            for side in (0,1):
                g=a.part(95*side,0,side)
                g.e('wk',37,25,9,8)
                g.e('k',41,28,2,3)
    if face=='dizzy':
        for side in (0,1):
            g=a.part(95*side,0,side)
            g.p('s',36,26, 45,26, 45,31, 36,31)
            g.l('k',36,28,38,31,43,31,45,29,43,26,39,26,39,29,42,29,42,28)
        a.p('h',41,36, 54,36, 51,41, 45,41)
        a.l('k',43,39,46,38,49,40,52,39)

def _wear(head,torso,level,face):
    # Keep the scratches fixed to the features even in a tilted or recoiling pose.
    if not level:return
    g=head
    g.p('s',35,32,43,32,45,34,40,36,37,35)
    g.p('d',36,32,40,33,43,32,42,34,39,35)
    g.l('k',37,33,39,34,41,34)
    g.l('d',39,37,42,35)
    g.l('k',41,37,43,35)
    g.l('w',57,28,58,31,57,32)
    g.l('k',59,30,59,32,58,33)
    g.l('d',50,41,52,40,53,40)
    torso.l('k',32,59,35,56)
    torso.l('r',32,60,36,56)
    torso.l('w',34,61,37,58)
    if level<2:return
    # Low health. Half-shut left eye, cheek tape and sweat at the jawline.
    if face not in ('ko','hurt','dizzy','closed','laugh','blink','kiss'):
        g.p('d',36,27, 41,26, 45,28, 45,31, 39,32, 36,30)
        g.l('k',36,28,39,29,44,29,45,30)
        g.l('k',36,30,40,30,43,30)
        g.l('s',39,31,43,31)
    g.p('sk',51,35,54,33,59,36,57,39)
    g.p('w',52,35,54,34,58,36,57,38)
    g.l('s',54,35,54,36)
    g.l('k',51,40,52,42)
    g.l('d',49,41,50,43)
    g.l('w',36,36,36,39,35,40)
    g.l('k',37,38,37,40,35,41)
    torso.l('k',58,62,63,58)
    torso.l('w',57,63,60,61)
    torso.l('r',59,64,62,61)
    torso.l('k',59,65,63,62)

def _wear_leather(g,level):
    # A strip of exposed leather on each glove. Anchor the abrasion
    # on the knuckle panel, not the logo, at every size and wrist angle.
    if not level:return
    g.l('r',-10,-1,-8,-4)
    g.l('k',-11,0,-9,-3)
    g.l('w',-10,2,-7,-2)
    if level==2:
        g.l('k',-5,1,-7,4)
        g.l('w',-6,4,-4,1)

def draw(index,pose,damage=0):
    from women_motion import key
    colors,pal=_palette(index)
    img=Image.new('RGBA',(96,96))
    a=_Pen(img,colors)
    if pose in _MOVES[index]:
        dx,dy,hx,hy,face,*arms=_MOVES[index][pose]
        angle=0
    else:
        dx,dy,hx,hy,angle,face,*arms=key(index,pose)
    torso=a.part(dx,dy)
    head=_Tilt(a,hx,hy,angle)
    lag=angle//4
    if index==0:
        _pony(_Tilt(a,hx,hy,angle+lag))
        head.p('bk',32,21,65,20,66,36,70,41,64,42,57,37,52,39,41,39,34,42,29,41,33,37)
    elif index==1:
        _puffs(head)
    else:
        _mane(head, index==3)
    if index<2:
        _body(torso,index)
        _face(head,index,face)
    else:
        _uniform(torso,index==3)
        _newface(head,index==3,face)
    _eyes(head,index,face)
    _expression(head,index,face)
    if face in ('grin','wink','idle') and index in (0,2):
        head.l('s',42,41,45,43,48,44,51,43)
        head.l('w',47,42,49,42)
    _wear(head,torso,damage,face)
    fists=[]
    for i,(u,v,x,y,size,tilt) in enumerate(arms):
        g=_Turn(a,x,y,i,size,tilt)
        _reach(a,(dx+(71 if i else 24),dy+55),(u,v),g,index)
        fists.append(g)
    _accent(a,index,pose)
    for g in sorted(fists,key=lambda pen:pen.sy):
        _glove(g,index)
        _wear_leather(g,damage)
    _together(a,index,pose)
    _fx(a,index,pose)
    return img,pal

def _split(a,x,y,wide):
    """Two halves of Roxy's falling heart."""
    for s in (-1,1):
        g=a.part(x+s*wide,y,s>0)
        g.p('pk',0,-3,-5,-7,-9,-6,-11,-3,-11,0, -2,9,1,4,-2,1)
        g.p('r',-9,0,-6,0,-4,3,-2,3,-3,6)
        g.l('w',-9,-2,-8,-4,-6,-5)
        g.l('w',0,-3,-2,0,0,3)

def _flare(a,x,y,r):
    g=a.part(x,y,scale=r/10)
    g.p('ck',0,-10, 3,-5, 8,-7, 6,-2, 11,0, 6,2, 8,7, 3,5, 0,10,
        -3,5,-8,7,-6,2,-11,0,-6,-2,-8,-7,-3,-5)
    g.e('yb',-5,-5,11,11)
    g.e('c',-4,-4,7,7)
    g.l('w',-3,-2,-1,-3,1,-3)

def _feather(a,x,y,angle,length):
    g=_Turn(a,x,y,False,length/16,angle)
    g.p('yk',0,-8, 4,-3, 4,1, 2,0, 3,3, 1,6, 0,8,-3,3,-4,0,-2,1,-4,-2,-3,-5)
    g.p('b',0,-4,2,-1,1,2,0,5)
    g.l('c',0,-6,-1,-2,0,6,1,10)

def _fx(a,index,pose):
    if not pose.startswith(('enter','win','fall')) or not pose[-1].isdigit():
        return
    j=int(pose[-1])
    if index==0:
        if pose.startswith('enter'):
            if j<=3:
                _heart(a,40+12*j,24-4*j,.68)
                _twinkle(a,49+12*j,20-4*j,'p',2)
                _heart(a,47+12*j,43-4*j,.42)
            if 3<=j<=7:
                _heart(a,8+2*(j-3),56-8*(j-3),.66)
                _heart(a,1+2*(j-3),71-9*(j-3),.4)
            if 4<=j<=8:
                _twinkle(a,27,22,'p',2 if j in (4,8) else 4)
                _twinkle(a,82,46, 'w',3 if j in (5,7) else 2)
        elif pose.startswith('win'):
            if j>=3:
                x,y,s=((49,37,.42),(56,34,.77),(65,28,1.02),(72,21,1.12),
                       (68,14,.83),(47,9,.69))[j-3]
                _heart(a,x,y,s)
                _twinkle(a,x-5,y-4,'w',2)
            if j>=5:
                _heart(a,7+(j-5)*3,39-(j-5)*7,.78)
                _heart(a,1+(j-5)*2,58-(j-5)*8,.47)
                _twinkle(a,11+(j-5)*3,34-(j-5)*7,'w',3)
            if j==8:
                _heart(a,80,53,.6)
                _twinkle(a,90,42,'p',3)
        elif j in (0,1):
            _twinkle(a,13,20-j*4,'w',4)
            _twinkle(a,68,14-j*4,'p',5)
        else:
            _split(a,(15,22,30,42,57,63,68)[j-2],(18,16,13,12,17,32,42)[j-2],j-2)
            _twinkle(a,84,24+4*j,'w',2 if j>4 else 4)
            _twinkle(a,8,34+2*j,'p',3)
    elif index==1:
        if pose.startswith('enter'):
            if j<=4:
                tail=(80,61,44,28,18)[j]
                for y,run in ((16,10),(20,13),(39,21),(64,11)):
                    a.p('p',tail,y+1,tail+run,y,tail+5,y+2)
                    a.l('w',tail+1,y+1,tail+5,y+1)
                _spark(a,tail+10,22,22,12)
                _spark(a,tail+25,61,23,-8)
            if j==6:
                _twinkle(a,48,52,'p',6)
                _spark(a,42,49,12,12)
            if 6<=j<=8:
                _spark(a,2,27-j,16,18)
                _spark(a,92,21-j,-12,23)
                _twinkle(a,75,4+j,'p',2)
        elif pose.startswith('win'):
            if j in (2,3,4):
                _spark(a,30,49,34,4)
                _twinkle(a,48,52,'p',4)
            if j>=5:
                _spark(a,8,43,10,12+j)
                _spark(a,87,40,-8,13+j)
                _spark(a,25,22-(j-5)*3,12,-8)
                _spark(a,70,22-(j-5)*3,-12,-8)
                _twinkle(a,15,20-(j-5)*3,'w',2)
                _twinkle(a,79,21-(j-5)*3,'w',3)
        else:
            if j<=4:
                _spark(a,16-j,8,11,8+j)
                _spark(a,75,3,-11,14+j)
                _twinkle(a,4,30+2*j,'p',3)
                _twinkle(a,91,23+j,'p',4)
            else:
                d=j-5
                _spark(a,6,18+10*d,7,12)
                _spark(a,76,15+9*d,15,6)
                _spark(a,50,11+7*d,-7,14)
                _twinkle(a,32,24+7*d,'p',4-d)
                _twinkle(a,64,7+8*d,'w',4-d)
    elif index==2:
        if pose.startswith('enter'):
            if j<5:
                y=49-10*j
                _moon(a,48,y,1.5-j*.08)
                _twinkle(a,53,y-3,'w',2)
            if j<9:
                for x,y in ((10,8),(3,33),(26,19),(86,21),(70,8),(89,46)):
                    yy=(y-6*j)%72
                    _twinkle(a,x,yy,'p',2+(j+x)%3)
        elif pose.startswith('win'):
            if j>=2:
                # The crescent lifts off the right glove and sails overhead.
                x,y=((84,13),(71,7),(50,9),(30,7),(16,11),(9,14),(13,8))[j-2]
                _moon(a,x,y,1.2)
                _twinkle(a,x+6,y-4,'w',2)
                for dx in (12,23):
                    _twinkle(a,x+dx,y+3,'p',2)
            if j>=5:
                _twinkle(a,83,27-(j-5)*3,'p',4)
                _twinkle(a,74,34-(j-5)*4,'w',2)
        elif j<3:
            _moon(a,76-6*j,16-4*j,.88)
            _twinkle(a,23,9+2*j,'w',3)
        else:
            x,y=((44,12),(34,9),(27,12),(20,18),(15,32),(14,44))[j-3]
            _moon(a,x,y,1.4)
            _twinkle(a,x+6,y-3,'w',2)
            for u,v in ((25,6),(41,8),(77,10),(90,17),(64,2)):
                _twinkle(a,u,v+3*(j-3),'p',2+(u+j)%3)
    elif index==3:
        if pose.startswith('enter'):
            if j<5:
                _feather(a,22,10+9*j,40-17*j,18)
                _feather(a,74,0+7*j,-20+17*j,15)
            if j in (3,4,5,6,7):
                _twinkle(a,12,8+j,'c',3)
                _twinkle(a,78,42-j,'w',2)
            if j in (3,4):
                _flare(a,77,33-j*4,6+j)
            if j in (6,7):
                _flare(a,17,10+(j-5)*3,15-j)
        elif pose.startswith('win'):
            if 2<=j<=4:
                _flare(a,16,16,6+j)
            if j==5:
                _flare(a,77,17,11)
            if j>=6:
                n=j-6
                for side in (0,1):
                    g=a.part(side*95,0,side)
                    g.p('y',0,27, 17,36+n*2, 0,31)
                    g.p('c',0,34, 18,39+n, 0,37)
                    g.p('y',0,43, 19,42+n, 0,46)
                    g.l('w',0,41,9,41)
                    _twinkle(g,9,16-n*3,'w',3)
                    _twinkle(g,29,12-n*3,'c',4)
        else:
            for offset,x,y,spin in ((0,12,4,-1),(1,78,10,1),(3,28,4,-1),(4,66,6,1)):
                d=j-offset
                if d>=0:
                    _feather(a,x+spin*(6-d*2),y+8*d,spin*(32+23*d),17)
            if j>4:
                _twinkle(a,19,9+j*3,'c',3)
                _twinkle(a,79,8+j*4,'c',4)

# Individual 11x11 eye charts. Space keeps the contour from the facial plane.
# The white catchlight, lower iris and sclera fit one four-colour ramp.

_EYES=(
    ('  kkkkkh   ',
     ' kkksskkhh ',
     ' sshhhhkkkh',
     'ksshhhhsskh',
     ' kkkkkkkssh',
     ' kkwwkwkkks',
     '  kwwkkkwkh',
     '  swwkkkwwh',
     '   swkskwhh',
     '  sshkkshhh',
     '   sshhhhhh'),
    ('  kkkkkhh  ',
     ' kkkskkkhhh',
     ' sshhhkkkhh',
     ' sshhhhsskk',
     'kkkkkkksssh',
     ' kkkwkwkkkh',
     '  kwwkkkwwk',
     '   wwkkkwwh',
     '   swwkswhh',
     '   hhskshhh',
     '   sshhhhhh'),
    ('   kkkhhh  ',
     '  ksskkkhhh',
     '  hhhhskkkh',
     'ksshhhhsskh',
     'kkkkkkksssh',
     ' kkwwkwkkkh',
     '  kwwkkkwwk',
     '  swwkskwwh',
     '   hhwwkwhh',
     '    hssshhh',
     '    sshhhhh'),
    ('    kkkk   ',
     '  kkksskk  ',
     '  shhhhskkh',
     ' sshhhhhhsk',
     'kkkkkkksssh',
     ' kkwwkwkkkh',
     '  kwwkkkwwk',
     '  swwkkkwwh',
     '   wwkskwwh',
     '   sshksshh',
     '    sshhhhh'),
)
def _eyes(a,index,expression):
    if expression in ('ko','hurt','blink','laugh','kiss','closed','dizzy','stun'):
        return
    tense=expression in ('swing','wind','charge')
    for side in (0,1):
        g=a.part(95*side,0,side)
        for j,row in enumerate(_EYES[index]):
            for i,pixel in enumerate(row):
                if pixel==' ':continue
                g.l(pixel,35+i,23+j)
        if tense:
            g.p('k',37,24,40,23,45,26,45,27,43,27,40,25)
            g.l('k',37,28,43,28,45,29)
            g.l('w',41,28)
        if index==0:
            g.l('s',37,33,40,34,41,34)
            if not tense:
                g.l('k',37,24,40,23,42,24,44,25,45,26)
                g.l('s',46,26,46,27)
            g.l('w',41,29)
            g.l('k',41,28)
        if index==1:
            g.l('w',41,29)
            g.l('k',41,28)
            g.l('k',41,31)
        if index==2:
            g.l('w',41,29)
            g.l('k',41,28)
            g.l('k',42,30)
            g.l('k',40,31)
        if index==3:
            g.l('w',36,33,37,34)
            g.l('w',38,33,39,34)
    if index==1:
        a.l('s',38,22,37,24)
        a.l('k',55,34)
    if index==2:
        a.l('k',55,34)
