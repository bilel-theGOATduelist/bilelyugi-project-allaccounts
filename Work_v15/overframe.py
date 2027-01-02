# frame C with overframe art: the creature (a picture with a transparent background) comes out of its window; boxes, name and text stay readable on top
import sys,subprocess,os
import vexframes as vf
from vexframes import *
from assets import path
def creature(l,px,extra=1.0):
    cr,t,a,m,dk,bk,_=art.C[l['n']]; p=path(cr)
    v='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-40 -40 592 592"><defs><linearGradient id="cr" x1=".1" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="%s"/><stop offset=".72" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient><filter id="sh" x="-20%%" y="-20%%" width="150%%" height="150%%"><feGaussianBlur stdDeviation="9"/></filter></defs><path d="%s" transform="translate(10,14)" fill="#000" filter="url(#sh)" opacity=".75"/><path d="%s" fill="%s" stroke="%s" stroke-width="14" stroke-linejoin="round"/><path d="%s" fill="url(#cr)"/></svg>'%(a,m,dk,p,p,dk,dk,p)
    open('/tmp/_o.svg','w').write(v); subprocess.run(['rsvg-convert','-w',str(int(px*S)),'/tmp/_o.svg','-o','/tmp/_o.png'],check=True); return Image.open('/tmp/_o.png').convert('RGBA')
def over(l,px,cx,cy):
    sc=art2.scene; art2.scene=lambda ic,a,m,dk,bk,seed,out,**k: backdrop(a,m,dk,bk,seed,out)
    c=shell(l,(132,145,566,615),637); art2.scene=sc
    im=creature(l,px); lay=Image.new('RGBA',c.size,(0,0,0,0)); lay.paste(im,(int((cx-px/2)*S),int((cy-px/2)*S))); 
    keep=c.copy(); c.paste(lay,(0,0),lay)
    #name bar, border and text box stay on top
    for b in ((34,34,W-34,94),(0,0,W,18),(0,H-20,W,H),(0,0,17,H),(W-17,0,W,H)): q=tuple(int(k*S) for k in b); c.paste(keep.crop(q),q[:2])
    top=662; q=(34*S,top*S,(W-34)*S,(H-20)*S); c.paste(keep.crop(q),q[:2])
    for i in range(7): star(c,W-62-i*32,115,14)
    ab=abil(l); h,g=88,8
    for i,k in enumerate(ab): tile(c,36,136+i*(h+g),78,h,l,k)
    foot(c,l,665+12); paragraph(c,full(l),684,H-46-42,20); return c
def backdrop(a,m,dk,bk,seed,out):
    import random; rnd=random.Random(seed)
    v='<svg xmlns="http://www.w3.org/2000/svg" viewBox="48 122 746 730"><defs><radialGradient id="bg" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="%s"/><stop offset=".45" stop-color="%s" stop-opacity=".75"/><stop offset="1" stop-color="%s"/></radialGradient></defs><rect x="48" y="122" width="746" height="730" fill="%s"/><rect x="48" y="122" width="746" height="730" fill="url(#bg)"/>'%(m,m,dk,dk)+art.back(bk,a,m,rnd)+'</svg>'
    open('/tmp/_s.svg','w').write(v); subprocess.run(['rsvg-convert','-w','1120','/tmp/_s.svg','-o',out],check=True)
if __name__=='__main__':
    by={l['n']:l for l in LEADERS}; f=lambda z: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',z)
    M=Image.new('RGB',(3*W+120,H+110),'#1b1824'); d=ImageDraw.Draw(M)
    for i,(t,im) in enumerate((('C: normal art',C(by['Epsilon'])),('C: overframe art',over(by['Epsilon'],640,352,372)),('C: overframe art, 5 boxes',over(by['Alpha'],640,356,372)))):
        x=30+i*(W+30); d.text((x,26),t,font=f(40),fill='#ffd76a'); M.paste(im.resize((W,H),Image.LANCZOS),(x,90))
    M.save('/home/claude/out15/Vex_Frame_C_Overframe_v1.png')
