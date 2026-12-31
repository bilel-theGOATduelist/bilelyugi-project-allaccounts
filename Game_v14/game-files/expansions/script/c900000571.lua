--Grand Bastion (900000571) - Bilel&&Yugi v14 test card (Extra Deck Spell/Trap), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_newcards.lua")
local s,id=GetID()
function s.initial_effect(c)
	Extra.Register(c,2,2,nil,function(sg) return sg:IsExists(Card.IsSpell,1,nil) and sg:IsExists(Card.IsTrap,1,nil) end)
	for _,code in ipairs{EFFECT_UPDATE_ATTACK,EFFECT_UPDATE_DEFENSE} do
		local e=Effect.CreateEffect(c)
		e:SetType(EFFECT_TYPE_FIELD)
		e:SetCode(code)
		e:SetRange(LOCATION_SZONE)
		e:SetTargetRange(LOCATION_MZONE,0)
		e:SetValue(700)
		c:RegisterEffect(e)
	end
end
