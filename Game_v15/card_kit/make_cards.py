#!/usr/bin/env python3
"""BILEL&&YUGI - CARD KIT v4 (CLAUDE-LEAD, 2027-01-02: Vex monsters = frame C1 with overframe art)
One list of cards in, one folder ready to install out.   Run:  python3 make_cards.py
HOW TO USE: 1) change PACKAGE and CARDS below. 2) run. 3) the folder  <PACKAGE>/expansions  goes into C:\\BilelYugi (merge the folders).
It writes: one .cdb (names, texts, numbers), one script per card, one finished picture per card, a deck to test, and it CHECKS the usual mistakes before writing.
PICTURES: put Bilel's image in the folder "art" next to this file, named <id>.png or <id>.jpg (or write picture='art/dragon.png' in the card).
          The image is cropped and gets the frame, the name, the text and ATK/DEF by itself. focus=(0.5,0.3) = the point to keep in the middle (0-1). Needs: pip install pillow
Read GUIDE_New-Cards_for-Gemini_v3.txt first."""
import os,shutil,sqlite3,sys
HERE=os.path.dirname(os.path.abspath(__file__))

PACKAGE='CARDS_Examples_v4_TEST'          # a new name for every package

CARDS=[
 # ---------- 1) A VEX LEADER ----------
 dict(kind='leader', id=900001000, name='Vex Leader Example', atk=2400, defe=2200, level=7, race='Dragon', attribute='FIRE',
      # ability = (times per turn, may it choose ITSELF?, words on the card, test in Lua: tc = the chosen monster)
      # Delete the lines of the abilities that this Leader does not have. In a "test" use VexInt.Prop.* (it respects face-down cards).
      abilities=dict(
        manifest  =(2, False, '★4 or lower',       'VexInt.Prop.IsLevelBelow(tc,4)'),
        vex_block =(1, True,  'Dragon',            'VexInt.Prop.IsRace(tc,RACE_DRAGON)'),
        chpos     =(2, False, 'FIRE monster',      'VexInt.Prop.IsAttribute(tc,ATTRIBUTE_FIRE)'),
        swap      =(1, True,  '2 of your monsters','true'),
        vex_attack=(1, True,  '★7 or higher',      'VexInt.Prop.IsLevelAbove(tc,7)'),
      )),
 # ---------- 2) A SUMMA MONSTER (Extra Deck). Total ATK and total DEF of the materials must be EXACTLY its ATK and DEF ----------
 dict(kind='summa', id=900101000, name='Summa Example Knight', atk=3000, defe=1600, level=8, race='Warrior', attribute='LIGHT', materials=(2,3),
      text='If this card is Summa Summoned: Draw 1 card.',
      script='''	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetCategory(CATEGORY_DRAW)
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_F)
	e1:SetCode(EVENT_SPSUMMON_SUCCESS)
	e1:SetProperty(EFFECT_FLAG_PLAYER_TARGET)
	e1:SetCondition(function(e) return e:GetHandler():IsSummonType(SUMMON_TYPE_SUMMA) end)
	e1:SetTarget(s.drtg)
	e1:SetOperation(s.drop)
	c:RegisterEffect(e1)''',
      functions='''function s.drtg(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return true end
	Duel.SetTargetPlayer(tp)
	Duel.SetTargetParam(1)
	Duel.SetOperationInfo(0,CATEGORY_DRAW,nil,0,tp,1)
end
function s.drop(e,tp,eg,ep,ev,re,r,rp)
	local p,d=Duel.GetChainInfo(0,CHAININFO_TARGET_PLAYER,CHAININFO_TARGET_PARAM)
	Duel.Draw(p,d,REASON_EFFECT)
end''', strings=['Draw 1 card']),
 # ---------- 3) A PYRAMID CARD (a Spell that uses a "door" of the Pyramid) ----------
 dict(kind='spell', family='pyramid', id=900002000, name='Pyramid Example Thief',
      text='Pick 1 card in your opponent\'s Pyramid without seeing it, and send it to the Graveyard.',
      script='''	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(s.condition)
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)''',
      functions='''function s.condition(e,tp,eg,ep,ev,re,r,rp)
	return Pyramid and Pyramid.GetAll(1-tp):GetCount()>0   --"Pyramid and": the rule can be OFF (puzzles, settings)
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	local g=Pyramid.Pick(tp,Pyramid.GetAll(1-tp),1,1)
	if g:GetCount()>0 then Pyramid.ToGrave(g) end
end'''),
 # ---------- 4) A MONSTER WITHOUT EFFECT (material) ----------
 dict(kind='normal', id=900101001, name='Summa Example Squire', atk=1500, defe=800, level=4, race='Warrior', attribute='LIGHT', text='Two of them are exactly one Summa Example Knight.'),
]

