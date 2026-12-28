"""Hand-lettered title, arena, match posters and cards. Coordinates are LCD pixels."""
import random
from PIL import Image, ImageDraw

def rgb(s): return tuple(bytes.fromhex(s))
def palette(s): return [rgb(h) for h in s.split()]
K,N,V,B,G,T,C,W,R,P,F,Y = palette('100e28 231e50 4343a0 508bff 066690 17c5cf 79fff8 fff8de a11c47 ff3056 ff8735 ffda48')
STAGE=[[K,N,V,B],[K,G,T,C],[K,R,P,W],[K,F,Y,W]]

# Five-wide hand-drawn capitals
letters = {
'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f','D':'1e11111111111e',
'E':'1f10101e10101f','F':'1f10101e101010','G':'0f10101711110f','H':'1111111f111111',
'I':'1f04040404041f','J':'0702020212120c','K':'11121418141211','L':'1010101010101f',
'M':'111b1515111111','N':'11191915131311','O':'0e11111111110e','P':'1e11111e101010',
'Q':'0e11111115120d','R':'1e11111e141211','S':'0f10100e01011e','T':'1f040404040404',
'U':'1111111111110e','V':'111111110a0a04','W':'11111115151b11','X':'11110a040a1111',
'Y':'11110a04040404','Z':'1f01020408101f','0':'0e11131519110e','1':'040c040404040e',
'2':'1e01010e10101f','3':'1e01010e01011e','4':'0212121f020202','5':'1f101e0101011e',
'6':'0e10101e11110e','7':'1f010204080808','8':'0e11110e11110e','9':'0e11110f01010e',
'!':'04040404040004','?':'0e110102040004','.':'00000000000c0c',' ':'00000000000000',
'+':'0004041f040400','-':'0000001f000000','/':'01010204081010',':':'00040000000400',
'>':'00180c060c1800','<':'0003060c060300',"'":'04040800000000','*':'0004150e150400',
}
def word(im,x,y,msg,c=W,z=1,w=1,s=1,sl=0,center=True):
    d = ImageDraw.Draw(im)
    adv=(5*w+s)*z
    if center: x-=(adv*len(msg)-s*z)//2
    for i,ch in enumerate(msg):
        for row,v in enumerate(bytes.fromhex(letters[ch])):
            for bit in range(5):
                if v&(16>>bit):
                    xx=x+i*adv+bit*w*z+(6-row)*sl//6
                    d.rectangle([xx,y+row*z,xx+(w*z)-1+(min(1,sl) if z>1 else 0),y+(row+1)*z-1],fill=c)
def sparkle(d,x,y,c1,c2,r=4):
    d.line((x-r,y,x+r,y),fill=c1)
    d.line((x,y-r-1,x,y+r+1),fill=c1)
    d.rectangle((x-1,y-1,x+1,y+1),fill=c2)
    d.point((x,y),fill=W)
