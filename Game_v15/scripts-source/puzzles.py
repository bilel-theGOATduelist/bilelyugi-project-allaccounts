NM={'GAMMA':900000031,'DELTA':900000032,'EPSILON':900000033,'KAPPA':900000034,'LAMBDA':900000035,'BETA':900000022,'ALPHA':900000021,'ALEX':43096270,'ELF':15025844,'DM':46986414,'SKULL':70781052,'BEWD':89631139,'CELTIC':91152256,'JAR':83968380,'MST':5318639,'BOOK':14087893,'MF':44095762,'NEG':14315573,'GEM':91152256}
FA,FD,DU,DD='POS_FACEUP_ATTACK','POS_FACEDOWN_ATTACK','POS_FACEUP_DEFENSE','POS_FACEDOWN'
def make(fn,title,goal,m0,s0,m1,s1,deck0,deck1,hand1,rules='{vexset="me"}',extra=(),hand0=(),opts=''):
    o=['-- %s'%fn,'-- '+title]+['-- '+g for g in goal]+['','Debug.SetAIName("%s")'%title,'Debug.ReloadFieldBegin(DUEL_SIMPLE_AI,5)','Debug.SetPlayerInfo(0,8000,0,1)','Debug.SetPlayerInfo(1,8000,0,1)','']
    for p,ms in ((0,m0),(1,m1)):
        for seq,(c,pos) in ms: o.append('Debug.AddCard(%d,%d,%d,LOCATION_MZONE,%d,%s) -- %s'%(NM[c],p,p,seq,pos,c))
    for p,ss in ((0,s0),(1,s1)):
        for seq,c in enumerate(ss): o.append('Debug.AddCard(%d,%d,%d,LOCATION_SZONE,%d,POS_FACEDOWN) -- %s'%(NM[c],p,p,seq,c))
    for c in hand1: o.append('Debug.AddCard(%d,1,1,LOCATION_HAND,0,POS_FACEDOWN)'%NM[c])
    for c in hand0: o.append('Debug.AddCard(%d,0,0,LOCATION_HAND,0,POS_FACEDOWN)'%NM[c])
    for c in extra: o.append('Debug.AddCard(%d,0,0,LOCATION_EXTRA,0,POS_FACEDOWN)'%NM[c])
    for p,d in ((0,deck0),(1,deck1)):
        for c in d: o.append('Debug.AddCard(%d,%d,%d,LOCATION_DECK,0,POS_FACEDOWN)'%(NM[c],p,p))
    o+=['','Debug.ReloadFieldEnd()','','BILELYUGI_RULES=%s -- rules of Bilel&&Yugi in this puzzle (bilelyugi_global.lua)'%rules]
    o+=['','Debug.ShowHint("%s")'%'\\n'.join([title]+goal)]
    open(fn,'w').write('\r\n'.join(o)+'\r\n')
mix=['ALEX','MST','ELF','MF','CELTIC','NEG','ALPHA','ALEX','BOOK','DM','ELF','MST','CELTIC','MF','ALEX','JAR','ELF','NEG','DM','CELTIC']
opp=['ELF','CELTIC','MST','ALEX','JAR','ELF','CELTIC','SKULL','ELF','MST','ALEX','CELTIC']*2
make('BilelYugi_Test24_VexSet-and-Abilities.lua','Test 24: Vex-set + abilities',['End your turn 1.','On his turn, one window offers both.','Try each button once.'],
 [(1,('BETA',FA)),(2,('ALEX',FA)),(3,('ELF',DU))],['MST'],[(1,('SKULL',FA)),(3,('ELF',FA))],['JAR','MST'],mix,opp,['CELTIC','ALEX'])
make('BilelYugi_Test25_VexSet-and-Battle.lua','Test 25: his Battle Phase',['End your turn 1. He attacks.','Vex step: Block, but no Vex-set.','After the battle: Vex-set again.'],
 [(1,('ALPHA',FA)),(2,('ELF',DU)),(3,('CELTIC',FA))],['MST'],[(1,('BEWD',FA)),(2,('SKULL',FA)),(3,('ALEX',FA))],['JAR'],mix,opp,['ELF'])
