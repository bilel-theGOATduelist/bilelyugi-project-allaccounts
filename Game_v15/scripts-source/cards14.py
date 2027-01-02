# CLAUDE-LEAD v14-16 (exploratory): the cards of the new mechanics. Table -> database, scripts, pictures (cards14_art), names of the families
import sqlite3,os,sys
F=sys.argv[1] if len(sys.argv)>1 else '../files'
SP,QP,CSP,EQ,TR,CTR,MON=2,0x10002,0x20002,0x40002,4,0x20004,0x21
SET={'bridge':0xb01,'vexplay':0xb02,'break':0xb03,'blind':0xb04,'reverse':0xb05,'extra':0xb06,'phase':0xb07,'neutral':0xb08,'two':0xb09,'arms':0xb0a}
NAMES={'bridge':'Bridge','vexplay':'Vex-Play','break':'Break','blind':'Blind','reverse':'Reverse','extra':'Extra Deck Spell/Trap','phase':'Phase card','neutral':'Neutral','two':'Double-sided','arms':'Vex Armament'}
C=[]
def card(id,fam,name,typ,desc,lua,strs=(),atk=0,df=0,lv=0,race=0,attr=0,icon='help',col=('#fff','#888','#222'),bk='rays'):
    C.append(dict(id=id,fam=fam,name=name,typ=typ,desc=desc,strs=strs,atk=atk,df=df,lv=lv,race=race,attr=attr,lua=lua,icon=icon,col=col,bk=bk))
EA,WA,FI,WI,LI,DA=1,2,4,8,16,32
SIDE='Duel.LoadScript("bilelyugi_side.lua")\n'; PLAY='Duel.LoadScript("bilelyugi_vexplay.lua")\n'; CH='Duel.LoadScript("bilelyugi_chain.lua")\n'; NEW='Duel.LoadScript("bilelyugi_newcards.lua")\n'; INT='Duel.LoadScript("bilelyugi_vex_interactions.lua")\n'
def act(op,target=None,code='EVENT_FREE_CHAIN',cat=None,extra='',cost=None):
    return '''	local e1=Effect.CreateEffect(c)
%s	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(%s)
%s%s%s	e1:SetOperation(%s)
	c:RegisterEffect(e1)
'''%('	e1:SetCategory(%s)\n'%cat if cat else '',code,extra,'	e1:SetCost(%s)\n'%cost if cost else '','	e1:SetTarget(%s)\n'%target if target else '',op)
def ini(body): return 'function s.initial_effect(c)\n'+body+'end\n'
def chk(cond): return 'function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return %s end end'%cond
def ign(op,cond,rng='LOCATION_MZONE',cost=None,cat=None,once=True):
    return '''	local e2=Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id,0))
%s	e2:SetType(EFFECT_TYPE_IGNITION)
	e2:SetRange(%s)
%s%s	e2:SetTarget(%s)
	e2:SetOperation(%s)
	c:RegisterEffect(e2)
'''%('	e2:SetCategory(%s)\n'%cat if cat else '',rng,'	e2:SetCountLimit(1)\n' if once else '','	e2:SetCost(%s)\n'%cost if cost else '',chk(cond),op)
CONT='	local e0=Effect.CreateEffect(c)\n	e0:SetType(EFFECT_TYPE_ACTIVATE)\n	e0:SetCode(EVENT_FREE_CHAIN)\n	c:RegisterEffect(e0)\n'
# ---------------------------------------------------------------- BRIDGE
B=('#ffe6b8','#c07a2a','#241204')
card(900000530,'bridge','Bridge Keeper',MON,'Once per turn: You can discard 1 card; add 1 card from your Side Deck to your hand. Your opponent sees it. This works while this card is face-up on the field.',
 SIDE+ini(ign('function(e,tp) Side.Call(tp,Side.Select(tp,tp,1,1,s.f)) end','#Side.Get(tp,s.f)>0',cost='s.cost'))+'''function s.f(c) return not Side.IsExtra(c) end
function s.cost(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return Duel.IsExistingMatchingCard(Card.IsDiscardable,tp,LOCATION_HAND,0,1,nil) end
	Duel.DiscardHand(tp,Card.IsDiscardable,1,1,REASON_COST+REASON_DISCARD)
end
''',['Discard 1 card; add 1 card from your Side Deck to your hand'],1500,1500,4,2,EA,'stone-bridge',B,'rock')
card(900000531,'bridge','Bridge Call',SP,'Add 1 monster from your Side Deck to your hand. Your opponent sees it.',
 SIDE+ini(act('function(e,tp) Side.Call(tp,Side.Select(tp,tp,1,1,s.f)) end',chk('#Side.Get(tp,s.f)>0')))+'function s.f(c) return c:IsMonster() and not Side.IsExtra(c) end\n',icon='trumpet-flag',col=B,bk='rays')