def star(d,x,y,r,c):
    d.polygon([(x,y-r),(x+r//3,y-r//4),(x+r,y-r//4),(x+r//2,y+r//5),(x+3*r//5,y+r),(x,y+r//2),(x-3*r//5,y+r),(x-r//2,y+r//5),(x-r,y-r//4),(x-r//3,y-r//4)],fill=c)

def rays(im,colors,cy=60):
    import math
    d=ImageDraw.Draw(im)
    for a in range(32):
        ang=a*math.pi/16
        pts=[(80,cy)]
        for v in (ang,ang+.088):
            pts.append((80+180*math.cos(v),cy+180*math.sin(v)))
        d.polygon(pts,fill=colors[a%len(colors)])

NAMES=['BRICK','ROXY','JET','LUNA','KODI','ONYX','SOL','TITAN']
MOVES=['PILE DRIVER','HEART BEAT','JET STREAM','MOON ARC','ICE BREAKER','BOLT STEP','SUN FLARE','KING CRUSH']
def rival(i,pose,damage=0):
    import men,women
    handlers=(men,women,men,women,men,women,women,men)
    return handlers[i].draw([0,0,2,2,3,1,3,1][i],pose,damage)

def ringside(i,pose,base,damage=0):
    from arenas import ramps
    from math import pi,sin,cos
    col=ramps(i)
    hot=col[3]
    flash=pose in ('burst','lift','drop')
    power=pose in ('charge','focus')
    img,pal=rival(i,'hurt' if flash else 'idle' if power else pose,damage)
    pic=base.crop((32,16,128,112)); d=ImageDraw.Draw(pic)
    if pose.startswith(('hit','extend')):
        for x,y in [(1,10),(26,1),(5,90),(81,1),(94,14),(91,91)]:
            d.polygon([(x,y),(x+2,y),(48,63)],fill=col[0][-1])
    if power or flash:
        pic.paste(K,(0,0,96,96))
        # Screen-space rays converge on Ace's uppercut.
        for a in range(0,32):
            def pt(j,r):
                angle=(a+j)*pi/16
                return 42+int(r*cos(angle)),54+int(r*sin(angle))
            d.polygon((pt(0,85),pt(.6,85),pt(.26,17 if flash else 40)),fill=(hot if flash else col[1])[a%2+1])
    pic.paste(img, (0,{'burst':-6,'lift':-11,'drop':-3}.get(pose,0)),img)
    if pose=='hurt':
        for x,y in ((24,25),(70,11),(18,14),(81,28)):
            star(d,x,y,5,K); star(d,x,y,4,hot[2])
        for x,y in [(38,54),(67,54)]:
            sparkle(d,x,y,hot[2],hot[3],4)
    if power:
        for x,j in [(2,10),(16,5),(73,2),(91,15),(64,23)]:
            sparkle(d,x,j,hot[2],hot[3],3 if pose=='charge' else 5)
        if pose=='focus':
            for x in (4,9,20,67,80,92):
                d.polygon((x,88,x+6,44-x%22,x+6,75),fill=hot[2])
    if flash:
        if pose!='drop':
            # Radial impact at the glove. Expand into a ring as the opponent lifts.
            for a in range(14):
                def impact(j,r):
                    angle=(a+j)*pi/7
                    return 41+int(r*cos(angle)),45+int(r*.75*sin(angle))
                inner=7 if pose=='burst' else 20
                d.polygon((impact(0,inner),impact(.32,34+a%3*6),impact(.72,inner)),fill=hot[2 if a%2 else 3])
            if pose=='burst':d.ellipse((27,35,56,57),hot[3])
        for x0,j in [(13,17),(73,21),(82,49),(21,9),(59,5),(6,45)]:
            x=x0+(-3 if x0<40 else 3) if pose=='lift' else x0
            star(d,x,j,7,K);star(d,x,j,6,hot[2]);d.point((x-1,j-2),fill=hot[3])
    return pic,pal+col

def logo(im,y):
    # Construct a connected, slanted, bevelled display face from chunky caps.
    mask=Image.new('1',im.size)
    d=ImageDraw.Draw(mask)
    for i,ch in enumerate('RING'):
        for row,v in enumerate(bytes.fromhex(letters[ch])):
            for bit in range(5):
                if v&(16>>bit):
                    x=22+i*30+bit*5+(6-row)
                    d.rectangle((x,y+3*row,x+5,y+3*row+3),1)
    for i,ch in enumerate('RIOT!'):
        for row,v in enumerate(bytes.fromhex(letters[ch])):
            for bit in range(5):
                if v&(16>>bit):
                    x=12+i*30+bit*5+(6-row)
                    d.rectangle((x,y+25+4*row,x+5,y+25+4*row+4),1)
    for n,shift,c in [(4,4,K),(3,3,R),(2,1,K),(1,0,K)]:
        for i in range(-n,n+1):
            for j in range(-n,n+1):
                im.paste(c,(i,j+shift,160+i,144+j+shift),mask)
    d=ImageDraw.Draw(im)
    for row in range(y,y+54):
        t=row-y
        c= W if t<11 else C if t<19 else T if t<22 else W if t<28 else Y if t<40 else F if t<49 else P
        for x in range(160):
            if mask.getpixel((x,row)):
                d.point((x,row),fill=W if not mask.getpixel((x,row-1)) else c)
    for x,yy in ((27,y+2),(126,y+24),(14,y+48)):
        sparkle(d,x,yy,C,W)
def title(saved=False):
    im=Image.new('RGB',(160,144),K); d=ImageDraw.Draw(im)
    rays(im,[R,N,V])
    for i,x,y in [(0,-8,1),(1,71,-5)]:
        img,_=rival(i,'idle')
        im.paste(img,(x,y),img)
    d.rectangle((0,91,159,143),K)
    for yy,c in [(92,R),(94,P),(98,R),(100,V),(103,N)]:
        d.line((0,yy,159,yy),fill=c,width=2)
    logo(im,44)
    for x in (13,147): star(d,x,112,4,Y)
    word(im,80,109,'START  CONTINUE' if saved else 'START   STORY',W,s=2)
    word(im,80,121,'B  EXHIBITION',Y,s=2)
    word(im,80,134,'SELECT  HOW TO BOX',C)
    return im,[STAGE[0],STAGE[1],[K,R,P,W],[K,F,Y,W]]+rival(0,'idle')[1][:2]+[rival(0,'idle')[1][0],rival(1,'idle')[1][2]]
def card(i,practice=False):
    from arenas import stage,ramps,VENUES
    im=stage(i)
    d=ImageDraw.Draw(im)
    col=ramps(i)
    img,pal=rival(i,'idle')
    # A ringside close-up. Most facial tiles now resolve at 4x4 source pixels.
    # Preserve square pixels and devote both ringside corners to the gloves.
    accent=col[3][2]
    cx=48
    top=(4,5,2,3,6,4,3,4)[i]
    portrait=img.crop((cx-40,top,cx+40,top+42)).resize((160,84),Image.Resampling.NEAREST)
    im.paste(portrait,(0,16),portrait)
    d.rectangle((0,0,159,15),K)
    for x in (0,140):
        for z in range(3):
            xx=x+z*6
            d.polygon((xx,11,xx+4,4,xx+7,4,xx+3,11),col[3][1+int(z==1)])
    word(im,80,4,'<  EXHIBITION  >' if practice else '*  BOUT '+str(i+1)+' / 8  *',col[3][3],s=2)
    d.line((0,15,159,15),fill=accent)
    d.rectangle((0,97,159,143),K)
    d.line((0,96,159,96),fill=accent)
    d.polygon((0,97,77,97,65,127,0,127),col[0][1])
    d.polygon((0,98,73,98,70,106,0,106),col[0][2])
    d.polygon((0,112,69,112,67,116,0,116),K)
    d.polygon((74,97,78,97,66,127,62,127),accent)
    for dx,dy,c in [(2,2,K),(-1,-1,K),(0,1,K),(0,0,col[3][3])]:
        word(im,33+dx,104+dy,NAMES[i],c,2,w=1,s=1,sl=2)
    word(im,118,101,VENUES[i],col[1][3])
    word(im,118,115,MOVES[i],accent)
    d.line((0,127,159,127),fill=col[0][2])
    word(im,80,133,'A FIGHT  UP REEL  B BACK' if practice else 'A  /  FIGHT',col[2][3],s=1 if practice else 2)
    return im,pal+col

def instructions(pause=False,story=False):
    im=Image.new('RGB',(160,144),K);d=ImageDraw.Draw(im)
    d.rectangle((0,0,159,23),K)
    for x in (8,151): star(d,x,11,4,Y)
    word(im,79,5,'TIME OUT' if pause else 'HOW TO BOX',W,2,sl=2)
    d.line((0,23,159,23),fill=Y)
    for i,(a,b) in enumerate([('A','QUICK JAB'),('B','HARD CROSS'),('< >','SLIP WITH ARROW'),('DOWN','GUARD'),('UP+A','RUSH PUNCH')]):
        y=30+13*i
        word(im,24,y,a,Y)
        word(im,50,y,b,W,center=False)
    d.rectangle((0,96,159,119),K)
    d.line((8,95,151,95),fill=G)
    word(im,80,99,'WIN TO SAVE' if story else 'SLIP TO CHARGE RUSH',C)
    word(im,80,109,'A LOSS ENDS YOUR RUN' if story else 'COUNTER WHEN OPEN',C)
    word(im,80,124,'START  RESUME' if pause else 'A  MATCH RULES',W,s=2)
    word(im,80,135,'SELECT  QUIT BOUT' if story else 'SELECT  EXIT' if pause else 'B  BACK',Y)
    return im,STAGE+[[K,N,W,Y],[K,V,B,W],[K,V,Y,W],[K,N,V,Y]]
def result(n,practice=False):
    im=Image.new('RGB',(160,144),K);d=ImageDraw.Draw(im)
    rays(im,[N,V,N],54)
    if n==2:
        # Trophy and confetti
        rng=random.Random(25)
        for j in range(50):
            x=rng.randrange(160);y=rng.randrange(82)
            d.line((x,y,x+rng.choice((1,-1)),y+2),fill=rng.choice((Y,P,C)),width=2)
        for x in [39,92]:
            d.ellipse((x,16,x+29,46),outline=K,width=8)
            d.ellipse((x,16,x+29,46),outline=F,width=4)
        d.polygon((55,13,104,13,100,41,91,51,84,54,84,62,96,67,96,71,63,71,63,67,75,62,75,54,67,50,59,41),fill=F,outline=K)
        d.polygon((60,15,94,15,92,40,81,51,75,50,64,40),fill=Y)
        d.line((63,19,66,37),fill=W,width=3)
        d.rectangle((52,10,107,16),K);d.rectangle((54,11,105,14),Y)
        d.rectangle((60,70,99,76),K);d.rectangle((62,71,97,73),F)
        star(d,80,31,10,K)
        sparkle(d,101,12,Y,W,6)
    else:
        for x in (9,150):
            star(d,x,40,7,K)
            star(d,x,40,5,Y)
        text='KO!' if n else 'OUT'
        for y,c in ((25,K),(23,R),(20,K),(18,K)):
            for dx in range(-2,3):
                word(im,78+dx,y,text,c,6,sl=6)
        # An oversized hand-lettered knockout banner.
        word(im,78,19,text,Y if n else P,6,sl=6)
        sparkle(d,32,19,Y,W)
        sparkle(d,124,59,Y,W)
    d.rectangle((0,81,159,143),K)
    d.line((0,80,159,80),fill=Y)
    word(im,79,88,['DOWN!','YOU WIN','CHAMPION'][n],W,2,sl=2)
    word(im,80,108,'A REPLAY  B PICK' if practice else ['A  REMATCH','A  NEXT BOUT','EIGHT STRAIGHT'][n],C,s=2)
    word(im,80,127,'SELECT  TITLE' if n!=2 else 'START  TITLE',Y)
    return im,STAGE+[[K,N,W,Y],[K,V,B,W],[K,V,Y,W],[K,N,V,Y]]


def rules_page():
    im=Image.new('RGB',(160,144),K);d=ImageDraw.Draw(im)
    word(im,78,4,'RING RULES',Y,2,sl=2)
    d.line((8,23,151,23),fill=F)
    for y,t,c in [(29,'3 ROUNDS   60 SEC EACH',W),(41,'3 DOWNS IN A ROUND',C),
                  (52,'MEANS A TKO',C),(67,'ON THE CANVAS?',Y),(79,'MASH A AND B',W),
                  (90,'GET UP BEFORE TEN',W),(102,'STORY SAVES AFTER WINS',C),
                  (111,'A LOSS ENDS YOUR RUN',C),
                  (121,'START  STORY',Y),(133,'B  BACK',C)]:
        word(im,80,y,t,c,s=1 if len(t)>18 else 2)
    return im,STAGE+[[K,N,W,Y],[K,V,B,W],[K,V,Y,W],[K,N,V,Y]]

def verdict(idx,won):
    im=Image.new('RGB',(160,144),K);d=ImageDraw.Draw(im)
    rays(im,[N,V,N] if won else [N,R,N],43)
    name=('KO','TKO','POINTS','DRAW')[idx]
    z=(8,7,4,5)[idx]
    y=(85-7*z)//2
    for dx,dy,c in [(1,6,K),(0,4,F if won else R),(-1,-1,K),(0,0,Y if won else W)]:
        word(im,77+dx,y+dy,name,c,z,sl=5)
    for x,y in [(14,17),(144,68),(124,7),(25,73)]:sparkle(d,x,y,Y,W,3)
    d.rectangle((0,84,159,143),K)
    d.line((0,84,159,84),fill=Y)
    word(im,79,89,'EVEN' if idx==3 else 'YOU WIN' if won else 'YOU LOSE',W,2,sl=2)
    word(im,80,110,'A  CONTINUE' if won else 'A  REMATCH',C,s=2)
    word(im,80,128,'B  BACK',Y,s=2)
    return im,STAGE+[[K,N,W,Y],[K,V,B,W],[K,V,Y,W],[K,N,V,Y]]
