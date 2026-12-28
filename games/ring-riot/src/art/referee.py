"""The third man in the ring. One cell is 96 x 96 native LCD pixels.

Each pose places the head, collar and hips independently. Arm keys control
the elbow, wrist, gesture, scale and angle of the hand in the foreground.
"""
from math import cos, sin, radians, hypot
from PIL import Image, ImageDraw

def _rgb(s):
    return tuple(bytes.fromhex(s))

K, SHADE, TAN, LIGHT, NAVY, SILVER, WHITE, RED, GOLD = map(_rgb,
    '100e28 963345 f48449 ffd796 464379 9cb1dd fffff0 e62840 ffbe24'.split())
PAL = [[K,SHADE,TAN,LIGHT],[K,NAVY,SILVER,WHITE],[K,SHADE,TAN,WHITE],[K,RED,GOLD,WHITE]]
# x, y, tilt, collar x, hip x, left and right arm keys.
# Each hand rotates clockwise from fingers up. The sign selects the thumb side.
POSES = {
    'ready':(48,3,0,48,48,
        (10,73,15,64, -13,0.92,-1,'flat'),
        (86,73,81,64, 13,0.92, 1,'flat')),
    'box':(50,3,-4,52,46,
        (11,67,31,71,  60,1.08,-1,'fist'),
        (85,65,76,57, -16,1.14, 1,'blade')),
    'raise':(41,3,6,43,48,
        (9,71,21,77,  69,.88,-1,'fist'),
        (84,47,76,25, -11,.91,1,'flat')),
    'chop':(39,7,8,43,49,
        (8,74,21,80,  69,.88,-1,'fist'),
        (86,61,76,45,  -16,1.19,1,'blade')),
    'point':(36,12,12,42,50,
        (8,77,23,81,  69,.88,-1,'fist'),
        (87,67,80,40,  220,1.11,-1,'point')),
    'stop':(48,5,0,48,48,
        (11,72,15,48,  -2,1.14,-1,'flat'),
        (85,72,81,48,   2,1.14, 1,'flat')),
    'out':(48,2,0,48,48,
        (17,77,64,52,  49,1.00,-1,'blade'),
        (79,77,32,52, -49,1.00, 1,'blade')),
    'bell':(55,6,-7,53,46,
        (14,69,25,48, -18,.95,-1,'fist'),
        (86,71,77,66, -43,.90, 1,'fist')),
}

