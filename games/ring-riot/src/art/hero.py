"""Ace's 64 × 80 native cels. A color Game Boy gives us 8 × 16 objects,
each with three opaque colors. All landmarks below are whole LCD pixels."""
from PIL import Image, ImageDraw
from math import hypot
from functools import lru_cache

def rgb(s):
    return tuple(bytes.fromhex(s))
K, B, C, W, S, O, H, D = map(rgb, '100e28 2655cf 02efde eeffff b33b51 ffa14e ffe390 8f2865'.split())
PALETTES = [
    [K,B,C], [K,C,W], [K,S,O], [K,O,C], [K,O,H], [K,B,O], [K,B,W], [K,D,O]
]
POSES = ['idle','bob','jabL','jabR','power','block','slipL','slipR','hurt','ko'] + ['rush%d'%i for i in range(9)] + ['jabMid','crossMid']
POSES += ['swayL','swayR','breathe','slipMidL','slipMidR','guardMid','jabStart','crossStart','jabBack','crossBack','recoil','recover']
POSES += [kind+str(i) for kind in ('enter','fall','win') for i in range(8)]

def pen(canvas, x=0, y=0, flip=False):
    d = ImageDraw.Draw(canvas)
    def points(coords):
        return [(x-a if flip else x+a, y+b) for a,b in zip(coords[::2],coords[1::2])]
    def poly(col,*coords):
        d.polygon(points(coords),fill=col)
    def line(col,*coords):
        d.line(points(coords),fill=col)
    return poly,line