card(900000532,'bridge','Bridge Gate',CSP,'Once per turn: You can Special Summon 1 Level 4 or lower monster from your Side Deck. This works while this card is face-up on the field.',
 SIDE+ini(CONT+ign('function(e,tp) if Duel.GetLocationCount(tp,LOCATION_MZONE)>0 then Side.Deploy(tp,Side.Select(tp,tp,1,1,s.f,e,tp)) end end','Duel.GetLocationCount(tp,LOCATION_MZONE)>0 and #Side.Get(tp,s.f,e,tp)>0','LOCATION_SZONE',cat='CATEGORY_SPECIAL_SUMMON'))+'function s.f(c,e,tp) return c:IsLevelBelow(4) and c:GetLevel()>0 and Side.CanDeploy(c,e,tp) end\n',
 ['Special Summon 1 Level 4 or lower monster from your Side Deck'],icon='portal' if False else 'gate',col=B,bk='rock')
card(900000533,'bridge','Bridge Fuel',SP,'Put up to 2 Extra Deck cards from your Side Deck into your Extra Deck.',
 SIDE+ini(act('function(e,tp) Side.Fuel(tp,Side.Select(tp,tp,1,2,Side.IsExtra)) end',chk('#Side.Get(tp,Side.IsExtra)>0'))),icon='fuel-tank' ,col=B,bk='fire')
card(900000534,'bridge','Bridge Toll',CTR,"Once per turn, when your opponent Special Summons a monster: You can send 1 card from your Side Deck to the Graveyard; inflict 500 damage to your opponent.",
 SIDE+ini(CONT+'''	local e2=Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id,0))
	e2:SetCategory(CATEGORY_DAMAGE)
	e2:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_TRIGGER_O)
	e2:SetCode(EVENT_SPSUMMON_SUCCESS)
	e2:SetRange(LOCATION_SZONE)
	e2:SetCountLimit(1)
	e2:SetCondition(function(e,tp,eg) return eg:IsExists(Card.IsSummonPlayer,1,nil,1-tp) end)
	e2:SetTarget('''+chk('Side.Count(tp)>0')+''')
	e2:SetOperation(function(e,tp) if Side.ToGrave(tp,Side.Select(tp,tp,1,1))>0 then Duel.Damage(1-tp,500,REASON_EFFECT) end end)
	c:RegisterEffect(e2)
'''),['Send 1 card from your Side Deck to the Graveyard; 500 damage'],icon='toll' if False else 'coins',col=B,bk='rock')
card(900000535,'bridge','Bridge Return',QP,'Put 1 other card from your hand, field or Graveyard into your Side Deck; then draw 1 card.',
 SIDE+ini(act('''function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(900000011,7))
		local g=Duel.SelectMatchingCard(tp,s.f,tp,LOCATION_HAND+LOCATION_ONFIELD+LOCATION_GRAVE,0,1,1,e:GetHandler(),tp)
		if #g>0 and Side.Return(g)>0 then Duel.BreakEffect() Duel.Draw(tp,1,REASON_EFFECT) end
	end''',chk('Duel.IsPlayerCanDraw(tp,1) and Duel.IsExistingMatchingCard(s.f,tp,LOCATION_HAND+LOCATION_ONFIELD+LOCATION_GRAVE,0,1,e:GetHandler(),tp)'),cat='CATEGORY_DRAW'))+'function s.f(c,tp) return Side.CanReturn(c) and c:GetOwner()==tp end\n',icon='return-arrow',col=B,bk='stars')
