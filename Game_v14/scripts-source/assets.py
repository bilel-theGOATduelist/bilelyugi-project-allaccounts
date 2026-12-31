# Bilel&&Yugi - all drawings of the game (symbols, symbol font, field pieces). Symbols: game-icons.net, CC BY 3.0 (see CREDITS)
import subprocess,re,os,math
from ic import D
O='/home/claude/v11/out/textures/bilelyugi/'
def png(svg,out,w,h=None):
    open('/tmp/_a.svg','w').write(svg); subprocess.run(['rsvg-convert','-w',str(w),'-h',str(h or w),'/tmp/_a.svg','-o',out],check=True)
def path(n): return ' '.join(re.findall(r' d="([^"]+)"',D[n]['body']))
def rect(x,y,w,h,hole=False):
    return ('M%g %gv%gh%gv%gz'%(x,y,h,w,-h)) if hole else ('M%g %gh%gv%gh%gz'%(x,y,w,h,-w))
# a card that turns from Attack Position to Defense Position (own drawing)
CHPOS=rect(52,40,170,250)+rect(82,70,110,190,True)+rect(222,312,250,160)+rect(252,342,190,100,True)+'M262 92C372 92 420 150 424 214L462 208L402 296L336 226L376 221C372 172 336 134 262 134Z'
ICON={ # key: (code point in the symbol font, path)
 'manifest':(0xE900,path('eye-of-horus')),'block':(0xE901,path('edged-shield')),'chpos':(0xE902,CHPOS),'swap':(0xE903,path('card-exchange')),
 'attack':(0xE904,path('broadsword')),'vexset':(0xE905,path('magic-hat')),'leader':(0xE906,path('queen-crown')),'pass':(0xE907,path('fast-forward-button')),
 'back':(0xE908,path('return-arrow')),'yes':(0xE909,path('check-mark')),'off':(0xE90A,path('cancel')),'build':(0xE90B,path('great-pyramid')),
 'claim':(0xE90C,path('open-chest')),'wait':(0xE90D,path('hourglass')),'summa':(0xE90E,path('summits') if 'summits' in D else path('fast-forward-button')),
}
TINT={'pass':('#cfd6df','#8a95a5'),'back':('#cfd6df','#8a95a5'),'wait':('#cfd6df','#8a95a5'),'off':('#ffb3a3','#c9452f'),'yes':('#c9f5c8','#4fae57')}
from symbols import SETS
def icons():
  for suffix,table in SETS:
    for k,p in table.items():
        a,b=TINT.get(k,('#fff6d8','#dfb24a'))
        png('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 -16 544 544"><defs><linearGradient id="g" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs><path d="%s" fill="#000" stroke="#000" stroke-width="26" stroke-linejoin="round" opacity="0.55" transform="translate(5,9)"/><path d="%s" fill="url(#g)"/></svg>'%(a,b,p,p),O+'icon_%s%s.png'%(k,suffix),128)
def font():
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.svgLib.path import parse_path
    GL={'i_%d_%s'%(n,k):(ICON[k][0]+0x20*n,p) for n,(_,t) in enumerate(SETS) for k,p in t.items()}
    names=['.notdef','space']+list(GL); gl={}; 
    for n in ('.notdef','space'): gl[n]=TTGlyphPen(None).glyph()
    for k,(cp,p) in GL.items():
        t=TTGlyphPen(None); parse_path(p,TransformPen(Cu2QuPen(t,1.0),(1.85,0,0,-1.85,25,830))); gl[k]=t.glyph()
    fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(names); fb.setupCharacterMap({32:'space',**{GL[k][0]:k for k in GL}})
    fb.setupGlyf(gl); fb.setupHorizontalMetrics({n:(1000 if n!='space' else 300,0) for n in names}); fb.setupHorizontalHeader(ascent=880,descent=-120)
    fb.setupNameTable(dict(familyName='BilelYugi Symbols',styleName='Regular')); fb.setupOS2(sTypoAscender=880,sTypoDescender=-120,usWinAscent=880,usWinDescent=120); fb.setupPost(); fb.save('/home/claude/v11/out/fonts/bilelyugi-symbols.ttf')
