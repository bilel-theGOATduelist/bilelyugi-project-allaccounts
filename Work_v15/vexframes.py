# CLAUDE-LEAD, 2026-12-31: 3 propositions for the frame of the Vex monsters = the boxes of v13 + the body of a duel card. Frames only, the drawings are the placeholders of v13.
import sys,subprocess,os
sys.path[:0]=['/home/claude/v11/kit','/home/claude/v11/src']
import numpy as np
from PIL import Image,ImageDraw
import card_picture as cp
from card_picture import *
from assets import ICON
from leaders import LEADERS,ORDER,words
import art,art2
KEY={'manifest':'manifest','vex_block':'block','chpos':'chpos','swap':'swap','vex_attack':'attack'}
SHORT={'manifest':'Manifest','vex_block':'Vex Block','chpos':'Position','swap':'Swap','vex_attack':'Vex Attack'}
ATT={1:'EARTH',2:'WATER',4:'FIRE',8:'WIND',16:'LIGHT',32:'DARK'}
_c={}
def icon(k,size,top='#fff6d8',bot='#dfb24a'):
    q=(k,size,top)
    if q not in _c:
        svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><linearGradient id="g" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs><path d="%s" fill="url(#g)"/></svg>'%(top,bot,ICON[KEY[k]][1])
        open('/tmp/_i.svg','w').write(svg); subprocess.run(['rsvg-convert','-w',str(int(size*S)),'/tmp/_i.svg','-o','/tmp/_i.png'],check=True); _c[q]=Image.open('/tmp/_i.png').convert('RGBA')
    return _c[q]
def tile(card,x,y,w,h,l,k,word=None,horizontal=False,isz=None):   #one ability box: pressed metal edge, dark violet inside, gold symbol, xN
    d=ImageDraw.Draw(card,'RGBA'); b=[int(v*S) for v in (x,y,x+w,y+h)]
    d.rounded_rectangle((b[0]-S,b[1]-S,b[2]+S,b[3]+S),9*S,fill=(8,5,14,255)); d.rounded_rectangle(b,8*S,fill=(206,208,224,255)); d.rounded_rectangle((b[0]+S,b[1]+S,b[2],b[3]),8*S,fill=(112,104,150,255));
    i=[b[0]+3*S,b[1]+3*S,b[2]-3*S,b[3]-3*S]; g=np.linspace(0,1,i[3]-i[1])[:,None,None]; a=np.array((66,48,122)); z=np.array((20,14,42)); f=Image.fromarray(np.repeat((a+(z-a)*g),i[2]-i[0],1).astype('uint8')); m=Image.new('L',f.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,f.width-1,f.height-1),6*S,fill=255); card.paste(f,(i[0],i[1]),m)
    n='×%d'%l['ab'][k][0]; d=ImageDraw.Draw(card)
    if horizontal:
        s=isz or h*.72; ic=icon(k,s); card.paste(ic,(int((x+7)*S),int((y+(h-s)/2)*S)),ic); d.text(((x+w-9)*S,(y+h/2)*S),n,font=_f(BOLD,h*.52),fill='#fff',anchor='rm')
    else:
        s=isz or min(w*.72,h*.52); ic=icon(k,s); top=y+(6 if word else 7); card.paste(ic,(int((x+(w-s)/2)*S),int(top*S)),ic)
        fs=h*(.25 if word else .29); ny=top+s+fs*.98; d.text(((x+w/2)*S,ny*S),n,font=_f(BOLD,fs),fill='#fff',anchor='ms')
        if word:
            f=_f(BOLD,15); lines=wrap(word,f,f,(w-8)*S); yy=ny+19
            for t in lines:
                ff=f
                if f.getlength(t)>(w-8)*S: ff=_f(BOLD,15*(w-8)*S/f.getlength(t))
                d.text(((x+w/2)*S,yy*S),t,font=ff,fill='#ffe6a6',anchor='ms'); yy+=15.5
