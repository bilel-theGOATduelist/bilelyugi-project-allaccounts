--Bridge Gate (900000532) - Bilel&&Yugi v14 test card (Bridge), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_side.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e0=Effect.CreateEffect(c)
	e0:SetType(EFFECT_TYPE_ACTIVATE)
	e0:SetCode(EVENT_FREE_CHAIN)
	c:RegisterEffect(e0)
	local e2=Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id,0))
	e2:SetCategory(CATEGORY_SPECIAL_SUMMON)
	e2:SetType(EFFECT_TYPE_IGNITION)
	e2:SetRange(LOCATION_SZONE)
	e2:SetCountLimit(1)
	e2:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.GetLocationCount(tp,LOCATION_MZONE)>0 and #Side.Get(tp,s.f,e,tp)>0 end end)
	e2:SetOperation(function(e,tp) if Duel.GetLocationCount(tp,LOCATION_MZONE)>0 then Side.Deploy(tp,Side.Select(tp,tp,1,1,s.f,e,tp)) end end)
	c:RegisterEffect(e2)
end
function s.f(c,e,tp) return c:IsLevelBelow(4) and c:GetLevel()>0 and Side.CanDeploy(c,e,tp) end
