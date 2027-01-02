import sqlite3,sys
from PIL import ImageFont
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',12)
W=lambda t:F.getlength(t)
S=[]  # (key,text,kind) kind: cap / btn / hint / tip
def a(k,t,kind): S.append((k,t,kind))
# engine texts: fixed places 0..2 of the first card
a('eng_battle','The battle ended.','hint'); a('eng_stop','The attack was stopped.','hint'); a('eng_vattack','The Vex Attack ended.','hint')
VW='Vex window: '; LC='Last call of the Vex window: '
YO=[('y','you','your','your'),('o','opponent',"opponent's",'his')]
for k,n in [('standby','Standby Phase'),('main1','Main Phase 1'),('battle','Battle Phase'),('main2','Main Phase 2'),('end','End Phase')]:
    a('start_%s_y'%k,VW+'start of your %s'%n,'cap'); a('start_%s_o'%k,VW+"start of your opponent's %s"%n,'cap')
EV=[('draw','drew a card'),('summon','Normal Summoned a monster'),('spsummon','Special Summoned a monster'),('flipsummon','Flip Summoned a monster'),('mset','Set a monster'),('sset','Set a Spell/Trap'),
 ('manifest','used Manifest'),('chpos','used Change Position'),('swap','used Swap Zones'),('vattack','used Vex Attack'),('vexset','Vex-set cards from the deck'),('poschange','changed the position of a monster')]
WHO={'y':'you','o':'your opponent'}
for k,t in EV:
    for r in 'yo':
        a('ev_%s_%s'%(k,r),VW+'after '+WHO[r]+' '+t,'cap'); a('lc_%s_%s'%(k,r),LC+'after '+WHO[r]+' '+t,'cap')
for k,ty,to in [('pyramid','you built or claimed your Pyramid','your opponent built or claimed his Pyramid'),('chain','your card resolved',"your opponent's card resolved"),('battle','the battle ended',None),('stop','the attack was stopped',None),('other','the field changed',None)]:
    for r,t in (('y',ty),('o',to)):
        if t: a('ev_%s_%s'%(k,r),VW+'after '+t,'cap'); a('lc_%s_%s'%(k,r),LC+'after '+t,'cap')
for k,n in [('draw','Draw Phase'),('standby','Standby Phase'),('pyramid','Pyramid Phase'),('main1','Main Phase 1'),('main2','Main Phase 2'),('end','End Phase')]:
    a('ending_%s_y'%k,LC+'before you end your %s'%n,'cap'); a('ending_%s_o'%k,LC+'before your opponent ends his %s'%n,'cap')
a('ending_bstep_y',LC+'before you stop attacking','cap'); a('ending_bstep_o',LC+'before your opponent stops attacking','cap')
a('ending_bend_y',LC+'before the Battle Phase ends','cap')
for r in 'yo':
    s_='' if r=='y' else 's'
    a('step_attack_'+r,'Vex step: %s attack%s'%(WHO[r],s_),'cap'); a('step_vattack_'+r,'Vex step: %s Vex Attack%s'%(WHO[r],s_),'cap')
    for k,t in [('block','Vex Block'),('manifest','Manifest'),('chpos','Change Position'),('swap','Swap Zones')]: a('step_%s_%s'%(k,r),'Vex step: %s used %s'%(WHO[r],t),'cap')
for k,ty in [('manifest','used Manifest.'),('chpos','used Change Position.'),('swap','used Swap Zones.'),('vexset','Vex-set cards from the deck.')]:
    for r,P in (('y','You'),('o','Your opponent')): a('card_%s_%s'%(k,r),P+' '+ty,'hint')
# buttons: the first character is a symbol, the client gives each symbol its colour
for i in range(1,6): a('b_vexset%d'%i,' Vex-set cards from your deck  (%d left)'%i,'btn')
for i in range(1,6): a('b_n%d'%i,' %d card%s'%(i,'' if i==1 else 's'),'btn')
from leaders import LEADERS,SYM,NAME
AB=[('manifest','turn a monster face-up'),('vex_block','change the attacked monster'),('chpos','Attack <-> Defense'),('swap','move 2 of your monsters'),('vex_attack','attack during his turn')]
for k,t in AB:
    for i in range(1,6): a('ab_%s_%d'%(k,i),'%s %s: %s  (%d left)'%(SYM[k],NAME[k],t,i),'btn')
