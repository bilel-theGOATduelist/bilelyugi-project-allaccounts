--Vex Blade (900000545) - Bilel&&Yugi v14 test card (Vex Armament), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_vex_interactions.lua")
local s,id=GetID()
local GRANT
function s.initial_effect(c)
	GRANT=GRANT or VexInt.DefineGrant{act="vex_attack",uses=2,match=function(tc,leader) return true end}
	aux.AddEquipProcedure(c,nil,VexInt.IsLeader)
	local e2=Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_EQUIP)
	e2:SetCode(VexInt.EFFECT_GRANT)
	e2:SetLabel(GRANT)
	c:RegisterEffect(e2)
	local e3=Effect.CreateEffect(c)
	e3:SetType(EFFECT_TYPE_EQUIP)
	e3:SetCode(EFFECT_UPDATE_ATTACK)
	e3:SetValue(500)
	c:RegisterEffect(e3)
end
