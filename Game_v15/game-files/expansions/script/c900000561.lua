--Reverse Sentinel (900000561) - Bilel&&Yugi v14 test card (Reverse), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_QUICK_O)
	e1:SetCode(EVENT_CHAINING)
	e1:SetRange(LOCATION_HAND)
	e1:SetCost(function(e,tp,eg,ep,ev,re,r,rp,chk) local c=e:GetHandler() if chk==0 then return c:IsDiscardable() end Duel.SendtoGrave(c,REASON_COST+REASON_DISCARD) end)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Reverse.CanUse() end Reverse.Use(tp) end)
	e1:SetOperation(function() end)
	c:RegisterEffect(e1)
end