card(900000536,'bridge','Bridge Smuggler',SP,'If your Pyramid has a hole: Put 1 card from your Side Deck face-down into it.',
 SIDE+ini(act('function(e,tp) local c=Side.Select(tp,tp,1,1,s.f):GetFirst() if c then Side.ToPyramid(tp,c) end end',chk('Pyramid~=nil and Pyramid.HasHoles(tp) and #Side.Get(tp,s.f)>0')))+'function s.f(c) return not Side.IsExtra(c) end\n',icon='great-pyramid',col=B,bk='sand')
card(900000537,'bridge','Bridge Raider',MON,"If this card is Normal Summoned: You can look at your opponent's Side Deck, and banish 1 card from it.",
 SIDE+ini('''	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetCode(EVENT_SUMMON_SUCCESS)
	e1:SetTarget('''+chk('Side.Count(1-tp)>0')+''')
	e1:SetOperation(function(e,tp) Side.Banish(tp,Side.Select(tp,1-tp,1,1)) end)
	c:RegisterEffect(e1)
'''),["Look at your opponent's Side Deck and banish 1 card"],1800,900,4,1,DA,'robber',B,'rock')
# ---------------------------------------------------------------- VEX-PLAY
V=('#ecd9ff','#8a3fd0','#1a0630'); VT='Vex-Play: Play this card in a Vex window, from your hand or face-down on your field. Only another Vex-Play card can answer it.\r\n'
def vp(d): return PLAY+ini('	VexPlay.Register(c,{%s})\n'%d)
card(900000540,'vexplay','Vex-Play: Strike',SP,VT+'Destroy 1 monster your opponent controls with 2000 or less ATK.',
 vp('''
		con=function(p) return Duel.IsExistingMatchingCard(s.f,p,0,LOCATION_MZONE,1,nil) end,
		choose=function(p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_DESTROY)
			local g=Duel.SelectMatchingCard(p,s.f,p,0,LOCATION_MZONE,1,1,nil)
			if #g>0 then Duel.HintSelection(g) return g:GetFirst() end
		end,
		op=function(p,tc) if tc:IsLocation(LOCATION_MZONE) then Duel.Destroy(tc,REASON_EFFECT) end end,
	''')+'function s.f(c) return c:IsFaceup() and c:IsAttackBelow(2000) end\n',icon='lightning-trio',col=V,bk='rays')
card(900000541,'vexplay','Vex-Play: Shelter',SP,VT+'Choose 1 monster you control: this turn, it cannot be destroyed by battle or by card effects.',
 vp('''
		con=function(p) return Duel.IsExistingMatchingCard(aux.TRUE,p,LOCATION_MZONE,0,1,nil) end,
		choose=function(p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_TARGET)
			local g=Duel.SelectMatchingCard(p,aux.TRUE,p,LOCATION_MZONE,0,1,1,nil)
			if #g>0 then Duel.HintSelection(g) return g:GetFirst() end
		end,
		op=function(p,tc,x)
			if not tc:IsLocation(LOCATION_MZONE) then return end
			for _,code in ipairs{EFFECT_INDESTRUCTABLE_BATTLE,EFFECT_INDESTRUCTABLE_EFFECT} do
				local e=Effect.CreateEffect(x.c)
				e:SetType(EFFECT_TYPE_SINGLE)
				e:SetProperty(EFFECT_FLAG_SET_AVAILABLE)
				e:SetCode(code)
				e:SetValue(1)
				e:SetReset(RESETS_STANDARD_PHASE_END)
				tc:RegisterEffect(e,true)
			end
		end,
	'''),icon='magic-shield',col=V,bk='stars')
card(900000542,'vexplay','Vex-Play: Denial',SP,VT+'Only as an answer: Negate the Vex-Play card you answer.',
 vp('answer="only",con=function(p,x) return x~=nil and x.p~=p end,op=function(p,d,x) if x.answers then x.answers.negated=true end end'),icon='cancel',col=V,bk='rock')
