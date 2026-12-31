--Dragon of the Calm Sea (900000567) - Bilel&&Yugi v14 test card (Double-sided), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	Two.Register(c,900000567,900000568)
	aux.AddNormalSummonProcedure(c,true,true,1,1,SUMMON_TYPE_TRIBUTE,aux.Stringid(id,0))
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_SINGLE)
	e1:SetProperty(EFFECT_FLAG_SINGLE_RANGE)
	e1:SetRange(LOCATION_MZONE)
	e1:SetCode(EFFECT_INDESTRUCTABLE_BATTLE)
	e1:SetValue(1)
	c:RegisterEffect(e1)
end
