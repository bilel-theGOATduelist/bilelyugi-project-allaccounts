--bilelyugi_side.lua - Bilel&&Yugi v14 (CLAUDE-LEAD): THE SIDE DECK IN THE DUEL + THE RELOAD PHASE + the doors for BRIDGE cards.
--The Side Deck cards are real cards kept "outside of the duel" (location 0), in the table Side.list. No effect can see them, except through these functions.
--RELOAD PHASE (Bilel 2026-12-30): after Main Phase 2, before the End Phase. The turn player chooses up to 3 cards (or none), they are shuffled into the WHOLE Deck.
--The opponent sees how many, not which. The engine skips the phase when the Side Deck has no card to reload.
--IN A PUZZLE: BILELYUGI_RULES={side={[0]={code,code,...},[1]={...}}}
if _G.Side then return end
Side={}
Side.TXT=900000011
Side.MAX=3              --cards per Reload Phase
Side.PHASE=0x800
Side.list={[0]={},[1]={}}
Side.EV_CALLED=EVENT_CUSTOM+900000505   --field: cards came from a Side Deck to the hand (ep = whose hand)
Side.EV_RELOADED=EVENT_CUSTOM+900000506 --field: ep reloaded ev cards
local function T(i) return aux.Stringid(Side.TXT,i) end
--a card that lives in the Extra Deck: it can never be reloaded or go to the hand
function Side.IsExtra(c)
	return c:IsType(TYPE_FUSION|TYPE_SYNCHRO|TYPE_XYZ|TYPE_LINK) or c:IsOriginalSetCard(0xb06) or (_G.TYPE_SUMMA~=nil and c:IsType(TYPE_SUMMA))
