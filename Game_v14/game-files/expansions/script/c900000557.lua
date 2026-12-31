--Blind Bluff (900000557) - Bilel&&Yugi v14 test card (Blind), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	Blind.Register(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return Duel.IsPlayerCanDraw(tp,2) end
		local c=e:GetHandler()
		s.hit[c]=false
		local w=Effect.GlobalEffect()   --did the opponent answer in this Chain?
		w:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
		w:SetCode(EVENT_CHAINING)
		w:SetOperation(function(_,_,_,_,_,_,_,q) if q~=tp then s.hit[c]=true end end)
		w:SetReset(RESET_CHAIN)
		Duel.RegisterEffect(w,tp)
	end)
	e1:SetOperation(function(e,tp) if s.hit[e:GetHandler()] then Duel.Draw(tp,2,REASON_EFFECT) end end)
	c:RegisterEffect(e1)
end
s.hit={}