# ======================================================================== nothing to change below
SYM={'manifest':'\ue900','vex_block':'\ue901','chpos':'\ue902','swap':'\ue903','vex_attack':'\ue904','vexset':'\ue905','leader':'\ue906','build':'\ue90b','claim':'\ue90c','summa':'\ue90e'}   # small pictures of fonts/bilelyugi-symbols.ttf; in any text write {manifest}, {vex_block}...
AB={'manifest':'Manifest','vex_block':'Vex Block','chpos':'Change Position','swap':'Swap Zones','vex_attack':'Vex Attack'}
RACE={n:1<<i for i,n in enumerate(['Warrior','Spellcaster','Fairy','Fiend','Zombie','Machine','Aqua','Pyro','Rock','Winged Beast','Plant','Insect','Thunder','Dragon','Beast','Beast-Warrior','Dinosaur','Fish','Sea Serpent','Reptile','Psychic','Divine-Beast','Creator God','Wyrm','Cyberse'])}
ATTR={n:1<<i for i,n in enumerate(['EARTH','WATER','FIRE','WIND','LIGHT','DARK','DIVINE'])}
TYPE={'leader':0x21,'effect':0x21,'normal':0x11,'summa':0x29,'spell':0x2,'quickplay':0x10002,'continuous_spell':0x20002,'equip':0x40002,'field':0x80002,'trap':0x4,'continuous_trap':0x20004,'counter_trap':0x100004}
#the families of version 14: family='bridge' in a card gives it its FRAME, its setcode and its library. Rules and functions: guide, part 5b
FAMILY={'pyramid':(0,None),'bridge':(0xb01,'side'),'vexplay':(0xb02,'vexplay'),'break':(0xb03,'chain'),'blind':(0xb04,'chain'),'reverse':(0xb05,'chain'),'extra':(0xb06,'newcards'),'phase':(0xb07,'newcards'),'neutral':(0xb08,'newcards'),'two':(0xb09,'newcards'),'twoback':(0xb09,'newcards'),'arms':(0xb0a,'vex_interactions')}
LINE={'spell':'Spell','quickplay':'Quick-Play Spell','continuous_spell':'Continuous Spell','equip':'Equip Spell','field':'Field Spell','trap':'Trap','continuous_trap':'Continuous Trap','counter_trap':'Counter Trap'}
RANGES={'leader':(900001000,900001999),'summa':(900101000,900101999)}
OWN=[(900001000,900002999),(900101000,900101999)]
def stop(c,why): sys.exit('STOP - card %s (%s): %s'%(c.get('id'),c.get('name'),why))
def sym(t):
    for k,v in SYM.items(): t=t.replace('{%s}'%k,v)
    return t
def leader_text(c):
    A=c['abilities']; L=[]
    for a in AB:
        if a in A:
            n,me,w,_=A[a]; L.append('%s ×%d %s: %s'%(SYM[a],n,AB[a],w if a=='swap' or not me else 'itself / '+w))
    n=max(v[0] for v in A.values())
    return '\n'.join(L+['','×%d: %s per turn.'%(n,'once' if n==1 else '%d times'%n),'One ability per phase.','One face-up Vex Leader per player.'])
def target_words(a,name):   #the words on the ribbon of frame C1
    n,me,w,_=a
    if name=='swap': return '2 of your monsters'
    w=('Itself / ' if me else '')+w.replace('★','Level ')
    return w[0].upper()+w[1:]
def script(c):
    k=c['kind']; o=['--%s (%d) - %s'%(c['name'],c['id'],PACKAGE)]
    if k=='leader': o.append('Duel.LoadScript("bilelyugi_vex_interactions.lua")')
    if k=='summa': o.append('Duel.LoadScript("proc_summa.lua")')
    if FAMILY.get(c.get('family'),(0,None))[1]: o.append('Duel.LoadScript("bilelyugi_%s.lua")'%FAMILY[c['family']][1])
    o+=['local s,id=GetID()','function s.initial_effect(c)']
    if k=='leader':
        o+=['\tVexInt.RegisterLeader(c,{','\t\tname="%s",'%c['name'].split()[-1].lower()]
        o+=['\t\t%s={max_uses=%d,allow_self=%s,match=function(tc,leader) return %s end},'%(a,c['abilities'][a][0],str(c['abilities'][a][1]).lower(),c['abilities'][a][3]) for a in AB if a in c['abilities']]
        o.append('\t})')
    if k=='summa': o+=['\tSumma.AddProcedure(c,%d,%d)'%c['materials']]
    if c.get('script'): o.append(c['script'])
    o.append('end')
    if c.get('functions'): o.append(c['functions'])
    return '\n'.join(o)+'\n'