for l in LEADERS: a('self_'+l['n'].lower(),' Manifest: turn %s face-up'%l['n'],'btn')
a('b_abil',' Use a Vex ability','btn'); a('b_pass',' Pass','btn'); a('b_pass_step',' Pass: let the attack continue','btn')
a('b_stop',' Turn OFF Vex windows','btn'); a('b_back',' Back','btn')
a('b_ab_phase',' Abilities: OFF until this phase ends','btn'); a('b_ab_turn',' Abilities: OFF until this turn ends','btn')
a('b_vs_phase',' Vex-set: OFF until this phase ends','btn'); a('b_vs_turn',' Vex-set: OFF until this turn ends','btn')
a('b_accept',' YES: Vex-set these cards','btn'); a('b_refuse',' NO: refuse them (they count as used)','btn')
a('b_nozone',' OK: they stay in your deck','btn')
a('c_nozone','Vex-set: no free zone for these cards','cap')
a('c_abil','Vex window: choose your ability','cap'); a('c_stop','Vex window: what do you turn OFF, and until when?','cap')
a('c_howmany','Vex-set: how many cards must your opponent pick?','cap'); a('c_accept','Vex-set: do you accept the cards your opponent picked?','cap')
a('c_blind',"Vex-set: choose the cards in your opponent's deck, without seeing them",'cap'); a('c_pick','Vex-set: the card your opponent picked','cap'); a('c_keep','Vex-set: not enough zones, choose the cards you keep','cap')
# choosing a monster
a('s_manifest','Manifest: choose the monster to turn face-up','cap'); a('s_block','Vex Block: choose the monster that takes the attack','cap'); a('s_chpos','Change Position: choose a monster','cap')
a('s_swap1','Swap Zones: choose the first monster','cap'); a('s_swap2','Swap Zones: choose the second monster','cap'); a('s_atk','Vex Attack: choose your attacker','cap'); a('s_tgt','Vex Attack: choose the monster you attack','cap')
a('s_two','Vex rule: only 1 face-up Leader. Send 1 to the Graveyard','cap')
# counters: hover the name box / hover a Leader
for i in range(6): a('t_left%d'%i,' Vex-set: %d card%s left this turn'%(i,'' if i==1 else 's'),'tip')
for i in range(6): a('t_done%d'%i,' Vex-set: %d card%s placed this turn'%(i,'' if i==1 else 's'),'tip')
for i in range(1,6): a('t_waste%d'%i,' Vex-set: %d card%s without a zone'%(i,'' if i==1 else 's'),'tip')
a('t_why1',' Vex-set not possible: no free zone','tip'); a('t_why2',' Vex-set not possible: your deck is empty','tip')
for k in ('manifest','vex_block','chpos','swap','vex_attack'):
    for i in range(6): a('h_%s_%d'%(k,i),'%s %s: %d left this turn'%(SYM[k],NAME[k],i),'tip')
a('h_ready',' This phase: 1 ability ready','tip'); a('h_used',' This phase: ability already used','tip')
# big announcements for the OTHER player: symbol + TITLE|sentence (client: bilelyugi_fx.cpp, Duel.Hint 231)
for i in range(1,6): a('ban_vs%d'%i,'\ue905VEX-SET!|Your opponent Vex-sets %d card%s from his deck. You choose them, without seeing them'%(i,'' if i==1 else 's'),'ban')
for i in range(1,6): a('ban_land%d'%i,'\ue905VEX-SET!|%d hidden card%s his Vex zones'%(i,' enters' if i==1 else 's enter'),'ban')
for k,cp,t,d in [('manifest','\ue900','MANIFEST!','Your opponent turns a monster face-up'),('chpos','\ue902','CHANGE POSITION!','Your opponent changes a battle position'),('swap','\ue903','SWAP ZONES!','Your opponent moves 2 of his monsters'),('block','\ue901','VEX BLOCK!','Another monster takes the attack'),('vattack','\ue904','VEX ATTACK!','Your opponent attacks during your turn')]: a('ban_'+k,cp+t+'|'+d,'ban')
# ---- v14: only ADD at the end (the AI opponent knows the older numbers)
for k,t in [('vexplay','played a Vex-Play card'),('reload','reloaded cards from the Side Deck')]:
    for r in 'yo':
        a('ev_%s_%s'%(k,r),VW+'after '+WHO[r]+' '+t,'cap'); a('lc_%s_%s'%(k,r),LC+'after '+WHO[r]+' '+t,'cap')
