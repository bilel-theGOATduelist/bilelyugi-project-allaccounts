--Phase of Dawn (900000575) - Bilel&&Yugi v14 test card (Phase card), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	PhaseCard.Register(c,PHASE_MAIN1,function(e,p) if Duel.Draw(p,1,REASON_EFFECT)>0 then Duel.DiscardHand(p,nil,1,1,REASON_EFFECT+REASON_DISCARD) end end)
end
