--Neutral Well (900000580) - Bilel&&Yugi v14 test card (Neutral), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	Neutral.Register(c,{desc=aux.Stringid(id,0),cat=CATEGORY_DRAW,con=function(tp) return Duel.IsPlayerCanDraw(tp,1) end,
		cost=function(e,tp,eg,ep,ev,re,r,rp,chk) if chk==0 then return Duel.CheckLPCost(tp,500) end Duel.PayLPCost(tp,500) end,
		op=function(e,tp) Duel.Draw(tp,1,REASON_EFFECT) end})
end
