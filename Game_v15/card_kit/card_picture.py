#!/usr/bin/env python3
"""BILEL&&YUGI - CARD PICTURE MAKER v3: DUEL CARD FRAMES (CLAUDE-LEAD, 2026-12-31; v3 2027-01-02: Vex monsters = frame C1, overframe art).  Needs Python + Pillow + numpy.
Turns ANY picture (drawing, photo, AI art) into a finished card picture 632x921: name bar, Attribute orb, level stars, square art, type line, text box, ATK / DEF.
  from card_picture import make;  make('art.png','900001000.jpg',kind='leader',name='...',atk=2400,defe=2200,level=7,line='FIRE Dragon',text='...')
EVERY frame has its own colour and its own pressed motif, so a family is recognised at first sight.
kind = the frame: normal effect summa spell trap leader  |  pyramid bridge vexplay arms break blind reverse extra phase neutral two twoback
line = for a monster "ATTRIBUTE Type" (DARK Dragon); for a Spell/Trap "Spell", "Quick-Play Spell", "Continuous Trap"...   focus=(x,y) = the point of the art to keep when it is cropped.
VEX MONSTERS (frame C1, Bilel 2027-01-02): make_vex(...): symbol, number and target of each ability stand in the picture, the text box is free for the story (Normal) or the effect.
  OVERFRAME: over='creature.png' = the creature alone on a TRANSPARENT background; it comes out of its window. art = the background behind it."""
import os,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
HERE=os.path.dirname(os.path.abspath(__file__)); S=2; W,H=632,921
def _font(names,size):
    for n in names:
        for d in (HERE+'/fonts/','','/usr/share/fonts/truetype/liberation/','/usr/share/fonts/truetype/dejavu/','/usr/share/fonts/opentype/noto/'):
            try: return ImageFont.truetype(d+n,size)
            except OSError: pass
    return ImageFont.load_default(size)
NAME=['LiberationSerif-Bold.ttf','DejaVuSerif-Bold.ttf']; TEXT=['LiberationSerif-Regular.ttf','DejaVuSerif.ttf']; BOLD=NAME; SYM=['bilelyugi-symbols.ttf']; KAN=['kanji-attributes.otf','NotoSerifCJK-Bold.ttc','NotoSansCJK-Bold.ttc','NotoSansCJK-Regular.ttc']
# the frame of each family: colour 1, colour 2 (bottom), motif, word on the type line. None = no family word
LOOK={'normal':('#d9b26a','#a87a34','plain','Normal'),'effect':('#c9733c','#8a4318','plain','Effect'),'summa':('#c2283f','#5c0a1c','rings','Summa'),
 'spell':('#1f9a86','#0c5a52','plain',None),'trap':('#b03a86','#6a1650','plain',None),'leader':('#7552c8','#2a1a62','weave','Vex'),
 'pyramid':('#d8a83a','#7a4a10','bricks','Pyramid'),'bridge':('#c47a34','#5a2c0c','arches','Bridge'),'vexplay':('#9a3ad8','#3a0c6a','bolts','Vex-Play'),'arms':('#d8c068','#76601c','brushed','Vex Armament'),
 'break':('#d0402a','#4a0a08','cracks','Break'),'blind':('#2c3a86','#080c28','night','Blind'),'reverse':('#0e4a48','#35c4ae','waves','Reverse'),'extra':('#8a2a74','#1a0818','hatch','Extra Deck'),
 'phase':('#5aa63c','#1c4a14','clock','Phase'),'neutral':('#e08a5a','#5a92d8','balance','Neutral'),'two':('#e8c25a','#2a2264','split','Double-Sided'),'twoback':('#2a2264','#e8c25a','split','Double-Sided')}
ORB={'LIGHT':('光','#fff3a0','#c99a10'),'DARK':('闇','#b48ae0','#34105c'),'EARTH':('地','#d8b088','#5c3414'),'WATER':('水','#a0dcff','#0c4c94'),'FIRE':('炎','#ffb088','#a81c0c'),'WIND':('風','#b4f0a0','#1c7024'),'SPELL':('魔','#9af0dc','#0c6a5c'),'TRAP':('罠','#ffb0dc','#8a1c62')}
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def mix(a,b,t): return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
def noise(w,h,seed):  #marble
    r=np.random.RandomState(seed); o=np.zeros((h,w)); amp=1.0; tot=0
    for k in (6,12,24,60,150):
        n=Image.fromarray((r.rand(max(2,int(k*h/w)),k)*255).astype('uint8')).resize((w,h),Image.BICUBIC); o+=np.asarray(n)/255*amp; tot+=amp; amp*=.6
    return o/tot