card(900000543,'vexplay','Vex-Play: Second Wind',SP,VT+'This turn, your face-up Vex Leader can use 1 more ability in each phase.',
 PLAY+INT+ini('''	VexPlay.Register(c,{
		con=function(p) return Duel.IsExistingMatchingCard(s.f,p,LOCATION_MZONE,0,1,nil) end,
		op=function(p,d,x)
			local tc=Duel.GetFirstMatchingCard(s.f,p,LOCATION_MZONE,0,nil)
			if not tc then return end
			local e=Effect.CreateEffect(x.c)
			e:SetType(EFFECT_TYPE_SINGLE)
			e:SetCode(VexInt.EFFECT_PHASE)
			e:SetValue(1)
			e:SetReset(RESETS_STANDARD_PHASE_END)
			tc:RegisterEffect(e,true)
		end,
	})
''')+'function s.f(c) return c:IsFaceup() and VexInt.IsLeader(c) end\n',icon='winged-shield',col=V,bk='stars')
# ---------------------------------------------------------------- VEX ARMAMENTS
A_=('#ffe9a8','#b0902a','#201604')
def arm(id,name,desc,icon,d,atk=0):
    card(id,'arms',name,EQ,desc,INT+'local GRANT\n'+ini('''	GRANT=GRANT or VexInt.DefineGrant{%s}
	aux.AddEquipProcedure(c,nil,VexInt.IsLeader)
	local e2=Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_EQUIP)
	e2:SetCode(VexInt.EFFECT_GRANT)
	e2:SetLabel(GRANT)
	c:RegisterEffect(e2)
'''%d+('''	local e3=Effect.CreateEffect(c)
	e3:SetType(EFFECT_TYPE_EQUIP)
	e3:SetCode(EFFECT_UPDATE_ATTACK)
	e3:SetValue(%d)
	c:RegisterEffect(e3)
'''%atk if atk else '')),icon=icon,col=A_,bk='rays')
arm(900000545,'Vex Blade','Equip only to a Vex Leader. It gains 500 ATK and can use Vex Attack 2 more times per turn. If it did not have Vex Attack, it gets it (any of your monsters can attack).','broadsword','act="vex_attack",uses=2,match=function(tc,leader) return true end',500)
arm(900000546,'Vex Lens','Equip only to a Vex Leader. It can use Manifest 2 more times per turn. If it did not have Manifest, it gets it (any other monster).','all-seeing-eye','act="manifest",uses=2,match=function(tc,leader) return tc~=leader end')
card(900000547,'arms','Vex Banner',CSP,'Your face-up Vex Leader can use 2 abilities in each phase, instead of 1.',INT+ini(CONT+'''	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetCode(VexInt.EFFECT_PHASE)
	e1:SetRange(LOCATION_SZONE)
	e1:SetTargetRange(LOCATION_MZONE,0)
	e1:SetTarget(function(e,c) return VexInt.IsLeader(c) end)
	e1:SetValue(1)
	c:RegisterEffect(e1)
'''),icon='flying-flag' ,col=A_,bk='rays')
# ---------------------------------------------------------------- BREAK
K=('#ffd6c8','#d0402a','#280804'); KT='Break: Play this card between two Chain Links, while a Chain resolves: from your hand in your turn, or face-down on your field.\r\n'
card(900000550,'break','Break: Shatter',SP,KT+'Destroy 1 card on the field.',CH+ini('''	Break.Register(c,{
		con=function(p) return Duel.IsExistingMatchingCard(aux.TRUE,p,LOCATION_ONFIELD,LOCATION_ONFIELD,1,nil) end,
		op=function(e,p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_DESTROY)
			local g=Duel.SelectMatchingCard(p,aux.TRUE,p,LOCATION_ONFIELD,LOCATION_ONFIELD,1,1,nil)
			if #g>0 then Duel.HintSelection(g) Duel.Destroy(g,REASON_EFFECT) end
		end,
	})
'''),icon='broken-shield',col=K,bk='fire')
card(900000551,'break','Break: Silence',SP,KT+"Negate the effect of the next Chain Link, if it is your opponent's.",CH+ini('''	Break.Register(c,{
		con=function(p) local n,q=Break.Next() return n~=nil and q~=p end,
		op=function(e,p) local n=Break.Next() if n then Duel.NegateEffect(n) end end,
	})
'''),icon='silence',col=K,bk='rock')
card(900000552,'break','Break: Ambush',SP,KT+'Special Summon 1 Level 4 or lower monster from your hand.',CH+ini('''	Break.Register(c,{
		con=function(p) return Duel.GetLocationCount(p,LOCATION_MZONE)>0 and Duel.IsExistingMatchingCard(s.f,p,LOCATION_HAND,0,1,nil,p) end,
		op=function(e,p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_SPSUMMON)
			local g=Duel.SelectMatchingCard(p,s.f,p,LOCATION_HAND,0,1,1,nil,p)
			if #g>0 then Duel.SpecialSummon(g,0,p,p,false,false,POS_FACEUP) end
		end,
	})
''')+'function s.f(c,p) return c:IsMonster() and c:IsLevelBelow(4) and c:GetLevel()>0 and c:IsSummonableCard() end\n',icon='wolf-head',col=K,bk='stars')
# ---------------------------------------------------------------- BLIND
N=('#c8d4ff','#38468a','#060a20'); NT='Blind: Activate this card face-down. Your opponent learns which card it is only when it resolves.\r\n'
card(900000555,'blind','Blind Blade',QP,NT+'Destroy 1 monster your opponent controls.',CH+ini('	Blind.Register(c)\n'+act('''function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_DESTROY)
		local g=Duel.SelectMatchingCard(tp,aux.TRUE,tp,0,LOCATION_MZONE,1,1,nil)
		if #g>0 then Duel.HintSelection(g) Duel.Destroy(g,REASON_EFFECT) end
	end''',chk('Duel.IsExistingMatchingCard(aux.TRUE,tp,0,LOCATION_MZONE,1,nil)'))),icon='hidden' ,col=N,bk='stars')
