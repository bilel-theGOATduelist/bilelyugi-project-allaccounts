# CLAUDE-LEAD 2027-01-02: frame C, step 2 [BILEL]: symbol + number + TARGET of each ability are all in the picture space; the text box stays free for the card text (Normal Vex monsters: story; Effect Vex monsters: effect)
import vexframes as vf
from vexframes import *
from overframe import creature,backdrop
STORY='"Nobody has seen the face behind the mask. The ones who follow him never look back."'
EFFECT='(Example) If this card is destroyed: Add 1 Vex monster from your Deck to your hand.'
def target(k,rule):
    n,me,(w,_)=rule
    if k=='swap': return '2 of your monsters'
    w=w.replace('★','Level ')
    if w=='any monster': return 'Itself / any monster' if me else 'Any other monster'
    return ('Itself / ' if me else '')+w
def plate(c,b,r,alpha,fill=(18,11,40),edge=(206,208,224)):
    o=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(o); q=[int(v*S) for v in b]; d.rounded_rectangle(q,r*S,fill=fill+(alpha,),outline=edge+(255,),width=int(1.5*S)); c.paste(o,(0,0),o)
def base(l,box,px,cx,cy,behind=None):
    sc=art2.scene; art2.scene=lambda ic,a,m,dk,bk,seed,out,**k: backdrop(a,m,dk,bk,seed,out); c=shell(l,box,637); art2.scene=sc
    if behind: behind(c)
    keep=c.copy(); im=creature(l,px); c.paste(im,(int((cx-px/2)*S),int((cy-px/2)*S)),im)
    for b in ((0,0,W,94),(0,0,17,H),(W-17,0,W,H),(0,637,W,H)): q=tuple(int(k*S) for k in b); c.paste(keep.crop(q),q[:2])
    for i in range(7): star(c,W-62-i*32,115,14)
    return c
def text(c,l,normal):
    d=ImageDraw.Draw(c); d.text((50*S,665*S),'[ %s / Vex / %s ]'%(l['race'][0],'Normal' if normal else 'Effect'),font=vf._f(BOLD,22),fill='#1a0f08',anchor='ls'); foot(c,l)
    f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',24*S) if normal else vf._f(TEXT,24)
    y=697
    for t in wrap(STORY if normal else EFFECT,f,f,(W-104)*S): d.text((50*S,y*S),t,font=f,fill='#1a0f08',anchor='ls'); y+=27
def lines(t,f,w):
    return wrap(t,f,f,w*S)
def C1(l,normal=False):   #the box of frame C + a ribbon that enters the picture with the target
    ab=abil(l); c=base(l,(132,145,566,615),500,400,385); h,g=88,8
    for i,k in enumerate(ab):
        y=136+i*(h+g); f=vf._f(BOLD,19); ls=lines(target(k,l['ab'][k]),f,128); w=max(f.getlength(t) for t in ls)/S; 
        plate(c,(100,y+14,128+w,y+h-14),8,205); d=ImageDraw.Draw(c); n=len(ls)
        for j,t in enumerate(ls): d.text((120*S,(y+h/2+(j-(n-1)/2)*20)*S),t,font=f,fill='#fff',anchor='lm')
        tile(c,36,y,78,h,l,k)
    text(c,l,normal); return c
def C2(l,normal=False):   #wide picture; a row of plates on the lower edge of the picture, half in, half out
    ab=abil(l); c=base(l,(45,145,587,600),520,316,345); n=len(ab); g=6; w=min(150,(W-60-(n-1)*g)/n); x=(W-(n*w+(n-1)*g))/2; y=487; h=146
    for i,k in enumerate(ab):
        X=x+i*(w+g); plate(c,(X,y,X+w,y+h),9,222); ic=icon(k,54); c.paste(ic,(int((X+w/2-52)*S) if w>110 else int((X+w/2-50)*S),int((y+9)*S)),ic); d=ImageDraw.Draw(c); d.text(((X+w/2+(6 if w>110 else 8))*S,(y+38)*S),'×%d'%l['ab'][k][0],font=vf._f(BOLD,32),fill='#fff',anchor='lm')
        f=vf._f(BOLD,18); ls=lines(target(k,l['ab'][k]),f,w-10)
        if len(ls)>3: f=vf._f(BOLD,16); ls=lines(target(k,l['ab'][k]),f,w-8)
        for j,t in enumerate(ls): d.text(((X+w/2)*S,(y+104+(j-(len(ls)-1)/2)*20)*S),t,font=f,fill='#ffe6a6',anchor='mm')
    text(c,l,normal); return c
if __name__=='__main__':
    by={l['n']:l for l in LEADERS}; f=lambda z: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',z); k=.8; w,h=int(W*k),int(H*k)
    M=Image.new('RGB',(4*w+150,h+150),'#1b1824'); d=ImageDraw.Draw(M)
    for i,(im,t) in enumerate(((C1(by['Epsilon'],True),'Normal monster'),(C1(by['Alpha']),'Effect, 5 abilities'),(C2(by['Epsilon'],True),'Normal monster'),(C2(by['Alpha']),'Effect, 5 abilities'))):
        x=30+i*(w+10)+(60 if i>1 else 0); im=im.resize((W,H),Image.LANCZOS); im.save('/home/claude/out15/vexC_%d.png'%i); M.paste(im.resize((w,h),Image.LANCZOS),(x,120)); d.text((x+6,78),t,font=f(26),fill='#fff')
    d.text((30,18),'C1: ribbons that enter the picture',font=f(40),fill='#ffd76a'); d.text((30+2*(w+10)+60,18),'C2: plates on the edge of a bigger picture',font=f(40),fill='#ffd76a')
    M.save('/home/claude/out15/Vex_Frame_C_Abilities-in-Picture_v1.png')