def _f(names,size): return cp._font(names,int(size*S))
def shell(l,art_box,paper_top,paper=True):   #body, name bar, orb, stars, art, paper
    kind='leader'; c1,c2,_,_=LOOK[kind]; a=rgb(c1); card=Image.new('RGB',(W*S,H*S),(8,6,8)); mask=Image.new('L',card.size,0); ImageDraw.Draw(mask).rounded_rectangle((15*S,15*S,(W-15)*S,(H-15)*S),9*S,fill=255); seed=sum(map(ord,kind)); card.paste(body(kind,seed),(0,0),mask)
    d=ImageDraw.Draw(card,'RGBA'); d.rounded_rectangle((15*S,15*S,(W-15)*S,(H-15)*S),9*S,outline=mix(a,(255,255,255),.45)+(200,),width=2*S); d.rounded_rectangle((18*S,18*S,(W-18)*S,(H-18)*S),7*S,outline=(0,0,0,130),width=2*S)
    metal=(206,208,224); bevel(card,(36,36,W-36,92),None,edge=metal); x1,y1,x2,y2=[int(k*S) for k in (41,41,W-41,87)]
    p=body(kind,seed+7).resize((x2-x1,y2-y1)); card.paste(Image.blend(p,Image.new('RGB',p.size,mix(a,(255,255,255),.22)),.35),(x1,y1)); smallcaps(card,50,77,470,'Vex Leader '+l['n'],37,'#ffffff',(16,8,10,255)); orb(card,W-66,64,23,ATT[l['attr']])
    for i in range(7): star(card,W-62-i*32,115,14)
    cr,t,x,m,dk,bk,_=art.C[l['n']]; art2.scene(cr,x,m,dk,bk,l['id'],'/tmp/_s.png',scale=.94); im=Image.open('/tmp/_s.png').convert('RGB')
    ax1,ay1,ax2,ay2=art_box; r=(ax2-ax1)/(ay2-ay1); k=min(im.width,im.height); im=im.crop(((im.width-k)//2,(im.height-k)//2,(im.width+k)//2,(im.height+k)//2))
    im=im.crop((0,int(k*(1-1/r)*.35),k,int(k*(1-1/r)*.35)+int(k/r))) if r>1 else im.crop((int(k*(1-r)/2),0,int(k*(1+r)/2),k))
    bevel(card,(ax1-9,ay1-9,ax2+9,ay2+9),im,edge=metal,width=9,r=2)
    if paper:
        bevel(card,(36,paper_top,W-36,H-46),None,edge=metal); x1,y1,x2,y2=[int(k*S) for k in (41,paper_top+5,W-41,H-51)]; pap=noise(x2-x1,y2-y1,3)[...,None]; base=np.array(mix((250,242,220),a,.10))[None,None,:]; card.paste(Image.fromarray(np.clip(base*(.90+.16*pap),0,255).astype('uint8')),(x1,y1))
    f=_f(BOLD,15); d=ImageDraw.Draw(card); d.text((40*S,(H-24)*S),str(l['id']),font=f,fill='#fff',anchor='ls',stroke_width=int(1.5*S),stroke_fill='#140a08'); d.text(((W-40)*S,(H-24)*S),'Bilel && Yugi',font=f,fill='#fff',anchor='rs',stroke_width=int(1.5*S),stroke_fill='#140a08')
    return card
def foot(card,l,typeline_y=None):
    d=ImageDraw.Draw(card); bot=H-46
    if typeline_y: d.text((50*S,typeline_y*S),'[ %s / Vex / Effect ]'%l['race'][0],font=_f(BOLD,22),fill='#1a0f08',anchor='ls')
    d.line((50*S,(bot-37)*S,(W-50)*S,(bot-37)*S),fill='#3a261a',width=2*S); d.text(((W-50)*S,(bot-12)*S),'ATK / %s    DEF / %s'%(l['atk'],l['df']),font=_f(BOLD,28),fill='#1a0f08',anchor='rs')
def paragraph(card,t,y,end,size=23):
    d=ImageDraw.Draw(card)
    while True:
        f=_f(TEXT,size); s=cp._font(SYM,int(size*.86*S)); ls=wrap(t,f,s,(W-104)*S); lh=size*1.1
        if len(ls)*lh<=end-y or size<11: break
        size-=.5
    ty=y+lh*.86
    for q in ls: write(d,50*S,ty*S,q,f,s,'#1a0f08'); ty+=lh
def short(k,rule):
    n,me,(w,_)=rule
    if k=='swap': return '2 monsters'
    w=w.replace('★','Lv ').replace(' or lower','−').replace(' or higher','+').replace('Defense Position','Defense').replace('−',' or less').replace('+',' or more')
    if w=='any monster': return 'itself / any' if me else 'any other'
    return ('itself / ' if me else '')+w
def abil(l): return [k for k in ORDER if k in l['ab']]
def full(l): return '\n'.join('%s %s: %s.'%(chr(ICON[KEY[k]][0]),{'chpos':'Change Position','swap':'Swap Zones'}.get(k,SHORT[k]),words(k,l['ab'][k]).replace('★','Level ')) for k in abil(l))
EX='When this card is Vex-Set: Draw 1 card.'
def A(l,own=''):   #boxes in a row between picture and text (the order of v13)
    c=shell(l,(81,145,551,488),628); ab=abil(l); w,g=94,7; x=(W-(len(ab)*w+(len(ab)-1)*g))/2
    for i,k in enumerate(ab): tile(c,x+i*(w+g),503,w,118,l,k,isz=66)
    foot(c,l,656); paragraph(c,full(l)+('\n'+own if own else ''),663,H-46-42,21); return c
def B(l,own=''):   #square picture of a real card, the boxes are INSIDE the text box and say everything
    c=shell(l,(81,145,551,615),637); ab=abil(l); n=len(ab); g=7; w=min(120,(W-100-(n-1)*g)/n); x=(W-(n*w+(n-1)*g))/2; foot(c,l,663)
    for i,k in enumerate(ab): tile(c,x+i*(w+g),672,w,158,l,k,short(k,l['ab'][k]),isz=66)
    return c
def C(l,own=''):   #boxes in a column on the side of the picture, like the scales of a Pendulum card: the whole text box stays free
    c=shell(l,(132,145,566,615),637); ab=abil(l); h,g=88,8; y=145-9;
    for i,k in enumerate(ab): tile(c,36,y+i*(h+g),78,h,l,k)
    foot(c,l,665); paragraph(c,full(l)+('\n'+own if own else ''),672,H-46-42,21); return c
if __name__=='__main__':
    by={l['n']:l for l in LEADERS}; out='/home/claude/out15'; os.makedirs(out,exist_ok=True); cw,ch=474,691
    f=lambda z,b=1: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'%('Bold' if b else 'Regular'),z)
    old=Image.open('/home/claude/keep/files_v13/expansions/pics/900000031.jpg').convert('RGB')
    rows=[('v13','The boxes you liked',None),('A','Boxes under the picture',A),('B','Boxes inside the text box',B),('C','Boxes on the side',C)]
    M=Image.new('RGB',(4*(cw+36)+36,ch*2+360),'#1b1824'); d=ImageDraw.Draw(M)
    for i,(n,t,fn) in enumerate(rows):
        x=36+i*(cw+36); d.text((x,24),n,font=f(60),fill='#ffd76a'); d.text((x+(130 if i==0 else 62),46),t,font=f(29),fill='#fff')
        g=fn(by['Gamma']).resize((W,H),Image.LANCZOS) if fn else old; a5=(fn(by['Alpha']) if fn else Image.open('/home/claude/keep/files_v13/expansions/pics/900000021.jpg').convert('RGB')).resize((W,H),Image.LANCZOS)
        if fn: g.save('%s/vex_%s.png'%(out,n)); a5.save('%s/vex5_%s.png'%(out,n))
        M.paste(g.resize((cw,ch),Image.LANCZOS),(x,106)); M.paste(a5.resize((cw,ch),Image.LANCZOS),(x,106+ch+24))
        yy=106+2*ch+48; M.paste(g.resize((124,181),Image.LANCZOS),(x,yy)); M.paste(a5.resize((124,181),Image.LANCZOS),(x+140,yy)); d.text((x+280,yy+60),'small',font=f(24,0),fill='#b8b2c8'); d.text((x+280,yy+90),'size',font=f(24,0),fill='#b8b2c8')
    M.save(out+'/Vex_Frame_Options_v1.png'); print(M.size)