a('ending_reload_y',LC+'before you end your Reload Phase','cap'); a('ending_reload_o',LC+'before your opponent ends his Reload Phase','cap')
for r,P in (('y','You'),('o','Your opponent')): a('step_vexplay_'+r,'Vex step: %s played a Vex-Play card'%WHO[r],'cap'); a('card_vexplay_'+r,P+' played a Vex-Play card.','hint')
a('b_play','\ue906 Play a Vex-Play card','btn')
lim={'ban':9999,'cap':640,'btn':285,'hint':640,'tip':9999} # title: 2 lines of 326; button: 330 minus the symbol box
bad=[(round(W(t)),t) for k,t,c in S if W(t)>lim[c]]
print(len(S),'texts; widest caption/button',max((round(W(t)),t) for k,t,c in S if c in('cap','btn')),'TOO LONG',bad)
assert len(set(k for k,_,_ in S))==len(S) and not bad
BASE=900000070
def build(cdb):
    import os
    if os.path.exists(cdb): os.remove(cdb)
    d=sqlite3.connect(cdb)
    d.execute('create table datas(id integer primary key,ot integer,alias integer,setcode integer,type integer,atk integer,def integer,level integer,race integer,attribute integer,category integer)')
    d.execute('create table texts(id integer primary key,name text,desc text,'+','.join('str%d text'%i for i in range(1,17))+')')
    for n in range(0,len(S),16):
        i=BASE+n//16; d.execute('insert into datas values(?,?,0,0,?,0,0,0,0,0,0)',(i,0,0x4011))
        t=[x[1] for x in S[n:n+16]]; t+=['']*(16-len(t))
        d.execute('insert into texts values(?,?,?'+',?'*16+')',[i,'Vex window texts %d (not a card)'%(n//16+1),'Texts of the Vex windows. Not a playable card.']+t)
    for i,n,w in ((900000008,'monsters','monster'),(900000009,'Spells/Traps','Spell/Trap')):  # the client turns these questions into a click on the lit zones
        d.execute('insert into datas values(?,0,0,0,?,0,0,0,0,0,0)',(i,0x4011))
        t=['Column 1 (left)','Column 2','Column 3','Column 4','Column 5 (right)','Vex-set: click one of the lit %s zones'%w]; d.execute('insert into texts values(?,?,?'+',?'*16+')',[i,'Vex zone choice, %s (not a card)'%n,'Texts of the choice of a Vex zone.']+t+['']*10)
    d.execute('insert into datas values(900000010,0,0,0,?,0,0,0,0,0,0)',(0x4011,)) # announcements of Summa and Pyramid
    t=['\ue90eSUMMA SUMMON!|Your materials become one','\ue90eSUMMA SUMMON!|Your opponent joins his monsters into one','\ue90cPYRAMID CLAIMED!|Your opponent takes his whole Pyramid in hand','\ue90bPYRAMID!|Your opponent builds one more layer with a card effect','\ue90bYOUR PYRAMID!|Your opponent takes a card out of it','\ue90bYOUR PYRAMID!|Your opponent looks at its cards','\ue90bYOUR PYRAMID!|Your opponent exchanges one of its cards','\ue90bPYRAMID LOCKED!|Look at the note on your name box','Choose the card of your hand that goes into the Pyramid','Pyramid Phase','\ue907 Nothing to use now: continue','\ue905VEX-SET REFUSED|The picked cards stay in the deck','Reload Phase']
    d.execute('insert into texts values(?,?,?'+',?'*16+')',[900000010,'Announcements (not a card)','Texts of the big announcements. Not a playable card.']+t+['']*(16-len(t)))
    for i,nm,t in ((900000011,'Side Deck',['Reload: choose up to 3 cards of your Side Deck. They are shuffled into your Deck','\ue905RELOAD!|1 card goes from the Side Deck into the Deck','\ue905RELOAD!|2 cards go from the Side Deck into the Deck','\ue905RELOAD!|3 cards go from the Side Deck into the Deck',
         'Side Deck: choose your card','Side Deck of your opponent: choose a card','\ue905YOUR SIDE DECK!|Your opponent takes a card out of it','Choose the card that goes back to the Side Deck']),
      (900000012,'New cards',['Vex-Play: choose your card','Your opponent plays a Vex-Play card. Do you answer?','\ue906 Answer with a Vex-Play card','\ue907 No answer',
         'BREAK: the Chain waits between two Links','\ue90d Play a Break card now','\ue907 Continue the Chain','Break: choose your card','\ue90dBREAK!|A card is played between two Chain Links','\ue906VEX-PLAY!|A card is played in the Vex window',
         'Turn this card over','Place it at the phase bar','Place it in the neutral zone','Choose the Spells/Traps that go to the Graveyard','\ue908REVERSE!|This Chain will resolve from Link 1 upwards','Bring it out of the Extra Deck'])):
        d.execute('insert into datas values(?,0,0,0,?,0,0,0,0,0,0)',(i,0x4011))
        d.execute('insert into texts values(?,?,?'+',?'*16+')',[i,nm+' texts (not a card)','Texts of the game. Not a playable card.']+t+['']*(16-len(t)))
    d.commit(); return BASE+(len(S)-1)//16
def lua(): return 'VexWin.STR={'+','.join('%s=aux.Stringid(%d,%d)'%(k,BASE+i//16,i%16) for i,(k,_,_) in enumerate(S))+'}'
if __name__=='__main__': print('last id',build(sys.argv[1]))