make('BilelYugi_Test26_VexSet-Full-Field.lua','Test 26: my field is full',['Your normal zones are almost full.','The Vex-set still works:','it has its own 10 zones.'],
 [(0,('BETA',FA)),(1,('ALEX',FA)),(2,('ELF',DU)),(3,('CELTIC',DU))],['MST','MF','NEG','BOOK'],[(1,('SKULL',FA)),(3,('ELF',FA))],['JAR'],mix,opp,['CELTIC'])

opp5=[(1,('SKULL',FA)),(2,('ELF',DU)),(3,('CELTIC',FA))]
def five(n,L,role,goal,m): make('BilelYugi_Test%d_Leader-%s.lua'%(n,L.capitalize()),'Test %d: Leader %s'%(n,L.capitalize()),goal,[(1,(L,FA))]+m,['MST'],opp5,['JAR'],mix,opp,['ELF'])
five(27,'GAMMA','',['Manifest your hidden monsters.','Change the position of a Warrior.'],[(0,('ALEX',FD)),(2,('ELF',FD)),(3,('CELTIC',FA))])
five(28,'DELTA','',['End your turn 1. He attacks.','Block with Delta or a Defense monster.'],[(0,('ALEX',FD)),(2,('ELF',DU)),(3,('CELTIC',DU))])
five(29,'EPSILON','',['End your turn 1.','On his turn: Vex Attack, Level 5+.'],[(0,('DM',FD)),(2,('SKULL',FA)),(3,('ELF',DU))])
five(30,'KAPPA','',['Swap zones and change positions,','on both turns.'],[(0,('ALEX',FA)),(2,('ELF',DU)),(3,('CELTIC',FA))])
five(31,'LAMBDA','',['All 5 abilities, once each per turn.','Try them on his turn.'],[(0,('ALEX',FD)),(2,('ELF',DU)),(3,('SKULL',FA))])

# THE ASSEMBLED GAME: every rule at once
NM.update(SUMMA=900100001,SA=900100002,SB=900100003,SC=900100005)
mix2=['SA','MST','SB','ALEX','BETA','SC','MF','CELTIC','ELF','BOOK','SC','DM','ALEX','MST','SC','ELF','ALPHA','NEG','JAR','CELTIC']
make('BilelYugi_Test32_EVERYTHING.lua','Test 32: EVERYTHING',['Pyramid + Vex-set + Leader + Summa.','Turn 1: Summa Summon the dragon','with A (1200/800) and B (1800/1000).'],
 [(0,('SA',FA)),(1,('BETA',FA)),(2,('SB',FA)),(3,('ALEX',FD))],['MST'],[(1,('SKULL',FA)),(2,('ELF',DU)),(3,('CELTIC',FA))],['JAR'],mix2,opp,['ELF'],rules='{vexset="me",pyramid=true,summa=true}',extra=['SUMMA'])

NM.update(EYE=900000511,HAND=900000512,GIFT=900000513,LOCK=900000514,SCOUT=900000516,THIEF=900000517,EXCH=900000518,GUARD=900000519,IDOL=900000520,ARCHI=900000521,BARR=900000522)
pym=['GUARD','ALEX','ELF','GUARD','CELTIC','DM','ELF','ALPHA','GUARD','ALEX','CELTIC','ELF','MST','GUARD','DM','ALEX','ELF','CELTIC','BOOK','ALEX','ELF','GUARD']
pyo=['ALEX','IDOL','ELF','CELTIC','ALEX','GUARD','ELF','IDOL','CELTIC','ALEX','ELF','GUARD','CELTIC','ALEX','ELF','IDOL','CELTIC','ALEX','ELF','GUARD','CELTIC','ALEX']
make('BilelYugi_Test33_PYRAMID-Cards.lua','Test 33: the Pyramid cards',['Both Pyramids already have 3 layers.','Click a Pyramid to see its triangle.','Try the 9 cards of your hand.'],
 [],[],[(2,('ELF',DU))],[],pym,pyo,[],rules='{pyramid=true,layers=3}',hand0=['EYE','THIEF','EXCH','HAND','GIFT','LOCK','ARCHI','SCOUT','BARR'])

