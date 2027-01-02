--Bridge Fuel (900000533) - Bilel&&Yugi v14 test card (Bridge), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_side.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return #Side.Get(tp,Side.IsExtra)>0 end end)
	e1:SetOperation(function(e,tp) Side.Fuel(tp,Side.Select(tp,tp,1,2,Side.IsExtra)) end)
	c:RegisterEffect(e1)
end
