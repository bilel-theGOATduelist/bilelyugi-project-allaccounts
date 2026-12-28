--Pyramid Architect (900000521) - Bilel&&Yugi, CLAUDE-LEAD v12 - doors and events: bilelyugi_pyramid.lua
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetCode(EVENT_SUMMON_SUCCESS)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Pyramid~=nil and Pyramid.CanBuild(tp) end end)
	e1:SetOperation(function(e,tp) if Pyramid then Pyramid.BuildByEffect(tp) end end)
	c:RegisterEffect(e1)
end