card(900000556,'blind','Blind Fortune',QP,NT+'Draw 2 cards, then discard 1 card.',CH+ini('	Blind.Register(c)\n'+act('function(e,tp) if Duel.Draw(tp,2,REASON_EFFECT)>0 then Duel.BreakEffect() Duel.DiscardHand(tp,nil,1,1,REASON_EFFECT+REASON_DISCARD) end end',chk('Duel.IsPlayerCanDraw(tp,2)'))),icon='card-random',col=N,bk='stars')
card(900000557,'blind','Blind Bluff',QP,NT+'If your opponent answered this card in the Chain: Draw 2 cards. If not, nothing happens.',CH+ini('	Blind.Register(c)\n'+act('function(e,tp) if s.hit[e:GetHandler()] then Duel.Draw(tp,2,REASON_EFFECT) end end','''function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return Duel.IsPlayerCanDraw(tp,2) end
		local c=e:GetHandler()
		s.hit[c]=false
		local w=Effect.GlobalEffect()   --did the opponent answer in this Chain?
		w:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
		w:SetCode(EVENT_CHAINING)
		w:SetOperation(function(_,_,_,_,_,_,_,q) if q~=tp then s.hit[c]=true end end)
		w:SetReset(RESET_CHAIN)
		Duel.RegisterEffect(w,tp)
	end'''))+'s.hit={}\n',icon='carnival-mask',col=N,bk='rays')
# ---------------------------------------------------------------- REVERSE
R_=('#c4fff0','#1f9a86','#04241e')
card(900000560,'reverse','Reverse Tide',QP,'Answer another card in a Chain: This Chain resolves from Link 1 upwards. When this card resolves: Draw 1 card.',CH+ini(act('function(e,tp) Duel.Draw(tp,1,REASON_EFFECT) end','''function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return Reverse.CanUse() end
		Reverse.Use(tp)
	end''')),icon='wave-crest',col=R_,bk='water')
card(900000561,'reverse','Reverse Sentinel',MON,"During either player's turn, when a Chain exists: You can discard this card; that Chain resolves from Link 1 upwards.",CH+ini('''	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_QUICK_O)
	e1:SetCode(EVENT_CHAINING)
	e1:SetRange(LOCATION_HAND)
	e1:SetCost(function(e,tp,eg,ep,ev,re,r,rp,chk) local c=e:GetHandler() if chk==0 then return c:IsDiscardable() end Duel.SendtoGrave(c,REASON_COST+REASON_DISCARD) end)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Reverse.CanUse() end Reverse.Use(tp) end)
	e1:SetOperation(function() end)
	c:RegisterEffect(e1)
'''),['Discard this card: the Chain resolves from Link 1 upwards'],1600,1600,4,64,WA,'anticlockwise-rotation',R_,'water')
# ---------------------------------------------------------------- DOUBLE-SIDED
def two(id,front,back,name,desc,body,strs,atk,df,lv,race,attr,icon,col,bk):
    card(id,'two',name,MON,desc,NEW+ini('	Two.Register(c,%d,%d)\n'%(front,back)+body),strs,atk,df,lv,race,attr,icon,col,bk)
