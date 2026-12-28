"""Eight hand-plotted rings, each with four background ramps and a house emblem."""
from PIL import Image, ImageDraw, ImageOps
from random import Random
from math import cos, sin, pi
from posters import K, W, rgb, palette, word, star, sparkle

VENUES=['IRON YARD','HEART CLUB','SKYPORT','MOON KEEP','FROST FJORD','STATIC CITY','SUNSET BAY','CROWN HALL']
# Shade ramps for the scenery, player corner, rival corner and the action prompts.
COLORS=[
 ('462034 a33e2a ee8045','14506a 32afbe a1ffef','951530 f34835 fff3d3','ae4d15 ffbf29 fff6d1'),
 ('39144c 8e2992 e874ff','17507c 19ccdd 96ffff','a50c62 ff3790 fff4ff','e96640 ffd34c fffedf'),
 ('244584 4590cd a4e5ff','115681 1ac4f9 cbffff','8e2040 ef3537 fff9ec','c36929 ffd438 fffff1'),
 ('211546 633cb2 ca96f9','284590 50afff c7feff','771044 ee3580 ffe6f6','ae5722 ffce48 fff6d8'),
 ('153b63 2f89a8 a6eaff','0b5367 17e0c2 b1fff4','832243 ff4265 fff8f5','c45518 ffd82c fff9d0'),
 ('141849 30329a 966bff','0d5162 00bed4 aaffff','9b1453 ff3580 fff9f4','528126 caff3e ffffcb'),
 ('571d47 e1494c ff9860','0e5474 0cbdae a9fff3','992044 ff3356 fff9ef','e3611a ffd641 fffed5'),
 ('37112f 8b1c36 e73d3e','284377 40c5dd cffbff','801133 ff3650 fff8e9','a44a0b ffb426 ffffbc')
]
def ramps(i):
    return [[K]+palette(row) for row in COLORS[i]]

def bolt(d,x,y,light):
    d.polygon((x,y,x+7,y,x+2,y+8,x+8,y+8,x-4,y+21,x,y+11,x-5,y+11),light)
