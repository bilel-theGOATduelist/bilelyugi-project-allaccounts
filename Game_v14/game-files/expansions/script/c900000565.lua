--Day Warden (900000565) - Bilel&&Yugi v14 test card (Double-sided), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	Two.Register(c,900000565,900000566)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetCode(EFFECT_CANNOT_SELECT_BATTLE_TARGET)
	e1:SetRange(LOCATION_MZONE)
	e1:SetTargetRange(0,LOCATION_MZONE)
	e1:SetValue(function(e,c) return c~=e:GetHandler() end)
	c:RegisterEffect(e1)
end
