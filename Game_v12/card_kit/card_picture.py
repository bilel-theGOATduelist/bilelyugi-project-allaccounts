#!/usr/bin/env python3
"""BILEL&&YUGI - CARD PICTURE MAKER v1 (CLAUDE-LEAD, 2026-12-28).  Needs only Python + Pillow.
Turns ANY picture (drawing, photo, AI art) into a finished card picture 632x921 in the style of the game.
  from card_picture import make;  make('art.png','900001000.jpg',kind='leader',name='...',atk=2400,defe=2200,level=7,line='FIRE Dragon',text='...')
kind: normal effect summa spell trap leader.  focus=(x,y) = the point of the art to keep when it is cropped (0-1, default the middle, a bit high)."""
import os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__))
def _font(names,size):
    for n in names:
        for d in (HERE+'/fonts/','','/usr/share/fonts/truetype/dejavu/'):
            try: return ImageFont.truetype(d+n,size)
            except OSError: pass
    return ImageFont.load_default(size)
BOLD=['DejaVuSans-Bold.ttf']; REG=['DejaVuSans.ttf']; SYM=['bilelyugi-symbols.ttf']
#     frame light, frame dark, plate, text of the type
LOOK={'normal':('#f0d79a','#7a5a22','#221a0e','MONSTER'),'effect':('#eda878','#7d3f1c','#22130b','EFFECT MONSTER'),'summa':('#ff8f94','#7c1226','#24080f','SUMMA MONSTER'),
      'spell':('#8fe0c8','#14614f','#0a1d1a','SPELL'),'trap':('#f0a0cc','#75204f','#220c19','TRAP'),'leader':('#d8cdf5','#4a3a86','#171226','VEX LEADER')}
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def gradient(size,a,b,diag=True):
    w,h=size; g=Image.new('RGB',(2,2)); m=tuple((x+y)//2 for x,y in zip(a,b))
    g.putpixel((0,0),a); g.putpixel((1,0),m if diag else a); g.putpixel((0,1),m if diag else b); g.putpixel((1,1),b); return g.resize(size,Image.BILINEAR)
def rounded(size,r):
    m=Image.new('L',(size[0]*2,size[1]*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,size[0]*2-1,size[1]*2-1),r*2,fill=255); return m.resize(size,Image.LANCZOS)
def paste(card,img,xy,r): card.paste(img,xy,rounded(img.size,r))
def runs(t,f,s):  #text with the symbols of the game (U+E900..) in their own font
    out=[]
    for ch in t:
        k=s if 0xE900<=ord(ch)<0xE920 else f
        if out and out[-1][1] is k: out[-1][0]+=ch
        else: out.append([ch,k])
    return out
def width(t,f,s): return sum(k.getlength(x) for x,k in runs(t,f,s))
def write(d,x,y,t,f,s,fill,shadow=True):
    for part,k in runs(t,f,s):
        if shadow: d.text((x+2,y+2),part,font=k,fill='#000',anchor='lm')
        d.text((x,y),part,font=k,fill=fill,anchor='lm'); x+=k.getlength(part)
def fit(t,names,size,w,least=14):
    while size>least and width(t,_font(names,size),_font(SYM,size))>w: size-=1
    return _font(names,size),_font(SYM,size),size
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
def make(art,out,kind,name,atk=None,defe=None,level=0,line='',text='',focus=(.5,.42),quality=92):
    light,dark,plate,label=LOOK[kind]; W,H=632,921; card=Image.new('RGB',(W,H),'#07060b')
    paste(card,gradient((W-14,H-14),rgb(light),rgb(dark)),(7,7),20)
    inner=(W-36,H-36); base=Image.new('RGB',inner,rgb(plate)); base.paste(gradient(inner,tuple(min(255,c+22) for c in rgb(plate)),rgb(plate),False)); paste(card,base,(18,18),14)
    d=ImageDraw.Draw(card)
    #name bar
    f,s,_=fit(name.upper(),BOLD,33,W-76); write(d,36,52,name.upper(),f,s,'#ffffff')
    #level stars
    aw,ah,ax,ay=W-72,502,36,112
    if level:
        n=min(level,12); st=_font(REG,27)
        for i in range(n): d.text((W-42-i*29,95),'★',font=st,fill='#ffd45e',anchor='rm',stroke_width=1,stroke_fill='#5a3a00')
        ay=116
    #art
    im=Image.open(art) if not isinstance(art,Image.Image) else art
    im=im.convert('RGB'); r=max(aw/im.width,ah/im.height); im=im.resize((max(aw,round(im.width*r)),max(ah,round(im.height*r))),Image.LANCZOS)
    x=min(max(round(im.width*focus[0]-aw/2),0),im.width-aw); y=min(max(round(im.height*focus[1]-ah/2),0),im.height-ah); im=im.crop((x,y,x+aw,y+ah))
    paste(card,gradient((aw+8,ah+8),rgb(light),rgb(dark)),(ax-4,ay-4),10); paste(card,im,(ax,ay),7)
    #type line
    y=ay+ah+24; t=' / '.join(x for x in ((label,line) if kind in('spell','trap') else (line,label)) if x); f,s,_=fit(t,BOLD,20,W-80); d=ImageDraw.Draw(card); write(d,38,y,t,f,s,light)
    #text box
    top=y+20; bottom=H-(78 if atk is not None else 36); box=Image.new('RGB',(W-72,bottom-top),'#f3ead6' if kind!='leader' else '#e9e2f7'); paste(card,box,(36,top),8); d=ImageDraw.Draw(card)
    size=23
    while True:
        f,s=_font(REG,size),_font(SYM,size); ls=wrap(text,f,s,W-104); lh=size*1.24
        if len(ls)*lh<=bottom-top-16 or size<=12: break
        size-=1
    ty=top+10+lh/2
    for l in ls:
        if ty+lh/2>bottom: break
        write(d,52,ty,l,f,s,'#1c1420',False); ty+=lh
    if atk is not None:
        f=_font(BOLD,34); write(d,40,H-48,'ATK %s'%atk,f,f,'#ffb59c'); v='DEF %s'%defe; write(d,W-40-f.getlength(v),H-48,v,f,f,'#a9d0ff')
    card.save(out,quality=quality)
