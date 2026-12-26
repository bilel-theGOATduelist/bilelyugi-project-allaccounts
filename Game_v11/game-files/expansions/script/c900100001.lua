-- Summa Test Dragon (test card, Bilel&&Yugi)
Duel.LoadScript("proc_summa.lua")
local s,id=GetID()
function s.initial_effect(c)
	Summa.AddProcedure(c,2,3)
end
