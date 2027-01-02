--Bridge Smuggler (900000536) - Bilel&&Yugi v14 test card (Bridge), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_side.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Pyramid~=nil and Pyramid.HasHoles(tp) and #Side.Get(tp,s.f)>0 end end)
	e1:SetOperation(function(e,tp) local c=Side.Select(tp,tp,1,1,s.f):GetFirst() if c then Side.ToPyramid(tp,c) end end)
	c:RegisterEffect(e1)
end
function s.f(c) return not Side.IsExtra(c) end
