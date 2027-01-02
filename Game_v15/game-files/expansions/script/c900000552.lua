--Break: Ambush (900000552) - Bilel&&Yugi v14 test card (Break), CLAUDE-LEAD
Duel.LoadScript("bilelyugi_chain.lua")
local s,id=GetID()
function s.initial_effect(c)
	Break.Register(c,{
		con=function(p) return Duel.GetLocationCount(p,LOCATION_MZONE)>0 and Duel.IsExistingMatchingCard(s.f,p,LOCATION_HAND,0,1,nil,p) end,
		op=function(e,p)
			Duel.Hint(HINT_SELECTMSG,p,HINTMSG_SPSUMMON)
			local g=Duel.SelectMatchingCard(p,s.f,p,LOCATION_HAND,0,1,1,nil,p)
			if #g>0 then Duel.SpecialSummon(g,0,p,p,false,false,POS_FACEUP) end
		end,
	})
end
function s.f(c,p) return c:IsMonster() and c:IsLevelBelow(4) and c:GetLevel()>0 and c:IsSummonableCard() end