def _head(layer, x, y, flying, wear=0):
    p,l=pen(layer,x,y)
    # Cobalt crown. The long quiff and a clipped nape make the band readable.
    p(K,0,10,-3,4,4,6,1,0,10,4,14,0,15,4,23,1,20,6,27,5,23,11,26,10,23,17,21,18,22,21,19,20,18,25,15,23,12,28,9,24,6,25,5,21,2,22,3,18,-1,19,0,14,-3,11)
    p(B,-1,6,6,8,4,3,11,6,13,3,14,7,20,4,17,8,23,7,20,10,16,10,19,8,12,10,13,8,10,8,10,11,6,10,3,9)
    p(B,2,10,6,11,7,12,2,11)
    l(C,5,5,8,6,9,7)
    l(C,15,7,18,6)
    l(B,1,16,4,17,7,17)
    l(B,17,19,20,17)
    l(B,15,22,17,20)
    # Wrap, folded band, and double tails in different phases of their sweep.
    p(K,-1,10,6,12,16,12,24,9,24,16,16,19,6,19,-1,16)
    p(B,0,12,7,13,16,13,23,11,23,15,16,18,7,18,0,15)
    p(C,0,11,6,13,16,13,23,10,22,14,15,16,5,16,0,14)
    l(C,14,16,18,15)
    l(W,17,13,20,12)
    # Carry the follow-through along the ribbon instead of cycling the whole body.
    wave=int(flying)
    a,b=[(0,0),(-5,-4),(-3,1),(3,3),(1,-2),(-7,0),(5,1)][wave]
    p(K,9,14,4,14,-3,10+a//2,-7,11+a//2,-13,8+a,-11,15+a,-6,18+a//2,1,18,8,19)
    p(C,6,16,-3,12+a//2,-8,12+a//2,-10,11+a,-8,14+a,-4,15+a//2,-1,14+a//2,3,17)
    p(K,8,16,4,16,-3,19+b//2,-11,20+b,-7,23+b,-10,26+b,-1,25+b//2,5,21,9,20)
    p(C,6,17,0,20+b//2,-7,21+b,-5,22+b,-7,24+b,-1,23+b//2,4,20)
    l(B,-6,24+b,-2,23+b//2)
    p(K,6,15,10,12,14,14,13,19,10,21,6,19)
    p(B,7,16,10,14,13,15,12,18,9,19,7,18)
    l(C,8,17,8,16,10,15,12,15)
    if wear:
        # A frayed edge, and a sweat bead running below the temple.
        l(K,20,12,19,14)
        p(C,22,18,23,21,22,23,21,22)
        l(W,22,20,22,21)
        if wear==2:
            p(K,-9,11+a,-6,13+a//2,-10,13+a)
            l(K,15,13,14,15)
            l(C,4,19,4,21,5,21)

def _glove(layer, x, y, flip=False):
    p,l=pen(layer,x,y,flip)
    # Padded leather, folded thumb and striped cuff.
    p(K,0,6,2,2,5,0,10,0,14,2,16,6,15,12,13,16,14,21,11,23,4,23,2,20,2,16,0,13)
    p(B,1,6,3,3,6,1,10,1,13,3,15,6,14,9,15,10,14,13,12,16,4,16,1,13)
    p(C,1,7,3,3,6,1,10,1,13,3,14,6,13,8,9,8,7,11,3,11,1,9)
    p(W,2,6,4,3,6,2,9,2,9,3,6,4,3,8,2,8)
    l(W,11,3,12,4)
    l(K,2,12,3,14,5,15,8,15)
    l(K,6,13,7,13,9,12)
    p(K,14,7,11,8,9,11,10,14,12,16,15,14,16,11,16,9)
    p(C,14,8,11,10,11,13,13,14,15,12,15,10)
    l(W,12,11,13,10,14,10)
    p(K,2,16,10,16,14,14,14,21,11,23,4,23,2,21)
    p(B,3,17,10,17,13,16,13,20,11,22,5,22,3,20)
    l(C,3,17,5,18,10,18,13,17)
    l(C,4,20,5,21,9,21)
    l(K,11,18,12,17)
    l(B,4,18,6,19)
    p(K,7,18,10,18,10,21,7,21)
    l(C,8,19,9,19,8,20)

def _joint(im, a, b, ra, rb):
    # Localized upper arm / forearm tracing around two connected pivots.
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    size=max(1,hypot(dx,dy))
    vx,vy=dy/size,-dx/size
    def shape(c,*points):
        v=[]
        for t,d in zip(points[::2],points[1::2]):
            w=d*(ra+(rb-ra)*t)
            v.append((round(x+t*dx+w*vx),round(y+t*dy+w*vy)))
        ImageDraw.Draw(im).polygon(v,c)
    shape(K,-.08,-.65,.13,-1,.71,-1,.98,-.8,1.12,-.22,1,.73,.56,1,.16,1,-.08,.63)
    shape(S,0,-.6,.15,-.86,.68,-.87,.95,-.65,1.05,-.18,.97,.58,.57,.83,.17,.82,0,.5)
    shape(O,.10,-.60,.25,-.78,.60,-.70,.96,-.42,.90,.13,.62,.34,.44,.06,.21,.16)
    shape(H,.20,-.58,.37,-.69,.58,-.63,.31,-.44)
    shape(K,.33,.69,.58,.55,.87,.22,.64,.58)

def _torso(im, raised=False, shift=0, drop=0, lean=0, wear=0):
    # Plane of the shoulder blades turns round the spine while the waist stays planted.
    cx=32+shift
    cy=48+drop
    p,l=pen(im,cx,cy)
    p(K,-9,-11,8,-11,9,-3,12,1,13,14,10,21,9,48,-8,48,-9,20,-14,13,-12,-2)
    p(S,-8,-9,8,-9,9,0,11,4,6,18,5,44,-7,44,-8,18,-11,4,-9,0)
    for flip in [False,True]:
        # Work outward from the vertical centerline. Elbows are drawn separately.
        p,l=pen(im,cx-(not flip),cy,not flip)
        d=lean if flip else -lean-(5 if raised else 0)
        outer=24-(max(0,shift) if flip else max(0,-shift))//2
        p(K,6,-7,11,-2+d//2,18,0+d,outer-1,5+d,outer+1,10+d,outer,16+d,21,21+d,18,23+d,15,31,14,44,0,44,0,0)
        p(S,6,-5,11,-1+d//2,18,1+d,outer-2,5+d,outer,10+d,outer-1,15+d,20,20+d,17,22+d,14,31,12,43,0,43,0,1)
        # Low, thick traps, with two diagonal grooves either side of the neck.
        p(O,5,-5,10,-1+d//2,15,1+d,11,3+d,6,8+d//2,4,12,1,8,2,2)
        p(H,6,-3,11,0+d//2,8,0+d//2,5,-1)
        l(K,5,-1,7,1,10,2+d//2)
        l(S,3,2,6,3,7,5)
        # Outer cap of the deltoid. A rim and a curved reflection separate
        # the triceps even in objects that also carry a bright glove cuff.
        p(O,outer-1,12+d,outer-2,6+d,18,2+d,15,2+d,11,4+d,9,8+d,14,6+d,19,7+d,21,10+d)
        if not flip:
            p(H,11,6+d,14,3+d,17,2+d,20,4+d,21,6+d,18,5+d,15,6+d)
            l(H,11,8+d,13,7+d,15,7+d)
        l(K,9,5+d,7,8+d//2,6,10+d//2)
        l(K,22,12+d,20,9+d,17,8+d,14,8+d)
        p(O,22,14+d,20,11+d,18,10+d,19,14+d,20,17+d)
        l(O,18,18+d,19,20+d)
        l(K,18,18+d,17,15+d,17,12+d)
        # Layer the fan of the upper back above the longer latissimus.
        # One side rolls into shade as the guard turns.
        p(O,16,10+d,11,9+d,8,11+d//2,5,15+d//2,3,16,7,15+d//2,13,12+d,16,14+d)
        p(O,16,16+d,13,15+d,9,18+d//2,4,19+d//2,2,17,2,22,8,22,13,20+d)
        p(O,12,24+d//2,9,25+d//2,3,26,2,31,7,29,10,28)
        if flip:
            p(S,16,10+d,13,9+d,8,11+d//2,13,11+d,16,14+d)
            l(K,14,11+d,9,13+d//2)
        else:
            l(K,15,14+d,11,15+d,8,17+d//2)
        l(K,17,20+d,14,21+d)
        l(K,12,22+d,8,23+d//2,6,23+d//2)
        l(K,2,8,3,11,2,13)
        l(K,23,13+d,21,17+d,20,18+d)
        l(K,15,25+d//2,13,26+d//2)
        l(K,14,27,12,30)
        l(K,4,26,2,29)
        if wear:
            if not flip:
                # Persistent contusion across the left shoulder. A pair of
                # fine angled hatch marks break through the shadow.
                p(D,20,4+d,15,3+d,11,7+d,12,10+d,16,10+d,20,6+d)
                l(K,18,5+d,14,9+d)
                l(K,18,8+d,15,11+d)
                if wear==2:
                    p(D,13,14+d,7,15+d//2,5,20,9,21,13,17+d)
                    l(K,12,15+d,8,18+d//2)
                    l(K,10,19+d//2,8,20+d//2)
            elif wear==2:
                p(D,9,2+d,15,4+d,19,10+d,14,10+d,12,6+d)
                l(K,12,4+d,17,8+d)
                l(K,11,6+d,14,9+d)
                p(D,11,17+d,16,19+d,13,23+d,9,21+d//2)
                l(K,10,19+d//2,13,21+d)
                l(K,5,17,8,20)
    p,l=pen(im,cx,cy)
    p(K,-1,10,0,12,0,16,-1,18)
    l(K,-1,21,-1,25)

def _sun_glove(im,x,y,size):
    """Uppercut fist. The near thumb rolls in as the wrist turns."""
    def coords(g):
        return [v*size//32 for v in g]
    poly,line=pen(im,x,y)
    def p(c,*g): poly(c,*coords(g))
    def l(c,*g): line(c,*coords(g))
    p(K,0,8,4,3,10,0,20,0,26,2,30,7,31,15,29,21,25,25,25,32,21,35,6,35,3,32,4,25,0,20)
    p(O,1,9,5,4,10,1,20,1,25,3,29,8,30,14,28,19,24,24,20,26,6,25,2,20,1,15)
    p(H,2,10,5,5,11,2,21,2,26,5,28,8,27,12,23,13,19,18,14,19,10,17,7,18,5,14,3,15)
    p(O,6,10,9,6,15,4,21,5,20,6,12,7,10,11,7,15)
    p(H,10,10,13,8,20,6,15,6)
    p(K,31,13,27,12,23,13,19,17,18,22,20,25,25,25,30,21)
    p(O,30,14,26,13,23,14,20,17,19,21,21,24,25,24,29,20)
    p(H,28,14,24,14,21,17,20,20,24,18,28,18)
    l(K,3,22,7,24,13,25,15,24)
    p(K,3,24,10,26,18,26,25,23,26,31,23,35,6,36,2,32)
    p(O,4,26,10,27,18,27,24,25,25,31,23,34,7,35,4,32)
    p(H,4,27,12,29,19,28,24,26,24,28,17,30,8,30,5,29)
    l(H,6,32,10,33,17,33,23,31)
    p(K,10,27,17,27,17,34,9,34)
    p(H,11,28,16,28,14,30,16,30,11,34,12,31,10,31)
    # Four-point glint punched through the bright upper surface.
    p(O,5,11,11,9,14,3,16,9,22,10,17,14,18,21,13,17,7,20,9,15)
    p(K,5,11,11,10,14,4,15,10,21,10,16,14,17,19,13,16,8,19,10,14)
    p(H,9,12,12,11,14,8,14,11,18,11,14,13,15,16,13,14,11,16,12,13)
    l(K,6,6,10,4)
    l(K,3,16,5,19,8,21)
    l(K,21,19,24,16,27,16)
    l(K,4,30,8,31)
    l(K,18,31,23,29)
    l(K,16,24,18,24,18,23)
    l(H,21,8,24,6)

def _spark(im,x,y,r,col=H):
    p,l=pen(im,x,y)
    p(col,-r,0,-1,-1,0,-r-1,1,-1,r,0,1,1,0,r+1,-1,1)

def _rush(step,wear):
    # Glove origin/scale, opposite guard, hairline, shoulder depth and rotation.
    # A deep left coil winds through the center into a full rightward twist.
    gx,gy,size,rx,ry,hx,hy,drop,tilt = [
        ( 2,36, 0,55,30,16,31, 9,-4),
        ( 1,53, 0,48,36, 9,41,18,-9),
        ( 0,47,20,49,31,10,38,15,-8),
        ( 1,28,22,55,30,20,32, 8,-2),
        ( 6,10,27,61,33,28,26, 1, 6),
        (16, 0,32,63,40,33,28,-5,12),
        (23,-4,28,63,42,35,31,-3,13),
        (26, 7,21,63,39,31,29, 1, 9),
        ( 5,19, 0,61,27,24,26, 4, 4),
    ][step]
    im=Image.new('RGBA',(64,80))
    p,l=pen(im)
    # Far arm stays tucked around the jaw during the turn.
    w=ry+19
    ex=min(61,hx+32)
    ey=60+drop+tilt
    p(K,rx-14,w,rx-3,w,ex+3,ey-5,ex,ey+5,ex-6,ey+8,ex-19,ey+2,ex-18,ey-11)
    p(S,rx-13,w+2,rx-4,w+2,ex+2,ey-5,ex-1,ey+4,ex-7,ey+7,ex-18,ey+1,ex-16,ey-10)
    p(O,rx-9,w+3,rx-4,w+2,ex+1,ey-4,ex-4,ey+3,ex-9,ey)
    _glove(im,rx,ry,True)
    # Shoulder plane: lift the lead deltoid, compress the opposite lat,
    # twist the spine, extend the lower back when the legs straighten.
    body=Image.new('RGBA',(64,80))
    _torso(body,step in (4,5,6,7),wear=wear)
    src=body.load()
    dst=im.load()
    for y in range(26,80):
        for x in range(64):
            t=max(0,min(1,(87-y)/33))
            u=round(32+(x-32-(hx-20)*t)*(1+abs(tilt)*0.013))
            v=min(79,round(y-drop-(u-32)*tilt/24))
            if 0<=u<64 and 0<=v and src[u,v][3]:
                dst[x,y]=src[u,v]
    # Upper arm and thick foreshortened forearm.
    fist=gx+(size//2 if size else 8)
    wrist=gy+(size if size else 19)
    sx=hx+1
    sy=57+drop-tilt
    ex,ey=[(5,69),(9,80),(7,79),(6,68),(7,55),(16,43),(23,42),(20,49),(7,61)][step]
    p(K,sx+5,sy-7,sx+10,sy+7,sx+5,sy+13,ex-2,ey+7,ex-5,ey+3,ex-5,ey-4,ex+2,ey-10)
    p(S,sx+4,sy-6,sx+9,sy+6,sx+4,sy+12,ex-2,ey+6,ex-4,ey+3,ex-4,ey-3,ex+2,ey-9)
    p(O,ex-3,ey-2,ex+5,ey-7,sx+3,sy-4,sx+8,sy+4,sx,sy+2,ex+6,ey+2,ex-2,ey+3)
    l(K,sx+2,sy+1,sx-4,sy+4,sx-6,sy+8)
    l(K,ex+4,ey+5,sx+1,sy+10,sx+5,sy+7)
    l(K,ex+6,ey-3,sx-4,sy-3,sx,sy-2)
    l(S,ex+8,ey-2,sx,sy+1)
    p(O,sx+6,sy+6,sx+4,sy+9,sx,sy+9,sx-1,sy+6)
    bw=9 if size>20 else 6
    p(K,fist-bw,wrist-4,fist+bw,wrist-2,ex+8,ey,ex+4,ey+6,ex-3,ey+5,ex-6,ey-1)
    p(S,fist-bw+1,wrist-3,fist+bw-1,wrist,ex+7,ey,ex+3,ey+5,ex-2,ey+4,ex-5,ey-1)
    p(O,fist-bw+2,wrist,fist+3,wrist,ex+1,ey-3,ex-2,ey+1,ex-4,ey-3)
    l(K,ex-3,ey+2,ex+1,ey-1,ex+4,ey-1)
    l(K,ex+4,ey+4,ex+7,ey-2)
    l(K,fist-5,wrist+2,fist-3,wrist+6)
    _head(im,hx,hy,step not in (0,8),wear)
    if step==1:
        _spark(im,8,37,4)
        _spark(im,20,61,2)
    if step==2:
        p(H,0,41,6,46,0,31,3,23,9,38,8,31,14,43,18,38,21,50,18,64,5,74,1,61)
        _spark(im,22,31,4)
        _spark(im,36,44,2)
        _spark(im,7,18,3)
    if step in (3,4,5,6,7):
        # Gold afterimages bend across the turn, then break into sparks.
        if step<=5:
            p(O,gx+2,gy+11,0,gy+27,2,51,8,63,8,55,15,61,8,46,gx+13,gy+12)
            p(H,gx+4,gy+7,1,gy+28,3,50,6,56,6,51,12,55,6,39,gx+11,gy+11)
            p(H,gx+size-3,gy+12,gx+size+4,gy+20,gx+size+2,gy+36,gx+size-2,gy+26)
        if step==3:
            _spark(im,27,25,4)
            _spark(im,4,18,2)
        if step==4:
            p(H,1,25,4,7,5,20)
            _spark(im,35,7,4)
            _spark(im,17,58,3)
        if step in (5,6):
            p(H,0,26,15,4,2,33,6,19)
            p(O,53,0,51,19,54,12,55,26,55,5)
            p(H,56,24,63,16,59,23,57,25)
            _spark(im,8,41,5)
            _spark(im,19,55,3)
            _spark(im,56,32,3)
        if step==6:
            p(H,4,63,9,34,24,13,15,33,19,31,13,41,14,54,9,46)
            p(O,0,50,3,34,9,22,3,41)
        if step==7:
            _spark(im,12,19,4)
            _spark(im,53,14,3)
            _spark(im,18,30,2)
    if size:
        _sun_glove(im,gx,gy,size)
    else:
        _glove(im,gx,gy)
    if step==8:
        _spark(im,22,15,3)
    return im


# Thorax (step, height, roll), head and scarf (x,y,wave), glove origins,
# and elbow pivots. Glove and shoulder timing lead and trail independently.
_MOTION={
 # Rock the lead shoulder under the chin, then exhale.
 'idle'     : ( 0, 0, 0, 20,22,0,  0,23,47,26,  6,61,57,62),
 'swayL'    : (-2, 2,-1, 17,24,4,  1,28,45,24,  6,64,56,61),
 'bob'      : (-1, 4,-1, 18,26,3,  1,30,45,26,  6,65,56,64),
 'swayR'    : ( 2, 2, 1, 23,24,2,  2,24,47,29,  8,62,58,64),
 'breathe'  : ( 1,-1, 1, 21,21,1,  1,21,47,27,  7,60,57,63),
 # Short left jab, farther-reaching right cross and their different returns.
 'jabStart' : ( 0, 1, 1, 20,23,3,  3,20,45,26,  5,58,56,62),
 'jabMid'   : ( 2,-1, 3, 23,23,2,  5,11,45,26,  7,50,55,62),
 'jabL'     : ( 3,-2, 5, 25,22,1,  9, 2,46,28, 10,41,56,65),
 'jabBack'  : ( 1, 0, 2, 21,22,5,  1,13,47,27,  7,53,56,63),
 'crossStart':(-1, 3,-1, 18,25,3,  2,25,46,24,  7,64,58,59),
 'crossMid' : (-3, 0,-4, 15,22,2,  0,26,41,12,  6,64,54,50),
 'jabR'     : (-6,-2,-6, 12,23,5,  0,29,34, 1,  6,66,48,39),
 'crossBack': (-3, 1,-3, 16,24,1,  0,27,44,14,  6,65,57,53),
 'power'    : ( 4,-1, 6, 26,24,1, 14, 0,47,29, 12,41,57,64),
 # Cross-body shield and slips.
 'guardMid' : ( 0, 2, 0, 20,26,2,  4,22,42,22,  6,60,57,60),
 'block'    : ( 0, 5, 0, 20,31,1, 13,19,34,19, 10,58,53,58),
 'slipMidL' : (-2, 2,-2, 16,25,2,  0,28,45,24,  6,66,55,61),
 'slipL'    : (-5, 5,-5, 11,29,1,  0,37,42,22,  6,70,53,59),
 'slipMidR' : ( 2, 2, 2, 24,24,4,  2,22,47,29,  8,61,57,66),
 'slipR'    : ( 5, 5, 5, 29,28,5,  5,21,47,37, 11,59,57,70),
 # Hit spray and recovery.
 'recoil'   : ( 1,-2, 2, 22,20,5,  0,25,47,27,  5,57,57,61),
 'hurt'     : ( 4, 4, 5, 27,29,1,  1,36,47,45,  8,62,57,74),
 'recover'  : ( 2, 5, 2, 23,29,6,  1,32,46,36,  8,64,57,68),
}
_MOTION.update({
 # First step from below, bounce, thump both gloves together, pull up to guard.
 'enter0':(-3,50, 0, 14,75,6,  0,80,41,80,  5,94,52,97),
 'enter1':(-2,37,-2, 16,59,3,  0,67,44,60,  6,90,53,90),
 'enter2':( 2,21, 2, 24,43,4,  2,48,47,56,  8,81,57,87),
 'enter3':( 1,11, 3, 23,33,0,  0,29,47,43,  5,70,58,78),
 'enter4':( 0,-1, 1, 21,20,3,  4,17,43,22,  8,58,55,60),
 'enter5':( 0,-3, 0, 20,22,6, 16,12,31,12, 12,52,51,52),
 'enter6':( 0, 1, 0, 20,24,2,  8,16,39,17,  8,56,55,56),
 'enter7':( 0, 2, 0, 20,24,1,  0,24,47,27,  6,62,57,64),
 # Stun, two stagger steps, fold, brush the mat, bounce and settle.
 'fall0' :( 5, 4, 5, 28,23,5,  0,37,47,48,  7,64,56,73),
 'fall1' :( 6, 9, 7, 30,34,2,  0,43,47,55,  7,66,57,80),
 'fall2' :( 1,11, 0, 19,40,3,  3,47,46,44,  9,71,55,72),
 'fall3' :(-5,15,-6, 10,45,1,  0,58,46,40,  5,81,54,70),
 'fall4' :(-6,24,-7,  8,59,5,  0,67,44,49,  5,91,53,79),
 'fall5' :(-5,35,-4,  9,68,5,  1,71,42,66,  6,98,50,88),
 'fall6' :(-5,30,-2, 11,62,1,  0,69,41,63,  6,93,50,86),
 'fall7' :(-6,36,-3, 10,68,0,  0,73,40,70,  5,97,48,87),
 # Coiled salute. Raise the lead glove, punch the other arm up after it,
 # then hold both gloves in the lights while the sparks wink out.
 'win0'  :( 0, 2, 0, 20,25,0,  0,30,47,33,  6,65,57,67),
 'win1'  :(-2, 6,-1, 17,31,2,  2,38,44,42,  8,69,55,72),
 'win2'  :( 1, 1, 3, 23,24,3,  0,21,47,39,  6,54,57,66),
 'win3'  :( 3,-3, 4, 25,18,6,  1, 2,47,29,  7,38,58,60),
 'win4'  :( 2,-2, 2, 22,20,4,  1, 4,47,15,  6,40,57,48),
 'win5'  :( 0,-4, 0, 20,16,6,  2, 0,45, 0,  6,36,57,36),
 'win6'  :( 0,-2, 0, 20,18,1,  0, 3,47, 3,  6,40,57,40),
 'win7'  :( 0,-3, 0, 20,17,4,  0, 1,47, 1,  6,38,57,38)
})
_MOTION['ko']=_MOTION['fall6']

def _splash(im,pose):
    p,l=pen(im)
    if pose=='recoil':
        for x,y,r in [(16,20,3),(46,15,2),(30,13,2)]:
            _spark(im,x,y,r,C)
    if pose in ('hurt','fall0'):
        p(W,8,13,19,20,16,13,23,24,19,23,19,28)
        p(W,4,21,10,23,11,25,7,25)
        p(C,29,17,27,14,29,7,30,15)
        p(C,43,20,48,11,47,17)
        p(W,51,22,57,17,54,22)
        _spark(im,36,9,2,W)
    if pose=='recover':
        p(C,3,25,4,21,6,27,4,28)
        p(C,56,24,57,19,59,25,57,26)

def _stars(im,pose):
    p,l=pen(im)
    if pose=='enter5':
        p(W,32,17,28,8,31,9,32,3,34,11,37,9)
        p(C,18,14,8,7,16,9)
        p(C,47,14,54,7,48,9)
        _spark(im,32,15,5,W)
    if pose=='enter6':
        _spark(im,32,6,3,W)
        _spark(im,7,10,2,C)
        _spark(im,56,10,2,C)
    for x,y,r in {
        'fall1':[(13,24,5),(38,14,3),(57,25,4)],
        'fall2':[(7,36,3),(25,20,5),(54,32,3)],
        'fall3':[(8,29,4),(39,35,3),(50,20,4)],
        'fall4':[(17,33,3),(32,44,2),(51,31,2)],
        'fall5':[(4,61,4),(36,64,5),(54,61,4)],
        'fall6':[(7,50,2),(37,52,2),(61,53,2)],
        'win3' :[(22,9,4),(4,30,3)],
        'win4' :[(28,5,3),(55,7,4)],
        'win5' :[(24,12,3),(41,6,4),(60,28,3),(3,25,3)],
        'win6' :[(24,6,4),(39,11,2)],
        'win7' :[(34,7,4),(42,3,2),(20,10,2)],
    }.get(pose,()):
        _spark(im,x,y,r,H)
    if pose=='fall5':
        p(W,0,71,0,64,14,73,9,75)
        p(W,57,74,63,61,63,70)
    if pose=='win5':
        p(H,17,0,23,0,27,10)
        p(H,51,0,48,0,44,12)
        p(W,32,12,28,5,31,6,32,1,33,6,37,5)
    if pose in ('jabL','power'):
        p(C,2,29,6,12,6,22)
        l(W,3,16,5,11)
        l(C,28,9,28,16,26,21)
    if pose=='jabR':
        p(C,54,24,54,11,61,30)
        l(W,59,17,61,23)
        l(C,29,18,31,9,30,16)
    if pose=='power':
        p(H,9,4,8,16,4,19)
        _spark(im,40,11,4)
        _spark(im,6,23,3)

def _pose(pose,wear):
    if pose.startswith('rush'):
        return _rush(int(pose[4:]),wear)
    dx,dy,roll,hx,hy,wave,lx,ly,rx,ry,ex,ey,fx,fy=_MOTION[pose]
    im=Image.new('RGBA',(64,80))
    for side,gx,gy,ux,uy in ((-1,lx,ly,ex,ey),(1,rx,ry,fx,fy)):
        shoulder=(32+dx+side*17,56+dy+side*roll)
        elbow=(ux,uy)
        wrist=(gx+8,gy+19)
        _joint(im,shoulder,elbow,8,7)
        # Round the outer elbow before putting the tapered forearm over it.
        draw=ImageDraw.Draw(im)
        draw.ellipse((ux-6,uy-6,ux+6,uy+6),fill=S,outline=K)
        _joint(im,elbow,wrist,7,6)
        if abs(uy-wrist[1])>=9:
            draw.line([(ux-side*2,uy+1),(ux-side*3,uy-2),(ux-side*3,uy-6)],fill=K)
    _torso(im,False,dx,dy,roll,wear)
    front=pose in ('enter5','enter6','block','guardMid')
    if front: _head(im,hx,hy,wave,wear)
    if pose=='win5':
        _sun_glove(im,0,0,18)
        other=Image.new('RGBA',im.size)
        _sun_glove(other,0,0,18)
        im.alpha_composite(other.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    else:
        _glove(im,lx,ly)
        _glove(im,rx+16,ry,True)
    if not front: _head(im,hx,hy,wave,wear)
    if wear:
        # Sweat flying clear of the silhouette. Keep the movement of the
        # droplets tied to shoulder rotation during a slip or counter.
        p,l=pen(im,hx,hy)
        dx,dy={
            'idle':(0,1),'swayR':(2,-2),'swayL':(4,-3),'bob':(4,-5),
            'breathe':(0,2),'guardMid':(-3,-7),'block':(-5,-10)
        }.get(pose,(0,0))
        if pose not in ('ko','hurt') and not pose.startswith(('fall','enter','win')):
            if pose not in ('jabR','crossMid','crossBack'):
                p(C,23+dx,dy,24+dx,-4+dy,26+dx,-5+dy,26+dx,-3+dy)
            if wear==2:
                if pose not in ('jabL','jabMid','jabBack','power'):
                    p(W,-1-dx,dy,-3-dx,-2+dy,-4-dx,-5+dy,-2-dx,-5+dy)
                p(C,20+dx,-6+dy,20+dx,-9+dy,22+dx,-10+dy,22+dx,-7+dy)
    _splash(im,pose)
    _stars(im,pose)
    return im

@lru_cache(None)
def _error(c,a):
    if c==C and a==B: return 87500
    if c==D:
        return 0 if a==D else 50000 if a==S else 96000
    if c==S and a==D: return 12000
    if c==H and a==O: return 36000
    wrong=(c in (B,C,W))!=(a in (B,C,W))
    return 140000*wrong + sum((x-y)**2 for x,y in zip(c,a))

def draw(pose,damage=0):
    """One cel and a stable eight-palette OBJ table. Damage runs from 0 to 2."""
    if pose not in POSES: raise ValueError(pose)
    if damage not in (0,1,2): raise ValueError(damage)
    im=_pose(pose,damage)
    pix=im.load()
    # Keep contours intact and choose the two non-ink colors jointly per object.
    for y in range(0,80,16):
        for x in range(0,64,8):
            colors=[(n,c[:3]) for n,c in im.crop((x,y,x+8,y+16)).getcolors() if c[3] and c[:3]!=K]
            if not colors: continue
            pal=min(PALETTES,key=lambda p:sum(n*min(_error(c,a) for a in p[1:]) for n,c in colors))
            mapping={c:min(pal[1:],key=lambda a:_error(c,a)) for n,c in colors}
            for j in range(y,y+16):
                for i in range(x,x+8):
                    c=pix[i,j]
                    if c[3] and c[:3]!=K: pix[i,j]=mapping[c[:3]]
    return im,PALETTES

if __name__=='__main__':
    import sys
    out=Image.new('RGB',(5*72,((len(POSES)+4)//5)*84),'#463985')
    for i,pose in enumerate(POSES):
        frame,_=draw(pose)
        out.paste(frame,(i%5*72+4,i//5*84+4),frame)
    out.resize((out.width*5,out.height*5),Image.Resampling.NEAREST).save(sys.argv[1])
