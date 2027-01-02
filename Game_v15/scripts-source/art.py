# pictures of the 7 Vex Leaders. Silhouettes: game-icons.net (CC BY 3.0); composition, light and frame: Bilel&&Yugi
import subprocess,random,math,sys
from ic import D
from assets import ICON,path
from leaders import LEADERS,ORDER
KEY={'manifest':'manifest','vex_block':'block','chpos':'chpos','swap':'swap','vex_attack':'attack'}
# creature, title, light colour, mid, dark (by Attribute), backdrop, flip
C={'Alpha':('lion','THE LION','#ffe2a6','#c97f1e','#2a1608','rays',0),'Beta':('spiked-dragon-head','THE DRAGON','#e9c2ff','#8a3fc4','#1c0a2c','smoke',0),
 'Gamma':('minotaur','THE MINOTAUR','#ecd9b4','#94683a','#20140a','rock',0),'Delta':('unicorn','THE UNICORN','#ffffff','#b9c6ea','#26304f','stars',0),
 'Epsilon':('hawk-emblem','THE PHOENIX','#ffe58a','#ee4e12','#2f0803','fire',0),'Kappa':('octopus','THE KRAKEN','#c9fbff','#168fb0','#04202f','sea',0),
 'Lambda':('robot-golem','THE COLOSSUS','#e6f0ee','#5d8a86','#0d1f1f','gear',0)}
