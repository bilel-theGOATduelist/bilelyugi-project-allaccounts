--Bridge Call (900000531) - Bilel&&Yugi v14 test card (Bridge), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_side.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return #Side.Get(tp,s.f)>0 end end)
	e1:SetOperation(function(e,tp) Side.Call(tp,Side.Select(tp,tp,1,1,s.f)) end)
	c:RegisterEffect(e1)
end
function s.f(c) return c:IsMonster() and not Side.IsExtra(c) end