def motif(kind,w,h,seed):  #white lines on black: they are pressed into the frame
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); rnd=random.Random(seed); s=S
    if kind=='weave':
        g=26*s
        for i in range(-h//g-2,w//g+2):
            d.line((i*g,0,i*g+h*.92,h),fill=110,width=2*s); d.line((i*g+h*.92,0,i*g,h),fill=110,width=2*s)
    elif kind=='rings':
        for cx,cy in ((0,0),(w,0),(0,h),(w,h),(w//2,h//2)):
            for r in range(40,460,44): d.ellipse((cx-r*s,cy-r*s,cx+r*s,cy+r*s),outline=120,width=2*s)
    elif kind=='bricks':
        bh=26*s; bw=64*s
        for j in range(h//bh+1):
            d.line((0,j*bh,w,j*bh),fill=130,width=2*s)
            for i in range(-1,w//bw+2): x=i*bw+(bw//2 if j%2 else 0); d.line((x,j*bh,x,(j+1)*bh),fill=130,width=2*s)
    elif kind=='arches':
        g=58*s
        for j in range(h//g+2):
            for i in range(-1,w//g+2):
                x=i*g+(g//2 if j%2 else 0); y=j*g
                for r in (g*.5,g*.36): d.arc((x-r,y-r,x+r,y+r),180,360,fill=130,width=2*s)
                d.line((x-g*.5,y,x+g*.5,y),fill=130,width=2*s)
    elif kind in('bolts','cracks'):
        for n in range(16 if kind=='bolts' else 11):
            x,y=(rnd.uniform(0,w),0) if kind=='bolts' else (w/2,h/2); a=rnd.uniform(0,6.28); 
            p=[(x,y)]
            while 0<=x<=w and 0<=y<=h and len(p)<60:
                if kind=='bolts': y+=rnd.uniform(20,60)*s; x+=rnd.uniform(-42,42)*s
                else: a+=rnd.uniform(-.7,.7); x+=math.cos(a)*34*s; y+=math.sin(a)*34*s
                p.append((x,y))
                if kind=='cracks' and rnd.random()<.45: q=a+rnd.choice((-1,1))*1.1; d.line((x,y,x+math.cos(q)*60*s,y+math.sin(q)*60*s),fill=170,width=2*s)
            d.line(p,fill=170,width=3*s)
    elif kind=='brushed':
        for y in range(0,h,2): d.line((0,y,w,y),fill=rnd.randint(0,90))
    elif kind=='night':
        for i in range(150):
            x,y,r=rnd.uniform(0,w),rnd.uniform(0,h),rnd.choice((1,1,1.6,3))*s; d.ellipse((x-r,y-r,x+r,y+r),fill=rnd.randint(110,240))
        for r in range(150,620,70): d.arc((w/2-r*s,h*.42-r*s*.55,w/2+r*s,h*.42+r*s*.55),0,360,fill=70,width=s)
    elif kind=='waves':
        for j in range(-1,h//(26*s)+2):
            p=[(x,j*26*s+math.sin(x/(34.*s)+(j%2)*3.14)*9*s) for x in range(0,w+8,8)]; d.line(p,fill=130,width=2*s)
    elif kind=='hatch':
        for i in range(-h,w,16*s): d.line((i,0,i+h,h),fill=95,width=3*s)
    elif kind=='clock':
        cx,cy=w/2,h*.41
        for i in range(60):
            a=i*math.pi/30; r1=(330 if i%5 else 300)*s; d.line((cx+math.cos(a)*r1,cy+math.sin(a)*r1,cx+math.cos(a)*700*s,cy+math.sin(a)*700*s),fill=60 if i%5 else 150,width=(1 if i%5 else 3)*s)
        for r in (300,345,420,500): d.ellipse((cx-r*s,cy-r*s,cx+r*s,cy+r*s),outline=130,width=2*s)
    elif kind=='balance':
        for i in range(0,w,18*s): d.line((i,0,i,h),fill=45,width=s)
    return im
def body(kind,seed):
    c1,c2,mo,_=LOOK[kind]; a,b=rgb(c1),rgb(c2); w,h=W*S,H*S
    y,x=np.mgrid[0:h,0:w].astype('float32'); u,v=x/w,y/h
    if mo=='split': t=np.clip(((u+v*1.0)-1.0)*40+.5,0,1)          #two sides, cut on the diagonal
    elif mo=='balance': t=np.clip((.42-v)*26+.5,0,1)               #my colour at the bottom, the opponent's at the top
    else: t=np.clip(v*.85+(u-.5)*.15,0,1)
    f=np.stack([a[i]+(b[i]-a[i])*t for i in range(3)],-1)
    n=noise(w,h,seed)[...,None]; f=f*(.70+.62*n)
    m=motif(mo,w,h,seed); e=np.asarray(m).astype('float32'); sh=np.asarray(ImageChops.offset(m,S,S)).astype('float32'); f+= ((e-sh)*.34)[...,None]+(e*.10)[...,None]
    r=np.hypot(u-.5,(v-.5)*.9); f*=(1.10-.55*np.clip(r-.28,0,1))[...,None]
    return Image.fromarray(np.clip(f,0,255).astype('uint8'))
def bevel(im,box,fill,up=True,r=6,width=5,edge=None):  #a plate with light on one side and shadow on the other
    x1,y1,x2,y2=[int(k*S) for k in box]; w=width*S; d=ImageDraw.Draw(im,'RGBA'); hi,lo=((255,255,255,150),(0,0,0,150)) if up else ((0,0,0,170),(255,255,255,120))
    d.rounded_rectangle((x1-2*S,y1-2*S,x2+2*S,y2+2*S),(r+2)*S,fill=(10,6,4,255))
    if edge: d.rounded_rectangle((x1,y1,x2,y2),r*S,fill=edge+(255,))
    d.polygon((x1,y1,x2,y1,x2-w,y1+w,x1+w,y2-w,x1,y2),fill=hi) if edge else None
    d.polygon((x2,y2,x1,y2,x1+w,y2-w,x2-w,y1+w,x2,y1),fill=lo) if edge else None
    if isinstance(fill,Image.Image): im.paste(fill.resize((x2-x1-2*w,y2-y1-2*w),Image.LANCZOS),(x1+w,y1+w))
    elif fill: d.rectangle((x1+w,y1+w,x2-w,y2-w),fill=fill+(255,))
def orb(im,cx,cy,r,key):
    k,hi,lo=ORB[key]; hi,lo=rgb(hi),rgb(lo); R=r*S; y,x=np.mgrid[-R:R,-R:R].astype('float32')/R; q=np.hypot(x,y); g=np.clip(np.hypot(x+.35,y+.42)/1.35,0,1)
    a=np.stack([hi[i]+(lo[i]-hi[i])*g for i in range(3)],-1); a+=np.clip(1-np.hypot(x+.38,y+.5)/.42,0,1)[...,None]*120
    al=np.clip((1-q)*R,0,1)*255; o=Image.fromarray(np.dstack([np.clip(a,0,255),al]).astype('uint8'),'RGBA'); d=ImageDraw.Draw(im,'RGBA'); X,Y=int(cx*S),int(cy*S)
    d.ellipse((X-R-3*S,Y-R-3*S,X+R+3*S,Y+R+3*S),fill=(20,12,6,255)); d.ellipse((X-R-2*S,Y-R-2*S,X+R+2*S,Y+R+2*S),fill=(238,214,150,255)); im.paste(o,(X-R,Y-R),o)
    f=_font(KAN,int(r*1.12*S)); d.text((X,Y-1*S),k,font=f,fill='#fff',anchor='mm',stroke_width=2*S,stroke_fill=mix(lo,(0,0,0),.55))
    f=_font(['LiberationSans-Bold.ttf','DejaVuSans-Bold.ttf'],int(8.6*S)); d.text((X,Y-R+5*S),key,font=f,fill='#fff',anchor='mm',stroke_width=S,stroke_fill=mix(lo,(0,0,0),.6))
def star(im,cx,cy,r):
    d=ImageDraw.Draw(im,'RGBA'); X,Y,R=cx*S,cy*S,r*S
    d.ellipse((X-R,Y-R,X+R,Y+R),fill=(70,10,4,255)); d.ellipse((X-R+S,Y-R+S,X+R-S,Y+R-S),fill=(214,60,20,255)); d.ellipse((X-R*.75,Y-R*.86,X+R*.45,Y+R*.1),fill=(255,150,80,120))
    p=[(X+math.cos(math.radians(-90+36*i))*(R*.80 if i%2==0 else R*.34),Y+math.sin(math.radians(-90+36*i))*(R*.80 if i%2==0 else R*.34)) for i in range(10)]; d.polygon(p,fill=(255,226,96,255),outline=(150,60,0,255))
def runs(t,f,s):
    out=[]
    for ch in t:
        k=s if 0xE900<=ord(ch)<0xE980 else f
        if out and out[-1][1] is k: out[-1][0]+=ch
        else: out.append([ch,k])
    return out
def width(t,f,s): return sum(k.getlength(x) for x,k in runs(t,f,s))
def write(d,x,y,t,f,s,fill):
    for part,k in runs(t,f,s): d.text((x,y),part,font=k,fill=fill,anchor='ls'); x+=k.getlength(part)
def smallcaps(im,x,y,w,t,size,fill,edge):  #name: first letters bigger
    d=ImageDraw.Draw(im)
    def parts(z):
        big,sm=_font(NAME,int(z*S)),_font(NAME,int(z*.80*S)); return [(c.upper(),big if (i==0 or t[i-1] in ' -&/:' or not c.islower()) else sm) for i,c in enumerate(t)]
    z=size; p=parts(z); L=sum(f.getlength(c) for c,f in p); k=min(1,w*S/L); lay=Image.new('RGBA',(int(L)+20*S,int(size*1.6*S)),(0,0,0,0)); e=ImageDraw.Draw(lay); X=8*S
    for c,f in p: e.text((X,size*1.15*S),c,font=f,fill=fill,anchor='ls',stroke_width=int(1.2*S),stroke_fill=edge); X+=f.getlength(c)
    if k<1: lay=lay.resize((int(lay.width*k),lay.height),Image.LANCZOS)   #a long name is squeezed, like on a real card
    im.paste(lay,(int(x*S)-8*S,int(y*S-size*1.15*S)),lay)
def wrap(t,f,s,w):
    lines=[]
    for para in t.replace('\r','').split('\n'):
        line=''
        for word in para.split(' '):
            n=(line+' '+word).strip()
            if line and width(n,f,s)>w: lines.append(line); line=word
            else: line=n
        lines.append(line)
    while lines and not lines[-1]: lines.pop()
    return lines
def make(art,out,kind,name,atk=None,defe=None,level=0,line='',text='',focus=(.5,.42),quality=93):
    text=text.replace('★','Level ')
    c1,c2,mo,word=LOOK[kind]; a,b=rgb(c1),rgb(c2); seed=sum(map(ord,kind)); mon=atk is not None
    card=Image.new('RGB',(W*S,H*S),(8,6,8)); mask=Image.new('L',card.size,0); ImageDraw.Draw(mask).rounded_rectangle((15*S,15*S,(W-15)*S,(H-15)*S),9*S,fill=255); card.paste(body(kind,seed),(0,0),mask)
    d=ImageDraw.Draw(card,'RGBA'); d.rounded_rectangle((15*S,15*S,(W-15)*S,(H-15)*S),9*S,outline=mix(a,(255,255,255),.45)+(200,),width=2*S); d.rounded_rectangle((18*S,18*S,(W-18)*S,(H-18)*S),7*S,outline=(0,0,0,130),width=2*S)
    metal=(222,196,128) if kind not in('blind','neutral','leader') else (206,208,224)
    #name bar + orb
    bevel(card,(36,36,W-36,92),None,edge=metal); x1,y1,x2,y2=[int(k*S) for k in (41,41,W-41,87)]
    plate=body(kind,seed+7).resize((x2-x1,y2-y1)); plate=Image.blend(plate,Image.new('RGB',plate.size,mix(rgb('#2a2264') if kind[:3]=='two' else a,(255,255,255),.22)),.35); card.paste(plate,(x1,y1))
    dark=kind in('normal','neutral','arms','pyramid'); smallcaps(card,50,77,470,name,37,'#160c06' if dark else '#ffffff',(255,246,214,150) if dark else (16,8,10,255))
    typ=line.split(' '); st=not mon
    orb(card,W-66,64,23,(('TRAP' if 'Trap' in line else 'SPELL') if st else (typ[0] if typ and typ[0] in ORB else 'DARK')))
    #stars or kind of Spell/Trap
    if mon:
        n=min(level,12)
        for i in range(n): star(card,W-62-i*32,115,14)
    else:
        t='[ %s Card ]'%(line or 'Spell'); f=_font(BOLD,int(24*S)); d=ImageDraw.Draw(card); d.text(((W-46)*S,121*S),t,font=f,fill='#fff',anchor='rs',stroke_width=2*S,stroke_fill='#140a08')
    #art
    aw=470; ax=(W-aw)//2; ay=145
    im=(Image.open(art) if not isinstance(art,Image.Image) else art).convert('RGB'); k=min(im.width,im.height); x=min(max(int(im.width*focus[0]-k/2),0),im.width-k); y=min(max(int(im.height*focus[1]-k/2),0),im.height-k)
    bevel(card,(ax-9,ay-9,ax+aw+9,ay+aw+9),im.crop((x,y,x+k,y+k)),edge=metal,width=9,r=2)
    #family word and number
    f=_font(BOLD,int(16*S)); d=ImageDraw.Draw(card); y=ay+aw+27
    if word and kind not in('normal','effect'): d.text(((ax-6)*S,y*S),word.upper(),font=f,fill='#fff',anchor='ls',stroke_width=2*S,stroke_fill='#140a08')
    num=os.path.splitext(os.path.basename(str(out)))[0]
    d.text(((ax+aw+6)*S,y*S),'BY-'+num[-4:] if num.isdigit() else 'BY',font=f,fill='#fff',anchor='rs',stroke_width=2*S,stroke_fill='#140a08')
    #text box
    top,bot=650,H-46; bevel(card,(36,top,W-36,bot),None,edge=metal); x1,y1,x2,y2=[int(k*S) for k in (41,top+5,W-41,bot-5)]
    pap=noise(x2-x1,y2-y1,3)[...,None]; base=np.array(mix((250,242,220),a,.10))[None,None,:]; card.paste(Image.fromarray(np.clip(base*(.90+.16*pap),0,255).astype('uint8')),(x1,y1)); d=ImageDraw.Draw(card)
    y=top+29
    if mon:
        f=_font(BOLD,int(22*S)); t='[ '+' / '.join(z for z in (' '.join(typ[1:]) if typ and typ[0] in ORB else line,word if kind not in('normal','effect') else None,'Normal' if kind=='normal' else 'Effect') if z)+' ]'; d.text((50*S,y*S),t,font=f,fill='#1a0f08',anchor='ls'); y+=6
    else: y=top+10
    end=bot-(42 if mon else 12); size=23
    while True:
        f,s=_font(TEXT,int(size*S)),_font(SYM,int(size*.86*S)); ls=wrap(text,f,s,(W-104)*S); lh=size*1.10
        if len(ls)*lh<=end-y or size<=11: break
        size-=.5
    ty=y+lh*.86
    for l in ls:
        if ty>end+4: break
        write(d,50*S,ty*S,l,f,s,'#1a0f08'); ty+=lh
    if mon:
        d.line((50*S,(bot-37)*S,(W-50)*S,(bot-37)*S),fill='#3a261a',width=2*S); f=_font(BOLD,int(28*S)); v='ATK / %s    DEF / %s'%(atk,defe); d.text(((W-50)*S,(bot-12)*S),v,font=f,fill='#1a0f08',anchor='rs')
    #bottom line
    f=_font(BOLD,int(15*S)); d.text((40*S,(H-24)*S),num if num.isdigit() else '',font=f,fill='#fff',anchor='ls',stroke_width=int(1.5*S),stroke_fill='#140a08'); d.text(((W-40)*S,(H-24)*S),'Bilel && Yugi',font=f,fill='#fff',anchor='rs',stroke_width=int(1.5*S),stroke_fill='#140a08')
    card.resize((W,H),Image.LANCZOS).save(out,quality=quality,subsampling=0)

def symbol(ch,size,top='#fff6d8',bot='#dfb24a'):  #an ability symbol in gold
    n=int(size*S); f=_font(SYM,n); m=Image.new('L',(n,n),0); ImageDraw.Draw(m).text((n/2,n/2),ch,font=f,fill=255,anchor='mm'); box=m.getbbox()
    if box: m=m.crop(box); k=n/max(m.size); m=m.resize((max(1,int(m.width*k)),max(1,int(m.height*k))),Image.LANCZOS)
    a,b=rgb(top),rgb(bot); g=np.linspace(0,1,m.height)[:,None,None]; c=np.repeat(np.array(a)+(np.array(b)-np.array(a))*g,m.width,1).astype('uint8'); o=Image.fromarray(c).convert('RGBA'); o.putalpha(m); return o
def make_vex(art,out,name,atk,defe,level,line,abilities,text='',normal=False,over=None,over_at=(400,385),over_size=520,focus=(.5,.42),quality=93):
    """abilities = [(symbol character, times per turn, 'target words'), ...] 1 to 5.  normal=True: the text is the story, in italics."""
    kind='leader'; a=rgb(LOOK[kind][0]); seed=sum(map(ord,kind)); typ=line.split(' ')
    card=Image.new('RGB',(W*S,H*S),(8,6,8)); mask=Image.new('L',card.size,0); ImageDraw.Draw(mask).rounded_rectangle((15*S,15*S,(W-15)*S,(H-15)*S),9*S,fill=255); card.paste(body(kind,seed),(0,0),mask)
    d=ImageDraw.Draw(card,'RGBA'); d.rounded_rectangle((15*S,15*S,(W-15)*S,(H-15)*S),9*S,outline=mix(a,(255,255,255),.45)+(200,),width=2*S); d.rounded_rectangle((18*S,18*S,(W-18)*S,(H-18)*S),7*S,outline=(0,0,0,130),width=2*S)
    metal=(206,208,224); bevel(card,(36,36,W-36,92),None,edge=metal); x1,y1,x2,y2=[int(k*S) for k in (41,41,W-41,87)]
    p=body(kind,seed+7).resize((x2-x1,y2-y1)); card.paste(Image.blend(p,Image.new('RGB',p.size,mix(a,(255,255,255),.22)),.35),(x1,y1)); smallcaps(card,50,77,470,name,37,'#ffffff',(16,8,10,255)); orb(card,W-66,64,23,typ[0] if typ[0] in ORB else 'DARK')
    im=(Image.open(art) if not isinstance(art,Image.Image) else art).convert('RGB'); r=434/470.; k=min(im.width/r,im.height); w,h=int(k*r),int(k); x=min(max(int(im.width*focus[0]-w/2),0),im.width-w); y=min(max(int(im.height*focus[1]-h/2),0),im.height-h)
    bevel(card,(123,136,575,624),im.crop((x,y,x+w,y+h)),edge=metal,width=9,r=2)
    top,bot=637,H-46; bevel(card,(36,top,W-36,bot),None,edge=metal); x1,y1,x2,y2=[int(k*S) for k in (41,top+5,W-41,bot-5)]
    pap=noise(x2-x1,y2-y1,3)[...,None]; base=np.array(mix((250,242,220),a,.10))[None,None,:]; card.paste(Image.fromarray(np.clip(base*(.90+.16*pap),0,255).astype('uint8')),(x1,y1))
    if over:
        o=(Image.open(over) if not isinstance(over,Image.Image) else over).convert('RGBA'); k=over_size*S/max(o.size); o=o.resize((int(o.width*k),int(o.height*k)),Image.LANCZOS); keep=card.copy(); card.paste(o,(int(over_at[0]*S-o.width/2),int(over_at[1]*S-o.height/2)),o)
        for b in ((0,0,W,94),(0,0,17,H),(W-17,0,W,H),(0,top,W,H)): q=tuple(int(v*S) for v in b); card.paste(keep.crop(q),q[:2])   #name, border and text stay on top
    for i in range(min(level,12)): star(card,W-62-i*32,115,14)
    h,g=88,8
    for i,(ch,n,target) in enumerate(abilities[:5]):
        y=136+i*(h+g); size=19
        while True:   #the target in 2 or 3 short lines on a ribbon that enters the picture
            f=_font(BOLD,int(size*S)); ls=wrap(target,f,f,(128 if len(target)<34 else 168)*S)
            if len(ls)*(size+1)<=h-26 or size<=12: break
            size-=1
        w=max(f.getlength(t) for t in ls)/S; lay=Image.new('RGBA',card.size,(0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle([int(v*S) for v in (100,y+12,128+w,y+h-12)],8*S,fill=(18,11,40,205),outline=metal+(255,),width=int(1.5*S)); card.paste(lay,(0,0),lay); d=ImageDraw.Draw(card)
        for j,t in enumerate(ls): d.text((120*S,(y+h/2+(j-(len(ls)-1)/2)*(size+1))*S),t,font=f,fill='#fff',anchor='lm')
        d=ImageDraw.Draw(card,'RGBA'); b=[int(v*S) for v in (36,y,114,y+h)]; d.rounded_rectangle((b[0]-S,b[1]-S,b[2]+S,b[3]+S),9*S,fill=(8,5,14,255)); d.rounded_rectangle(b,8*S,fill=metal+(255,)); d.rounded_rectangle((b[0]+S,b[1]+S,b[2],b[3]),8*S,fill=(112,104,150,255))
        q=[b[0]+3*S,b[1]+3*S,b[2]-3*S,b[3]-3*S]; z=np.linspace(0,1,q[3]-q[1])[:,None,None]; c=np.array((66,48,122)); e=np.array((20,14,42)); fc=Image.fromarray(np.repeat(c+(e-c)*z,q[2]-q[0],1).astype('uint8')); m=Image.new('L',fc.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,fc.width-1,fc.height-1),6*S,fill=255); card.paste(fc,(q[0],q[1]),m)
        ic=symbol(ch,44); card.paste(ic,(int(75*S-ic.width/2),int((y+32)*S-ic.height/2)),ic); ImageDraw.Draw(card).text((75*S,(y+h-10)*S),'\u00d7%d'%n,font=_font(BOLD,int(25*S)),fill='#fff',anchor='ms')
    d=ImageDraw.Draw(card); d.text((50*S,(top+28)*S),'[ %s / Vex / %s ]'%(' '.join(typ[1:]) if typ[0] in ORB else line,'Normal' if normal else 'Effect'),font=_font(BOLD,int(22*S)),fill='#1a0f08',anchor='ls')
    text=text.replace('★','Level ').strip(); y=top+35; end=bot-42; size=23; names=['LiberationSerif-Italic.ttf']+TEXT if normal else TEXT
    while True:
        f,s=_font(names,int(size*S)),_font(SYM,int(size*.86*S)); ls=wrap(text,f,s,(W-104)*S); lh=size*1.10
        if len(ls)*lh<=end-y or size<=11: break
        size-=.5
    ty=y+lh*.86
    for l in ls: write(d,50*S,ty*S,l,f,s,'#1a0f08'); ty+=lh
    d.line((50*S,(bot-37)*S,(W-50)*S,(bot-37)*S),fill='#3a261a',width=2*S); d.text(((W-50)*S,(bot-12)*S),'ATK / %s    DEF / %s'%(atk,defe),font=_font(BOLD,int(28*S)),fill='#1a0f08',anchor='rs')
    num=os.path.splitext(os.path.basename(str(out)))[0]; f=_font(BOLD,int(15*S)); d.text((40*S,(H-24)*S),num if num.isdigit() else '',font=f,fill='#fff',anchor='ls',stroke_width=int(1.5*S),stroke_fill='#140a08'); d.text(((W-40)*S,(H-24)*S),'Bilel && Yugi',font=f,fill='#fff',anchor='rs',stroke_width=int(1.5*S),stroke_fill='#140a08')
    card.resize((W,H),Image.LANCZOS).save(out,quality=quality,subsampling=0)
