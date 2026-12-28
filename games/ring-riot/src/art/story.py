"""The Harbor Gym serial. Eleven 160 by 144 color Game Boy comic panels."""
from PIL import Image, ImageDraw, ImageOps
from posters import K,W,Y,N,V,B,P,R,word,rival,star,sparkle,palette
from arenas import half, ramps, crown, palm, snowflake
from random import Random

# Dialogue stays within 24 columns, in the same lettering as the match clock.
PAGES=(
 ('HARBOR GYM',('COACH JO, THE OLD CHAMP,','TOOK ACE IN AND TAUGHT','HIM TO BOX FOR FREE.','THE STORM TOOK THE ROOF.')),
 ('01  BRICK',('ACE PROMISES JO A ROOF.','BRICK GRINS. "WANT THE','CROWN CIRCUIT PURSE?','WIN EIGHT FIGHTS!"')),
 ('02  ROXY',('ROXY GRABS THE MIC.','"WHEN I SAY HARBOR, YOU','SAY GYM!" THE CROWD','SHAKES THE RAFTERS.')),
 ('03  JET',('JET FLIES IN A LETTER.','"DEAR ACE, CAN I STILL','SIGN UP? I SAVED A SPOT','BY THE DOOR.  - KIT"')),
 ('04  LUNA',('LUNA LIFTS THE CRACKED','GYM BELL AND TAPS IT.','"HEAR THAT? STILL RINGS,','EVEN WITH A SCAR."')),
 ('05  KODI',('ACE SHIVERS IN THE COLD.','KODI GRINS. "WATCH ME.','SLOW BREATH IN.','QUICK JAB OUT!"')),
 ('06  ONYX',('ONYX CUTS TO COACH JO.','HE GRINS. "HANDS UP,',"ACE! THAT ROOF WON'T",'PAY FOR ITSELF!"')),
 ('07  SOL',('SOL POINTS TO THE PIER.','"SEE ALL THOSE LIGHTS?','YOUR WHOLE BLOCK CAME','TO WALK YOU HOME."')),
 ('08  TITAN',('TITAN TAPS HIS BELT.','"BEAT ME AND YOU CAN','CHARGE A FORTUNE, KID.','WHAT\'S YOUR PRICE?"')),
 ('THE PURSE',('TITAN FALLS. ACE BRINGS','THE PRIZE MONEY HOME.','JO BUYS THE LUMBER. ALL','EIGHT RIVALS PITCH IN.')),
 ('OPEN AGAIN',('KIT HAS NO MONEY.','ACE OFFERS HIS GLOVES.','"FIRST LESSON\'S FREE.','SO\'S THE NEXT."')),
)
BLUE,AQUA,SHADOW,SKIN,LIGHT,COPPER=palette('2752c2 05e7e8 b83452 ff9c55 ffe397 b24329')
INKS=[[K,BLUE,AQUA,W],[K,SHADOW,SKIN,LIGHT],[K,COPPER,Y,W]]
DAY=palette('100e28 165787 27b0cb 9df4ff')
DUSK=palette('100e28 583681 e65264 ffc36a')
RAIN=palette('100e28 252651 505eb1 81ceef')
EXTRA=[[K,R,P,W],[K,N,V,B],[K,SKIN,LIGHT,W],[K,BLUE,DAY[2],AQUA]]

def _text(im,x,y,msg,ink):
    for ch in msg:
        if ch=='"':
            d=ImageDraw.Draw(im)
            for z in (0,3):
                d.line((x+z+1,y,x+z+1,y+1,x+z,y+2),ink)
                d.point((x+z,y),ink)
        elif ch==',':
            d=ImageDraw.Draw(im)
            d.line((x+1,y+7,x+2,y+6,x+2,y+5,x+1,y+5),ink)
        else:
            word(im,x,y,ch,ink,center=False)
        x+=6

