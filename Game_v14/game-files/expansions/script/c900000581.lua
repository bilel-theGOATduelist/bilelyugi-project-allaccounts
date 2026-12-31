--Neutral Forge (900000581) - Bilel&&Yugi v14 test card (Neutral), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	Neutral.Register(c,{desc=aux.Stringid(id,0),con=function(tp) return Duel.IsExistingMatchingCard(Card.IsFaceup,tp,LOCATION_MZONE,0,1,nil) end,
		op=function(e,tp)
			Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_FACEUP)
			local tc=Duel.SelectMatchingCard(tp,Card.IsFaceup,tp,LOCATION_MZONE,0,1,1,nil):GetFirst()
			if not tc then return end
			local a=Effect.CreateEffect(e:GetHandler())
			a:SetType(EFFECT_TYPE_SINGLE)
			a:SetCode(EFFECT_UPDATE_ATTACK)
			a:SetValue(1000)
			a:SetReset(RESETS_STANDARD_PHASE_END)
			tc:RegisterEffect(a)
		end})
end
