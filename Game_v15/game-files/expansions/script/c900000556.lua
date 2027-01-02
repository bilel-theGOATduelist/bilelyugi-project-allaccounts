--Blind Fortune (900000556) - Bilel&&Yugi v14 test card (Blind), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	Blind.Register(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.IsPlayerCanDraw(tp,2) end end)
	e1:SetOperation(function(e,tp) if Duel.Draw(tp,2,REASON_EFFECT)>0 then Duel.BreakEffect() Duel.DiscardHand(tp,nil,1,1,REASON_EFFECT+REASON_DISCARD) end end)
	c:RegisterEffect(e1)
end
