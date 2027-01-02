# CLAUDE-LEAD v12: pictures of the Summa monsters, their materials and the Pyramid cards. Silhouettes: game-icons.net (CC BY 3.0). Frame: kit/card_picture.py
import subprocess,random,sys,sqlite3,math
sys.path.insert(0,'/home/claude/v11/kit')
from ic import D
from assets import path
import art
from card_picture import make
def scene(icon,a,m,dk,bk,seed,out,extra='',scale=1.0,dy=0):
    rnd=random.Random(seed); p=path(icon); s=1.22*scale; tx,ty=421-256*s,480+dy-256*s
    v='<svg xmlns="http://www.w3.org/2000/svg" viewBox="48 122 746 730"><defs><radialGradient id="bg" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="%s"/><stop offset=".45" stop-color="%s" stop-opacity=".75"/><stop offset="1" stop-color="%s"/></radialGradient>'%(m,m,dk)
    v+='<linearGradient id="cr" x1=".1" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="%s"/><stop offset=".72" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient><filter id="gl" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="24"/></filter><filter id="sh" x="-20%%" y="-20%%" width="150%%" height="150%%"><feGaussianBlur stdDeviation="8"/></filter></defs>'%(a,m,dk)
    v+='<rect x="48" y="122" width="746" height="730" fill="%s"/><rect x="48" y="122" width="746" height="730" fill="url(#bg)"/>'%dk+(sand(a,m,rnd) if bk=='sand' else orbs(a,m) if bk=='orbs' else art.back(bk,a,m,rnd))+extra
    T='translate(%g,%g) scale(%g)'%(tx,ty,s)
    v+='<path d="%s" transform="%s" fill="%s" filter="url(#gl)" opacity=".85"/><path d="%s" transform="translate(%g,%g) scale(%g)" fill="#000" filter="url(#sh)" opacity=".7"/>'%(p,T,a,p,tx+12,ty+18,s)
    v+='<path d="%s" transform="%s" fill="%s" stroke="%s" stroke-width="15" stroke-linejoin="round"/><path d="%s" transform="%s" fill="url(#cr)"/></svg>'%(p,T,dk,dk,p,T)
    open('/tmp/_s.svg','w').write(v); subprocess.run(['rsvg-convert','-w','1120','/tmp/_s.svg','-o',out],check=True)
def sand(a,m,rnd):  #desert night: sun, pyramids, dunes, sparks
    o='<circle cx="421" cy="430" r="250" fill="%s" opacity=".20"/><circle cx="421" cy="430" r="170" fill="%s" opacity=".20"/>'%(a,a)
    for x,y,w in ((150,740,250),(700,740,300),(420,760,420)): o+='<path d="M%g %gL%g %gL%g %gZ" fill="#000" opacity=".30"/><path d="M%g %gL%g %gL%g %gZ" fill="%s" opacity=".18"/>'%(x-w/2,y,x,y-w*.62,x+w/2,y,x,y-w*.62,x+w/2,y,x+w*.12,y,a)
    for i,y in enumerate((720,765,810)): o+='<path d="M40 %gQ230 %g 421 %gT800 %gV860H40Z" fill="%s" opacity=".30"/>'%(y,y-50+i*20,y,y,m)
    for i in range(60): o+='<circle cx="%g" cy="%g" r="%g" fill="#ffe9b0" opacity="%g"/>'%(rnd.uniform(60,780),rnd.uniform(130,820),rnd.uniform(1,3.5),rnd.uniform(.2,.9))
    return o
def orbs(a,m):  #Summa: 6 lights joining in the middle
    o=''
    for i in range(6):
        t=math.pi/3*i-math.pi/2; x,y=421+300*math.cos(t),487+300*math.sin(t)
        o+='<path d="M%g %gQ%g %g 421 487" stroke="%s" stroke-width="16" fill="none" opacity=".25"/><path d="M%g %gQ%g %g 421 487" stroke="#fff" stroke-width="3" fill="none" opacity=".55"/><circle cx="%g" cy="%g" r="46" fill="%s" opacity=".35"/><circle cx="%g" cy="%g" r="26" fill="#fff" opacity=".85"/>'%(x,y,421+150*math.cos(t+.7),487+150*math.sin(t+.7),a,x,y,421+150*math.cos(t+.7),487+150*math.sin(t+.7),x,y,a,x,y)
    return o+'<circle cx="421" cy="487" r="300" fill="none" stroke="%s" stroke-width="4" opacity=".35"/>'%a
