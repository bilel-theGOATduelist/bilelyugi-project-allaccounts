--Vex-Play: Denial (900000542) - Bilel&&Yugi v14 test card (Vex-Play), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_vexplay.lua")
local s,id=GetID()
function s.initial_effect(c)
	VexPlay.Register(c,{answer="only",con=function(p,x) return x~=nil and x.p~=p end,op=function(p,d,x) if x.answers then x.answers.negated=true end end})
end