DT='Double-sided: always face-up. Once per turn, in your Main Phase, you can turn it over.\r\n'
TURNED='''	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetProperty(EFFECT_FLAG_DELAY)
	e1:SetCode(Two.EV_TURNED)
	e1:SetTarget(%s)
	e1:SetOperation(%s)
	c:RegisterEffect(e1)
'''
two(900000565,900000565,900000566,'Day Warden',DT+'Your opponent cannot attack your other monsters.\r\nOTHER SIDE: Night Hunter, DARK Fiend, ATK 2000 / DEF 500. When turned to that side: destroy 1 Spell/Trap.','''	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetCode(EFFECT_CANNOT_SELECT_BATTLE_TARGET)
	e1:SetRange(LOCATION_MZONE)
	e1:SetTargetRange(0,LOCATION_MZONE)
	e1:SetValue(function(e,c) return c~=e:GetHandler() end)
	c:RegisterEffect(e1)
''',[],1200,2000,4,4,LI,'sun-radiations',('#fff6c8','#e0a830','#3a2404'),'rays')
two(900000566,900000565,900000566,'Night Hunter',DT+'When this card is turned to this side: You can destroy 1 Spell/Trap on the field.\r\nOTHER SIDE: Day Warden, LIGHT Fairy, ATK 1200 / DEF 2000. Your opponent cannot attack your other monsters.',TURNED%(chk('Duel.IsExistingMatchingCard(Card.IsSpellTrap,tp,LOCATION_ONFIELD,LOCATION_ONFIELD,1,nil)'),'''function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_DESTROY)
		local g=Duel.SelectMatchingCard(tp,Card.IsSpellTrap,tp,LOCATION_ONFIELD,LOCATION_ONFIELD,1,1,nil)
		if #g>0 then Duel.HintSelection(g) Duel.Destroy(g,REASON_EFFECT) end
	end'''),['Destroy 1 Spell/Trap'],2000,500,4,8,DA,'evil-moon',('#c8b8ff','#4a2a90','#08041c'),'stars')
two(900000567,900000567,900000568,'Dragon of the Calm Sea',DT+'You can Tribute 1 monster less to Tribute Summon this card. This card cannot be destroyed by battle.\r\nOTHER SIDE: Dragon of the Storm, WIND Dragon, ATK 2800 / DEF 1500. When turned to that side: return 1 card your opponent controls to the hand.','''	aux.AddNormalSummonProcedure(c,true,true,1,1,SUMMON_TYPE_TRIBUTE,aux.Stringid(id,0))
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_SINGLE)
	e1:SetProperty(EFFECT_FLAG_SINGLE_RANGE)
	e1:SetRange(LOCATION_MZONE)
	e1:SetCode(EFFECT_INDESTRUCTABLE_BATTLE)
	e1:SetValue(1)
	c:RegisterEffect(e1)
''',['Tribute Summon with 1 Tribute'],2000,2800,7,8192,WA,'sea-dragon',('#c8f0ff','#2a80c0','#04182c'),'water')
two(900000568,900000567,900000568,'Dragon of the Storm',DT+'When this card is turned to this side: You can return 1 card your opponent controls to the hand.\r\nOTHER SIDE: Dragon of the Calm Sea, WATER Dragon, ATK 2000 / DEF 2800. It cannot be destroyed by battle.',TURNED%(chk('Duel.IsExistingMatchingCard(Card.IsAbleToHand,tp,0,LOCATION_ONFIELD,1,nil)'),'''function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_RTOHAND)
		local g=Duel.SelectMatchingCard(tp,Card.IsAbleToHand,tp,0,LOCATION_ONFIELD,1,1,nil)
		if #g>0 then Duel.HintSelection(g) Duel.SendtoHand(g,nil,REASON_EFFECT) end
	end'''),["Return 1 card of your opponent to the hand"],2800,1500,7,8192,WI,'wyvern',('#eaf0ff','#6070a8','#0c1024'),'rays')