# ---- v14-16: the new mechanics (exploratory)
NM.update(KEEP=900000530,CALL=900000531,GATE=900000532,FUEL=900000533,TOLL=900000534,RETURN=900000535,SMUG=900000536,RAID=900000537,STRIKE=900000540,SHELT=900000541,DENY=900000542,WIND=900000543,BLADE=900000545,LENS=900000546,BANNER=900000547,
 SHATTER=900000550,SILENCE=900000551,AMBUSH=900000552,BBLADE=900000555,BFORT=900000556,BLUFF=900000557,TIDE=900000560,SENT=900000561,DAY=900000565,CALM=900000567,TKEY=900000569,LIBRARY=900000570,BASTION=900000571,
 DAWN=900000575,WAR=900000576,JUDGE=900000577,WELL=900000580,FORGE=900000581,STARD=44508094)
def side(a,b): return 'side={[0]={%s},[1]={%s}}'%(','.join(str(NM[x]) for x in a),','.join(str(NM[x]) for x in b))
sd=['ALEX','DM','BEWD','MST','MF','CELTIC','GUARD','EYE','ALPHA','BOOK','STARD','LIBRARY']; so=['SKULL','ELF','MST','JAR','ALEX']
make('BilelYugi_Test34_SideDeck-Reload-Bridge.lua','Test 34: Side Deck, Reload, Bridge',['Your Side Deck has 12 cards (left of the field).','Try the Bridge cards of your hand.','End your turn: Reload Phase, up to 3 cards.'],
 [(2,('KEEP',FA))],[],[(2,('ELF',DU))],['JAR'],pym,pyo,[],rules='{vexset="me",pyramid=true,layers=2,%s}'%side(sd,so),hand0=['CALL','GATE','FUEL','RETURN','RAID','SMUG','HAND'])
make('BilelYugi_Test35_VexPlay-Armaments.lua','Test 35: Vex-Play and Armaments',['Equip the Leader: more abilities.','In a Vex window: button Play a Vex-Play card.','End your turn and play them on his turn.'],
 [(1,('ALPHA',FA)),(2,('ALEX',FD)),(3,('ELF',DU))],['STRIKE'],opp5,['JAR'],mix,opp,['ELF'],hand0=['STRIKE','SHELT','WIND','BLADE','LENS','BANNER'])
make('BilelYugi_Test36_Break.lua','Test 36: Break',['Play Jar of Greed (Set), then answer with MST.','When the first Link has resolved,','a window asks: play a Break card?'],
 [(2,('ALEX',FA))],['JAR','MST'],[(1,('SKULL',FA)),(2,('ELF',DU))],['MF','NEG'],mix,opp,['ELF'],rules='{vexset="me"}',hand0=['SHATTER','SILENCE','AMBUSH','MST','BFORT','ALEX'])
make('BilelYugi_Test37_Blind-Reverse.lua','Test 37: Blind and Reverse',['A Blind card is activated face-down.','Reverse Tide: the Chain resolves','from Link 1 upwards.'],
 [(2,('ALEX',FA))],['JAR'],[(1,('SKULL',FA)),(2,('ELF',DU))],['MF'],mix,opp,['ELF'],rules='{vexset="me"}',hand0=['BBLADE','BFORT','BLUFF','TIDE','SENT','MST'])
make('BilelYugi_Test38_Double-Sided.lua','Test 38: Double-sided cards',['Summon Day Warden, then click it:','Turn this card over.','Turning Key turns it again.'],
 [(1,('CALM',FA)),(3,('ALEX',FA))],['MST'],[(1,('SKULL',FA)),(2,('ELF',DU))],['MF','JAR'],mix,opp,['ELF'],rules='{vexset="me"}',hand0=['DAY','TKEY','TKEY','BOOK','CALM'])
make('BilelYugi_Test39_ExtraSpells-Phase-Neutral.lua','Test 39: Extra Spells, Phase, Neutral',['Set 2 Spells/Traps, then open your Extra Deck.','Phase cards: next to the phase bar.','Neutral cards: 1 place for both players.'],
 [(2,('ALEX',FA))],['MST','MF','NEG'],[(1,('SKULL',FA)),(2,('ELF',DU))],['JAR'],mix,opp,['ELF'],rules='{vexset="me"}',extra=['LIBRARY','BASTION'],hand0=['DAWN','WAR','JUDGE','WELL','FORGE'])
