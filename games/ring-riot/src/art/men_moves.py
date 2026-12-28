"""Ring Riot: key poses for Jet, Kodi, and the four heavyweight finishers.
A pose sets head position/tilt, waist, then each fist (x, y, radius) and elbow.
Each arm is redrawn from those anchors at the cartridge's final resolution.
"""
from math import hypot
from PIL import Image, ImageDraw

SPECIAL = [
    { # Brick: clap the gloves, wind up over his head, then hammer down.
    'tell': (48,23,0,48, (34,54,15,12,63), (62,54,15,83,63)),
    'load': (48,46,0,48, (34,14,15,10,40), (62,14,15,85,40)),
    'launch': (48,33,0,48, (27,23,21,11,54), (69,23,21,84,54)),
    'smash': (48,26,0,48, (25,51,24,10,32), (71,51,24,85,32)),
    'follow': (48,32,0,48, (31,75,19,13,46), (65,75,19,82,46)),
    'taunt': (48,25,9,48, (14,25,13,10,56), (81,25,13,85,56))},
    { # Titan: crowns himself with both gloves, pulls back, punches in stereo.
    'tell': (47,35,0,48, (22,22,16,11,54), (73,22,16,84,54)),
    'load': (48,31,0,48, (14,54,14,8,76), (81,54,14,87,76)),
    'launch': (48,20,0,48, (17,41,18,13,64), (78,41,18,82,64)),
    'smash': (48,26,0,48, (22,50,25,14,80), (73,50,25,81,80)),
    'follow': (47,30,0,48, (28,57,19,11,70), (67,57,19,84,70)),
    'taunt': (40,28,11,54, (18,56,14,16,77), (74,29,14,81,57))},
    { # Jet: bank hard to the left, then sweep horizontally across the ring.
    'tell': (35,27,12,58, (13,40,13,12,69), (82,35,12,74,60)),
    'load': (30,40,19,51, (12,21,12,12,48), (58,60,12,71,76)),
    'launch': (42,27,-10,35, (16,38,17,6,54), (74,57,12,70,75)),
    'smash': (64,28,-17,39, (31,44,26,4,52), (82,66,11,69,73)),
    'follow': (67,34,-22,42, (76,54,17,24,48), (52,71,11,74,79)),
    'taunt': (49,26,-8,42, (20,66,13,11,61), (74,16,12,87,46))},
    { # Kodi: hoists a frozen fist, locks his shoulder, drives downward.
    'tell': (42,26,5,47, (17,62,16,10,74), (77,29,17,86,59)),
    'load': (38,35,14,52, (21,67,16,12,80), (73,20,21,84,50)),
    'launch': (29,30,12,49, (13,49,14,11,75), (69,26,26,86,60)),
    'smash': (28,28,5,42, (12,62,13,12,78), (62,50,30,86,39)),
    'follow': (33,39,19,46, (15,61,13,10,78), (56,78,21,83,53)),
    'taunt': (48,32,0,48, (17,40,16,12,69), (78,40,16,83,69))}
]
if __package__:
    from .men_choreo import keyframe
else:
    from men_choreo import keyframe