def back(kind,a,m,rnd):
    o=[]; cx,cy=421,470
    if kind in('rays','stars'):
        for i in range(24):
            t=2*math.pi*i/24; w=.055 if i%2 else .03; o.append('<path d="M%d %dL%g %gL%g %gZ" fill="%s" opacity="%g"/>'%(cx,cy,cx+900*math.cos(t-w),cy+900*math.sin(t-w),cx+900*math.cos(t+w),cy+900*math.sin(t+w),a,.10 if i%2 else .17))
    if kind=='stars':
        for i in range(60):
            x,y,r=rnd.uniform(60,780),rnd.uniform(130,820),rnd.uniform(1.5,6); o.append('<path d="M%g %gq%g %g %g %gq%g %g %g %gq%g %g %g %gq%g %g %g %gz" fill="#fff" opacity="%g"/>'%(x,y-r*2,0,r*2,r*2,r*2,-r*2,0,-r*2,r*2,0,-r*2,-r*2,-r*2,r*2,0,r*2,-r*2,rnd.uniform(.3,.9)))
    if kind=='fire':
        for i in range(26):
            x=rnd.uniform(40,800); h=rnd.uniform(200,560); w=rnd.uniform(40,100); o.append('<path d="M%g 840C%g %g %g %g %g %gC%g %g %g %g %g 840Z" fill="%s" opacity=".16"/>'%(x-w,x-w*1.3,840-h*.5,x+w*.5,840-h*.6,x,840-h,x+w*1.2,840-h*.55,x+w*.4,840-h*.3,x+w,rnd.choice([a,m,'#ff9a2e'])))
        for i in range(70): o.append('<circle cx="%g" cy="%g" r="%g" fill="#ffd76a" opacity="%g"/>'%(rnd.uniform(50,790),rnd.uniform(140,820),rnd.uniform(1,4.5),rnd.uniform(.3,.95)))
    if kind=='sea':
        for j in range(7):
            y=560+j*42; o.append('<path d="M40 %d'%y+''.join('q55 %d 110 0'%(-34 if i%2 else 34) for i in range(8))+'V860H40Z" fill="%s" opacity=".12"/>'%a)
        for i in range(40): r=rnd.uniform(3,16); o.append('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="2" opacity="%g"/>'%(rnd.uniform(60,780),rnd.uniform(140,800),r,a,rnd.uniform(.25,.7)))
    if kind=='smoke':
        for i in range(34): r=rnd.uniform(50,150); o.append('<circle cx="%g" cy="%g" r="%g" fill="%s" opacity=".07"/>'%(rnd.uniform(40,800),rnd.uniform(420,860),r,a))
        for i in range(5):
            x=rnd.uniform(90,750); y=130; p='M%g %g'%(x,y)
            while y<560: y+=rnd.uniform(40,80); x+=rnd.uniform(-48,48); p+='L%g %g'%(x,y)
            o.append('<path d="%s" fill="none" stroke="%s" stroke-width="9" opacity=".12"/><path d="%s" fill="none" stroke="#fff" stroke-width="2.5" opacity=".5"/>'%(p,a,p))
    if kind=='rock':
        for i in range(9):
            x=40+i*95; h=rnd.uniform(120,360); o.append('<path d="M%g 860L%g %gL%g %gL%g 860Z" fill="%s" opacity=".18"/>'%(x-70,x-20,860-h,x+36,860-h*.8,x+90,a))
        for i in range(30): s=rnd.uniform(4,16); o.append('<rect x="%g" y="%g" width="%g" height="%g" transform="rotate(%g 400 400)" fill="%s" opacity=".35"/>'%(rnd.uniform(60,760),rnd.uniform(150,780),s,s,rnd.uniform(-8,8),a))
    if kind=='gear':
        for gx,gy,R in ((170,300,170),(690,640,210),(660,220,90)):
            pts=[]
            for i in range(64):
                r=R*(1.12 if (i//2)%2==0 else .95); t=2*math.pi*(i+.5)/64; pts.append('%g,%g'%(gx+r*math.cos(t),gy+r*math.sin(t)))
            o.append('<polygon points="%s" fill="%s" opacity=".13"/><circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="10" opacity=".22"/>'%(' '.join(pts),a,gx,gy,R*.6,a))
    return ''.join(o)
def card(l,out):
    n=l['n']; cr,title,a,m,dk,bk,_=C[n]; rnd=random.Random(n); p=path(cr); s=1.06; tx,ty=421-256*s,455-256*s
    v='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 842 1228"><defs>'
    v+='<radialGradient id="bg" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="%s"/><stop offset=".45" stop-color="%s" stop-opacity=".75"/><stop offset="1" stop-color="%s"/></radialGradient>'%(m,m,dk)
    v+='<linearGradient id="cr" x1=".1" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="%s"/><stop offset=".72" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'%(a,m,dk)
    v+='<linearGradient id="fr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8cdf5"/><stop offset=".5" stop-color="#6b57ad"/><stop offset="1" stop-color="#2c2150"/></linearGradient><linearGradient id="pl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2342"/><stop offset="1" stop-color="#120e20"/></linearGradient>'
    v+='<filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter><filter id="sh" x="-20%" y="-20%" width="150%" height="150%"><feGaussianBlur stdDeviation="7"/></filter><clipPath id="c"><rect x="48" y="122" width="746" height="730" rx="10"/></clipPath>'
    v+='<linearGradient id="gi" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#fff6d8"/><stop offset="1" stop-color="#dfb24a"/></linearGradient></defs>'
    v+='<rect width="842" height="1228" rx="30" fill="#0a0812"/><rect x="10" y="10" width="822" height="1208" rx="26" fill="url(#fr)"/><rect x="26" y="26" width="790" height="1176" rx="18" fill="url(#pl)"/>'
    v+='<g clip-path="url(#c)"><rect x="48" y="122" width="746" height="730" fill="%s"/><rect x="48" y="122" width="746" height="730" fill="url(#bg)"/>'%dk+back(bk,a,m,rnd)
    T='translate(%g,%g) scale(%g)'%(tx,ty,s)
    v+='<path d="%s" transform="%s" fill="%s" filter="url(#gl)" opacity=".85"/>'%(p,T,a)
    v+='<path d="%s" transform="translate(%g,%g) scale(%g)" fill="#000" filter="url(#sh)" opacity=".7"/>'%(p,tx+12,ty+18,s)
    v+='<path d="%s" transform="%s" fill="%s" stroke="%s" stroke-width="15" stroke-linejoin="round"/><path d="%s" transform="%s" fill="url(#cr)"/>'%(p,T,dk,dk,p,T)
    v+='<rect x="48" y="752" width="746" height="100" fill="#000" opacity=".62"/><text x="421" y="820" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="52" letter-spacing="5" fill="%s">%s</text></g>'%(a,title)
    v+='<rect x="48" y="122" width="746" height="730" rx="10" fill="none" stroke="#cbbcf2" stroke-width="4"/>'
    v+='<text x="54" y="92" font-family="DejaVu Sans" font-weight="bold" font-size="56" fill="#fff">%s</text><text x="790" y="90" text-anchor="end" font-family="DejaVu Sans" font-weight="bold" font-size="46" fill="#ffd76a">★7</text>'%n.upper()
    ab=[k for k in ORDER if k in l['ab']]; w=140; x0=421-(len(ab)*w+(len(ab)-1)*12)/2
    for i,k in enumerate(ab):
        x=x0+i*(w+12); q=ICON[KEY[k]][1]
        v+='<rect x="%g" y="874" width="%d" height="206" rx="16" fill="#1c1730" stroke="#8c78cf" stroke-width="3"/><path d="%s" transform="translate(%g,886) scale(.215)" fill="url(#gi)"/><text x="%g" y="1062" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="54" fill="#fff">×%d</text>'%(x,w,q,x+15,x+w/2,l['ab'][k][0])
    v+='<text x="60" y="1164" font-family="DejaVu Sans" font-weight="bold" font-size="56" fill="#ffb59c">ATK %d</text><text x="782" y="1164" text-anchor="end" font-family="DejaVu Sans" font-weight="bold" font-size="56" fill="#a9d0ff">DEF %d</text></svg>'%(l['atk'],l['df'])
    open('/tmp/_c.svg','w').write(v); subprocess.run(['rsvg-convert','-w','632','-h','921','/tmp/_c.svg','-o','/tmp/_c.png'],check=True); subprocess.run(['convert','/tmp/_c.png','-background','#0a0812','-flatten','-quality','92',out+'/%d.jpg'%l['id']],check=True)
if __name__=='__main__':
    for l in LEADERS: card(l,sys.argv[1])
