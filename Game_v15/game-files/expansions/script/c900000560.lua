--Reverse Tide (900000560) - Bilel&&Yugi v14 test card (Reverse), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return Reverse.CanUse() end
		Reverse.Use(tp)
	end)
	e1:SetOperation(function(e,tp) Duel.Draw(tp,1,REASON_EFFECT) end)
	c:RegisterEffect(e1)
end
