--Break: Silence (900000551) - Bilel&&Yugi v14 test card (Break), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	Break.Register(c,{
		con=function(p) local n,q=Break.Next() return n~=nil and q~=p end,
		op=function(e,p) local n=Break.Next() if n then Duel.NegateEffect(n) end end,
	})
end
