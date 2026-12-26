--Pyramid Scout (TEST)  -  Bilel&&Yugi test card for the doors SEE + TAKE OUT (owner: Trinity, package CARDS_Pyramid-Doors_v3_DONT-INSTALL)
--Continuous Spell. Bilel's first example card (2026-11-14), written like an official card, no special category.
--Card text: "Once per turn: You can look at the first card of each layer of your opponent's Pyramid. Your opponent is told, but does not
--see the cards. Then, if you saw a Level 4 or lower monster, you can Special Summon 1 of them to your field."
--"The first card" = the LEFTMOST slot (slot 1) of the layer; a hole in slot 1 = nothing to look at in that layer (Bilel 2026-11-14).
--The summoned card stays the opponent's card (it goes back to its owner's zones when it leaves) and leaves a hole in his Pyramid.
--strings: 0 effect description / 1 Yes-No question / 2 hint for the opponent
local s,id=GetID()
function s.initial_effect(c)
	--activation of the Continuous Spell
	local e0=Effect.CreateEffect(c)
	e0:SetType(EFFECT_TYPE_ACTIVATE)
	e0:SetCode(EVENT_FREE_CHAIN)
	c:RegisterEffect(e0)
	--once per turn: look at the first card of each layer, then maybe Special Summon one of them
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_IGNITION)
	e1:SetRange(LOCATION_SZONE)
	e1:SetCountLimit(1)
	e1:SetCondition(s.condition)
	e1:SetOperation(s.operation)
	c:RegisterEffect(e1)
end
--the first card (slot 1) of every layer of the Pyramid of owner, as a Group (a layer whose slot 1 is a hole gives nothing)
function s.firstcards(owner)
	local g=Group.CreateGroup()
	for _,k in ipairs(Pyramid.GetLayers(owner)) do
		for tc in aux.Next(Pyramid.GetLayer(owner,k)) do
			if Pyramid.slotOf[tc]==1 then g:AddCard(tc) end
		end
	end
	return g
end
function s.condition(e,tp,eg,ep,ev,re,r,rp)
	return Pyramid and Pyramid.GetAll and Pyramid.GetAll(1-tp):GetCount()>0
end
function s.spfilter(c,e,tp)
	return c:IsType(TYPE_MONSTER) and c:IsLevelBelow(4) and c:IsCanBeSpecialSummoned(e,0,tp,false,false)
end
function s.operation(e,tp,eg,ep,ev,re,r,rp)
	local g=s.firstcards(1-tp)
	if g:GetCount()==0 then return end
	Pyramid.See(tp,g,aux.Stringid(id,2))  --you see the faces; the opponent is told (a hint) but sees nothing
	local sg=g:Filter(s.spfilter,nil,e,tp)
	if sg:GetCount()==0 or Duel.GetLocationCount(tp,LOCATION_MZONE)<=0 then return end
	if not Duel.SelectYesNo(tp,aux.Stringid(id,1)) then return end
	Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_SPSUMMON)
	local tc=sg:Select(tp,1,1,nil):GetFirst()
	if tc then Pyramid.SpSummon(tp,Group.FromCards(tc)) end
end
