--Vex-Play: Strike (900000540) - Bilel&&Yugi v14 test card (Vex-Play), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_vexplay.lua")
local s,id=GetID()
function s.initial_effect(c)
	VexPlay.Register(c,{
		con=function(p) return Duel.IsExistingMatchingCard(s.f,p,0,LOCATION_MZONE,1,nil) end,
		choose=function(p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_DESTROY)
			local g=Duel.SelectMatchingCard(p,s.f,p,0,LOCATION_MZONE,1,1,nil)
			if #g>0 then Duel.HintSelection(g) return g:GetFirst() end
		end,
		op=function(p,tc) if tc:IsLocation(LOCATION_MZONE) then Duel.Destroy(tc,REASON_EFFECT) end end,
	})
end
function s.f(c) return c:IsFaceup() and c:IsAttackBelow(2000) end
