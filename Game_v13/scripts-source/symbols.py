# Bilel&&Yugi v13 - the four symbol sets (Quick Settings > Symbols). A = classic, B = arcane, C = cards, D = simple
# A and B: game-icons.net (CC BY 3.0). C: own cards with small game-icons inside. D: own drawings.
import math
from ic import D as _D
import re
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
def path(n): return ' '.join(re.findall(r' d="([^"]+)"',_D[n]['body']))
def tx(p,s,dx,dy,rot=0):
    c,k=math.cos(rot)*s,math.sin(rot)*s
    o=SVGPathPen(None); parse_path(p,TransformPen(o,(c,k,-k,c,dx,dy))); return o.getCommands()
def rect(x,y,w,h,hole=False): return ('M%g %gv%gh%gv%gz'%(x,y,h,w,-h)) if hole else ('M%g %gh%gv%gh%gz'%(x,y,w,h,-w))
def poly(*pts,hole=False):
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    if (a>0)==hole: pts=pts[::-1]
    return 'M'+'L'.join('%g %g'%p for p in pts)+'Z'
def card(x=96,y=16,w=320,h=480,b=34): return rect(x,y,w,h)+rect(x+b,y+b,w-2*b,h-2*b,True)
def incard(n,s=.44,dy=0): return card()+' '+tx(path(n) if n in _D else n,s,256-256*s,256-256*s+dy)
CHPOS=rect(52,40,170,250)+rect(82,70,110,190,True)+rect(222,312,250,160)+rect(252,342,190,100,True)+'M262 92C372 92 420 150 424 214L462 208L402 296L336 226L376 221C372 172 336 134 262 134Z'
KEYS=['manifest','block','chpos','swap','attack','vexset','leader','pass','back','yes','off','build','claim','wait','summa']
A=dict(zip(KEYS,[path('eye-of-horus'),path('edged-shield'),CHPOS,path('card-exchange'),path('broadsword'),path('magic-hat'),path('queen-crown'),path('fast-forward-button'),path('return-arrow'),path('check-mark'),path('cancel'),path('great-pyramid'),path('open-chest'),path('hourglass'),path('summits') if 'summits' in _D else path('fast-forward-button')]))
B=dict(zip(KEYS,[path('all-seeing-eye'),path('magic-shield'),CHPOS,path('body-swapping'),path('winged-sword'),path('magic-portal'),path('jewel-crown'),path('next-button'),path('anticlockwise-rotation'),path('check-mark'),path('cancel'),path('mayan-pyramid'),path('open-treasure-chest'),path('hourglass'),path('star-formation')]))
def arrow_down(cx,y,w,h,t): return poly((cx-t/2,y),(cx+t/2,y),(cx+t/2,y+h-w/2),(cx+w/2,y+h-w/2),(cx,y+h),(cx-w/2,y+h-w/2),(cx-t/2,y+h-w/2))
def arrow_h(x,cy,l,w,t,left=False):
    p=[(x,cy-t/2),(x+l-w/2,cy-t/2),(x+l-w/2,cy-w/2),(x+l,cy),(x+l-w/2,cy+w/2),(x+l-w/2,cy+t/2),(x,cy+t/2)]
    return poly(*([(2*x+l-a,b) for a,b in p] if left else p))
two=rect(24,130,190,280)+rect(54,160,130,220,True)+rect(298,130,190,280)+rect(328,160,130,220,True)
C=dict(zip(KEYS,[incard('all-seeing-eye',.46),incard('shield' if 'shield' in _D else 'round-shield',.44),CHPOS,two+arrow_h(120,62,272,88,34)+arrow_h(120,456,272,88,34,True),incard('pointy-sword',.50),
 rect(146,20,220,300)+rect(178,52,156,236,True)+arrow_down(256,96,110,150,44)+rect(24,360,464,40)+rect(24,280,40,90)+rect(448,280,40,90)+rect(84,428,344,40),
 incard('queen-crown',.46),path('fast-forward-button'),path('return-arrow'),path('check-mark'),path('cancel'),incard('great-pyramid',.46),path('card-pickup'),path('hourglass'),
 card(24,120,170,250,28)+card(318,120,170,250,28)+card(150,40,212,310,30)+rect(236,130,40,130)+rect(191,175,45,40)+rect(276,175,45,40)+arrow_down(256,372,150,120,60)]))
eye='M16 256C80 130 170 92 256 92C342 92 432 130 496 256C432 382 342 420 256 420C170 420 80 382 16 256Z'+'M72 256C124 350 190 372 256 372C322 372 388 350 440 256C388 162 322 140 256 140C190 140 124 162 72 256Z'+'M256 166A90 90 0 0 1 256 346A90 90 0 0 1 256 166Z'
sh='M256 20L460 86V250C460 370 370 452 256 496C142 452 52 370 52 250V86Z'
Dd=dict(zip(KEYS,[eye,sh+'M256 76L104 124V250C104 338 170 402 256 440C342 402 408 338 408 250V124Z',CHPOS,arrow_h(30,160,452,190,80)+arrow_h(30,352,452,190,80,True),
 poly((420,24),(488,92),(228,352),(160,284))+poly((112,268),(244,400),(204,440),(72,308))+poly((120,352),(160,392),(76,476),(36,436)),
 arrow_down(256,24,230,300,96)+rect(40,400,432,72)+rect(40,292,64,120)+rect(408,292,64,120),
 poly((40,420),(20,130),(150,250),(256,70),(362,250),(492,130),(472,420)),
 poly((60,60),(256,256),(60,452),(60,320),(124,256),(60,192))+poly((250,60),(446,256),(250,452),(250,320),(314,256),(250,192)),
 arrow_h(40,256,432,280,110,True),poly((40,270),(110,200),(200,290),(402,88),(472,158),(200,430)),
 poly((100,40),(256,196),(412,40),(472,100),(316,256),(472,412),(412,472),(256,316),(100,472),(40,412),(196,256),(40,100)),
 poly((256,30),(338,170),(174,170))+poly((160,196),(352,196),(420,316),(92,316))+poly((76,342),(436,342),(504,470),(8,470)),
 poly((256,210),(496,480),(16,480))+poly((256,20),(376,140),(300,140),(300,196),(212,196),(212,140),(136,140)),
 poly((70,30),(442,30),(442,86),(290,256),(442,426),(442,482),(70,482),(70,426),(222,256),(70,86)),
 poly((70,40),(442,40),(442,150),(382,150),(366,106),(206,106),(330,256),(206,406),(366,406),(382,362),(442,362),(442,472),(70,472),(70,420),(208,256),(70,92))]))
SETS=[('',A),('_b',B),('_c',C),('_d',Dd)]
