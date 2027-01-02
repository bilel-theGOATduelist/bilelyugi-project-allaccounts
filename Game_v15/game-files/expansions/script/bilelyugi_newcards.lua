--bilelyugi_newcards.lua - Bilel&&Yugi v16 (CLAUDE-LEAD): DOUBLE-SIDED cards, SPELLS/TRAPS OF THE EXTRA DECK, PHASE cards, NEUTRAL cards.
if _G.Two then return end
local TXT=900000012
local function T(i) return aux.Stringid(TXT,i) end

--DOUBLE-SIDED: one real card, two card numbers (front and back). No face-down position: it is always face-up, on one side or the other.
--In the Deck, the hand and the Graveyard it is the FRONT side. On the field its player can turn it over once per turn, in his Main Phase.
--Two.Register(c,front,back,{turned=function(e,tp,c) end})  in the scripts of BOTH sides. turned = effect of this side when the card is turned to it (optional)
Two={def={},used={}}
Two.EV_TURNED=EVENT_CUSTOM+900000507   --single: the card was turned to this side
function Two.Is(c) return Two.def[c:GetOriginalCode()]~=nil or c:IsOriginalSetCard(0xb09) end
function Two.Other(c) local d=Two.def[c:GetOriginalCode()] return d and (c:GetOriginalCode()==d.front and d.back or d.front) end
function Two.Turn(c,by)
	local code=Two.Other(c)
	if not code or not c:IsLocation(LOCATION_ONFIELD) then return false end
	Duel.HintSelection(Group.FromCards(c))
	c:Recreate(code,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,true)
	Duel.Hint(HINT_CARD,0,code)
	Duel.Hint(HINT_CARD,1,code)
	Duel.AdjustInstantly(c)
	Duel.RaiseSingleEvent(c,Two.EV_TURNED,nil,REASON_EFFECT,by or c:GetControler(),c:GetControler(),0)
	return true
end
function Two.Register(c,front,back)
	Two.def[front]={front=front,back=back}
	Two.def[back]=Two.def[front]
	for _,code in ipairs{EFFECT_CANNOT_MSET,EFFECT_CANNOT_SSET,EFFECT_CANNOT_TURN_SET} do
		local e=Effect.CreateEffect(c)
		e:SetType(EFFECT_TYPE_SINGLE)
		e:SetProperty(EFFECT_FLAG_CANNOT_DISABLE+EFFECT_FLAG_UNCOPYABLE)
		e:SetCode(code)
		c:RegisterEffect(e)
	end
	local t=Effect.CreateEffect(c)
	t:SetDescription(T(10))
	t:SetType(EFFECT_TYPE_IGNITION)
	t:SetProperty(EFFECT_FLAG_CANNOT_DISABLE)
	t:SetRange(LOCATION_MZONE)
	t:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk)
		local c=e:GetHandler()
		if chk==0 then return Two.used[c]~=Duel.GetTurnCount() end
		Two.used[c]=Duel.GetTurnCount()
	end)
	t:SetOperation(function(e,tp)
		local c=e:GetHandler()
		if c:IsLocation(LOCATION_MZONE) and c:IsFaceup() then Two.Turn(c,tp) end
	end)
	c:RegisterEffect(t)
	local l=Effect.CreateEffect(c)
	l:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_CONTINUOUS)
	l:SetProperty(EFFECT_FLAG_CANNOT_DISABLE+EFFECT_FLAG_UNCOPYABLE)
	l:SetCode(EVENT_LEAVE_FIELD)
	l:SetOperation(function(e)
		local c=e:GetHandler()
		if c:GetOriginalCode()~=front then c:Recreate(front,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,true) end
	end)
	c:RegisterEffect(l)
end

