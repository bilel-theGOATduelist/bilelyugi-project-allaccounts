--Pyramid Thief (900000517) - Bilel&&Yugi, CLAUDE-LEAD v12 - doors and events: bilelyugi_pyramid.lua
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(function(e,tp) return Pyramid and Pyramid.CanTouch(tp,1-tp) and Pyramid.GetAll(1-tp):GetCount()>0 end)
	e1:SetOperation(function(e,tp)
		local g=Pyramid.Pick(tp,Pyramid.GetAll(1-tp),1,1)
		if g:GetCount()>0 then Pyramid.Steal(tp,g) end
	end)
	c:RegisterEffect(e1)
end
