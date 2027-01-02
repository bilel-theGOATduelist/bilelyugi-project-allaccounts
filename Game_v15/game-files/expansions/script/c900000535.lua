--Bridge Return (900000535) - Bilel&&Yugi v14 test card (Bridge), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_side.lua")
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetCategory(CATEGORY_DRAW)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.IsPlayerCanDraw(tp,1) and Duel.IsExistingMatchingCard(s.f,tp,LOCATION_HAND+LOCATION_ONFIELD+LOCATION_GRAVE,0,1,e:GetHandler(),tp) end end)
	e1:SetOperation(function(e,tp)
		Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(900000011,7))
		local g=Duel.SelectMatchingCard(tp,s.f,tp,LOCATION_HAND+LOCATION_ONFIELD+LOCATION_GRAVE,0,1,1,e:GetHandler(),tp)
		if #g>0 and Side.Return(g)>0 then Duel.BreakEffect() Duel.Draw(tp,1,REASON_EFFECT) end
	end)
	c:RegisterEffect(e1)
end
function s.f(c,tp) return Side.CanReturn(c) and c:GetOwner()==tp end
