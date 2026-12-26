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
def icons():
    for k,(cp,p) in ICON.items():
        a,b=TINT.get(k,('#fff6d8','#dfb24a'))
        png('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 -16 544 544"><defs><linearGradient id="g" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs><path d="%s" fill="#000" stroke="#000" stroke-width="26" stroke-linejoin="round" opacity="0.55" transform="translate(5,9)"/><path d="%s" fill="url(#g)"/></svg>'%(a,b,p,p),O+'icon_%s.png'%k,96)
def font():
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.svgLib.path import parse_path
    names=['.notdef','space']+['i_'+k for k in ICON]; gl={}; 
    for n in ('.notdef','space'): gl[n]=TTGlyphPen(None).glyph()
    for k,(cp,p) in ICON.items():
        t=TTGlyphPen(None); parse_path(p,TransformPen(Cu2QuPen(t,1.0),(1.85,0,0,-1.85,25,830))); gl['i_'+k]=t.glyph()
    fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(names); fb.setupCharacterMap({32:'space',**{ICON[k][0]:'i_'+k for k in ICON}})
    fb.setupGlyf(gl); fb.setupHorizontalMetrics({n:(1000 if n!='space' else 300,0) for n in names}); fb.setupHorizontalHeader(ascent=880,descent=-120)
    fb.setupNameTable(dict(familyName='BilelYugi Symbols',styleName='Regular')); fb.setupOS2(sTypoAscender=880,sTypoDescender=-120,usWinAscent=880,usWinDescent=120); fb.setupPost(); fb.save('/home/claude/v11/out/fonts/bilelyugi-symbols.ttf')
def zones():
    S='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 220 240">'
    for k,icon,c1,c2 in (('monster','beast-eye','#8f7bd8','#4d3f8c'),('spell','magic-portal','#8f7bd8','#4d3f8c')):
        ic=path({'monster':'lion','spell':'open-book'}[k])
        svg=S+'<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#15121f"/><stop offset="1" stop-color="#0a0910"/></linearGradient></defs>'
        svg+='<rect x="2" y="2" width="216" height="236" fill="url(#f)" fill-opacity="0.90"/><rect x="5" y="5" width="210" height="230" rx="10" fill="none" stroke="#7f6bd0" stroke-opacity="0.30" stroke-width="7"/><rect x="5" y="5" width="210" height="230" rx="10" fill="none" stroke="%s" stroke-width="2.4"/>'%('#a596e8')
        for x,y,a,b in ((16,16,1,1),(204,16,-1,1),(16,224,1,-1),(204,224,-1,-1)): svg+='<path d="M%d %dl%d 0M%d %dl0 %d" stroke="#d9d0ff" stroke-width="3.4" stroke-linecap="round"/>'%(x,y,20*a,x,y,20*b)
        svg+='<g transform="translate(66,76) scale(0.172)"><path d="%s" fill="#b9aef0" fill-opacity="0.17"/></g></svg>'%ic
        png(svg,O+'zone_%s.png'%k,220,240)
    png(S+'<defs><radialGradient id="r"><stop offset="0" stop-color="#ffe08a" stop-opacity="0.18"/><stop offset="1" stop-color="#ffcf4a" stop-opacity="0.62"/></radialGradient></defs><rect x="4" y="4" width="212" height="232" rx="12" fill="url(#r)" stroke="#ffe9a8" stroke-width="7"/></svg>',O+'zone_lit.png',220,240)
def turn():
    png('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0b8"/><stop offset=".5" stop-color="#c8963a"/><stop offset="1" stop-color="#6d4a12"/></linearGradient><radialGradient id="i"><stop offset="0" stop-color="#2b2741"/><stop offset="1" stop-color="#0c0a14"/></radialGradient></defs>
<circle cx="128" cy="128" r="122" fill="#000" opacity=".5"/><circle cx="128" cy="128" r="116" fill="url(#g)"/><circle cx="128" cy="128" r="98" fill="#1a1408"/><circle cx="128" cy="128" r="94" fill="url(#i)"/>'''+''.join('<circle cx="%g" cy="%g" r="4.2" fill="#fff3c9"/>'%(128+107*math.cos(i*math.pi/6),128+107*math.sin(i*math.pi/6)) for i in range(12))+
'<text x="128" y="72" font-family="DejaVu Sans" font-weight="bold" font-size="23" letter-spacing="5" fill="#d7b467" text-anchor="middle">TURN</text></svg>',O+'turn_medal.png',256)
    s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 96">'
    for i in range(10): s+='<text x="%d" y="80" font-family="DejaVu Sans" font-weight="bold" font-size="88" fill="#fff6d8" stroke="#2a1c00" stroke-width="3" text-anchor="middle">%d</text>'%(32+64*i,i)
    png(s+'</svg>',O+'turn_digits.png',640,96)
def pyzone():
    p=path('great-pyramid')
    png('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0b8"/><stop offset="1" stop-color="#c08a24"/></linearGradient></defs><rect x="6" y="6" width="244" height="244" rx="26" fill="#120f1c" fill-opacity=".92" stroke="#d9ad4c" stroke-width="7"/><g transform="translate(40,20) scale(.345)"><path d="%s" fill="url(#g)"/></g></svg>'%p,O+'py_zone.png',192)
if __name__=='__main__':
    icons(); font(); zones(); turn(); pyzone()
