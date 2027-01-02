--Phase of War (900000576) - Bilel&&Yugi v14 test card (Phase card), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	PhaseCard.Register(c,PHASE_BATTLE_START,function(e,p,c)
		for tc in aux.Next(Duel.GetMatchingGroup(Card.IsFaceup,p,LOCATION_MZONE,0,nil)) do
			local a=Effect.CreateEffect(c)
			a:SetType(EFFECT_TYPE_SINGLE)
			a:SetCode(EFFECT_UPDATE_ATTACK)
			a:SetValue(300)
			a:SetReset(RESETS_STANDARD_PHASE_END)
			tc:RegisterEffect(a)
		end
	end)
end