card(900000569,'two','Turning Key',QP,'Turn over 1 Double-sided card on the field.',NEW+ini(act('''function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_TARGET)
		local c=Duel.SelectMatchingCard(tp,s.f,tp,LOCATION_MZONE,LOCATION_MZONE,1,1,nil):GetFirst()
		if c then Two.Turn(c,tp) end
	end''',chk('Duel.IsExistingMatchingCard(s.f,tp,LOCATION_MZONE,LOCATION_MZONE,1,nil)')))+'function s.f(c) return c:IsFaceup() and Two.Other(c)~=nil end\n',icon='key' ,col=A_,bk='rays')
# ---------------------------------------------------------------- EXTRA DECK SPELLS/TRAPS
X=('#ffd0ec','#a83a86','#260620'); XT='This card is in your Extra Deck. '
card(900000570,'extra','Grand Library',CSP,XT+'To bring it out, in your Main Phase: send 2 Spells/Traps you control to the Graveyard.\r\nOnce per turn: You can draw 1 card.',NEW+ini('	Extra.Register(c,2,2)\n'+ign('function(e,tp) Duel.Draw(tp,1,REASON_EFFECT) end','Duel.IsPlayerCanDraw(tp,1)','LOCATION_SZONE',cat='CATEGORY_DRAW')),['Draw 1 card'],icon='bookshelf',col=X,bk='rays')
card(900000571,'extra','Grand Bastion',CTR,XT+'To bring it out, in your Main Phase: send 1 Spell and 1 Trap you control to the Graveyard.\r\nYour monsters gain 700 ATK and DEF.',NEW+ini('''	Extra.Register(c,2,2,nil,function(sg) return sg:IsExists(Card.IsSpell,1,nil) and sg:IsExists(Card.IsTrap,1,nil) end)
	for _,code in ipairs{EFFECT_UPDATE_ATTACK,EFFECT_UPDATE_DEFENSE} do
		local e=Effect.CreateEffect(c)
		e:SetType(EFFECT_TYPE_FIELD)
		e:SetCode(code)
		e:SetRange(LOCATION_SZONE)
		e:SetTargetRange(LOCATION_MZONE,0)
		e:SetValue(700)
		c:RegisterEffect(e)
	end
'''),icon='castle',col=X,bk='rock')
# ---------------------------------------------------------------- PHASE CARDS
Q=('#d8ffd0','#4a9a3a','#0a2006'); QT='Phase card: Place it in the Phase zone (1 zone for both players; a new Phase card sends the old one to the Graveyard). It works each turn, for the turn player.\r\n'
card(900000575,'phase','Phase of Dawn',CSP,QT+'Before Main Phase 1: the turn player draws 1 card, then discards 1 card.',NEW+ini('	PhaseCard.Register(c,PHASE_MAIN1,function(e,p) if Duel.Draw(p,1,REASON_EFFECT)>0 then Duel.DiscardHand(p,nil,1,1,REASON_EFFECT+REASON_DISCARD) end end)\n'),icon='sunrise',col=Q,bk='rays')
card(900000576,'phase','Phase of War',CSP,QT+'Before the Battle Phase: the monsters of the turn player gain 300 ATK until the end of the turn.',NEW+ini('''	PhaseCard.Register(c,PHASE_BATTLE_START,function(e,p,c)
		for tc in aux.Next(Duel.GetMatchingGroup(Card.IsFaceup,p,LOCATION_MZONE,0,nil)) do
			local a=Effect.CreateEffect(c)
			a:SetType(EFFECT_TYPE_SINGLE)
			a:SetCode(EFFECT_UPDATE_ATTACK)
			a:SetValue(300)
			a:SetReset(RESETS_STANDARD_PHASE_END)
			tc:RegisterEffect(a)
		end
	end)
'''),icon='crossed-swords',col=Q,bk='fire')
card(900000577,'phase','Phase of Judgment',CSP,QT+'Before the End Phase: the turn player takes 200 damage for each card in his hand.',NEW+ini('	PhaseCard.Register(c,PHASE_END,function(e,p) local n=Duel.GetFieldGroupCount(p,LOCATION_HAND,0) if n>0 then Duel.Damage(p,n*200,REASON_EFFECT) end end)\n'),icon='scales',col=Q,bk='rock')
# ---------------------------------------------------------------- NEUTRAL
U=('#f4f4f4','#8a90a0','#14161c'); UT='Neutral: Place it in the neutral zone (it belongs to both players; a new one replaces it). Each player, once in his own turn: '
card(900000580,'neutral','Neutral Well',CSP,UT+'Pay 500 Life Points; draw 1 card.',NEW+ini('''	Neutral.Register(c,{desc=aux.Stringid(id,0),cat=CATEGORY_DRAW,con=function(tp) return Duel.IsPlayerCanDraw(tp,1) end,
		cost=function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.CheckLPCost(tp,500) end Duel.PayLPCost(tp,500) end,
		op=function(e,tp) Duel.Draw(tp,1,REASON_EFFECT) end})
'''),['Pay 500 Life Points; draw 1 card'],icon='well',col=U,bk='water')
card(900000581,'neutral','Neutral Forge',CSP,UT+'1 monster he controls gains 1000 ATK until the end of the turn.',NEW+ini('''	Neutral.Register(c,{desc=aux.Stringid(id,0),con=function(tp) return Duel.IsExistingMatchingCard(Card.IsFaceup,tp,LOCATION_MZONE,0,1,nil) end,
		op=function(e,tp)
			Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_FACEUP)
			local tc=Duel.SelectMatchingCard(tp,Card.IsFaceup,tp,LOCATION_MZONE,0,1,1,nil):GetFirst()
			if not tc then return end
			local a=Effect.CreateEffect(e:GetHandler())
			a:SetType(EFFECT_TYPE_SINGLE)
			a:SetCode(EFFECT_UPDATE_ATTACK)
			a:SetValue(1000)
			a:SetReset(RESETS_STANDARD_PHASE_END)
			tc:RegisterEffect(a)
		end})
'''),['1 monster you control gains 1000 ATK'],icon='anvil',col=U,bk='fire')
if __name__=='__main__':
    p=F+'/expansions/BilelYugi_NewCards.cdb'
    if os.path.exists(p): os.remove(p)
    d=sqlite3.connect(p)
    d.execute('create table datas(id integer primary key,ot integer,alias integer,setcode integer,type integer,atk integer,def integer,level integer,race integer,attribute integer,category integer)')
    d.execute('create table texts(id integer primary key,name text,desc text,'+','.join('str%d text'%i for i in range(1,17))+')')
    HEAD='local s,id=GetID()\n'
    for c in C:
        fam=SET[c['fam']] if c['id']!=900000569 else 0
        d.execute('insert into datas values(?,3,0,?,?,?,?,?,?,?,0)',(c['id'],fam,c['typ'],c['atk'],c['df'],c['lv'],c['race'],c['attr']))
        d.execute('insert into texts values(?,?,?'+',?'*16+')',[c['id'],c['name'],c['desc']]+list(c['strs'])+['']*(16-len(c['strs'])))
        l=c['lua']; loads=''
        while l.startswith('Duel.LoadScript'): i=l.index('\n')+1; loads+=l[:i]; l=l[i:]
        open(F+'/expansions/script/c%d.lua'%c['id'],'w').write('--%s (%d) - Bilel&&Yugi v14 test card (%s), CLAUDE-LEAD\n'%(c['name'],c['id'],NAMES[c['fam']])+loads+HEAD+l)
    d.commit(); print(len(C),'new cards')
    f=F+'/expansions/strings.conf'
    old=[l for l in open(f,encoding='utf8').read().splitlines() if '#byv14' not in l and not any('0x%x '%v in l for v in SET.values())] if os.path.exists(f) else []
    open(f,'w',encoding='utf8').write('\n'.join(old+['#byv14 card families of Bilel&&Yugi']+['!setname 0x%x %s'%(v,NAMES[k]) for k,v in SET.items()])+'\n')
