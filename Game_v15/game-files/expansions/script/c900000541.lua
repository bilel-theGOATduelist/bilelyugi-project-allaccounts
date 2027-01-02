--Vex-Play: Shelter (900000541) - Bilel&&Yugi v14 test card (Vex-Play), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_vexplay.lua")
local s,id=GetID()
function s.initial_effect(c)
	VexPlay.Register(c,{
		con=function(p) return Duel.IsExistingMatchingCard(aux.TRUE,p,LOCATION_MZONE,0,1,nil) end,
		choose=function(p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_TARGET)
			local g=Duel.SelectMatchingCard(p,aux.TRUE,p,LOCATION_MZONE,0,1,1,nil)
			if #g>0 then Duel.HintSelection(g) return g:GetFirst() end
		end,
		op=function(p,tc,x)
			if not tc:IsLocation(LOCATION_MZONE) then return end
			for _,code in ipairs{EFFECT_INDESTRUCTABLE_BATTLE,EFFECT_INDESTRUCTABLE_EFFECT} do
				local e=Effect.CreateEffect(x.c)
				e:SetType(EFFECT_TYPE_SINGLE)
				e:SetProperty(EFFECT_FLAG_SET_AVAILABLE)
				e:SetCode(code)
				e:SetValue(1)
				e:SetReset(RESETS_STANDARD_PHASE_END)
				tc:RegisterEffect(e,true)
			end
		end,
	})
end