def _type(im,index):
    title,lines=PAGES[index]
    d=ImageDraw.Draw(im)
    right=index in (2,4,6,8,10)
    # The angled top tab leaves the opposite corner clear for the portrait.
    w=11+6*len(title)
    x=160-w if right else 0
    flip=-1 if right else 1
    edge=x if right else x+w
    r=159 if right else 0
    d.polygon((r,0,edge+flip*4,0,edge-flip*2,16,r,16),K)
    d.polygon((r,0,edge+flip*2,0,edge-flip*4,13,r,13),Y)
    word(im,x+(7 if right else 3),3,title,K,sl=1,center=False)
    # Screen-printed parchment with a torn top edge.
    d.rectangle((0,80,159,143),K)
    d.rectangle((0,81,159,126),W)
    d.line((0,79,159,79),K)
    d.line((0,127,159,127),Y)
    for y in range(82,126,4):
        for x in (1,157):
            d.point((x,y),Y)
            d.point((x+1,y+2),Y)
    for i,line in enumerate(lines):
        assert len(line)<=24,(index,line,len(line))
        _text(im,8,84+10*i,line,K)
    for x,width,label,c in ((8,12,'A',AQUA),(72,36,'START',Y)):
        d.polygon((x+1,130,x+width+1,130,x+width-1,141,x-1,141),c)
        word(im,x+width//2,132,label,K)
        word(im,x+width+5,132,'NEXT' if x==8 else 'SKIP',W,s=2,center=False)
    d.polygon((146,132,151,135,146,139),Y)
    d.polygon((151,132,156,135,151,139),Y)

def _brush(im,x=0,y=0):
    d=ImageDraw.Draw(im)
    def pts(a):return [(x+u,y+v) for u,v in zip(a[::2],a[1::2])]
    def p(c,*a):d.polygon(pts(a),fill=c)
    def l(c,*a):d.line(pts(a),fill=c)
    def box(c,u,v,w,h):d.rectangle((x+u,y+v,x+u+w-1,y+v+h-1),fill=c)
    def oval(c,u,v,w,h):d.ellipse((x+u,y+v,x+u+w-1,y+v+h-1),fill=c)
    return p,l,box,oval

def _ace(im,x,y,happy=False):
    """Three-quarter close up. The ribbon trails to camera left."""
    p,l,b,e=_brush(im,x,y)
    # Shoulders, collarbone and the slight twist of the neck.
    p(K,-6,79,-2,66,5,61,19,56,22,45,37,42,42,55,58,62,67,81)
    p(SHADOW,-4,79,1,66,7,62,20,57,24,44,36,44,41,56,56,63,62,81)
    p(SKIN,-2,79,1,68,7,64,19,61,27,66,34,64,36,58,44,58,54,63,58,80)
    p(LIGHT,1,72,4,66,10,63,18,63,12,65,14,66,9,66)
    p(LIGHT,22,68,30,70,34,68,38,70,35,80,26,77)
    l(K,10,75,14,71,19,70,27,70)
    p(SHADOW,23,53,33,62,32,67,27,62)
    p(K,37,61,42,64,48,64,43,66,39,65)
    # Hard-edged spikes, sideburns and back rim.
    p(K,12,38,5,42,7,34,0,35,7,27,0,21,7,21,1,10,13,15,8,4,
      22,10,22,0,32,8,41,1,40,9,55,4,50,13,62,10,55,21,59,20,
      53,28,50,34,19,44,14,48)
    p(BLUE,8,15,22,20,18,12,27,16,26,7,32,13,38,7,35,16,49,9,45,16,
      57,13,46,22,48,17,37,20,42,15,31,19,32,15,25,21,23,18,18,23)
    l(AQUA,10,15,16,17,18,19)
    l(AQUA,27,9,31,13)
    l(AQUA,39,13,45,10)
    p(BLUE,5,25,13,26,10,29,15,27,11,33,4,33,9,29)
    # Jaw, nose and cheek planes.
    p(K,16,24,49,21,53,31,51,38,56,43,52,45,51,52,44,59,35,59,23,53,18,48,13,49,9,43,11,36,15,36)
    p(SHADOW,17,26,48,24,51,31,49,39,54,42,50,44,49,51,44,57,36,57,25,51,20,45,16,47,11,43,12,38,17,39)
    p(SKIN,22,26,47,24,50,32,48,38,52,42,48,44,49,50,44,56,38,56,26,49,23,45)
    p(LIGHT,25,27,47,25,47,32,42,35,45,39,51,42,45,43,43,45,47,46,
      48,51,43,55,38,54,35,51,36,47,32,43,28,42,38,42,40,38,28,37)
    p(K,12,31,20,28,25,30,23,32,22,41,19,44,17,37,13,38)
    l(K,13,40,14,39,17,41,16,44)
    l(SKIN,20,43,18,46)
    l(SHADOW,29,45,32,47,30,47)
    # Eyes look into the opposing panel.
    p(K,24,32,29,31,40,35,40,37,36,36,30,34)
    p(K,42,35,49,30,50,33,45,36,43,36)
    p(K,26,35,32,35,39,37,39,40,30,40)
    p(W,28,36,32,36,38,38,38,39,31,39)
    b(K,34,37,3,3)
    b(W,35,37,1,1)
    p(K,44,37,50,34,49,39,45,40)
    b(W,45,37,4,2)
    b(K,47,36,2,3)
    l(SHADOW,38,41,34,42)
    l(K,43,39,45,42,48,43,46,44)
    if happy:
        p(K,32,45,38,47,48,46,45,51,40,52,36,50)
        p(W,35,47,42,48,46,47,44,49,38,49)
        l(SHADOW,40,51,43,51)
    else:
        l(K,36,49,40,47,47,47)
        l(SHADOW,41,50,45,50)
    # Folded headband and tails.
    p(K,13,23,43,22,51,20,52,29,40,31,14,33,11,28)
    p(BLUE,13,24,43,23,50,21,50,28,40,30,15,31,13,28)
    p(AQUA,14,24,42,23,50,22,50,26,39,28,15,28)
    l(W,23,25,40,24,45,23)
    p(K,22,22,28,20,27,28)
    p(K,10,26,3,27,-8,22,-19,24,-11,30,2,32,11,31)
    p(AQUA,10,28,2,28,-8,24,-15,25,-11,28,0,30,9,30)
    p(K,9,30,0,34,-9,33,-15,40,-5,38,-2,40,12,34)
    p(AQUA,9,32,0,35,-8,34,-11,38,-5,36,-2,38,10,33)
    e(K,7,24,11,10)
    e(BLUE,8,25,9,8)
    l(AQUA,9,30,11,26,14,26)
    b(W,10,28,2,2)

def _jo(im,x,y,worried=False):
    """The old champ at the gym and on the arena's live feed."""
    p,l,b,e=_brush(im,x,y)
    steel=RAIN[3]
    # The cobalt warmup jacket has a standing collar and two sleeve stripes.
    p(K,-5,70,-2,54,4,49,11,46,11,40,21,36,39,36,46,42,47,46,57,51,64,70)
    p(BLUE,-3,68,0,55,7,50,16,47,42,46,55,53,61,69)
    p(K,9,61,14,54,19,52,29,58,37,57,46,50,50,58,47,65,41,66,32,63,18,67)
    p(BLUE,11,61,17,54,31,59,35,63,26,61,19,64)
    p(BLUE,37,61,46,52,47,58,44,56)
    p(AQUA,-3,61,3,53,12,49,16,51,5,56,0,64)
    l(W,0,56,5,52,12,50)
    l(AQUA,1,65,6,57,16,53)
    p(AQUA,47,48,56,52,60,59,54,54,50,53)
    l(W,49,50,55,53)
    p(K,11,41,21,38,38,37,45,40,48,48,36,59,29,59,14,51)
    p(SHADOW,18,38,41,38,42,45,34,53,25,51,18,46)
    p(SKIN,20,42,35,48,41,45,36,51,32,53,26,49)
    p(AQUA,12,42,16,42,22,50,31,56,19,51,15,47)
    p(BLUE,14,44,21,51,16,49)
    p(AQUA,45,43,47,47,37,56,42,48)
    l(W,15,47,19,50,24,52)
    # Old brass whistle on a cord.
    l(K,19,49,30,59,42,49)
    l(W,21,52,30,59,38,53)
    p(K,27,57,35,57,39,54,41,57,36,63,28,64,25,62)
    p(Y,28,58,34,58,39,56,36,61,29,62)
    e(Y,26,58,7,6)
    e(K,28,59,3,3)
    b(W,27,58,3,1)
    # A receding hairline with bright combed-back silver at each temple.
    p(K,7,26,5,18,2,16,6,14,2,9,9,10,7,6,14,6,19,3,26,1,37,2,45,6,
      49,12,48,20,45,25,40,26,17,31)
    p(BLUE,9,24,8,17,5,16,9,15,5,11,12,12,10,8,16,8,20,5,29,3,39,5,
      44,7,47,13,46,19,43,24,39,22,17,27)
    p(steel,8,15,12,15,7,11,15,13,11,7,18,8,23,4,33,3,39,5,43,9,46,11,
      46,18,42,20,35,14,20,15,14,22,11,17)
    p(W,8,12,16,14,13,9,19,11,17,8,23,5,29,4,25,7,33,4,37,6,
      31,8,24,8,17,16,14,18,13,16)
    p(W,39,6,44,9,47,13,45,16,43,11)
    l(BLUE,10,16,13,18,16,18)
    # Broad jaw and heavy neck. Jo is looking across the gym at Ace.
    p(K,14,21,19,16,21,9,28,5,37,5,42,8,46,15,46,22,48,27,46,33,46,39,
      43,44,36,47,24,46,17,40,13,33,9,33,5,27,7,22,11,21)
    p(SHADOW,15,22,20,17,22,10,28,6,36,6,41,9,44,15,44,22,46,27,
      44,34,44,39,42,42,35,45,25,44,18,38,14,31,10,31,7,27,8,23,12,23)
    p(SKIN,18,24,22,16,23,11,28,7,35,7,40,9,43,15,43,23,45,28,43,34,
      43,40,39,42,32,44,26,42,22,38,19,33)
    p(LIGHT,24,14,27,9,32,8,38,9,41,12,41,16,35,16,32,18,26,16)
    p(LIGHT,37,22,42,21,44,27,42,31,38,30,33,28)
    p(LIGHT,23,26,29,25,26,28,22,28)
    p(LIGHT,28,39,34,40,41,38,41,40,37,42,30,42)
    # Forehead creases, ear, swept sideburn and crow's feet.
    l(SHADOW,26,13,30,12,35,12,38,13)
    l(SKIN,28,15,35,15)
    l(K,9,26,10,24,14,26,12,28,13,30)
    l(LIGHT,7,25,8,23,11,23)
    p(K,9,18,15,18,20,14,22,13,20,20,17,23,17,30,14,28,13,23)
    p(steel,11,19,16,19,20,16,16,23,16,27,14,22)
    p(W,12,19,16,19,19,17,15,21)
    l(SHADOW,19,26,21,28,24,29)
    l(K,17,32,20,35,22,36)
    p(SHADOW,23,39,27,41,34,44,28,44)
    if worried:
        p(K,17,20,24,18,29,15,32,17,31,20,24,21,19,22)
        p(W,18,20,23,19,29,16,30,18,24,20)
        p(K,35,16,38,15,42,17,46,18,45,21,40,20,36,20)
        p(W,36,17,38,16,44,19,40,19)
    else:
        p(K,16,16,23,15,29,17,32,20,30,22,23,20,19,20)
        p(W,18,16,24,16,29,18,30,20,23,18,20,18)
        p(K,34,20,39,16,45,15,46,18,41,19,38,21,35,22)
        p(W,36,20,40,17,45,16,43,18,39,19)
    # A narrow, pale break cuts through Jo's near eyebrow.
    l(SHADOW,26,14,21,23)
    l(LIGHT,27,14,24,20)
    p(K,20,22,25,20,31,21,29,25,24,26,21,24)
    p(W,22,22,26,21,29,22,28,24,24,24)
    b(K,26 if worried else 24,21,3,4)
    b(W,27 if worried else 25,22,1,1)
    p(K,35,22,40,20,44,20,43,24,39,26,36,25)
    p(W,37,22,42,21,42,23,40,24,37,24)
    b(K,40 if worried else 37,21,2,4)
    l(SHADOW,22,27,27,27,29,26)
    l(SHADOW,39,27,43,26)
    # The smile goes under the whiskers, above the cleft in his chin.
    if worried:
        p(K,26,36,30,33,39,33,42,36,37,35,31,35)
        l(SHADOW,30,37,37,37)
    else:
        p(K,23,32,32,32,43,32,40,37,36,40,31,40,26,37)
        p(W,27,34,40,34,37,36,30,36)
        p(SHADOW,31,39,34,37,38,38,36,39)
    l(SHADOW,32,41,34,42,36,41)
    p(K,34,27,27,27,23,29,20,32,17,31,19,35,24,36,22,39,28,36,33,32,
      35,32,40,35,45,36,49,33,46,32,42,28,38,27)
    p(steel,34,29,27,28,23,30,21,33,19,32,22,34,26,34,24,37,31,33,34,31,
      41,34,45,34,47,33,44,32,42,29)
    p(W,33,29,27,28,24,30,23,32,21,33,26,33,30,30,27,34,34,31,38,32,
      42,33,40,30,44,33,46,33,41,29)
    p(K,30,28,33,23,35,22,37,25,40,27,38,30,33,30)
    p(SKIN,32,28,34,23,35,23,36,26,38,27,37,29,34,29)
    p(LIGHT,33,27,34,24,37,27)

def _kit(im,x,y):
    p,l,b,e=_brush(im,x,y)
    p(K,8,46,15,36,42,33,50,41,53,58,5,58)
    p(SHADOW,10,46,17,38,40,35,48,41,51,58,7,58)
    p(Y,9,47,18,41,36,42,47,39,42,45,32,49,24,48)
    e(K,6,7,41,37)
    e(SHADOW,7,8,38,34)
    p(SKIN,10,24,27,14,41,20,43,27,40,37,32,42,21,41,13,35)
    p(LIGHT,12,23,23,18,37,21,39,30,33,38,21,40,14,36,10,32)
    p(K,34,20,45,16,49,26,45,26,47,34,43,38,41,30,39,35)
    for a in (12,26):
        e(K,a,23,9,10)
        e(W,a+1,24,7,8)
        e(K,a+1,24,5,7)
        b(W,a+2,25,2,2)
        l(SKIN,a,34,a+3,34)
    l(SHADOW,22,31,20,33,22,33)
    p(K,16,35,22,36,30,34,27,38,21,39)
    l(W,22,37,27,36)
    p(K,3,19,8,7,16,3,30,1,40,5,47,13,48,21,41,24,28,21,9,22)
    p(COPPER,5,18,10,8,17,4,30,3,39,6,46,14,46,20,40,22,30,19)
    p(Y,8,14,12,8,19,5,29,4,35,6,20,7,16,10,26,11,18,13)
    p(K,4,15,21,12,33,14,43,19,41,24,28,21,13,22,-6,20)
    p(Y,5,16,21,14,32,16,39,21,28,19,-2,19)
    star(ImageDraw.Draw(im),x+27,y+9,5,W)

def _mitt(im,x,y):
    p,l,b,e=_brush(im,x,y)
    p(K,1,23,0,13,2,5,9,1,18,0,24,4,27,11,29,12,31,19,27,26,
      22,29,20,36,16,39,3,37,2,32,4,27)
    p(BLUE,3,23,2,12,4,6,10,3,17,2,23,5,25,11,28,14,29,19,25,25,
      18,27,17,34,14,37,4,35,6,27)
    p(AQUA,3,16,4,8,9,4,16,3,21,5,24,10,19,11,16,15,16,20,
      10,22,6,21)
    p(W,5,15,6,8,11,5,16,5,10,8,8,14)
    b(W,19,7,2,2)
    p(K,25,11,21,11,17,16,17,23,21,25,18,21,19,17)
    p(AQUA,20,18,24,13,28,15,28,19,24,22,21,21)
    l(W,21,17,24,14,26,15)
    l(K,5,25,13,27,19,26)
    l(AQUA,5,29,13,31,18,30)
    l(W,5,33,14,35,17,33)

def _harbor(im,night=False):
    d=ImageDraw.Draw(im)
    k,n,v,c=RAIN if night else DAY
    d.rectangle((0,0,159,79),n if night else v)
    d.rectangle((0,18,159,49),v if night else c)
    if night:
        d.polygon((124,0,111,16,117,17,100,36,126,14,119,13,132,0),W)
        d.polygon((80,0,68,9,75,11,55,21,82,9,76,7,87,0),c)
    else:
        d.ellipse((111,5,148,42),Y)
        for x,y in ((2,8),(53,16),(87,7),(145,18)):
            d.ellipse((x,y,x+16,y+10),W)
            d.ellipse((x+8,y+1,x+29,y+12),W)
            d.rectangle((x-4,y+8,x+34,y+12),W)
        for x,y in ((74,5),(142,24),(81,22)):
            d.line((x-4,y-2,x,y,x+4,y-2),K)
    for x in [4,16,24,43,85,110,127,136,149]:
        y=29-(x%5)*3
        d.rectangle((x,y,x+10,44),n)
        d.line((x+3,y,x+3,y-5),n)
        for u in (x+2,x+6):
            for z in range(y+3,39,5):d.rectangle((u,z,u+1,z+1),v)
    # Harbor beacons, sails and a distant breakwater.
    d.rectangle((0,40,159,73),n)
    rng=Random(2)
    for _ in range(44):
        x,y=rng.randrange(160),rng.randrange(41,73)
        d.line((x,y,x+rng.randrange(3,15),y),rng.choice((v,c)))
    for x in (5,118,144):
        d.polygon((x,45,x+14,45,x+10,49,x+4,49),k)
        d.polygon((x+5,43,x+5,29,x+12,43),c)
        d.line((x+4,28,x+4,46),k)
    d.rectangle((0,70,159,79),k)
    for x in range(0,160,14):
        d.line((x,70,x+8,79),n)
        d.rectangle((x,60,x+3,73),k)
        d.line((x,60,x+3,60),v)

def _gym(im,x,y,broken=False):
    p,l,b,e=_brush(im,x,y)
    b(K,0,13,85,46)
    b(COPPER if not broken else RAIN[1],3,16,79,40)
    for j in range(17,56,7):
        l(K,3,j,81,j)
        for z in range(9 if j%2 else 3,79,14):
            l(K,z,j,z,j+6)
    p(K,-4,16,8,3,75,3,88,16)
    if broken:
        p(RAIN[2],0,14,10,5,26,5,49,14)
        p(K,18,5,13,-2,38,2,57,8,69,-3,78,8,72,12,41,8)
        p(RAIN[2],17,0,42,5,59,11,34,5)
        p(RAIN[1],41,10,47,2,54,4,63,0,60,11,73,5,75,11)
        l(RAIN[3],63,0,60,11,72,5)
        l(RAIN[3],18,0,40,4,46,7)
        l(RAIN[3],9,4,2,11)
        l(RAIN[3],37,3,28,-4,24,-4)
        p(K,56,8,62,-10,68,-9,65,-3)
        l(RAIN[3],56,8,63,-9,68,-9)
        l(RAIN[2],59,5,65,-7)
    else:
        p(SHADOW,0,14,9,5,74,5,83,14)
        p(Y,2,13,10,5,70,5,74,8,11,8)
        for z in range(9,73,8):l(K,z,9,z-3,14)
    b(K,-2,14,88,5)
    b(RAIN[2] if broken else Y,-2,14,87,2)
    for z in (7,57):
        b(K,z,34,21,19)
        b(BLUE,z+2,36,17,14)
        for a in (z+2,z+11):
            p(AQUA,a,39,a+3,36,a+6,36,a,43)
        b(K,z+9,36,2,15)
        b(K,z+2,42,17,1)
    b(K,32,31,21,28)
    b(Y if not broken else RAIN[1],34,33,17,24)
    b(K,41,34,2,23)
    if broken:
        for z in (7,32,57):
            p(K,z,35,z+3,33,z+23,48,z+20,51)
            p(COPPER,z+2,35,z+3,34,z+21,48,z+20,49)
        l(K,21,37,16,41,20,44,16,48)
    b(K,6,16,73,15)
    b(W,7,17,71,12)
    word(im,x+42,y+20,'HARBOR GYM',K,sl=1)

def _home(index):
    im=Image.new('RGB',(160,80),K)
    d=ImageDraw.Draw(im)
    night=index==0
    _harbor(im,night)
    if night:
        _gym(im,36,15,True)
        for x in (18,27,31,94,118):
            d.polygon((x,76,x+25,68,x+27,71,x+1,79),K)
            d.line((x+2,76,x+25,69),RAIN[2])
        rng=Random(36)
        for _ in range(120):
            x,y=rng.randrange(165),rng.randrange(80)
            if 44<x<128 and 25<y<49:continue
            d.line((x,y,x-3,y+5),RAIN[3])
        _jo(im,-7,15,True)
        # Ace and Jo face one another across the ruin.
        ace=Image.new('RGBA',(70,80))
        _ace(ace,4,5)
        ace=ImageOps.mirror(ace)
        im.paste(ace,(107,2),ace)
    elif index==9:
        _gym(im,71,8)
        _ace(im,6,8,True)
        _prize(im,54,39)
    else:
        _gym(im,47,9)
        _ace(im,-1,11,True)
        _kit(im,108,29)
        _mitt(im,63,46)
        _mitt(im,89,49)
        for x,y in ((58,42),(94,51),(104,44)):
            sparkle(d,x,y,Y,W,3)
    if night:
        return im,INKS+[RAIN,[K,SHADOW,SKIN,W],[K,BLUE,RAIN[3],W]]+EXTRA[2:]
    return im,INKS+[DAY]+EXTRA

def _prize(im,x,y):
    p,l,b,e=_brush(im,x,y)
    p(K,2,0,12,3,21,0,27,3,37,1,29,11,41,25,42,43,0,43,-4,32,0,24,9,11)
    p(COPPER,6,3,15,5,21,2,27,5,33,4,27,11,38,26,40,43,2,43,-2,33,3,24,13,12)
    p(Y,6,3,15,6,19,4,15,10,23,4,23,10,20,13,28,17,34,28,29,36,11,39,2,35,
      3,26,12,16,17,14)
    l(W,3,32,5,25,12,18)
    b(K,8,10,23,5)
    b(AQUA,9,11,21,2)
    e(K,10,16,21,21)
    crown(ImageDraw.Draw(im),x+20,y+26,Y)
    sparkle(ImageDraw.Draw(im),x+32,y+17,W,Y,3)

def _microphone(im):
    p,l,b,e=_brush(im,96,19)
    b(K,21,42,10,27)
    b(AQUA,24,43,3,26)
    b(W,24,43,1,26)
    e(K,4,6,44,44)
    e(BLUE,6,8,40,40)
    e(K,9,3,34,42)
    e(AQUA,11,5,30,38)
    b(K,9,16,34,15)
    b(W,11,16,30,15)
    for j in range(16,33,4):b(K,12,j,28,2)
    b(AQUA,24,14,4,20)
    b(W,24,14,2,19)
    for i in range(15,38,5):
        b(K,i,11-3*(19<i<35),2,5)
        b(BLUE,i,34,2,4)
    for x in (1,42):
        e(K,x,23,9,12)
        e(Y,x+2,25,5,8)
    e(K,20,42,12,11)
    e(Y,22,44,8,7)
    for x,y in ((-7,16),(43,-3),(50,33)):
        e(Y,x,y+7,7,5)
        b(Y,x+5,y,2,9)
        p(Y,x+7,y,x+11,y+3,x+11,y+6,x+7,y+4)
    sparkle(ImageDraw.Draw(im),106,32,AQUA,W,3)

def _letter(im):
    p,l,b,e=_brush(im,8,26)
    p(K,0,17,25,-2,56,9,63,42,7,53)
    p(Y,2,18,25,0,54,10,61,40,9,51)
    b(K,5,2,47,37)
    b(W,6,3,45,35)
    for j in range(9,29,5):b(BLUE,10,j,17+(j%4)*3,1)
    b(K,35,5,14,14)
    b(AQUA,36,6,12,12)
    star(ImageDraw.Draw(im),50,37,5,K)
    p(K,0,16,34,25,56,9,63,42,7,53)
    p(Y,2,19,34,27,54,13,60,40,8,50)
    p(COPPER,4,22,32,32,48,19,55,14,55,20,57,37,40,29,33,35)
    p(W,8,48,24,30,36,34,41,27,59,40)
    l(K,8,47,24,29,35,33,42,26,59,40)
    word(im,40,63,'KIT',K,sl=1)
    for x,y in ((-5,15),(12,17),(34,13)):
        b(W,x,y,9,1)

def _bell(im):
    p,l,b,e=_brush(im,99,23)
    e(K,14,-2,22,21)
    e(Y,17,0,16,16)
    e(K,21,3,8,10)
    e(K,17,40,16,14)
    e(Y,19,42,12,10)
    e(COPPER,22,45,9,7)
    p(K,-3,42,-2,37,5,31,8,17,12,12,19,9,31,9,38,12,42,19,45,31,53,38,53,44,-3,44)
    p(COPPER,-1,40,7,31,10,18,13,14,21,11,30,11,37,14,40,21,43,32,51,39,51,42,-1,42)
    p(Y,10,31,12,19,18,14,26,13,32,15,35,21,38,32,42,36,3,36)
    p(W,13,29,14,20,20,15,24,15,18,19,17,27)
    l(W,2,39,45,39)
    l(K,8,33,32,33)
    p(K,35,17,30,25,35,24,32,29,40,32,36,37,39,43,34,43,32,37,36,33,28,30,31,26,26,27)
    l(W,29,30,34,33,31,37)
    for x in (2,46):
        l(W,x,12,x-1,5)
        l(Y,x+1,13,x+6,7)
    sparkle(ImageDraw.Draw(im),110,36,Y,W,4)

def _broadcast(im):
    p,l,b,e=_brush(im,94,18)
    b(K,-2,-3,66,61)
    b(AQUA,0,-1,64,57)
    b(K,1,0,62,55)
    b(BLUE,3,2,58,51)
    screen=Image.new('RGB',(58,51),BLUE)
    _jo(screen,0,0)
    im.paste(screen,(97,20))
    for z in range(2,52,4):b(K,3,z,3,1)
    b(K,5,44,27,9)
    word(im,113,63,'LIVE',Y)
    e(Y,49,45,5,5)

def _pier(im):
    p,l,b,e=_brush(im)
    d=ImageDraw.Draw(im)
    b(DUSK[1],0,28,80,19)
    b(AQUA,0,43,80,35)
    b(BLUE,0,46,80,32)
    e(Y,38,15,27,27)
    for y in (27,30,35):b(DUSK[2],37,y,30,1)
    b(DUSK[2],0,13,80,3)
    b(DUSK[1],0,32,80,15)
    palm(d,15,22,K)
    palm(d,76,34,K)
    for x,y in ((28,22),(35,16),(68,17)):l(K,x-3,y-2,x,y,x+3,y-2)
    for i in range(16):
        x=(i*19)%72
        y=47+(i*7)%33
        b(AQUA,x,y,8+(x%3),1)
    p(K,0,48,80,42,80,47,0,55)
    for x in (4,19,34,49,64):
        b(K,x,48-x//12,3,24-x//5)
        y=56-x//9
        b(Y,x+6,y,4,1)
        b(Y,x+4,y+4,9,1)
    for i in range(12):
        x=i*6+3
        y=48-x//12
        h=6+i%4
        e(K,x,y-h,5,5)
        b(K,x+1,y-h+4,4,h-2)
        l(K,x+3,y-h+6,x+7,y-h)
        e(K,x+4,y-h-4,7,7)
        e(Y,x+5,y-h-3,5,5)
        b(W,x+6,y-h-2,2,2)
    for x in (12,34,52):sparkle(d,x,32,Y,W,3)

def _belt(im):
    p,l,b,e=_brush(im,94,21)
    p(K,-5,17,68,10,69,35,-5,46)
    p(COPPER,-5,20,67,12,67,33,-4,44)
    p(K,-5,22,66,14,66,31,-5,42)
    for x,y in ((-3,31),(60,23)):
        e(Y,x-3,y-5,10,10)
        e(COPPER,x-1,y-3,6,6)
        e(W,x,y-2,3,3)
    e(K,3,0,54,54)
    e(Y,5,2,50,50)
    e(COPPER,8,5,44,44)
    e(Y,11,8,38,38)
    e(K,13,10,34,34)
    crown(ImageDraw.Draw(im),124,45,Y)
    for z in (14,28,42):
        star(ImageDraw.Draw(im),95+z,56-abs(z-28)//2,3,W)
    sparkle(ImageDraw.Draw(im),108,29,Y,W,5)
    sparkle(ImageDraw.Draw(im),140,66,Y,W,3)

def _chapter(i):
    # Each portrait gets a second panel with a prop from the scene.
    face,pal=rival(i,('enter7','win6','enter7','taunt','enter8','win8','win3','idle')[i])
    right=i%2==0
    ar=half(i).crop((0,0,80,80))
    main=Image.new('RGB',(160,80),K)
    main.paste(ar)
    main.paste(ImageOps.mirror(ar),(80,0))
    main.paste(face,(67 if right else -3,2),face)
    col=[ramps(i)[0],ramps(i)[0],DAY,ramps(i)[0],DAY,ramps(i)[0],DUSK,ramps(i)[0]][i]
    second=Image.new('RGB',(160,80),col[1])
    d=ImageDraw.Draw(second)
    # Alternating radial wedges and dotted screen tones.
    for y in range(-100,180,28):
        d.polygon((0 if right else 159,y,0 if right else 159,y+16,
                   34 if right else 124,44),col[2])
    for y in range(1,80,4):
        for x in range(2+(y//4)%2*2,160,4):
            d.point((x,y),col[3] if y%8==1 else K)
    if i==0:
        _ace(second,-2,15)
        _mitt(second,49,55)
    if i==1:_microphone(second)
    if i==2:_letter(second)
    if i==3:_bell(second)
    if i==4:
        _ace(second,1,15)
        d.polygon((49,64,55,63,57,59,62,58,66,60,68,62,64,66,56,66),W)
        d.ellipse((56,60,62,67),W)
        d.line((56,65,62,64,65,62),AQUA)
        snowflake(d,8,25,W)
    if i==5:_broadcast(second)
    if i==6:
        d.rectangle((0,0,85,48),DUSK[2])
        d.rectangle((0,21,85,48),DUSK[2])
        _pier(second)
    if i==7:_belt(second)
    mask=Image.new('1',(160,80))
    edge=0 if right else 159
    top,bottom=((78,61) if right else (82,99))
    ImageDraw.Draw(mask).polygon((edge,0,top,0,bottom,79,edge,79),1)
    main.paste(second,(0,0),mask)
    d=ImageDraw.Draw(main)
    d.line((top,0,bottom,79),K,width=5)
    d.line((top,0,bottom,79),W,width=2)
    return main,pal+INKS+[col]

def page(index):
    if not 0<=index<len(PAGES):raise ValueError(index)
    im=Image.new('RGB',(160,144),K)
    panel,pal=_home(index) if index in (0,9,10) else _chapter(index-1)
    im.paste(panel)
    _type(im,index)
    return im,pal
