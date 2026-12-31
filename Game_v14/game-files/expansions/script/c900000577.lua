--Phase of Judgment (900000577) - Bilel&&Yugi v14 test card (Phase card), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	PhaseCard.Register(c,PHASE_END,function(e,p) local n=Duel.GetFieldGroupCount(p,LOCATION_HAND,0) if n>0 then Duel.Damage(p,n*200,REASON_EFFECT) end end)
end
