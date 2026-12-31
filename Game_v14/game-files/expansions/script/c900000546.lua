--Vex Lens (900000546) - Bilel&&Yugi v14 test card (Vex Armament), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_vex_interactions.lua")
local s,id=GetID()
local GRANT
function s.initial_effect(c)
	GRANT=GRANT or VexInt.DefineGrant{act="manifest",uses=2,match=function(tc,leader) return tc~=leader end}
	aux.AddEquipProcedure(c,nil,VexInt.IsLeader)
	local e2=Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_EQUIP)
	e2:SetCode(VexInt.EFFECT_GRANT)
	e2:SetLabel(GRANT)
	c:RegisterEffect(e2)
end