def zones():
    """one family: same dark glass, same line, same corners. The COLOUR of the line tells the zone; the Vex zones have their own woven motif (no symbol on them)"""
    def tile(name,w,h,line,fill,op,motif='',icon=None,icop=.16):
        g='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="#080a10"/></linearGradient>%s<clipPath id="c"><rect x="5" y="5" width="%d" height="%d" rx="9"/></clipPath></defs>'%(w,h,fill,motif,w-10,h-10)
        g+='<rect x="4" y="4" width="%d" height="%d" rx="10" fill="url(#f)" fill-opacity="%g"/>'%(w-8,h-8,op)
        if motif: g+='<g clip-path="url(#c)"><rect width="%d" height="%d" fill="url(#m)"/><rect width="%d" height="%d" fill="url(#v)"/></g>'%(w,h,w,h)
        if icon: s_=w*.42/512; g+='<path d="%s" transform="translate(%g,%g) scale(%g)" fill="%s" fill-opacity="%g"/>'%(path(icon),w/2-256*s_,h/2-256*s_,s_,line,icop)
        g+='<rect x="4" y="4" width="%d" height="%d" rx="10" fill="none" stroke="%s" stroke-opacity=".34" stroke-width="10"/><rect x="4" y="4" width="%d" height="%d" rx="10" fill="none" stroke="%s" stroke-width="3.6"/></svg>'%(w-8,h-8,line,w-8,h-8,line)
        png(g,O+name+'.png',w,h)
    me,op,vex,side='#ff9a6e','#74b0ff','#b49bff','#a3aec6'
    tile('zone_main0',220,240,me,'#1a1c28',.55); tile('zone_main1',220,240,op,'#1a1c28',.55)
    tile('zone_st0',220,240,me,'#12202a',.55); tile('zone_st1',220,240,op,'#12202a',.55)
    tile('zone_extra',220,240,'#e0b95f','#241f16',.60)
    tile('zone_deck',160,240,side,'#141823',.70); tile('zone_grave',160,240,side,'#141823',.70,icon='tombstone'); tile('zone_banished',160,240,side,'#141823',.70,icon='portal' if 'portal' in D else 'magic-portal'); tile('zone_field',160,240,side,'#141823',.70,icon='mountains')
    tile('zone_side',160,240,'#e59a4a','#23180c',.80,icon='card-exchange',icop=.22); tile('zone_phase',160,240,'#7fd06a','#12200e',.85,icon='hourglass',icop=.25); tile('zone_neutral',160,240,'#e8e8f0','#1c1e26',.85,icon='yin-yang' if 'yin-yang' in D else 'scales',icop=.25)
    veil='<radialGradient id="v" cx=".5" cy=".5" r=".72"><stop offset="0" stop-color="#0b0916" stop-opacity=".55"/><stop offset="1" stop-color="#0b0916" stop-opacity="0"/></radialGradient>'
    #monsters: a diamond weave; Spells/Traps: overlapping waves (scales)
    weave='<pattern id="m" width="22" height="24" patternUnits="userSpaceOnUse" patternTransform="scale(2)"><path d="M11 0L22 12L11 24L0 12Z" fill="#7a5fd6" fill-opacity=".16" stroke="#a78df5" stroke-opacity=".50" stroke-width="1.2"/><path d="M11 7L15.6 12L11 17L6.4 12Z" fill="#c9b8ff" fill-opacity=".22"/></pattern>'
    waves='<pattern id="m" width="22" height="16" patternUnits="userSpaceOnUse" patternTransform="scale(2)"><path d="M0 16A11 11 0 0 1 22 16M4.5 16A6.5 6.5 0 0 1 17.5 16M-11 8A11 11 0 0 1 11 8M11 8A11 11 0 0 1 33 8M-6.5 8A6.5 6.5 0 0 1 6.5 8M15.5 8A6.5 6.5 0 0 1 28.5 8" fill="none" stroke="#a78df5" stroke-opacity=".40" stroke-width="1.3"/></pattern>'
    tile('zone_monster',220,240,vex,'#241a4a',.88,weave+veil); tile('zone_spell',220,240,vex,'#1c1a4a',.88,waves+veil)
    S='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 240">'
    png(S+'<defs><radialGradient id="r"><stop offset="0" stop-color="#ffe08a" stop-opacity="0.18"/><stop offset="1" stop-color="#ffcf4a" stop-opacity="0.62"/></radialGradient></defs><rect x="4" y="4" width="212" height="232" rx="12" fill="url(#r)" stroke="#ffe9a8" stroke-width="7"/></svg>',O+'zone_lit.png',220,240)
    png(S+'<defs><radialGradient id="r"><stop offset=".55" stop-color="#b48bff" stop-opacity="0"/><stop offset="1" stop-color="#c79bff" stop-opacity=".75"/></radialGradient></defs><rect x="6" y="6" width="208" height="228" rx="14" fill="url(#r)" stroke="#f1e4ff" stroke-width="8"/></svg>',O+'zone_new.png',220,240)
