--Bridge Raider (900000537) - Bilel&&Yugi v14 test card (Bridge), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_side.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetCode(EVENT_SUMMON_SUCCESS)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Side.Count(1-tp)>0 end end)
	e1:SetOperation(function(e,tp) Side.Banish(tp,Side.Select(tp,1-tp,1,1)) end)
	c:RegisterEffect(e1)
end