def main():
    ids=set(); root=PACKAGE+'/expansions'
    for c in CARDS:
        k=c['kind']
        if k not in TYPE: stop(c,'unknown kind "%s". Known: %s'%(k,', '.join(TYPE)))
        if c.get('family') and c['family'] not in FAMILY: stop(c,'unknown family. Known: '+', '.join(FAMILY))
        if c['id'] in ids: stop(c,'the same id twice')
        ids.add(c['id'])
        if not any(a<=c['id']<=b for a,b in OWN): stop(c,'id outside the ranges of Gemini: '+str(OWN))
        if k in RANGES and not RANGES[k][0]<=c['id']<=RANGES[k][1]: stop(c,'a %s must have an id in %s'%(k,RANGES[k]))
        mon=TYPE[k]&1
        if mon and (c.get('race') not in RACE or c.get('attribute') not in ATTR or not 1<=c.get('level',0)<=12): stop(c,'monster: race, attribute or level is missing or wrong')
        if k=='leader' and (not c.get('abilities') or set(c['abilities'])-set(AB)): stop(c,'a Leader needs abilities among '+', '.join(AB))
        if k=='summa' and c['materials'][0]<2: stop(c,'a Summa needs at least 2 materials')
        if len(c.get('strings',[]))>16: stop(c,'16 strings at most')
    shutil.rmtree(PACKAGE,ignore_errors=True); os.makedirs(root+'/script'); os.makedirs(root+'/pics')
    d=sqlite3.connect('%s/%s.cdb'%(root,PACKAGE))
    d.execute('create table datas(id integer primary key,ot integer,alias integer,setcode integer,type integer,atk integer,def integer,level integer,race integer,attribute integer,category integer)')
    d.execute('create table texts(id integer primary key,name text,desc text,'+','.join('str%d text'%i for i in range(1,17))+')')
    for c in CARDS:
        k=c['kind']; t=c.get('text','')
        if k=='leader': t=leader_text(c)+('\n\n'+t if t else '')
        if k=='summa': t='[Summa] %s face-up monsters you control whose total ATK = %d and total DEF = %d (exactly). Send them to the GY. Special Summon this card from your Extra Deck.'%('%d to %d'%c['materials'] if c['materials'][0]!=c['materials'][1] else c['materials'][0],c['atk'],c['defe'])+('\n'+t if t else '')
        d.execute('insert into datas values(?,3,0,?,?,?,?,?,?,?,0)',(c['id'],c.get('setcode',FAMILY.get(c.get('family'),(0,0))[0]),TYPE[k],c.get('atk',0),c.get('defe',0),c.get('level',0),RACE.get(c.get('race'),0),ATTR.get(c.get('attribute'),0)))
        s=[sym(x) for x in c.get('strings',[])]; s+=['']*(16-len(s))
        d.execute('insert into texts values(?,?,?'+',?'*16+')',[c['id'],c['name'],sym(t).replace('\n','\r\n')]+s)
        if k!='normal': open('%s/script/c%d.lua'%(root,c['id']),'w',encoding='utf-8',newline='\n').write(script(c))
        pic=c.get('picture') and os.path.join(HERE,c['picture'])
        for e in ('png','jpg','jpeg','webp'): pic=pic or (os.path.exists('%s/art/%d.%s'%(HERE,c['id'],e)) and '%s/art/%d.%s'%(HERE,c['id'],e)) or None
        if pic and not os.path.exists(pic): stop(c,'picture not found: '+pic)
        if pic:
            from card_picture import make
            look={'leader':'leader','normal':'normal','summa':'summa','effect':'effect'}.get(k,'trap' if TYPE[k]&4 else 'spell'); mon=TYPE[k]&1
            if k=='leader':   #frame C1: the abilities stand in the picture. art/<id>_over.png (transparent background) = overframe art; text = the effect, or the story with normal=True
                from card_picture import make_vex
                o='%s/art/%d_over.png'%(HERE,c['id']); ab=[(sym('{%s}'%a),c['abilities'][a][0],target_words(c['abilities'][a],a)) for a in AB if a in c['abilities']]
                make_vex(pic,'%s/pics/%d.jpg'%(root,c['id']),c['name'],c['atk'],c['defe'],c['level'],'%s %s'%(c['attribute'],c['race']),ab,sym(c.get('text','')),normal=c.get('normal',False),over=o if os.path.exists(o) else None,focus=c.get('focus',(.5,.42)))
            else: make(pic,'%s/pics/%d.jpg'%(root,c['id']),c.get('family') or look,c['name'],c.get('atk') if mon else None,c.get('defe') if mon else None,c.get('level',0) if mon else 0,'%s %s'%(c['attribute'],c['race']) if mon else LINE[k],sym(t),c.get('focus',(.5,.42)))
        print('OK',c['id'],c['name'],'| picture made' if pic else '| NO PICTURE YET: put art/%d.png'%c['id'])
    #a test deck: 3 copies of each Main Deck card, filled with Alexandrite Dragon up to 40
    os.makedirs(PACKAGE+'/deck'); main=[c['id'] for c in CARDS if c['kind']!='summa' for _ in range(3)][:60]; main+=[43096270]*max(0,40-len(main))
    open('%s/deck/%s.ydk'%(PACKAGE,PACKAGE),'w').write('#created by Bilel&&Yugi\n#main\n'+''.join('%d\n'%i for i in main)+'#extra\n'+''.join('%d\n'%c['id'] for c in CARDS if c['kind']=='summa' for _ in range(3))+'!side\n')
    d.commit(); d.close(); print('DONE ->',PACKAGE,'(copy its folders "expansions" and "deck" into C:\\BilelYugi)')
if __name__=='__main__': main()