G=('#ffe9a8','#c08a24','#2a1a06')
P={ # id: icon, light, mid, dark, backdrop, kind
 900100001:('double-dragon','#ffd0d4','#d02a4a','#2c0410','orbs','summa'),900100002:('visored-helm' if 'visored-helm' in D else 'swordman','#f6f1df','#8a9ab8','#111a2a','rays','normal'),900100003:('mounted-knight','#fff0c4','#4a7ec0','#08162c','rays','normal'),
 900100004:('broken-shield','#ecd9c4','#8a5a40','#1c0d08','rock','normal'),900100005:('high-shot' if 'high-shot' in D else 'bowman','#e2f7c8','#5a9a3a','#0c1c08','stars','normal'),900100006:('giant' if 'giant' in D else 'minotaur','#f0dcc0','#8a6a48','#1a1008','rock','normal'),
 900000511:('eye-of-horus',)+G+('sand','spell'),900000512:('evil-hand','#e9d0ff','#7a3fb0','#180628','sand','spell'),900000513:('gift-of-knowledge','#c9ffe4','#1f9a70','#04241a','sand','spell'),
 900000514:('padlock','#cfe4ff','#4a6a9a','#0a1426','sand','spell'),900000516:('telescope','#ffe2b0','#b06a24','#241004','sand','spell'),900000517:('robber','#d8d8ff','#4a4a90','#0c0c24','sand','spell'),
 900000518:('card-exchange','#b8fff4','#1a8a88','#042022','sand','spell'),900000519:('egyptian-sphinx',)+G+('sand','effect'),900000520:('scarab-beetle','#d2ffb0','#4a8a2a','#0a1c06','sand','effect'),
 900000521:('architect-mask','#ffe6c0','#c0762a','#261204','sand','effect'),900000522:('templar-shield','#cfeaff','#3a7ab8','#061a2e','sand','trap'),
}
RACE={1:'Warrior',2:'Spellcaster',8:'Fiend',0x100:'Rock',0x2000:'Dragon'}; ATT={1:'EARTH',2:'WATER',4:'FIRE',8:'WIND',16:'LIGHT',32:'DARK'}
LEAD={'Alpha':'lion','Beta':'spiked-dragon-head','Gamma':'minotaur','Delta':'unicorn','Epsilon':'hawk-emblem','Kappa':'octopus','Lambda':'robot-golem'}
if __name__=='__main__':
    out=sys.argv[1]; rows={}
    for f in ('cards_summa','BilelYugi_PyramidCards'):
        for r in sqlite3.connect('/home/claude/v11/files/expansions/%s.cdb'%f).execute('select d.id,name,desc,type,atk,def,level,race,attribute from datas d join texts t on t.id=d.id'): rows[r[0]]=r
    for i,(ic,a,m,dk,bk,kind) in P.items():
        scene(ic,a,m,dk,bk,i,'/tmp/_s.png',scale=.94); _,n,t,ty,at,de,lv,ra,ab=rows[i]; mon=ty&1
        make('/tmp/_s.png','%s/%d.jpg'%(out,i),'pyramid' if 900000511<=i<=900000522 else kind,n,at if mon else None,de if mon else None,lv if mon else 0,' '.join(x for x in (ATT.get(ab,''),RACE.get(ra,'')) if x) if mon else {0x10002:'Quick-Play Spell',0x20002:'Continuous Spell',0x20004:'Continuous Trap',2:'Spell',4:'Trap'}.get(ty,''),t,focus=(.5,.5))
    from leaders import LEADERS,text
    from leaders import ORDER,SYM,words
    from card_picture import make_vex
    from overframe import creature,backdrop
    for l in LEADERS:   #the Vex Leaders: frame C1, the creature comes out of its window
        cr,t,x,m,dk,bk,_=art.C[l['n']]; backdrop(x,m,dk,bk,l['id'],'/tmp/_s.png')
        ab=[(SYM[k],l['ab'][k][0],(lambda w:w[0].upper()+w[1:])(words(k,l['ab'][k]).replace('★','Level '))) for k in ORDER if k in l['ab']]
        make_vex('/tmp/_s.png','%s/%d.jpg'%(out,l['id']),'Vex Leader '+l['n'],l['atk'],l['df'],7,ATT[l['attr']]+' '+l['race'][0],ab,'The numbers are the uses per turn. You can use 1 ability in each phase. You can control only 1 face-up Vex Leader.',over=creature(l,500))
    print(len(P),'pictures')
