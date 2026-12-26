--Pyramid Example Thief (900002000) - CARDS_Examples_v1_TEST
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(s.condition)
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)
end
function s.condition(e,tp,eg,ep,ev,re,r,rp)
	return Pyramid and Pyramid.GetAll(1-tp):GetCount()>0   --"Pyramid and": the rule can be OFF (puzzles, settings)
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	local g=Pyramid.Pick(tp,Pyramid.GetAll(1-tp),1,1)
	if g:GetCount()>0 then Pyramid.ToGrave(g) end
end