def board():
    """the mat under everything: one shape for the normal field, the Vex rows and the piles. 1 unit of the board = 100"""
    X=lambda x:(x+1.05)*100; Y=lambda y:(y+5.68)*100
    def shape(g):
        c=26; L,R,l,r=X(-.93)+g,X(8.83)-g,X(1.08)+g,X(6.82)-g; t,u=Y(-5.62)+g,Y(-4.02)+g; v,b=Y(4.02)-g,Y(5.62)-g
        return 'M%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gL%g %gZ'%(l+c,t,r-c,t,r,t+c,r,u-c,r+c,u,R-c,u,R,u+c,R,v-c,R-c,v,r+c,v,r,v+c,r,b-c,r-c,b,l+c,b,l,b-c,l,v+c)+'' if 0 else 'M%g %gH%gL%g %gV%gL%g %gH%gL%g %gV%gL%g %gH%gL%g %gV%gL%g %gH%gL%g %gV%gL%g %gH%gL%g %gV%gL%g %gH%gL%g %gV%gZ'%(l+c,t,r-c,r,t+c,u-c,r+c,u,R-c,R,u+c,v-c,R-c,v,r+c,r,v+c,b-c,r-c,b,l+c,l,b-c,v+c,l-c,v,L+c,L,v-c,u+c,L+c,u,l-c,l,u-c,t+c)
    m=X(3.95); q=Y(0)
    svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1136"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#142338"/><stop offset=".5" stop-color="#171522"/><stop offset="1" stop-color="#33201d"/></linearGradient><linearGradient id="t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3dc9a"/><stop offset=".5" stop-color="#9c7630"/><stop offset="1" stop-color="#f0d48a"/></linearGradient>'
    svg+='<pattern id="p" width="36" height="36" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0H36M0 0V36" stroke="#fff" stroke-opacity=".035" stroke-width="2"/></pattern><radialGradient id="o" gradientUnits="userSpaceOnUse" cx="%g" cy="%g" r="430"><stop offset="0" stop-color="#e0b95f" stop-opacity=".16"/><stop offset="1" stop-color="#e0b95f" stop-opacity="0"/></radialGradient><clipPath id="c"><path d="%s"/></clipPath></defs>'%(m,q,shape(0))
    svg+='<path d="%s" fill="url(#g)" fill-opacity=".93"/><g clip-path="url(#c)"><rect width="1000" height="1136" fill="url(#p)"/><rect width="1000" height="1136" fill="url(#o)"/>'%shape(0)
    svg+=''.join('<circle cx="%g" cy="%g" r="%d" fill="none" stroke="#e0b95f" stroke-opacity="%g" stroke-width="%g"/>'%(m,q,r,o,w) for r,o,w in ((150,.22,2),(158,.12,1),(300,.10,2),(308,.07,1),(470,.07,2)))
    svg+='<path d="M%g %gH%g" stroke="#e0b95f" stroke-opacity=".30" stroke-width="2"/></g>'%(X(-.93),q,X(8.83))
    svg+='<path d="%s" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="9"/><path d="%s" fill="none" stroke="url(#t)" stroke-width="4"/><path d="%s" fill="none" stroke="#e0b95f" stroke-opacity=".35" stroke-width="1.5"/></svg>'%(shape(2),shape(3),shape(10))
    png(svg,O+'board.png',1300,1477)