end
--the cards still in the Side Deck of p; the client learns the number of cards (Duel.Hint 234)
function Side.Sync(p)
	local l,n={},0
	for _,c in ipairs(Side.list[p]) do
		if c:GetLocation()==0 then
			l[#l+1]=c
			if not Side.IsExtra(c) then n=n+1 end
		end
	end
	Side.list[p]=l
	if Duel.SetSideCount then Duel.SetSideCount(p,n) end
	if Side.shown==nil then Side.shown={} end
	if Side.shown[p]~=#l or Side.dirty then
		Side.shown[p]=#l
		Duel.Hint(234,0,1|(p<<4)|(#l<<8))   --everybody: the number
		Duel.Hint(235,p,0)                  --the player only: his own cards (he can click his pile)
		for _,c in ipairs(l) do Duel.Hint(235,p,c:GetOriginalCode()) end
	end
	return l
end
--DOORS ---------------------------------------------------------------------------------
--the cards of the Side Deck of owner that fit f, as a Group
function Side.Get(owner,f,...)
	local g=Group.CreateGroup()
	for _,c in ipairs(Side.Sync(owner)) do if not f or f(c,...) then g:AddCard(c) end end
	return g
end
function Side.Count(owner) return #Side.Sync(owner) end
--tp chooses min..max cards in the Side Deck of owner (he sees them). min 0 = he may take none
function Side.Select(tp,owner,min,max,f,...)
	local g=Side.Get(owner,f,...)
	if #g==0 then return g end
	Duel.Hint(HINT_SELECTMSG,tp,T(owner==tp and 4 or 5))
	return g:Select(tp,math.min(min,#g),math.min(max,#g),nil)
end
local function after(g,tp)
	Side.Sync(0) Side.Sync(1)
	return g
end
local function warn(g,tp) for c in aux.Next(g) do if c:GetOwner()~=tp then Duel.Hint(231,1-tp,T(6)) return end end end
--CALL: Side Deck -> hand of tp. The opponent sees the cards
function Side.Call(tp,g)
	if #g==0 then return 0 end
	warn(g,tp)
	local n=Duel.SendtoHand(g,tp,REASON_EFFECT)
	Duel.ConfirmCards(1-tp,g)
	after(g,tp)
	Duel.RaiseEvent(g,Side.EV_CALLED,nil,REASON_EFFECT,tp,tp,n)
	return n
end
--DEPLOY: Side Deck -> field of tp (Special Summon)
function Side.CanDeploy(c,e,tp) return c:IsMonster() and c:IsCanBeSpecialSummoned(e,0,tp,false,false) end
function Side.Deploy(tp,g,pos)
	if #g==0 then return 0 end
	warn(g,tp)
	local n=Duel.SpecialSummon(g,0,tp,tp,false,false,pos or POS_FACEUP)
	after(g,tp)
	return n
end
--SEND: Side Deck -> Graveyard / a hole of the Pyramid of tp
function Side.ToGrave(tp,g)
	if #g==0 then return 0 end
	warn(g,tp)
	local n=Duel.SendtoGrave(g,REASON_EFFECT)
	after(g,tp)
	return n
end
function Side.Banish(tp,g)
	if #g==0 then return 0 end
	warn(g,tp)
	local n=Duel.Remove(g,POS_FACEUP,REASON_EFFECT)
	after(g,tp)
	return n
end
function Side.ToPyramid(tp,c)
	if not (Pyramid and Pyramid.HasHoles(tp)) then return false end
	local g=Pyramid.Add(c,nil,tp)
	after(g,tp)
	return #g>0
end
--FUEL: Side Deck -> Extra Deck (only cards that live there)
function Side.Fuel(tp,g)
	if #g==0 then return 0 end
	local n=Duel.SendtoDeck(g,tp,SEQ_DECKTOP,REASON_EFFECT)
	after(g,tp)
	return n
end
--RETURN: from the field, hand or Graveyard back to the Side Deck of its owner. Tokens cannot
function Side.CanReturn(c) return not c:IsType(TYPE_TOKEN) end
function Side.Return(g)
	if g.IsCode then g=Group.FromCards(g) end
	local t={}
	for c in aux.Next(g) do if Side.CanReturn(c) then t[#t+1]=c end end
	local n=0
	for _,c in ipairs(t) do
		local p=c:GetOwner()
		Duel.SendtoDeck(c,nil,-2,REASON_EFFECT)
		if c:GetLocation()==0 then n=n+1 table.insert(Side.list[p],c) end
	end
	after()
	return n
end
--THE RELOAD PHASE ---------------------------------------------------------------------
function Side.Reload(p)
	local pool=Side.Get(p,function(c) return not Side.IsExtra(c) end)
	if #pool==0 then return end
	local g
	if Side.Auto and p==1 then g=Side.Auto(pool)   --TEST HOOK
	else
		Duel.Hint(HINT_SELECTMSG,p,T(0))
		g=pool:Select(p,0,math.min(Side.MAX,#pool),nil)
	end
	if not g or #g==0 then return end
	local n=#g
	Duel.Hint(232,p,T(n))      --one line in the duel log of both players: the number, never the names
	Duel.Hint(231,1-p,T(n))
	Duel.SendtoDeck(g,p,SEQ_DECKSHUFFLE,REASON_RULE)
	Duel.ShuffleDeck(p)
	Side.Sync(p)
	if VexWin and VexWin.Note then VexWin.Note('reload',p) end
	Duel.RaiseEvent(g,Side.EV_RELOADED,nil,0,p,p,n)
end
function Side.Register()
	if Side.registered then return end
	Side.registered=true
	local function fill()
		if Side.filled then return end
		local want=_G.BILELYUGI_RULES
		local puzzle=type(want)=="table" and type(want.side)=="table" and want.side or nil
		Side.filled=true
		for p=0,1 do
			local codes=puzzle and puzzle[p] or (Duel.GetSideDeckCodes and Duel.GetSideDeckCodes(p)) or {}
			for _,code in ipairs(codes) do
				local c=Duel.CreateToken(p,code)
				if c then table.insert(Side.list[p],c) end
			end
			Side.Sync(p)
		end
		if Duel.EnableReloadPhase then Duel.EnableReloadPhase() end
	end
	local s=Effect.GlobalEffect()
	s:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	s:SetCode(EVENT_PHASE_START+PHASE_DRAW)
	s:SetOperation(fill)
	Duel.RegisterEffect(s,0)
	local r=Effect.GlobalEffect()
	r:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	r:SetCode(EVENT_PHASE_START+Side.PHASE)
	r:SetOperation(function() Side.Reload(Duel.GetTurnPlayer()) end)
	Duel.RegisterEffect(r,0)
	--a card can leave the Side Deck without these doors (never forget it): the number stays true
	local a=Effect.GlobalEffect()
	a:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	a:SetCode(EVENT_CHAIN_END)
	a:SetOperation(function() Side.Sync(0) Side.Sync(1) end)
	Duel.RegisterEffect(a,0)
end
--Side.Register() is called by bilelyugi_global.lua when the rule is ON (a card script only loads the doors)