def draw_move(index,pose,heavy,damage=0):
    jet, bear, brick, king = index==2,index==3,index==0,index==1
    special = pose in SPECIAL[index]
    hx,hy,tilt,waist,left,right = keyframe(index,pose,SPECIAL[index])
    enter=int(pose[5:]) if pose.startswith('enter') else -1
    win=int(pose[3:]) if pose[:3]=="win" and pose[3:].isdigit() else -1
    fall=int(pose[4:]) if pose.startswith('fall') else -1
    down=fall>=4 or pose=='ko'
    hurt=fall>=0 or pose in ('recoil','hurt','ko','recover')
    grin=win>=0 or pose=='taunt' or (brick and enter in [5,6,7])
    shout = (pose in ('smash','launch','hitL','hitR','load') or
        (bear and (win>1 or enter in [4,5,6] or pose=='taunt')) or
        (brick and win in [3,6,8]) or (king and win in [6,7,8]))
    blink=pose=='coverMid' or (bear and enter in (1,2))
    expression=('ko' if down else 'hurt' if hurt else 'shout' if shout else
                'grin' if grin else 'blink' if blink else 'idle')
    if jet:
        cols = '100e28 b13e42 f59152 ffd395 475488 9ebfea ffffea 22279e 1a72fa ffffea'
    elif bear:
        cols = '100e28 a13b4a f28257 ffc592 56649b a2c8e9 f2ffff 126095 31c5f7 f2ffff'
    else:
        face,pal = heavy(index,expression)
    if jet or bear:
        I,S,M,H,R,O,Y,D,G,W = (tuple(bytes.fromhex(c)) for c in cols.split())
        pal = [[I,S,M,H],[I,R,O,Y],[I,D,G,W],[I,S,M,W] if bear else [I,S,(249,46,54),W]]
    else:
        I,S,M,H = pal[0]
        _,R,O,Y = pal[1]
        _,D,G,W = pal[2]
    accent = pal[3][2]
    im = Image.new('RGBA',(96,96))
    d = ImageDraw.Draw(im)
    p = lambda c,*v: d.polygon(v,c)
    e = lambda c,x,y,a,b: d.ellipse((x-a,y-b,x+a,y+b),c)
    r = lambda c,*v: d.rectangle(v,c)
    def spark(x,y,size=5,col=W):
        s=size
        p(I,x,y-s-2,x+2,y-2,x+s+1,y,x+2,y+2,x,y+s+2,x-2,y+2,x-s-1,y,x-2,y-2)
        p(col,x,y-s,x+1,y-1,x+s-1,y,x+1,y+1,x,y+s,x-1,y+1,x-s+1,y,x-1,y-1)
    def star(x,y):
        p(I,x,y-6,x+2,y-2,x+6,y-2,x+3,y+1,x+4,y+6,x,y+4,x-4,y+6,x-3,y+1,x-6,y-2,x-2,y-2)
        p(W,x,y-4,x+1,y-1,x+4,y-1,x+2,y+1,x+2,y+3,x,y+2,x-2,y+3,x-2,y+1,x-4,y-1,x-1,y-1)
    def ice(x,y,w,h):
        p(I,x-w,y,x,y-h,x+w,y,x,y+h)
        p(G,x-w+1,y,x,y-h+2,x+w-1,y,x,y+h-2)
        p(W,x-w+1,y,x,y-h+2,x,y+2)
    def crown(x,y):
        p(I,x-16,y-5,x-6,y,x,y-9,x+6,y,x+16,y-5,x+12,y+8,x-12,y+8)
        p(G,x-13,y-2,x-5,y+2,x,y-6,x+5,y+2,x+13,y-2,x+10,y+6,x-10,y+6)
        r(D,x-9,y+4,x+9,y+5)
        p(W,x-3,y+2,x,y-1,x+3,y+2,x,y+5)
    # Negative space behind the fighter carries the arc of the special.
    if brick and pose in ('launch','smash'):
        for a in [5,16,25,70,79,90]:
            p(G,a-4,49,a,1,a+5,44)
            p(W,a,13,a+1,39,a-2,40)
    if king and pose in ('launch','smash'):
        for s in [-1,1]:
            for a in [3,16,30]:
                p(G,47+s*18,42,47+s*(47-a),0,47+s*(40-a),1)
            p(W,47+s*28,40,47+s*48,12,47+s*47,22)
    if jet and pose in ('launch','smash','follow'):
        for a,b in [(12,18),(19,32),(28,15),(47,26),(59,38),(69,29)]:
            p(O,0,a,0,a+4,b+29,a+2)
            p(W,0,a,0,a+1,b,a+2)
    if jet and pose in ('tell','load'):
        # Contrails behind the banking wing.
        for a in [4,12,20]:
            p(O,42+a,26,64+a,6+a//2,73+a,5+a//2)
            p(W,47+a,23,64+a,8+a//2,68+a,7+a//2)
    if bear and pose in ('load','launch','smash'):
        for a,b in [(18,12),(59,5),(87,8),(89,30),(43,9)]:
            ice(a,b,4,9)

    # Shoulder line rotates independently of the waist.
    cx = (hx*2+waist)//3
    cy = hy+17+(5 if bear else 0)
    wide = 24 if jet else (33 if bear else 31)
    if jet:
        # Red silk scarf flies opposite the turn.
        x,y = cx,cy
        if pose in ('launch','smash','follow') or 0<=enter<=4:
            p(I,x,y-3,x-18,y-4,4,y-23,7,y-14,1,y-10,x-28,y+6,x,y+7)
            p(accent,x,y,x-18,y-2,8,y-19,10,y-13,6,y-11,x-20,y+5)
            p(W,x-20,y-1,x-32,y-5,10,y-16)
        else:
            # The scarf tip follows his head by a beat.
            ty=y+{'idle':0,'bob':-4,'swayL':-6,'swayR':5,'breathe':3,'windL':4,
                  'windR':-7,'extendL':7,'extendR':-3,'hitL':9,'hitR':-5}.get(pose,0)
            p(I,x+6,y,x+26,y-16,x+37,ty-21,x+44,ty-32,x+43,ty-17,x+46,ty-13,x+24,y,x+7,y+5)
            p(accent,x+9,y,x+31,y-17,x+38,ty-19,x+42,ty-27,x+41,ty-16,x+43,ty-14,x+19,y+1)
            p(S,x+22,y-2,x+36,ty-14,x+42,ty-14,x+29,y-6)
            p(W,x+24,y-8,x+35,ty-17,x+29,y-10)

    # Tapered torso, belt, segmented abs.
    x,y=cx,cy
    w = wide-4
    p(I,x-w,y,x+w,y,waist+w-3,y+40,waist+w+4,108,waist-w-4,108,waist-w+3,y+40)
    p(S,x-w+2,y,x+w-2,y,waist+w-5,y+42,waist-w+5,y+42)
    for s in (-1,1):
        for row in [0,1,2]:
            a = round(cx+(waist-cx)*(22+row*8)/40)
            b = y+21+row*8
            t = w//2
            p(M,a+s,b-3,a+s*5,b-5,a+s*t,b-3,a+s*(t-2),b+3,a+s,b+2)
            p(I,a+s*(t+1),b-2,a+s*(w-5),b-6,a+s*(t+3),b-2)
            p(M,a+s*t,b+1,a+s*(w-6),b-3,a+s*(w-8),b+1,a+s*t,b+3)
            # Segmented rectus, with the light coming over the left shoulder.
            p(S,a+s,b+2,a+s*(t-3),b+1,a+s*(t-1),b-2,a+s*(t-2),b+3,a+s*2,b+3)
            p(I,a+s*(t+1),b+2,a+s*(t+2),b-1,a+s*(t+4),b-2)
            if row<2 or s==-1:p(H,a+s*2,b-3,a+s*(t-4),b-4,a+s*(t-2),b-3,a+s*4,b-2)
            if s==1:p(S,a+s*(t-1),b+3,a+s*t,b-3,a+s*(t-3),b-3,a+s*(t-4),b+2)
            if not jet and row==1:p(H,a+s*(t+1),b+2,a+s*(w-8),b-2,a+s*(w-10),b)

    # The weight of the chin sits on a thick trapezius.
    p(I,hx-12,hy+5,hx+12,hy+5,cx+wide,cy-5,cx+wide,cy+5,cx-wide,cy+5,cx-wide,cy-5)
    p(S,hx-10,hy+8,hx+10,hy+8,cx+wide-1,cy-3,cx+wide-2,cy+4,cx-wide+1,cy+4,cx-wide+1,cy-3)
    p(M,hx-11,hy+6,cx-18,cy,cx-30,cy+1,cx-27,cy-5)
    p(H,hx-11,hy+6,cx-24,cy-3,cx-28,cy-3)
    y+=39
    p(I,waist-w,y,waist+w,y,waist+w+6,108,waist-w-6,108)
    p(O if king else D,waist-w+2,y+3,waist+w-2,y+3,waist+w+3,108,waist-w-3,108)
    r(G,waist-w+2,y+1,waist+w-2,y+5)
    r(W,waist-7,y+1,waist+7,y+5)
    r(I,waist-4,y+2,waist+4,y+4)
    for s in (-1,1):
        p(Y if king else G,waist+s*(w-6),y+8,waist+s*(w-1),y+8,waist+s*(w-3),y+20)
        p(I,waist+s*7,y+8,waist+s*(w-9),y+9,waist+s*7,y+11)
        r(W,waist+s*5,y+1,waist+s*5,y+4)
    # Shoulder, biceps, elbow and bent forearm.
    def limb(x0,y0,x1,y1,rad):
        for col,offset in [(I,0),(S,2),(M,4)]:
            t=rad-offset
            b=offset//2
            d.line([x0,y0-b,x1,y1-b],fill=col,width=2*t+1)
            e(col,x0,y0-b,t,t)
            e(col,x1,y1-b,t,t)
        # Side light on the forearm, with a dark crook at the elbow.
        dx,dy=x1-x0,y1-y0
        length=max(1,hypot(dx,dy))
        vx,vy=dx/length,dy/length
        def pt(u,v):
            return (round(x0+vx*u-vy*v*s),round(y0+vy*u+vx*v*s))
        d.polygon([pt(-3,rad-5),pt(0,rad-6),pt(length*.66,rad-5),pt(length*.46,rad-3)],H)
        d.polygon([pt(-2,-rad+5),pt(length*.27,-rad+3),pt(length*.54,-rad+5),pt(length*.34,-rad+6)],S)
        d.polygon([pt(-2,3-rad),pt(1,6-rad),pt(2,3-rad)],I)
        # Elbow tuck and a long flexor, then a few hard pixels of key light.
        d.polygon([pt(-5,0),pt(1,-rad+4),pt(length*.48,-rad+6),pt(3,-rad+7)],S)
        if length>16:
            d.polygon([pt(-3,1),pt(-1,rad-5),pt(length*.25,rad-6),pt(2,rad-7)],H)
            d.polygon([pt(1,-rad+4),pt(length*.48,-rad+4),pt(length*.23,-rad+6)],I)

    for s,(gx,gy,z,ex,ey) in zip((-1,1),(left,right)):
        x,y = cx+s*wide,cy+tilt*s//4
        rad = 10 if jet else 14 if bear else 12
        limb(x,y+4,ex,ey,rad)
        # Biceps flex independently of the deltoid during a curl.
        if not bear:
            fx,fy=(x+ex)//2,(y+ey+5)//2
            size=rad+(3 if brick and win in (3,4,6,8) else 0)
            e(I,fx,fy,size,size+1)
            e(S,fx,fy,size-2,size-1)
            e(M,fx+s,fy-2,size-4,size-3)
            p(H,fx-6,fy+2,fx-6,fy-3,fx-3,fy-7,fx+2,fy-8,fx-3,fy-5)
            p(S,fx-2,fy+3,fx+6,fy,fx+8,fy-4,fx+6,fy+4,fx,fy+6)
            p(I,fx-4,fy+8,fx+1,fy+7,fx+6,fy+5,fx+3,fy+8)
        e(I,x,y,rad,rad-1)
        e(S,x,y,rad-2,rad-3)
        e(M,x-1,y-2,rad-3,rad-5)
        p(H,x-8,y-1,x-6,y-5,x-2,y-7,x+3,y-7,x+5,y-5,x-1,y-5,x-5,y-3)
        p(S,x-6,y+3,x-4,y,x,y+1,x+5,y-1,x+7,y-4,x+7,y,x+3,y+4)
        p(I,x-9,y+4,x-1,y+5,x+6,y+3,x+2,y+6,x-5,y+6)

        # Pecs, obliques and collarbones.
        a,b = cx+s*(w//2),cy+10+s*tilt//6
        t=w//2
        p(I,cx,b-6,a+s*4,b-13,a+s*t,b-10,a+s*(t+2),b+4,a+s*(t-4),b+11,a-s*5,b+11,cx,b+6)
        p(S,cx+s,b-5,a+s*4,b-11,a+s*t,b-9,a+s*t,b+4,a+s*(t-4),b+9,a-s*5,b+9,cx+s,b+6)
        p(M,cx+s,b-1,a+s*5,b-10,a+s*(t-1),b-6,a+s*(t-1),b+2,a+s*(t-5),b+6,a-s*5,b+7,cx+s,b+4)
        p(H,a-s*6,b-1,a+s*2,b-7,a+s*6,b-6,a+s*7,b-4,a+s*2,b-5)
        # Round the underside of each pec and separate it from the rib cage.
        p(S,a+s*4,b+1,a+s*7,b+1,a+s*6,b+3)
        p(S,cx+s,b+1,a-s*7,b+4,a+s*3,b+5,a+s*10,b+2,a+s*8,b+7,
          a+s*3,b+8,a-s*6,b+8,cx+s,b+5)
        p(I,cx+s,b+6,a-s*6,b+8,a+s*3,b+9,a+s*7,b+8,a+s*3,b+10,a-s*5,b+10)
        p(S,cx+s,b,a+s*2,b-9,a+s*7,b-8,a+s*2,b-7,a-s*4,b-3,cx+s*2,b+1)
        if not jet:
            p(H,a-s*7,b,a-s*2,b-4,a+s*3,b-6,a+s*7,b-4,a+s*3,b-4,a-s*3,b-1)
            p(H,a+s*9,b-4,a+s*10,b-2,a+s*9,b-1)
        if s==1:
            p(S,a+s*9,b+1,a+s*11,b-5,a+s*12,b+1,a+s*10,b+5,a+s*4,b+6)
        if jet:
            p(H,cx+s*2,b+1,cx+s*7,b-1,cx+s*9,b,cx+s*7,b)
            p(I,a+s*2,b-15,a+s*9,b-16,a+s*6,b+17,a+s*1,b+16)
            p(D,a+s*4,b-14,a+s*7,b-15,a+s*4,b+14,a+s*2,b+13)
            e(W,a+s*4,b+6,2,2)
        if bear:
            # Polar pelt and jagged tufts.
            for u,v in [(33,-4),(24,-6),(17,-2),(10,4)]:
                a,b=cx+s*u,cy+v
                p(I,a-s*11,b,a-s*3,b-12,a+s*9,b-9,a+s*15,b+7,a+s*7,b+6,a+s*8,b+15,a,b+10,a-s*5,b+14)
                p(O,a-s*8,b,a-s*3,b-10,a+s*7,b-7,a+s*12,b+5,a+s*5,b+3,a+s*6,b+11,a,b+8,a-s*3,b+11)
                p(W,a-s*7,b+2,a-s*2,b-9,a+s*6,b-6,a+s*10,b+2,a+s*2,b,a+s*3,b+6,a-s*2,b+2)
        if king:
            for xx,yy in [(20,-5),(17,1),(15,6),(11,10),(6,13),(1,14)]:
                a,b=cx+s*xx,cy+yy
                e(I,a,b,4,4)
                e(G,a,b,2,2)
                r(W,a-1,b-1,a,b-1)
    if damage:
        # Grazes ride the shoulder line and bend with the rib cage.
        x,y=cx+(17 if king else 12 if not jet else 6),cy+11+tilt//6+int(bear or king)*6
        p(S,x-4,y+1,x+4,y-5,x+3,y-1,x-4,y+3)
        p(I,x-2,y+1,x+3,y-3,x+1,y)
        p(S,x,y+4,x+5,y,x+3,y+3)
        p(H,x-1,y+3,x+3,y,x+1,y+3)
        if damage==2 and pose not in ('recover','recoil'):
            x,y=cx-(16 if king else 11 if not jet else 6),cy+12-tilt//6+int(bear or king)*7
            p(S,x-3,y-1,x,y-3,x+4,y-1,x+2,y+2,x-2,y+1)
            p(I,x-3,y-3,x+1,y-1,x+2,y+1,x-2,y-1)
            p(I,x+1,y-3,x+4,y-2,x+5,y-1,x+2,y-1)
            p(H,x-4,y,x,y+2,x+1,y+3,x-3,y+2)
    if king:
        x,y=cx,cy+17
        p(I,x-7,y,x,y-6,x+7,y,x,y+8)
        p(G,x-5,y,x,y-4,x+5,y,x,y+6)
        p(W,x-4,y,x,y-4,x,y+3)
    if jet:
        e(I,cx,cy+1,17,8)
        e(S,cx,cy+1,15,6)
        e(accent,cx,cy,14,5)
        p(W,cx-10,cy,cx,cy+3,cx+8,cy,cx,cy+1)
    # Each head has its own cel, so the chin can lead the movement.
    if jet or bear:
        face = Image.new("RGBA",(64,64))
        d = ImageDraw.Draw(face)
        if jet:
            p(I,15,13,48,14,46,31,40,38,35,42,30,42,19,33)
            p(S,17,15,46,16,44,31,35,40,30,40,20,32)
            p(M,19,17,45,18,42,32,35,39,30,39,23,32)
            p(H,22,26,42,26,40,31,33,38,29,36)
            p(M,32,25,29,31,34,30)
            p(I,30,30,33,30,31,29)
            # Ear covers and the leather strap.
            for sign in (-1,1):
                a=32+sign*16
                e(I,a,23,5,8)
                e(R,a,23,3,6)
                r(W,a-1,19,a,23)
            # Wind-swept quiff with a fringe across the bridge.
            p(I,16,23,9,17,13,17,5,10,12,10,8,4,22,7,20,1,30,5,39,0,40,5,56,1,51,8,61,8,55,15,49,17,48,24,42,17,33,18,30,22,27,17,21,18)
            p(O,17,20,13,14,15,14,10,12,17,12,13,7,25,10,23,4,30,7,37,3,37,8,52,4,47,10,57,10,51,15,47,15,47,20,43,15,32,16,30,19,28,15,20,16)
            p(W,15,8,26,11,25,6,30,8,36,5,34,11,49,5,42,11,54,11,45,13,38,12,30,15,25,12,20,14)
            p(R,16,15,23,14,20,18)
            # Broad aviator goggles, bridge and angled mirror flares.
            for s in [-1,1]:
                def l(col,*v):
                    d.polygon([(32+s*u,b) for u,b in zip(v[::2],v[1::2])],col)
                l(I,0,19,11,16,16,17,15,25,11,29,5,29,1,25,0,25)
                l(D,2,20,11,18,14,19,13,24,10,27,6,27,3,24)
                l(G,3,20,12,19,11,23,6,25,3,23)
                if hurt:
                    l(W,4,21,7,21,11,24,9,25)
                    l(W,10,20,12,20,6,26,5,26)
                else:
                    l(W,4,20,8,19,5,23)
                    l(W,9,20,11,20,8,24,6,25)
            if pose=='taunt':
                spark(44,21,7)
            if hurt:
                e(I,33,35,4,3)
                r(W,31,33,34,34)
            elif shout and pose!='taunt':
                p(I,25,31,39,31,35,37,29,36)
                r(W,28,32,36,33)
                r(accent,30,35,34,36)
            else:
                p(I,25,32,33,32,41,29,37,34,31,36,28,35)
                p(W,28,33,37,32,34,34,30,34)
                if win in (2,3):
                    e(H,32,34,7,4)
                    e(I,32,34,4,3)
                    e(accent,32,34,2,1)
                elif grin:
                    p(I,24,31,40,30,37,36,31,37,27,35)
                    p(W,26,32,38,31,35,34,31,35,28,34)
        else:
            # Kodi's bear hood has round ears, a split tuft and a black snout.
            for s in [-1,1]:
                a = 32+18*s
                e(I,a,10,8,9)
                e(O,a,10,6,7)
                e(W,a,9,6,5)
                e(R,a,11,4,4)
                e(I,a,12,2,2)
            p(I,7,32,11,14,17,8,25,4,23,0,36,3,42,0,40,5,50,10,56,25,54,35,58,40,47,38,16,39,5,41,9,33)
            p(O,9,30,14,13,24,6,29,6,27,3,36,5,39,3,37,7,48,11,54,24,52,35,54,38,45,35,14,36,8,38,11,33)
            p(W,13,21,16,12,25,7,30,7,33,5,34,8,44,10,51,19,45,16,47,21,38,17,34,21,23,18,18,22,19,16)
            for s in [-1,1]:
                p(I,32+s*9,14,32+s*16,11,32+s*15,15,32+s*12,16)
                r(W,32+s*13,14,32+s*13,14)
            e(W,32,17,8,6)
            p(I,25,15,29,13,36,13,39,15,34,20,30,20)
            r(R,28,15,34,16)
            r(W,29,14,32,14)
            # Compact scowl under the hood, big beard in dark auburn.
            p(I,14,31,18,19,29,20,32,22,44,18,49,31,49,39,43,49,41,46,34,54,29,51,26,53,19,45,16,46)
            p(S,16,31,20,21,43,21,47,31,47,38,43,45,41,43,34,51,30,48,27,50,21,42,18,43)
            p(M,18,31,21,22,43,21,46,32,38,35,26,35)
            for s in (-1,1):
                def l(col,*v):
                    d.polygon([(32+s*u,b) for u,b in zip(v[::2],v[1::2])],col)
                l(I,0,25,10,21,15,23,12,25,10,30,3,30,0,27)
                if not (hurt or blink):
                    l(W,3,27,11,25,10,28,5,29)
                    l(I,5,26,7,26,7,28,5,28)
                else:
                    l(M,4,27,10,26,6,28,10,29,3,29)
                l(H,7,31,13,29,12,31)
                l(I,3,33,13,34,17,31,16,35,13,39,7,37,3,36)
                l(M,5,34,12,35,15,34,13,37)
                l(M,11,39,13,39,11,43)
                l(I,13,39,16,37,15,42)
            p(I,27,32,31,29,35,29,38,32,36,35,29,35)
            p(M,28,31,31,29,35,29,36,32,30,33)
            r(H,30,30,34,31)
            if shout or hurt:
                e(I,32,40,9,6)
                r(W,26,36,38,38)
                p(W,26,37,29,37,27,41)
                p(W,35,37,38,37,37,41)
                e(M,32,43,4,1)
            else:
                p(I,23,38,30,35,37,35,41,38,40,41,23,41)
                p(W,25,38,31,36,37,37,39,39,25,39)
                p(I,27,38,29,38,28,40)
                p(I,34,38,36,38,35,40)
        details(face,index,damage,32,27 if bear else 23,pal,hurt)
        face=face.rotate(tilt,center=(32,23))
        im.alpha_composite(face,(hx-32,hy-23))
        d = ImageDraw.Draw(im)
    else:
        if king and (pose in ('tell','taunt') or 0<=enter<=6 or fall>=1):
            # Raise the actual crown off his brow.
            df=ImageDraw.Draw(face)
            df.rectangle((8,0,40,9),fill=(0,0,0,0))
            df.polygon((11,11,16,6,30,6,38,12,31,14,15,14),I)
            df.polygon((15,10,18,7,27,7,25,9,19,9),O)
        if brick and pose=='taunt':
            # Big grin, single tooth gap.
            df=ImageDraw.Draw(face)
            df.polygon((15,32,34,32,32,38,19,38),I)
            df.polygon((17,33,32,33,31,37,20,37),W)
            df.rectangle((26,33,27,35),I)
        details(face,index,damage,25,22,pal,hurt)
        head=Image.new('RGBA',(64,64))
        head.paste(face,(7,5))
        im.alpha_composite(head.rotate(tilt,center=(32,28)),(hx-32,hy-28))
    if pose=='breathe':
        # Lead side glints follow one another on the upward motion.
        if king:
            spark(hx+9,hy-16,3)
        elif jet:
            spark(hx+10,hy-4,3)
        elif bear:
            spark(hx+8,hy-10,3)
        else:
            spark(hx+6,hy+13,3)
    if pose == 'hurt':
        p(W,22,18,11,12,14,9)
        p(W,77,17,87,7,89,9)
    if pose == 'ko':
        for a,b in [(10,44),(39,19),(72,29)]: star(a,b)
    if king and pose == 'tell':
        crown(48,9)
    # Rounded foreshortened boxing gloves, turned on the axis of each forearm.
    hands=sorted([(-1,left),(1,right)],key=lambda t:t[1][2])
    for s,(gx,gy,z,ex,ey) in hands:
        if z<19 or pose=='follow' or enter>=0 or win>=0 or fall>=0:
            limb(ex,ey,gx,gy,9 if jet else (12 if bear else 10))
    if bear and pose in ('tell','load'):
        # Tall crystal fan makes the signature readable before impact.
        for xx,yy,h in [(62,20,17),(72,18,18),(82,17,14),(90,25,14)]:
            ice(xx,yy,6,h)
    for s,(gx,gy,z,ex,ey) in hands:
        dx,dy=ex-gx,ey-gy
        # The wrist turns so the tape stays below the foreshortened punch.
        if z>=18 and pose not in ('launch','load','smash'):
            dy=max(12,dy)
        length=max(1,hypot(dx,dy))
        vx,vy=dx/length,dy/length
        ux,uy=s*vy,-s*vx
        def xy(a,b):
            return round(gx+(ux*a+vx*b)*z/16),round(gy+(uy*a+vy*b)*z/16)
        def g(c,*pts):
            d.polygon([xy(a,b) for a,b in zip(pts[::2],pts[1::2])],c)
        # Tape backed cuff and flat-wound impact pad.
        g(I,-12,9,11,8,11,21,-11,21)
        g(D,-10,10,9,10,9,19,-9,19)
        g(W,-9,16,9,16,9,18,-9,18)
        if bear:
            g(I,-13,10,12,10,14,20,9,18,7,23,0,20,-6,23,-8,19,-13,21)
            g(O,-10,11,10,11,12,18,8,16,6,21,0,18,-5,21,-8,16,-11,19)
            g(W,-9,13,10,13,7,18,4,16,2,18,-4,16,-8,18)
        g(I,-15,4,-15,-7,-11,-13,-5,-16,5,-16,12,-13,16,-6,16,4,12,12,6,15,-7,15,-13,11)
        g(D,-13,4,-13,-6,-10,-12,-4,-14,5,-14,11,-11,14,-6,14,4,10,11,6,13,-6,13,-11,10)
        g(G,-13,2,-13,-6,-10,-12,-4,-14,5,-14,11,-11,14,-6,13,1,9,6,2,9,-8,8)
        g(W,-11,-6,-9,-11,-4,-13,3,-13,0,-11,-6,-10,-9,-6)
        g(W,5,-12,9,-10,7,-9,4,-10)
        g(D,11,-6,12,-2,9,3,8,3)
        g(D,-6,6,-2,8,6,7,9,5,7,9,1,11,-5,9)
        g(I,-6,10,1,12,9,10,5,12,-1,13)
        g(W,-9,-7,-6,-9,-4,-8,-7,-7)
        g(I,-12,-3,-8,0,-5,6,-7,11,-13,13,-18,8,-18,3)
        g(D,-12,-1,-9,1,-7,6,-9,10,-13,11,-16,8,-16,4)
        g(G,-12,-1,-9,1,-8,5,-12,8,-16,7,-16,4)
        g(W,-13,1,-11,1,-12,4,-15,5)
        if jet:
            # Air wing emblem.
            g(W,-5,-3,10,-8,8,-5,-3,0)
            g(W,-3,1,8,-3,6,0,-1,3)
            g(W,-1,5,5,2,3,5,0,7)
        if brick:
            g(D,2,-8,-6,1,0,1,-3,8,9,-3,3,-2)
        if king:
            g(D,2,-9,5,-4,11,-4,7,1,8,7,2,4,-3,7,-2,1,-6,-3,0,-4)
            g(W,2,-7,4,-3,9,-3,5,0,6,5,2,3,-1,5,0,0,-4,-2,1,-2)
        if bear:
            # Paw stamp in the ice.
            g(D,-5,5,-2,0,2,-2,6,1,8,5,5,7,1,6,-3,7)
            for a,b in [(-5,-4),(0,-6),(5,-6),(9,-3)]:
                g(W,a-1,b-2,a+1,b-2,a+1,b+1,a-1,b+2,a-2,b)
    if special:
        if brick and pose=='tell':
            spark(48,52,7)
        if brick and pose=='load':
            for s in [-1,1]:
                p(W,48+s*41,6,48+s*30,17,48+s*38,5)
                p(G,48+s*40,21,48+s*31,23,48+s*45,17)
        if brick and pose=='follow':
            for s in [-1,1]:
                p(W,48+s*33,83,48+s*48,58,48+s*44,76,48+s*47,74,48+s*41,82)
        if brick and pose=='taunt':
            spark(57,35,4)
        if king and pose=='tell':
            spark(63,8,5)
        if king and pose=='taunt':
            crown(71,10)
            spark(84,6,5)
        if king and pose=='load':
            for s in [-1,1]:
                spark(48+s*32,42,7)
        if king and pose=='smash':
            spark(47,50,11)
            spark(12,30,6)
            spark(85,33,5)
        if jet and pose=='tell':
            spark(43,24,6)
        if jet and pose=='smash':
            p(W,0,36,27,34,0,33)
            p(G,0,55,32,57,0,59)
            p(W,0,61,18,61,0,63)
        if jet and pose=='follow':
            p(W,5,38,24,60,67,68,38,66,17,56)
            p(O,5,50,24,65,50,70,25,68)
        if bear and pose=='tell':
            spark(83,18,7)
            ice(60,34,4,9)
            ice(91,39,4,10)
        if bear and pose=='launch':
            ice(86,14,6,14)
            ice(92,30,3,10)
        if bear and pose=='smash':
            for a,b in [(39,27),(84,22),(88,68),(32,61)]: ice(a,b,4,10)
        if bear and pose=='follow':
            for a,b,w,h in [(33,71,6,13),(82,69,7,17),(90,77,4,10),(72,85,9,19),(31,84,4,10)]:
                ice(a,b,w,h)
        if bear and pose=='taunt':
            for s in [-1,1]:
                p(W,48+s*28,23,48+s*39,4,48+s*40,10)
                p(G,48+s*35,22,48+s*46,15,48+s*46,19)
    # Ceremony props follow a second set of arcs, independent of the joints.
    def puff(x,y,w,h,col=O):
        """A cluster of cel-shaded curls, with a cutout to show the roll."""
        for tint,k in ((I,0),(col,2),(W,4)):
            for dx,dy,size in [(-w//2,1,3*w//5),(0,-h//3,w*2//3),(w//2,0,w//2)]:
                if size>k:
                    e(tint,x+dx,y+dy-k//2,size-k,max(1,size*h//w-k))
        p(col,x-3,y-1,x,y-4,x+4,y-3,x+3,y,x+2,y-2,x-1,y-2)
    def victory_belt(y):
        # A red leather strap, gold side plates and star medallion.
        p(I,19,y-7,28,y-5,48,y-9,68,y-5,77,y-7,77,y+9,63,y+9,48,y+12,31,y+9,19,y+9)
        p(S,20,y-5,36,y-4,62,y-4,76,y-5,76,y+7,62,y+7,48,y+10,34,y+7,20,y+7)
        for s in (-1,1):
            x=48+s*20
            r(I,x-4,y-5,x+4,y+6)
            r(G,x-3,y-4,x+3,y+4)
            p(W,x-3,y-4,x+3,y-4,x-3,y)
            r(D,x-2,y+2,x+2,y+3)
        e(I,48,y,16,12)
        e(D,48,y,14,10)
        e(G,48,y-1,13,9)
        p(W,36,y-3,39,y-6,43,y-8,48,y-8,39,y)
        e(I,48,y,9,8)
        p(G,48,y-6,50,y-2,56,y-2,51,y+1,53,y+6,48,y+3,43,y+6,45,y+1,40,y-2,46,y-2)
        p(W,48,y-6,48,y-1,44,y+3,45,y+1,41,y-2,46,y-2)
    def fracture(x,y,w,h):
        p(I,x-w,y,x-w,y-h*2//3,x-w//3,y-h,x+w,y-h*3//4,x+w,y,x+w//3,y+7)
        p(D,x-w+1,y-1,x-w+1,y-h*2//3,x-w//3,y-h+2,x+w-1,y-h*3//4+1,x+w-1,y-1)
        p(G,x-w+1,y-1,x-w+1,y-h*2//3,x-w//3,y-h+2,x+w-1,y-h*3//4+1,x-w//3,y-2)
        p(W,x-w+1,y-h*2//3,x-w//3,y-h+2,x+w-1,y-h*3//4+1,x-w//4,y-h*3//5)
        p(W,x-w//3,y-h*3//5,x-w//3,y-h//2,x-w+3,y-9,x-w+3,y-17)
    if brick:
        if enter in (5,7):
            spark(48,52 if enter==5 else 49,8 if enter==5 else 10)
            for s in (-1,1):
                p(W,48+s*7,34,48+s*10,30,48+s*14,26,48+s*9,34)
                p(G,48+s*9,67,48+s*12,72,48+s*7,68)
        if enter in (6,8):
            for a,b in [(34,35),(59,66),(44,63),(65,32)]:
                spark(a,b,3)
        if enter in (1,2,3):
            for s in (-1,1):
                a,b=hx+s*(10+8*enter),78+enter*3
                puff(a,b,8,5,G if enter<2 else M)
        if win in (3,4,6,8):
            for s in (-1,1):
                if (win in (3,4) and s==1) or (win==6 and s==-1):continue
                spark(48+s*31,8,7)
                p(W,48+s*38,33,48+s*46,25,48+s*44,32)
        if win in (4,5,6,7,8):
            for s in (-1,1):
                if (win<6 and s==1) or (win==6 and s==-1):continue
                t=1 if win in (5,7) else 0
                # A valve of steam blows from each end of the moustache.
                a,b=hx+s*21,hy+9
                p(I,a,b,a+s*13,b+3,a+s*11,b+9,a+s*4,b+6)
                p(W,a+s*2,b+1,a+s*11,b+4,a+s*10,b+7,a+s*5,b+5)
                puff(a+s*(14+6*t),b+6+5*t,7+2*t,5+2*t,H)
        if fall in (1,2,3,4,5,6,7,8):
            a,b= [(0,0),(36,10),(24,15),(17,22),(14,34),(31,44),(57,38),(76,45),(65,47)][fall]
            star(a,b)
            star(96-a,b+5)
            spark(47,hy-26,4)
        if fall in (5,6,7):
            for s in (-1,1):
                puff(48+s*(32+3*(fall-5)),87-8*(fall-5),9,6,M)
    if king:
        if 0<=enter<=6:
            x,y=[(59,20),(45,16),(29,18),(17,14),(25,9),(39,7),(48,16)][enter]
            crown(x,y)
            spark(x-11+(enter*7)%23,y-5,6)
        if enter in (7,8): spark(51,hy-16,6)
        if win>=2:
            y=[0,0,93,68,51,28,12,20,12][win]
            victory_belt(y)
            if win>3:
                spark(34 if win%2 else 61,y-5,6)
                spark(21 if win%2==0 else 75,y+4,4)
            if win>=6:
                for x,y in [(7,46),(28,40),(79,55),(67,37)]:
                    spark(x,y-2*(win-6),3+(x+win)%3)
        if fall>0:
            x,y=[(0,0),(56,6),(60,9),(68,14),(74,26),(77,48),(72,68),(68,54),(68,68)][fall]
            crown(x,y)
            if fall in (5,6):
                p(W,x-10,y-9,x-12,y-22,x-8,y-14)
                p(G,x-1,y-13,x+2,y-26,x+2,y-15)
                p(W,x+7,y-11,x+11,y-21,x+10,y-10)
            if fall in (6,8):spark(x+10,y-6,5)
            if fall>2:
                star(27+3*(fall-4),hy-29)
                spark(15,hy-20,5)
    if jet:
        if 0<=enter<=5:
            for a,b in [(6,38),(15,4),(52,26),(64,54),(75,8)]:
                x=(b+enter*21)%108-18
                if a>60 or a<18 or x<hx-36:
                    p(O,x-11,a-1,x+31,a+3,x-8,a+3)
                    p(W,x-11,a-1,x+19,a+2,x-8,a+1)
            if 1<=enter<=4:puff(10*(enter-1),68+3*enter,9,6)
        if enter in (7,8):spark(hx+10,hy-4,8 if enter==7 else 5)
        if win in (3,4,5,6,7,8):
            # A tiny looping paper jet breaks out of his blown kiss.
            x,y=[(28,23),(16,18),(26,10),(49,5),(77,11),(82,26)][win-3]
            if win!=8:
                p(I,x-11,y-5,x+11,y,x-10,y+7,x-6,y+1)
                p(W,x-8,y-3,x+7,y,x-5,y)
                p(O,x-5,y+1,x+4,y+1,x-8,y+5)
                p(accent,x-5,y+1,x-2,y+1,x-7,y+4)
            if win>=5:
                for j in range(4):
                    a=(x-14-j*6)%72
                    b=y+2+j*j
                    if a<24 or a>67:puff(a,b,4,3)
            if win==8:
                spark(52,23,7)
                spark(87,8,5)
        if 0<=fall<=6:
            for j in range(2):
                x,y=[(74,12),(81,9),(66,12),(42,8),(22,18),(15,33),(31,50)][fall]
                spark(x-j*12,y+7*j,5-j)
        if fall>=4:
            a,b=[(22,26),(22,43),(29,56),(44,52),(61,44)][fall-4]
            for x,y in [(a-10,b+7),(a,b),(a+10,b-5)]:
                puff(x,y,6,4)
            star(a+5,b-7)
    if bear:
        if 0<=enter<=4:
            h=(67,60,48,31,12)[enter]
            for x in (8,87,29,67,48):
                fracture(x,96,13,(11 if x!=48 else 1)+h)
            if enter in (1,2,3):
                a=96-h
                p(I,48,a+4,39,a+16,46,a+13,38,a+32,50,a+10,43,a+13)
                p(I,42,a+19,56,a+20,60,a+29,56,a+17)
                spark(48,a+5,8)
        if 4<=enter<=7:
            for x,y,w in [(8,5,4),(18,8,7),(64,4,4),(88,14,6),(6,73,6),(89,66,6),(31,80,5),(66,84,6)]:
                yy=y+((enter-5)**2)*9
                ice(x+(-4 if x<48 else 4)*(enter-5),yy,w,w+4)
        if win in (2,5):
            x=58 if win==2 else 38
            spark(x,62,10)
            for s in (-1,1):
                p(W,x+s*13,76,x+s*21,82,x+s*18,82)
        if win in (7,8):
            for s in (-1,1):
                x,y=48+s*8,hy+18
                p(W,x,y,x+s*13,y+3,x+s*13,y+8,x+s*4,y+3)
                for j in range(win-5):
                    puff(x+s*(14+7*j),y+j*3+4,6+j,4+j)
        if fall>=2:
            for j,(x,y) in enumerate([(7,30),(73,17),(28,12),(64,5),(85,52),(13,62)]):
                b=y+((fall-2)*5+11*j)%49-12
                if abs(x-hx)>27 or b<hy-24:ice(x,b,3,6)
        if fall>=5:
            for s in (-1,1):
                for j in range(3):
                    puff(48+s*(24+11*j),107-(fall-5)*8-(j-1)*3,8+j,6+j)
    return im,pal

def details(face,index,damage,x,y,pal,hurt):
    """Facial planes, eye reflections and damage, in local head coordinates."""
    d=ImageDraw.Draw(face)
    I,S,M,H=pal[0]
    _,R,O,Y=pal[1]
    _,D,G,W=pal[2]
    def p(c,*pts):
        d.polygon([(x+a,y+b) for a,b in zip(pts[::2],pts[1::2])],fill=c)
    def r(c,a,b,u,v):
        d.rectangle((x+a,y+b,x+u,y+v),fill=c)
    if index==2:
        # Jet's ventilated nose bridge and winglets.
        p(I,-3,2,0,-2,3,2,1,1,-1,1)
        r(W,-1,-2,1,-2)
        p(R,-26,-13,-18,-12,-16,-9,-21,-10)
        p(O,0,-13,8,-19,3,-12)
        p(R,6,-8,18,-11,12,-8,7,-7)
        p(S,-3,7,-1,5,-1,7,2,7,0,8)
        p(H,-3,8,-2,6,-2,8)
    if index==3:
        # Fur tufts, cheek planes, beard and snout whiskers.
        p(R,-23,-7,-18,-14,-21,-5,-24,-2)
        p(R,22,-9,23,-2,21,3,21,-3)
        p(O,-10,-17,-6,-18,-8,-14)
        p(O,8,-16,12,-18,11,-14)
        r(I,-6,-8,-5,-8)
        r(I,5,-8,6,-8)
        p(I,-10,17,-6,18,-4,22,-9,20)
        p(M,-6,17,-2,18,-1,22)
        p(I,4,18,8,16,6,21,1,24)
        p(M,0,18,4,17,2,20)
    if not damage:return
    # Puffed eye or split aviator lens.
    if index==2:
        p(I,-12,-4,-7,-1,-9,0,-6,4,-9,4,-11,1,-10,-1)
        p(W,-12,-4,-9,-2,-10,0,-12,2,-11,-1)
        p(I,-8,-1,-3,-3,-6,0)
        if damage==2:
            p(I,3,-3,8,-1,12,-4,10,0,12,3,9,2,8,5,6,1)
            p(W,10,-3,8,0,10,3,7,0)
            p(S,-6,8,-4,6,-3,8,-6,10)
    else:
        p(S,-12,-3,-8,-3,-2,0,-3,4,-8,6,-12,3)
        p(I,-12,-3,-10,-4,-4,-1,-2,1,-7,0)
        p(I,-11,0,-4,0,-2,2,-6,2,-9,2)
        if damage==1 and not hurt:r(W,-9,1,-8,1)
        p(I,-8,4,-4,3,-6,4)
        p(H,-10,4,-8,5,-9,5)
        if damage==2:
            p(S,6,2,13,1,11,4,6,5)
            p(I,6,3,10,1,10,2,8,4)
            p(I,10,4,13,2,12,4)
            if index==0:
                p(I,16,10,22,6,21,10,19,11,18,14,16,13)
                p(R,12,10,17,11,15,13,17,15,12,14)
            if index==1:
                p(I,7,-18,10,-12,8,-11,11,-8,7,-10,5,-13,7,-14)
            if index==3:
                p(I,16,-21,20,-19,17,-17,20,-16,17,-13,13,-17)
    # Droplets jump away from skin during the hardest shots.
    x-=20 if index!=3 else 22
    y+=-7 if index==2 else -4
    if hurt and index>=2:x-=2
    p(I,0,-3,3,2,3,5,1,7,-2,7,-3,5,-2,2)
    p(W,0,0,1,3,1,5,-1,5,-1,3)
    if damage<2:return
    # White butterfly tape over the bridge or temple.
    x+=19 if index!=3 else 22
    y+=12 if index==2 else 9
    if index==2:
        x-=13
        y-=11
    p(I,-5,0,4,-2,6,2,-4,5)
    p(W,-4,1,3,-1,4,1,-3,3)
    r(S,-1,1,0,1)
    x+=20 if index!=2 else 34
    y-=7 if index!=2 else 1
    p(I,0,-4,3,2,3,5,1,7,-2,6,-3,4,-2,0)
    p(W,0,-1,1,2,1,5,-1,4,-1,2)