def heart(d,x,y,r,c):
    for dx in [-r//2,r//2]: d.ellipse((x+dx-r//2,y-r//2,x+dx+r//2,y+r//2),c)
    d.polygon((x-r+1,y+2,x+r-1,y+2,x,y+r+2),c)
def crown(d,x,y,c):
    d.polygon((x-10,y-5,x-4,y,x,y-7,x+4,y,x+10,y-5,x+7,y+5,x-7,y+5),c)
    d.line((x-7,y+7,x+7,y+7),fill=c,width=2)
def palm(d,x,y,c):
    d.line((x-3,y+37,x+3,y+16,x,y),fill=c,width=4)
    for s in [-1,1]:
        for xx,yy in [(11,-9),(17,1),(13,11),(6,10)]:
            d.polygon((x,y,x+xx*s//2,y+yy//2-5,x+xx*s-2*s,y+yy-4,x+xx*s,y+yy,x+xx*s//2,y+yy//2-1),c)
def snowflake(d,x,y,c):
    for j in range(6):
        a=pi*j/3+pi/2
        d.line((x,y,x+round(8*cos(a)),y+round(8*sin(a))),fill=c,width=2)
        for s in [-1,1]:
            d.line((x+round(4*cos(a)),y+round(4*sin(a)),x+round(7*cos(a+s*.5)),y+round(7*sin(a+s*.5))),fill=c)
def half(i,right=False):
    # Leave room above the ropes for a signature landmark in each corner.
    im=Image.new('RGB',(80,128),K)
    d=ImageDraw.Draw(im)
    (_,n,v,b),(_,g,t,c),(_,r,p,w),(_,f,y,h)=ramps(i)
    rng=Random(77+i)
    rect=d.rectangle
    poly=d.polygon
    def ln(*a):d.line(*a)
    def row(y0,y1,c):rect((0,y0,79,y1),c)
    row(0,64,n)
    if i==0:
        row(0,20,b);row(21,36,v)
        d.ellipse((24,3,44,23),y)
        for x,j in [(4,11),(13,18),(38,26),(51,12),(65,18)]:
            rect((x,j,x+5,52),n);rect((x-1,j,x+6,j+2),K)
            for j0 in range(j+4,42,7):rect((x,j0,x+5,j0+2),v)
            poly((x+1,j-2,x-1,j-6,x+9,j-10,x+15,j-9,x+3,j-5,x+4,j-2),v)
        poly((21,36,25,0,28,0,33,40),K)
        ln((0,20,38,0),K,3);ln((0,26,46,1),K,2)
        for x0 in range(1,36,6):ln((x0,23-x0//2,x0+3,18-x0//2),K,2)
        ln((2,24,2,33),K,1);d.arc((0,30,6,36),330,265,fill=K,width=2)
        for x,j in [(0,40),(11,34),(26,39),(45,32)]:
            rect((x,j,x+15,64),K)
            for m in range(4):rect((x+2+m*3,j+3,x+3+m*3,j+6),y)
        for yy in (48,63):
            row(yy,yy+4,K)
            for a in range(0,80,8):poly((a,yy,a+3,yy,a+6,yy+4,a+3,yy+4),f)
    if i==1:
        row(0,46,K)
        for x in range(0,76,8):
            rect((x,1,x+4,42),n)
            for j in range(0,28,4):rect((x,42-j,x+4,44-j),v if j<=x%23 else n)
        for x in (-10,38,56):poly((x,0,x+3,0,x+29,44,x+14,44),v)
        d.rounded_rectangle((1,2,30,30),6,fill=K,outline=p,width=2)
        heart(d,16,13,10,r);heart(d,16,13,8,p);heart(d,16,13,5,K)
        ln((9,12,10,10,13,10),w,2)
        for x in (35,55):
            ln((x,0,x,10),t,1);d.ellipse((x-6,9,x+6,21),t)
            for j in range(3):ln((x-5,12+j*3,x+5,12+j*3),c,1)
        for x in (0,18):
            rect((x,33,x+14,69),K,outline=v)
            for yy in (42,58):
                for rad,col in [(6,v),(5,n),(3,K),(1,b)]:d.ellipse((x+7-rad,yy-rad,x+7+rad,yy+rad),col)
    if i==2:
        row(0,47,v)
        for x,j in [(4,8),(33,15),(60,6),(15,28)]:
            for a in (0,5,12,19):
                top=j+abs(a-10)//2
                d.ellipse((x+a,top,x+a+11,j+11),b)
            rect((x,j+8,x+34,j+11),b)
        # Biplane with red cowling, two wings and a tiny prop.
        poly((4,17,9,14,19,15,28,11,30,12,25,18,13,21,5,20),K)
        rect((6,16,11,18),p);ln((4,12,4,24),K,1)
        ln((10,10,24,10),K,3);ln((10,23,23,23),K,3)
        ln((13,12,13,22),K,2);ln((20,12,20,22),K,2)
        for x in (31,54):
            rect((x,29,x+8,52),n);rect((x-4,25,x+12,32),K)
            rect((x-2,26,x+10,30),b);rect((x+3,19,x+4,25),K)
        row(47,69,n)
        for x in range(0,80,10):
            rect((x,48,x+4,50),y)
            for j in range(0,24,6):rect((x+(j//6%2)*5,52+j,x+4+(j//6%2)*5,57+j),K)
    if i==3:
        row(0,37,n)
        for _ in range(35):d.point((rng.randrange(80),rng.randrange(34)),b)
        if not right:
            d.ellipse((3,2,26,25),b);d.ellipse((11,-1,30,20),n)
        else:
            for x,j in ((4,9),(27,5),(28,19),(10,22)):
                sparkle(d,x,j,v,b,2)
        sparkle(d,18,12,v,b,2)
        for x,j in [(0,38),(10,43),(24,23),(35,38),(49,17),(60,38)]:
            rect((x-5,j+6,x+5,64),K)
            poly((x-7,j+6,x,j-9,x+7,j+6),K)
            ln((x,j-13,x,j),K,1)
            rect((x-3,j+9,x-2,j+15),b);rect((x+2,j+9,x+3,j+15),v)
        for x,j in [(6,27),(35,9),(52,17)]:poly((x-5,j-2,x-2,j-2,x,j,x+2,j-2,x+5,j-2,x+2,j,x,j+3,x-2,j),K)
        for x in range(0,80,8):rect((x,53,x+3,62),v)
    if i==4:
        row(0,18,K)
        for k,col in [(0,g),(4,t),(6,c)]:
            poly((0,12+k,9,6+k,24,9+k,50,-5+k,80,2+k,80,5+k,50,-2+k,24,12+k,9,9+k,0,15+k),col)
        for x,j in [(9,25),(28,15),(48,24),(68,12)]:
            poly((x-25,52,x,j,x+25,52),v);poly((x,j,x+6,39,x+25,52),n)
            poly((x-10,j+15,x,j,x+13,j+17,x+3,j+10,x+1,j+14,x-2,j+7),b)
        row(46,65,b)
        for x,j in [(1,32),(14,39),(32,29),(49,37),(60,26)]:
            for m in (0,7,13):poly((x,j+m,x-5-m//3,j+13+m,x+5+m//3,j+13+m),K)
        snowflake(d,13,29,c)
    if i==5:
        row(0,40,n)
        for x,j in [(0,8),(9,24),(17,7),(33,14),(50,4),(62,31)]:
            rect((x,j,x+13,66),K)
            rect((x+4,j-5,x+5,j),K)
            ln((x+1,j,x+12,j),b,1)
            for xx in range(x+1,x+12,3):
                for yy in range(j+4,55,5):
                    rect((xx,yy,xx+1,yy+1),v if rng.random()>.25 else b)
        rect((6,4,25,32),K,outline=f,width=2)
        bolt(d,15,8,y)
        ln((33,3,25,15,33,13,23,32),c,2)
        for a in range(4):ln((0,36+a*2,15,41+a*2,40,33+a*2),K,1)
        for j in range(3):ln((0,53+j*4,49,53+j*4),v if j%2 else b,1)
    if i==6:
        row(0,14,v);row(15,39,b)
        if not right: d.ellipse((9,5,34,30),y)
        else:
            for x,j in [(15,9),(23,13),(12,21)]:ln((x,j,x+3,j+2,x+6,j),K,1)
        for yy in (19,23,28):ln((0,yy,44,yy),b,1)
        row(35,64,g)
        for j in range(14):
            x=rng.randrange(52);yy=rng.randrange(36,62);ln((x,yy,x+13,yy),t,1)
        palm(d,6,15,K);palm(d,35,25,K)
        for x in (14,29,49):ln((x,32,x+3,34,x+6,32),K,1)
    if i==7:
        for x in range(0,80,8):
            rect((x,0,x+3,58),v)
        poly((0,0,32,0,22,12,17,17,12,17,4,11),K)
        ln((0,1,15,14,29,1),y,2)
        for x in (1,31,64):
            rect((x-3,0,x+4,70),K);rect((x-2,0,x+2,69),f);rect((x-2,0,x,69),y)
        rect((5,9,27,39),K);poly((6,37,26,37,16,46),K)
        ln((6,8,6,38,16,45,26,38,26,8),y,1)
        crown(d,16,24,y)
        for x in range(6,64,12):
            rect((x,49,x+6,63),K);d.ellipse((x,45,x+6,51),y)
    # Three taut ropes and stacked turnbuckles. Leave the top landmark unobscured.
    rope=[(r,p,w),(r,p,w),(n,v,b),(n,v,b),(g,t,c),(f,y,h),(r,p,w),(f,y,h)][i]
    for j in range(3):
        yy=55+11*j
        a,m,q=(g,t,c) if j==1 and i not in (4,7) else rope
        row(yy-1,yy+4,K);row(yy,yy+2,a);row(yy,yy,m)
        for x in range(16,80,24):rect((x,yy,x+3,yy),q)
        if not j:rect((2,52,11,84),K)
        d.rounded_rectangle((0,yy-3,13,yy+6),2,fill=K)
        d.rounded_rectangle((1,yy-2,12,yy+5),2,fill=a)
        rect((2,yy-2,8,yy+3),m);ln((3,yy-2,7,yy-2),q,1)
    row(84,127,n);row(84,85,b)
    if i in (0,2,1):
        for j in range(5):
            for x in range(-1,6):
                xx=x*16-j*4
                col= v if (x+j)%2==0 else n
                poly((xx,86+j*9,xx+15,86+j*9,xx+11,94+j*9,xx-4,94+j*9),col)
        if i==0:
            for x in range(-8,60,12):poly((x,89,x+5,89,x+12,95,x+7,95),y)
        if i==2:
            for x0 in range(10,76,12):ln((x0,86,x0-20,126),b,2)
    else:
        for x0 in range(0,76,13):
            poly((x0,86,x0+6,86,x0-11,127,x0-21,127),v)
        if i==7: poly((40,86,80,86,80,127,24,127),v)
        if i==4: snowflake(d,21,96,b)
        if i==5: bolt(d,25,84,y)
    ln((53,86,29,127),rope[1],2)
    ln((59,86,38,127),rope[1],1)
    d.ellipse((43,89,116,109),K)
    return im
def stage(i):
    im=Image.new('RGB',(160,144),K)
    left=half(i)
    im.paste(left,(0,16));im.paste(ImageOps.mirror(half(i,True)),(80,16))
    d=ImageDraw.Draw(im)
    co=ramps(i)
    # Bring the closest rope in front of the far side of the canvas.
    d.rectangle((0,112,159,119),K)
    d.line((0,113,159,113),fill=co[0][3])
    d.line((0,114,159,114),fill=co[0][2],width=2)
    d.line((0,116,159,116),fill=co[0][1])
    for x in (4,148):
        d.rectangle((x,112,x+6,117),K)
        d.rectangle((x+1,113,x+5,116),co[3][1])
        d.line((x+1,113,x+5,113),fill=co[3][2])
    for l in (0,128):
        d.rectangle((l,120,l+31,143),K)
        d.line((l,120,l+31,120),fill=co[1 if not l else 3][2])
    word(im,16,124,'RUSH',co[1][3])
    word(im,144,124,'ROUND',co[3][2])
    return im
