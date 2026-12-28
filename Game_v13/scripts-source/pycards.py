# CLAUDE-LEAD v12: the 11 Pyramid cards (table -> database + scripts), Summa test cards, pictures list. Names and texts: short, like official cards
import sqlite3,os,sys
F=sys.argv[1] if len(sys.argv)>1 else '../files'
SP,QP,TRC,CSP,MON=2,0x10002,0x20004,0x20002,0x21
C=[]
def card(id,name,typ,desc,strs=(),atk=0,df=0,lv=0,race=0,attr=0,lua=None): C.append(dict(id=id,name=name,typ=typ,desc=desc,strs=strs,atk=atk,df=df,lv=lv,race=race,attr=attr,lua=lua))
card(900000511,'Pyramid Eye',SP,"Look at cards in a Pyramid: the whole Pyramid, 1 layer (your choice, the newest or a random one), or 1 random card of a layer you choose. If it is your opponent's Pyramid, you decide whether they are told.",
 ['My Pyramid',"Opponent's Pyramid (in secret)","Opponent's Pyramid (opponent is told)",'The whole Pyramid','A layer I choose','The newest layer','A random layer','1 random card of a layer I choose','Your opponent looked at a part of your Pyramid.'])
card(900000512,'Pyramid Hand',SP,"Take a whole layer of a Pyramid, or pick 1 card in it without seeing it; then add what you took to its owner's hand, send it to the Graveyard, shuffle it into the Deck, or banish it face-up. Each card leaves a hole.",
 ['My Pyramid',"Opponent's Pyramid",'Take a whole layer','Pick 1 card in the whole Pyramid','Pick 1 card in a layer I choose',"To its owner's hand",'To the Graveyard','Back to the Deck (shuffled)','Banish face-up'])
card(900000513,'Pyramid Gift',SP,'If your Pyramid has a hole: Put 1 card from your hand face-down into a hole of your Pyramid.',['The first hole','A layer I choose'])
card(900000514,'Pyramid Lock',SP,'Until the end of your opponent\'s next turn, they cannot Build and/or cannot Claim (your choice).',['Opponent cannot Build','Opponent cannot Claim','Both','No Build until the end of this player\'s next turn.','No Claim until the end of this player\'s next turn.'])
card(900000516,'Pyramid Scout',CSP,"Once per turn: You can look at the first card (on the left) of each layer of your opponent's Pyramid. They are told, but do not see the cards. Then, if you saw a Level 4 or lower monster, you can Special Summon 1 of them to your field.",
 ['Look at the first card of each layer','Special Summon 1 Level 4 or lower monster?','Your opponent looked at your Pyramid.'])