def draw(pose):
    im=Image.new('RGBA',(96,96))
    d=ImageDraw.Draw(im)
    hx,hy,tilt,cx,hip,arm_l,arm_r=POSES[pose]
    cy=hy+44
    def p(col,*coords):
        d.polygon(coords,fill=col)
    def r(col,x,y,u,v):
        d.rectangle((min(x,u),min(y,v),max(x,u),max(y,v)),fill=col)
    def e(col,x,y,a,b):
        d.ellipse((x-a,y-b,x+a,y+b),fill=col)
    def axes(x,y,side=1,angle=0,scale=1):
        a=radians(angle)
        co,si=cos(a)*scale,sin(a)*scale
        def local(col,*coords):
            pts=[(x+round(side*u*co-v*si),y+round(v*co+side*u*si))
                for u,v in zip(coords[::2],coords[1::2])]
            d.polygon(pts,fill=col)
        return local
    def sparkle(x,y,n):
        p(K,x-n-1,y,x-2,y-2,x,y-n-2,x+2,y-2,x+n+1,y,x+2,y+2,x,y+n+2,x-2,y+2)
        p(WHITE,x-n,y,x-1,y-1,x,y-n,x+1,y-1,x+n,y,x+1,y+1,x,y+n,x-1,y+1)
    def muscle(x,y,ex,ey,thickness):
        # Round elbow, angled light and shadow on flexor and triceps.
        dx,dy=ex-x,ey-y
        size=max(1,hypot(dx,dy))
        for color,t in ((K,thickness),(SHADE,thickness-2),(TAN,thickness-4)):
            k=0 if color==K else 1 if color==SHADE else 2
            d.line((x-k,y-k,ex-k,ey-k),fill=color,width=2*t+1)
            e(color,x-k,y-k,t,t)
            e(color,ex-k,ey-k,t,t)
        s=1 if dy>=0 else -1
        def pt(a,b):
            return (round(x+(a*dx-s*b*dy)/size),round(y+(a*dy+s*b*dx)/size))
        t=thickness
        d.polygon([pt(-4,t-5),pt(-1,t-2),pt(size*.6,t-3),pt(size*.8,t-5),pt(1,t-6)],fill=LIGHT)
        d.polygon([pt(size*.22,-t+3),pt(size*.48,-t+6),pt(size*.83,-t+4),pt(size*.6,-t+3)],fill=SHADE)
        d.polygon([pt(size*.9,t-6),pt(size*.8,t-3),pt(size,t-5),pt(size+3,0)],fill=SHADE)
        if size>=10:
            d.polygon([pt(-4,-t+3),pt(size*.33,-t+5),pt(size*.45,-t+3),pt(1,-t+6)],fill=K)
            d.polygon([pt(0,-t+6),pt(size*.54,-t+5),pt(size*.68,-t+3),pt(size*.40,-t+3)],fill=SHADE)
            d.polygon([pt(-3,0),pt(4,t-5),pt(size*.47,t-6),pt(5,t-8)],fill=LIGHT)
            d.polygon([pt(6,-t+5),pt(size*.55,-t+2),pt(size*.72,-t+5),pt(size*.42,-t+5)],fill=SHADE)
            d.polygon([pt(-2,-3),pt(2,-6),pt(5,-5),pt(0,-4)],fill=SHADE)

    # Muscular upper arms and folded, black-piped short sleeves.
    for s,(ex,ey,*_) in zip((-1,1),(arm_l,arm_r)):
        x,y=cx+s*28,cy+s*tilt//4
        muscle(x,y+3,ex,ey,10)
        fx,fy=(2*x+ex)//3,(2*y+ey)//3
        e(K,fx,fy,13,15)
        e(SHADE,fx,fy,11,13)
        e(TAN,fx-1,fy-2,10,10)
        p(LIGHT,fx-8,fy+2,fx-8,fy-6,fx-3,fy-10,fx+1,fy-10,fx-5,fy-5)
        p(K,fx+2,fy+7,fx+8,fy+2,fx+6,fy+7)
        a=axes(x,y,s)
        a(K,-11,-6,-4,-12,3,-12,11,-8,15,1,13,11,-4,15,-12,10)
        a(SILVER,-9,-4,-4,-10,3,-10,10,-6,13,1,11,9,-3,12,-10,9)
        a(WHITE,-6,-7,-2,-10,3,-10,9,-6,10,0,1,-3,-5,1)
        a(K,-3,-11,0,-11,5,-7,7,1,7,11,2,12,2,2,0,-4)
        a(NAVY,7,-6,12,-1,12,7,10,6)
        a(K,-6,8,9,4,14,2,14,9,-5,15)
        a(NAVY,-4,10,8,7,11,5,10,8,-2,12)
        a(WHITE,3,-9,9,-5,12,1,11,4,8,4,7,-2)
        a(WHITE,-5,-9,-2,-7,-1,-2,-2,5,-6,6,-5,-1)
        a(SILVER,-5,12,12,7,12,8,-4,14)
    # Broad chest, darted waist and stripes that taper into the belt.
    p(K,cx-31,cy-7,cx-11,cy-15,cx+11,cy-15,cx+31,cy-7,cx+28,cy+15,
      hip+22,cy+37,hip+26,106,hip-26,106,hip-22,cy+37,cx-28,cy+15)
    p(NAVY,cx-27,cy-6,cx,cy-12,cx+27,cy-6,cx+27,cy+12,hip+19,cy+37,hip-19,cy+37,cx-27,cy+12)
    for s in (-1,1):
        a=axes(cx,cy,s)
        a(K,0,0,19,-10,29,-7,30,9,27,18,20,22,8,21,0,17)
        a(NAVY,1,1,19,-8,27,-5,28,9,25,16,20,19,9,19,1,15)
        a(K,1,10,6,14,16,15,24,12,28,4,26,16,20,20,9,19,1,16)
        # A row of three bright pinstripes on each side of the placket.
        a(K,4,1,14,-2,26,0,26,16,18,35,4,35)
        # Stripe across the deltoid remains visible above a raised arm.
        a(WHITE,26,-4,28,-6,32,-5,36,-2,38,1,38,4,34,4,32,0)
        a(SILVER,34,4,38,4,38,6,35,7)
        a(NAVY,28,1,30,2,31,7,29,9)
        a(SILVER,29,11,36,9,36,10,29,13)
        for i in (5,13,21):
            b=hip+s*round(i*0.78)
            a(WHITE,i,-1,i+3,-2,i+4,10,i+3,14,i,13)
            a(SILVER,i,12,i+3,11,i+3,16,i,16)
            p(SILVER,cx+s*i,cy+16,cx+s*(i+3),cy+16,b+s*3,cy+35,b,cy+35)
            p(WHITE,cx+s*i,cy+18,cx+s*(i+3),cy+18,b+s*3,cy+30,b,cy+33)
            a(NAVY,i,16,i+3,15,i+3,17,i,18)
            p(SILVER,b,cy+27,b+3*s,cy+24,b+s,cy+27)
        # Shirt collar above pectorals.
        a(K,-1,-7,9,-16,16,-12,13,3,7,0,1,3)
        a(SILVER,1,-7,8,-13,13,-11,11,1,5,-3)
        a(WHITE,2,-6,8,-12,11,-10,10,-3)
    r(K,hip-23,cy+36,hip+23,104)
    r(NAVY,hip-20,cy+37,hip+20,cy+38)
    r(GOLD,hip-7,cy+36,hip+7,cy+43)
    r(WHITE,hip-6,cy+36,hip+6,cy+37)
    r(K,hip-5,cy+38,hip+5,cy+41)
    r(GOLD,hip+1,cy+39,hip+6,cy+40)
    # Neck and a projecting crimson bow tie.
    r(K,cx-3,cy+6,cx+3,cy+36)
    for j in (12,20,28):
        r(WHITE,cx-1,cy+j,cx+1,cy+j+1)
    for s in (-1,1):
        a=axes(cx,cy+2,s)
        a(K,0,-3,9,-8,12,-7,13,2,11,8,0,4)
        a(RED,2,-1,9,-6,10,-6,11,2,10,6,2,2)
        a(WHITE,5,-2,9,-5,9,-3)
        a(K,1,0,8,0,6,1,1,2)
    e(K,cx,cy+2,4,5)
    r(RED,cx-2,cy,cx+2,cy+5)
    r(WHITE,cx-2,cy,cx,cy+1)

    # Silver widow's peak, flared sideburns and conspicuous square chin.
    a=axes(hx,hy+20,1,tilt)
    a(K,-17,1,-22,-4,-20,-8,-24,-12,-17,-11,-19,-17,-11,-14,-9,-19,
      -4,-18,4,-21,11,-20,17,-15,21,-16,20,-10,24,-11,21,-4,17,0,
      16,12,10,21,7,23,-7,23,-13,19,-16,14)
    a(NAVY,-16,0,-19,-5,-18,-8,-21,-10,-13,-9,-16,-14,-10,-12,-8,-17,
      -3,-16,6,-19,11,-18,17,-12,19,-13,17,-8,21,-9,18,-5,15,-4,15,5,-15,7)
    a(SILVER,-17,-7,-11,-7,-13,-12,-7,-10,-7,-15,-3,-13,4,-18,10,-18,15,-14,
      14,-12,18,-11,17,-6,10,-4,1,-1,-11,-4)
    a(WHITE,-11,-11,-5,-9,-6,-13,0,-11,-3,-13,6,-17,11,-16,6,-14,13,-14,16,-10,
      8,-12,12,-9,6,-10,3,-7,-1,-8,-5,-6)
    a(NAVY,-14,-11,-10,-9,-5,-12,-2,-10,6,-16,1,-9,-3,-8,-4,-10,-8,-8)
    a(WHITE,3,-16,6,-17,10,-17,7,-15)
    a(SILVER,0,-11,8,-17,11,-17,6,-15)
    a(NAVY,4,-8,8,-12,15,-10,9,-10)
    a(K,-15,-2,-10,-8,-6,-8,0,-5,8,-8,13,-6,16,-1,12,16,7,21,-7,21,-13,15)
    a(SHADE,-14,0,-10,-6,-7,-6,0,-3,9,-6,13,-3,14,6,11,15,7,20,-6,20,-12,15)
    a(TAN,-12,0,-10,-5,-7,-5,1,-2,8,-5,10,-4,13,5,10,13,5,18,-6,18,-10,14)
    a(LIGHT,-9,-5,-6,-4,-1,-1,-8,-1,-11,-2)
    a(SHADE,-8,15,7,15,4,17,0,16,-5,17)
    a(TAN,-9,13,-5,16,4,16,8,13,6,17,1,19,-3,18,-6,18)
    a(LIGHT,-6,14,2,15,4,17,-3,16)
    for s in (-1,1):
        h=axes(hx,hy+20,s,tilt)
        h(K,14,-1,18,-3,21,0,20,6,16,10,14,10)
        h(TAN,16,1,18,-1,19,1,18,6,16,7)
        h(SHADE,16,5,17,1,18,2)
        h(K,10,-4,15,-8,18,-5,17,3,14,8,12,6,13,1)
        h(SILVER,12,-4,16,-6,16,1,14,4,14,0)
        h(WHITE,12,-4,16,-6,15,-4)
        h(LIGHT,7,5,12,4,10,7,7,8)
        # Angular sockets and sweeping silver brows.
        h(K,1,0,9,-2,12,-3,12,1,11,5,5,6,1,4)
        h(WHITE,2,1,10,0,10,3,8,4,4,4,2,3)
        off=1 if pose in ('raise','chop','point') and s==1 else 0
        h(K,4+off,0,6+off,0,6+off,3,4+off,3)
        h(WHITE,6+off,1,7+off,1,7+off,2)
        h(TAN,10,3,13,0,13,4,11,6,7,6)
        h(TAN,1,1,2,1,2,4,0,6,0,3)
        h(K,0,1,2,-4,10,-6,13,-8,15,-8,14,-4,11,-2,3,1)
        h(SILVER,2,-1,4,-3,10,-4,13,-6,11,-3)
        h(WHITE,3,-2,5,-4,11,-5,8,-4)
        h(SHADE,9,5,12,4,10,6,6,7)
    if pose in ('box','point','out'):
        a(K,-10,9,-4,8,6,8,10,10,6,16,-5,16)
        a(WHITE,-7,10,7,10,6,11,-5,11)
        a(RED,-3,14,0,13,4,14,3,15,-3,15)
    else:
        a(K,-9,11,-5,9,6,9,9,12,5,14,-5,14)
        a(WHITE,-6,11,5,11,7,12,-5,12)
    for s in (-1,1):
        h=axes(hx,hy+20,s,tilt)
        h(K,0,7,6,6,11,7,16,5,14,10,11,12,12,14,7,13,3,10,0,11)
        h(SILVER,1,8,6,7,10,8,14,7,12,10,9,10,10,12,5,10)
        h(WHITE,1,8,5,7,10,8,13,7,10,9,4,9)
        h(NAVY,4,9,9,10,7,11)
    a(K,-5,7,-2,3,2,3,5,7,3,9,-3,9)
    a(TAN,-4,7,-2,3,2,3,3,7,1,8,-3,8)
    a(LIGHT,-3,6,-1,4,2,4,2,6)
    a(SHADE,0,7,3,6,3,8,1,8)
    a(K,-4,19,-1,17,0,19,2,18,5,19,3,22,-2,22)
    a(SILVER,-2,19,0,20,3,19,1,21)
    # Whistle on a loop when counting, between the teeth to halt action.
    if pose in ('ready','stop','bell'):
        a(K,-1,10,9,10,14,8,20,11,21,17,17,21,10,21,7,16,-1,15)
        a(GOLD,1,12,9,12,14,10,18,12,19,16,16,19,11,19,8,14,1,13)
        a(WHITE,8,12,13,10,16,11,11,13)
        a(K,13,13,16,13,17,16,13,17,12,15)
        a(RED,13,16,16,16,16,17,13,17)
        a(WHITE,8,14,10,14,11,16,9,16)
        if pose!='ready':
            for j in range(3):
                x,y=hx+23,hy+32
                p(K,x,y+j*3,x+7,y-5+j*8,x+8,y-2+j*8)
                p(WHITE,x+3,y-1+j*4,x+7,y-4+j*8,x+7,y-3+j*8)
    else:
        a=axes(cx,cy,1)
        a(K,-13,4,-11,4,-1,24,-1,28)
        a(K,13,4,11,4,0,24,0,28)
        a(GOLD,-11,8,-9,9,-1,25,-2,25)
        a(GOLD,11,8,9,9,1,25,2,25)
        e(K,cx,cy+28,6,5)
        e(GOLD,cx,cy+28,4,3)
        e(K,cx+1,cy+28,1,1)
        r(WHITE,cx-2,cy+26,cx,cy+26)

    # Long forearms in front of the shirt and large white cotton gloves.
    for ex,ey,x,y,ang,z,sign,gesture in (arm_l,arm_r):
        muscle(ex,ey,x,y,10 if pose=='out' else 11)
        h=axes(x,y,sign,ang,z)
        h(K,-9,-3,9,-3,9,6,-9,6)
        h(NAVY,-7,-2,7,-2,7,4,-7,4)
        h(SILVER,-6,2,6,1,6,3,-6,4)
        h(WHITE,-6,2,-1,2,-4,3,-6,3)
        if gesture=='flat':
            # Spread palm, thumb facing inwards.
            h(K,-6,-2,-11,-10,-13,-15,-10,-16,-7,-13,-8,-23,-6,-25,-4,-24,-3,-18,
                -3,-26,-1,-28,1,-27,2,-19,3,-25,5,-25,7,-24,6,-17,8,-21,10,-21,11,-19,9,-12,9,-6,6,0,-5,0)
            h(SILVER,-5,-2,-11,-12,-11,-14,-8,-11,-5,-10,-7,-22,-6,-23,-5,-22,-4,-14,-2,-14,-2,-25,
                -1,-26,0,-25,0,-15,2,-15,4,-23,5,-23,5,-21,4,-14,6,-13,9,-19,10,-19,8,-12,7,-6,5,-2)
            h(WHITE,-4,-3,-9,-12,-5,-9,-4,-11,-6,-22,-5,-22,-4,-14,-2,-13,-1,-25,0,-23,0,-14,
                2,-13,4,-22,5,-22,4,-12,6,-12,8,-16,6,-9,5,-7,2,-8,-1,-6,2,-7,4,-5,1,-4)
            h(K,-5,-10,-3,-11,-1,-8,-1,-6,-3,-9)
            h(NAVY,0,-11,4,-12,5,-10,2,-11)
            h(NAVY,0,-6,3,-8,5,-6,3,-7)
            h(K,-6,-18,-6,-17,-4,-13,-5,-14)
            h(NAVY,0,-15,1,-21,1,-15)
            h(NAVY,5,-16,7,-19,6,-16)
        elif gesture=='blade':
            h(K,-6,0,-10,-11,-10,-17,-8,-18,-6,-16,-6,-25,-3,-28,0,-28,2,-27,4,-26,7,-22,8,-11,6,0)
            h(SILVER,-5,-2,-8,-10,-9,-16,-7,-15,-5,-11,-5,-24,-3,-26,1,-26,4,-24,6,-21,6,-9,4,-2)
            h(WHITE,-4,-2,-8,-12,-5,-9,-4,-11,-4,-24,-2,-26,2,-24,4,-20,5,-12,1,-5)
            h(NAVY,-2,-25,-1,-22,-1,-14,-2,-19)
            h(NAVY,1,-23,2,-18,2,-13,1,-15)
            h(NAVY,-5,-14,-3,-12,-2,-8,-5,-10)
        elif gesture=='point':
            h(K,-8,0,-12,-8,-13,-14,-11,-16,-8,-17,-7,-27,-5,-30,-2,-30,0,-28,0,-18,7,-17,11,-13,10,-6,6,0)
            h(SILVER,-6,-2,-11,-8,-11,-13,-7,-15,-6,-26,-5,-28,-3,-28,-2,-27,-2,-17,6,-15,9,-12,8,-6,5,-2)
            h(WHITE,-7,-4,-10,-10,-9,-13,-6,-14,-5,-27,-3,-28,-3,-25,-4,-16,1,-15,6,-13,8,-12,7,-8,4,-6)
            for j in (-2,2,6):
                h(K,j,-15,j+1,-9,j,-8)
            h(K,-10,-10,-7,-12,2,-9,1,-6,-4,-6)
            h(WHITE,-9,-10,-7,-11,0,-9,0,-8,-4,-8)
        else:
            h(K,-8,0,-12,-8,-11,-14,-8,-18,-2,-20,6,-19,10,-16,11,-7,7,0)
            h(SILVER,-7,-2,-10,-9,-9,-13,-7,-16,-2,-18,5,-17,9,-14,9,-7,6,-2)
            h(WHITE,-6,-3,-8,-11,-7,-15,-1,-17,4,-16,7,-13,7,-8,1,-7)
            for j in (-2,2,6):
                h(NAVY,j,-17,j+1,-12,j,-10)
            h(K,-10,-8,-7,-13,2,-12,3,-9,-2,-6,-4,-3)
            h(WHITE,-9,-8,-6,-12,1,-11,0,-10,-4,-9,-5,-5)
    if pose=='bell':
        a=axes(24,32,1,-20)
        a(K,-4,2,-4,-12,5,-12,5,2)
        a(GOLD,-2,1,-2,-11,3,-11,3,1)
        a(K,-14,-5,-9,-11,-8,-19,-4,-23,4,-23,8,-19,9,-12,14,-6,14,-3,-14,-3)
        a(GOLD,-12,-6,-7,-11,-6,-18,-3,-21,3,-21,6,-18,7,-11,12,-6)
        a(WHITE,-7,-10,-5,-18,-2,-20,0,-20,-3,-16,-4,-10)
        a(RED,3,-20,6,-17,7,-10,9,-8,2,-9,4,-11)
        a(K,-9,-10,-5,-9,8,-9,8,-8,-8,-8)
        a(K,-4,-4,4,-4,4,-1,2,1,-2,1,-4,-1)
        a(RED,-2,-4,2,-4,1,-1,-2,-1)
        a(WHITE,-12,-6,10,-6,11,-5,-12,-5)
        p(GOLD,25,30,27,27,30,32,26,35)
        p(K,8,11,10,2,12,5,11,8)
        p(WHITE,8,9,10,3,11,5)
        sparkle(9,16,4)
        sparkle(28,7,4)
    if pose=='box':
        for j in range(3):
            p(WHITE,94,17+7*j,83,31+4*j,94,22+7*j)
    return im,PAL
