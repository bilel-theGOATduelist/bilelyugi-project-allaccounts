--Vex Leader Example (900001000) - CARDS_Examples_v1_TEST
Duel.LoadScript("bilelyugi_vex_interactions.lua")
local s,id=GetID()
function s.initial_effect(c)
	VexInt.RegisterLeader(c,{
		name="example",
		manifest={max_uses=2,allow_self=false,match=function(tc,leader) return VexInt.Prop.IsLevelBelow(tc,4) end},
		vex_block={max_uses=1,allow_self=true,match=function(tc,leader) return VexInt.Prop.IsRace(tc,RACE_DRAGON) end},
		chpos={max_uses=2,allow_self=false,match=function(tc,leader) return VexInt.Prop.IsAttribute(tc,ATTRIBUTE_FIRE) end},
		swap={max_uses=1,allow_self=true,match=function(tc,leader) return true end},
		vex_attack={max_uses=1,allow_self=true,match=function(tc,leader) return VexInt.Prop.IsLevelAbove(tc,7) end},
	})
end
