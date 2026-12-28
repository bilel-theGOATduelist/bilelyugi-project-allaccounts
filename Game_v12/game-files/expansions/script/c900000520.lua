--Cursed Idol of the Pyramid (900000520) - Bilel&&Yugi, CLAUDE-LEAD v12 - doors and events: bilelyugi_pyramid.lua
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetCategory(CATEGORY_DAMAGE)
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_F)
	e1:SetProperty(EFFECT_FLAG_PLAYER_TARGET+EFFECT_FLAG_DAMAGE_STEP+EFFECT_FLAG_DELAY)
	e1:SetCode(EVENT_CUSTOM+900000502)   --Pyramid.EV_TAKEN: rp = who took it, ep = the owner of the Pyramid
	e1:SetCondition(function(e,tp,eg,ep,ev,re,r,rp) return rp~=ep and ep==e:GetHandler():GetOwner() end)
	e1:SetTarget(function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return true end
		local p=1-e:GetHandler():GetOwner()
		Duel.SetTargetPlayer(p)
		Duel.SetTargetParam(1000)
		Duel.SetOperationInfo(0,CATEGORY_DAMAGE,nil,0,p,1000)
	end)
	e1:SetOperation(function()
		local p,d=Duel.GetChainInfo(0,CHAININFO_TARGET_PLAYER,CHAININFO_TARGET_PARAM)
		Duel.Damage(p,d,REASON_EFFECT)
	end)
	c:RegisterEffect(e1)
end
