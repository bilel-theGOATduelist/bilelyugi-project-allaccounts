--Turning Key (900000569) - Bilel&&Yugi v14 test card (Double-sided), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.IsExistingMatchingCard(s.f,tp,LOCATION_MZONE,LOCATION_MZONE,1,nil) end end)
	e1:SetOperation(function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_TARGET)
		local c=Duel.SelectMatchingCard(tp,s.f,tp,LOCATION_MZONE,LOCATION_MZONE,1,1,nil):GetFirst()
		if c then Two.Turn(c,tp) end
	end)
	c:RegisterEffect(e1)
end
function s.f(c) return c:IsFaceup() and Two.Other(c)~=nil end