def turn():
    """a struck gold medal: ring with a bevel, dark enamel, big metal digits. turn_shine = a glint that the game turns slowly on the ring"""
    c=lambda r,f,x='': '<circle cx="256" cy="256" r="%g" fill="%s" %s/>'%(r,f,x)
    gold='<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffbe0"/><stop offset=".22" stop-color="#f2c75c"/><stop offset=".48" stop-color="#8a5a12"/><stop offset=".72" stop-color="#f7d98a"/><stop offset="1" stop-color="#7a4c0c"/></linearGradient><linearGradient id="h" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff6cf"/><stop offset=".5" stop-color="#b57a1c"/><stop offset="1" stop-color="#5e3a08"/></linearGradient><radialGradient id="i" cx=".5" cy=".32" r=".8"><stop offset="0" stop-color="#3d4f8f"/><stop offset=".55" stop-color="#161b3a"/><stop offset="1" stop-color="#070814"/></radialGradient><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    t='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs>'+gold+'</defs>'+c(252,'#000','opacity=".55"')+c(242,'url(#g)')+c(216,'url(#h)')+c(204,'#1c1203')+c(199,'url(#i)')
    t+=''.join('<path d="M256 %g L%g %g L256 %g L%g %g Z" fill="#fff3c0" stroke="#5a3a08" stroke-width="2" transform="rotate(%d 256 256)"/>'%(18,263,27,36,249,27,a) for a in range(0,360,30))
    t+='<path d="M80 200A184 184 0 0 1 432 200A230 150 0 0 1 80 200Z" fill="url(#s)"/>'
    t+='<text x="256" y="140" font-family="DejaVu Sans" font-weight="bold" font-size="56" letter-spacing="6" fill="#ffe19a" stroke="#000" stroke-width="7" paint-order="stroke" text-anchor="middle">TURN</text></svg>'
    png(t,O+'turn_medal.png',512)
    a='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><radialGradient id="r"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".25" stop-color="#fff8d8" stop-opacity=".75"/><stop offset="1" stop-color="#ffe9a0" stop-opacity="0"/></radialGradient><clipPath id="k"><path clip-rule="evenodd" d="M14 256A242 242 0 0 0 498 256A242 242 0 0 0 14 256ZM54 256A202 202 0 0 1 458 256A202 202 0 0 1 54 256Z"/></clipPath></defs><g clip-path="url(#k)"><circle cx="256" cy="30" r="130" fill="url(#r)"/><circle cx="256" cy="482" r="80" fill="url(#r)" opacity=".7"/></g><path d="M256 -6L263 24L300 32L263 40L256 72L249 40L212 32L249 24Z" fill="#fff" opacity=".95"/></svg>'
    png(a,O+'turn_shine.png',512)
    s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 240"><defs><linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#ffe9a6"/><stop offset=".5" stop-color="#e0a93a"/><stop offset="1" stop-color="#fff2c2"/></linearGradient></defs>'
    for i in range(10): s+='<text x="%d" y="206" font-family="DejaVu Sans" font-weight="bold" font-size="236" fill="url(#d)" stroke="#120a00" stroke-width="16" paint-order="stroke" stroke-linejoin="round" text-anchor="middle">%d</text>'%(80+160*i,i)
    png(s+'</svg>',O+'turn_digits.png',1600,240)
def pyzone():
    p=path('great-pyramid')
    png('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0b8"/><stop offset="1" stop-color="#c08a24"/></linearGradient></defs><rect x="6" y="6" width="244" height="244" rx="26" fill="#120f1c" fill-opacity=".92" stroke="#d9ad4c" stroke-width="7"/><g transform="translate(40,20) scale(.345)"><path d="%s" fill="url(#g)"/></g></svg>'%p,O+'py_zone.png',192)
if __name__=='__main__':
    icons(); font(); zones(); board(); turn(); pyzone()
