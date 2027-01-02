--Break: Shatter (900000550) - Bilel&&Yugi v14 test card (Break), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	Break.Register(c,{
		con=function(p) return Duel.IsExistingMatchingCard(aux.TRUE,p,LOCATION_ONFIELD,LOCATION_ONFIELD,1,nil) end,
		op=function(e,p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_DESTROY)
			local g=Duel.SelectMatchingCard(p,aux.TRUE,p,LOCATION_ONFIELD,LOCATION_ONFIELD,1,1,nil)
			if #g>0 then Duel.HintSelection(g) Duel.Destroy(g,REASON_EFFECT) end
		end,
	})
end