HEAD='''local s,id=GetID()
'''
card(900000517,'Pyramid Thief',SP,"Pick 1 card in your opponent's Pyramid without seeing it, and add it to your hand.",[],lua='''function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(function(e,tp) return Pyramid and Pyramid.CanTouch(tp,1-tp) and Pyramid.GetAll(1-tp):GetCount()>0 end)
	e1:SetOperation(function(e,tp)
		local g=Pyramid.Pick(tp,Pyramid.GetAll(1-tp),1,1)
		if g:GetCount()>0 then Pyramid.Steal(tp,g) end
	end)
	c:RegisterEffect(e1)
end
''')
card(900000518,'Pyramid Exchange',QP,"Pick 1 card in either player's Pyramid without seeing it: Send it to the Graveyard, and put 1 card from your hand face-down in its place.",['My Pyramid',"Opponent's Pyramid"],lua='''function s.owners(tp)
	local t={}
	for i,p in ipairs{tp,1-tp} do
		if Pyramid.CanTouch(tp,p) and Pyramid.GetAll(p):GetCount()>0 then t[#t+1]={p,aux.Stringid(id,i-1)} end
	end
	return t
end
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(function(e,tp) return Pyramid and #s.owners(tp)>0 and Duel.IsExistingMatchingCard(aux.TRUE,tp,LOCATION_HAND,0,1,e:GetHandler()) end)
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)
end
function s.activate(e,tp)
	local t=s.owners(tp)
	if #t==0 or Duel.GetFieldGroupCount(tp,LOCATION_HAND,0)==0 then return end
	local p=t[1][1]
	if #t==2 then p=t[Pyramid.Option(tp,7,t[1][2],t[2][2])+1][1] end
	local old=Pyramid.Pick(tp,Pyramid.GetAll(p),1,1):GetFirst()
	if not old then return end
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(900000010,8))
	local new=Duel.SelectMatchingCard(tp,aux.TRUE,tp,LOCATION_HAND,0,1,1,nil):GetFirst()
	if new then Pyramid.Swap(old,new,Pyramid.ToGrave) end
end
''')
card(900000519,'Pyramid Guardian',MON,'If this card is added to your hand by Claiming your Pyramid: You can Special Summon it.',['Special Summon it'],1000,2000,4,0x100,1,'''function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetCategory(CATEGORY_SPECIAL_SUMMON)
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetProperty(EFFECT_FLAG_DELAY)
	e1:SetCode(EVENT_CUSTOM+900000501)   --Pyramid.EV_CLAIMED
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk)
		local c=e:GetHandler()
		if chk==0 then return Duel.GetLocationCount(tp,LOCATION_MZONE)>0 and c:IsCanBeSpecialSummoned(e,0,tp,false,false) end
		Duel.SetOperationInfo(0,CATEGORY_SPECIAL_SUMMON,c,1,tp,0)
	end)
	e1:SetOperation(function(e,tp)
		local c=e:GetHandler()
		if c:IsRelateToEffect(e) then Duel.SpecialSummon(c,0,tp,tp,false,false,POS_FACEUP) end
	end)
	c:RegisterEffect(e1)
end
''')
card(900000520,'Cursed Idol of the Pyramid',MON,"If your opponent takes this card out of your Pyramid with a card effect: Inflict 1000 damage to them.",['Inflict 1000 damage'],1300,1300,3,8,32,'''function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetCategory(CATEGORY_DAMAGE)
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_F)
	e1:SetProperty(EFFECT_FLAG_PLAYER_TARGET+EFFECT_FLAG_DAMAGE_STEP+EFFECT_FLAG_DELAY)
	e1:SetCode(EVENT_CUSTOM+900000502)   --Pyramid.EV_TAKEN: rp = who took it, ep = the owner of the Pyramid
	e1:SetCondition(function(e,tp,eg,ep,ev,re,r,rp) return rp~=ep and ep==e:GetHandler():GetOwner() end)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return true end
		local p=1-e:GetHandler():GetOwner()
		Duel.SetTargetPlayer(p)
		Duel.SetTargetParam(1000)
		Duel.SetOperationInfo(0,CATEGORY_DAMAGE,nil,0,p,1000)
	end)
	e1:SetOperation(function()
		local p,d=Duel.GetChainInfo(0,CHAININFO_TARGET_PLAYER,CHAININFO_TARGET_PARAM)
		Duel.Damage(p,d,REASON_EFFECT)
	end)
	c:RegisterEffect(e1)
end
''')
card(900000521,'Pyramid Architect',MON,'If this card is Normal Summoned: You can Build the next layer of your Pyramid.',['Build the next layer of your Pyramid'],1600,1400,4,2,1,'''function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetCode(EVENT_SUMMON_SUCCESS)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Pyramid~=nil and Pyramid.CanBuild(tp) end end)
	e1:SetOperation(function(e,tp) if Pyramid then Pyramid.BuildByEffect(tp) end end)
	c:RegisterEffect(e1)
end
''')
card(900000522,'Pyramid Barrier',TRC,"Your opponent's card effects cannot look at, pick, exchange or take out the cards of your Pyramid.",[],lua='''function s.initial_effect(c)
	local e0=Effect.CreateEffect(c)
	e0:SetType(EFFECT_TYPE_ACTIVATE)
	e0:SetCode(EVENT_FREE_CHAIN)
	c:RegisterEffect(e0)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetProperty(EFFECT_FLAG_PLAYER_TARGET)
	e1:SetCode(900000522)   --Pyramid.EFFECT_GUARD
	e1:SetRange(LOCATION_SZONE)
	e1:SetTargetRange(1,0)
	c:RegisterEffect(e1)
end
''')
def write(p,rows):
    if os.path.exists(p): os.remove(p)
    d=sqlite3.connect(p)
    d.execute('create table datas(id integer primary key,ot integer,alias integer,setcode integer,type integer,atk integer,def integer,level integer,race integer,attribute integer,category integer)')
    d.execute('create table texts(id integer primary key,name text,desc text,'+','.join('str%d text'%i for i in range(1,17))+')')
    for c in rows:
        d.execute('insert into datas values(?,3,0,0,?,?,?,?,?,?,0)',(c['id'],c['typ'],c['atk'],c['df'],c['lv'],c['race'],c['attr']))
        d.execute('insert into texts values(?,?,?'+',?'*16+')',[c['id'],c['name'],c['desc']]+list(c['strs'])+['']*(16-len(c['strs'])))
    d.commit(); d.close()
if __name__=='__main__':
    tok=dict(id=900000515,name='Pyramid rule texts',typ=0x4011,desc='Texts of the Pyramid rule. Not a playable card.',strs=['Hole in your Pyramid: you cannot Claim.'],atk=0,df=0,lv=1,race=0,attr=0)
    write(F+'/expansions/BilelYugi_PyramidCards.cdb',C+[tok])
    for c in C:
        if c['lua']: open(F+'/expansions/script/c%d.lua'%c['id'],'w').write('--%s (%d) - Bilel&&Yugi, CLAUDE-LEAD v12 - doors and events: bilelyugi_pyramid.lua\n'%(c['name'],c['id'])+HEAD+c['lua'])
    d=sqlite3.connect(F+'/expansions/bilelyugi_pyramid.cdb'); d.execute("update texts set str7='Pyramid: pick a card, without seeing it' where id=900000502")
    for i,t in ((8,'Pyramid: whose Pyramid?'),(9,'Pyramid: which cards?'),(10,'Pyramid: where do they go?'),(11,'Pyramid: choose a layer'),(12,'Pyramid: what do you lock?'),(13,'Pyramid: into which hole?')): d.execute('update texts set str%d=? where id=900000502'%i,(t,))
    d.commit()
    #Summa test cards: names of characters instead of "Material A"
    d=sqlite3.connect(F+'/expansions/cards_summa.cdb')
    for i,n,t in ((900100001,'Summa Test Dragon',None),(900100002,'Summa Squire','Material for a Summa Summon (ATK 1200 / DEF 800). With "Summa Knight" it is exactly 3000 / 1800.'),(900100003,'Summa Knight','Material for a Summa Summon (ATK 1800 / DEF 1000). With "Summa Squire" it is exactly 3000 / 1800.'),
      (900100004,'Summa Broken Blade','Material for a Summa Summon (ATK 1800 / DEF 900). With "Summa Squire" the DEF is 100 too low: no Summa.'),(900100005,'Summa Archer','Material for a Summa Summon (ATK 1000 / DEF 600). Three of them are exactly 3000 / 1800.'),(900100006,'Summa Lone Giant','ATK 3000 / DEF 1800 alone: a Summa Summon needs at least 2 materials.')):
        d.execute('update texts set name=? where id=?',(n,i))
        if t: d.execute('update texts set desc=? where id=?',(t,i))
    d.commit(); print(len(C),'pyramid cards')
