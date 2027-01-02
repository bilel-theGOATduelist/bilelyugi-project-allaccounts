--Vex-Play: Second Wind (900000543) - Bilel&&Yugi v14 test card (Vex-Play), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_vexplay.lua")
Duel.LoadScript("bilelyugi_vex_interactions.lua")
local s,id=GetID()
function s.initial_effect(c)
	VexPlay.Register(c,{
		con=function(p) return Duel.IsExistingMatchingCard(s.f,p,LOCATION_MZONE,0,1,nil) end,
		op=function(p,d,x)
			local tc=Duel.GetFirstMatchingCard(s.f,p,LOCATION_MZONE,0,nil)
			if not tc then return end
			local e=Effect.CreateEffect(x.c)
			e:SetType(EFFECT_TYPE_SINGLE)
			e:SetCode(VexInt.EFFECT_PHASE)
			e:SetValue(1)
			e:SetReset(RESETS_STANDARD_PHASE_END)
			tc:RegisterEffect(e,true)
		end,
	})
end
function s.f(c) return c:IsFaceup() and VexInt.IsLeader(c) end