--SPELLS/TRAPS OF THE EXTRA DECK (card family 0xb06: the engine and the deck editor put them in the Extra Deck).
--Extra.Register(c,min,max,filter,check): bring it out in your Main Phase by sending min..max Spells/Traps you control to the Graveyard. It is always face-up.
Extra={}
function Extra.Register(c,min,max,filter,check)
	local function mats(tp,c)
		return Duel.GetMatchingGroup(function(x) return x:IsSpellTrap() and x~=c and x:IsAbleToGraveAsCost() and (not filter or filter(x)) end,tp,LOCATION_ONFIELD,0,nil)
	end
	local function ok(sg,e,tp)
		if check and not check(sg) then return false end
		return Duel.GetLocationCount(tp,LOCATION_SZONE)+sg:FilterCount(function(x) return x:IsLocation(LOCATION_SZONE) and x:GetSequence()<5 end,nil)>0
	end
	local e=Effect.CreateEffect(c)
	e:SetDescription(T(15))
	e:SetType(EFFECT_TYPE_IGNITION)
	e:SetProperty(EFFECT_FLAG_CANNOT_DISABLE+EFFECT_FLAG_UNCOPYABLE)
	e:SetRange(LOCATION_EXTRA)
	e:SetCost(function(e,tp,eg,ep,ev,re,r,rp,chk)
		local g=mats(tp,c)
		if chk==0 then return aux.SelectUnselectGroup(g,e,tp,min,max,ok,0) end
		local sg=aux.SelectUnselectGroup(g,e,tp,min,max,ok,1,tp,T(13))
		Duel.SendtoGrave(sg,REASON_COST+REASON_MATERIAL)
	end)
	e:SetOperation(function(e,tp)
		local c=e:GetHandler()
		if c:IsLocation(LOCATION_EXTRA) and Duel.GetLocationCount(tp,LOCATION_SZONE)>0 then Duel.MoveToField(c,tp,tp,LOCATION_SZONE,POS_FACEUP,true) end
	end)
	c:RegisterEffect(e)
end

--the two places at the margin: 6 = Phase card, 7 = Neutral card
local function place(c,desc,slot,old,extra)
	local s=Effect.CreateEffect(c)
	s:SetType(EFFECT_TYPE_SINGLE)
	s:SetProperty(EFFECT_FLAG_CANNOT_DISABLE+EFFECT_FLAG_UNCOPYABLE)
	s:SetCode(EFFECT_CANNOT_SSET)
	c:RegisterEffect(s)
	local e=Effect.CreateEffect(c)
	e:SetDescription(desc)
	e:SetType(EFFECT_TYPE_IGNITION)
	e:SetRange(LOCATION_HAND)
	e:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.MoveToMargin~=nil end end)
	e:SetOperation(function(e,tp)
		local c=e:GetHandler()
		if not c:IsRelateToEffect(e) or not c:IsLocation(LOCATION_HAND) then return end
		local g=old(tp)
		if #g>0 then Duel.SendtoGrave(g,REASON_RULE) end
		Duel.MoveToMargin(c,tp,tp,slot)
	end)
	c:RegisterEffect(e)
end
local function at(p,slot) local g=Group.CreateGroup() local c=Duel.GetFieldCard(p,LOCATION_SZONE,slot) if c then g:AddCard(c) end return g end

--PHASE CARDS (family 0xb07): placed next to the phase bar, no zone. Each turn, when the game passes there, the effect happens by itself for the TURN PLAYER.
--ONE Phase zone for both players [Bilel 2027-01-02]: a new Phase card sends the old one to its owner's Graveyard. It can be destroyed like any Spell. PhaseCard.Register(c,phase,op): op(e,p,c) runs just BEFORE this phase starts
PhaseCard={}
function PhaseCard.Register(c,phase,op)
	place(c,T(11),6,function() local g=at(0,6) g:Merge(at(1,6)) return g end)
	local e=Effect.CreateEffect(c)
	e:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	e:SetCode(EVENT_PHASE_START+phase)
	e:SetRange(LOCATION_SZONE)
	e:SetCondition(function(e) return e:GetHandler():GetSequence()==6 end)
	e:SetOperation(function(e)
		local c=e:GetHandler()
		local p=Duel.GetTurnPlayer()
		Duel.Hint(HINT_CARD,0,c:GetOriginalCode())
		Duel.Hint(HINT_CARD,1,c:GetOriginalCode())
		op(e,p,c)
	end)
	c:RegisterEffect(e)
end

--NEUTRAL CARDS (family 0xb08): ONE place for both players, at the margin. A new Neutral card replaces the old one.
--Each player can use it once in his own turn. Neutral.Register(c,{desc=,cat=,con=function(tp),cost=,op=function(e,tp)})
Neutral={}
function Neutral.Register(c,d)
	place(c,T(12),7,function() local g=at(0,7) g:Merge(at(1,7)) return g end)
	local e=Effect.CreateEffect(c)
	if d.desc then e:SetDescription(d.desc) end
	if d.cat then e:SetCategory(d.cat) end
	e:SetType(EFFECT_TYPE_IGNITION)
	e:SetProperty(EFFECT_FLAG_BOTH_SIDE)
	e:SetRange(LOCATION_SZONE)
	e:SetCountLimit(1)
	e:SetCondition(function(e,tp) return e:GetHandler():GetSequence()==7 and (not d.con or d.con(tp)) end)
	if d.cost then e:SetCost(d.cost) end
	e:SetOperation(function(e,tp) if e:GetHandler():IsRelateToEffect(e) then d.op(e,tp) end end)
	c:RegisterEffect(e)
end
