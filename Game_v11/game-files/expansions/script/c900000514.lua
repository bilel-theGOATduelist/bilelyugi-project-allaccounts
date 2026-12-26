--Pyramid Lock (TEST) v2  -  test card for the door LOCK
--Normal Spell, no limit: your opponent cannot Build and/or cannot Claim until the end of his next turn. A hint shows it on his side
--(little icon next to his life points, text on mouse over).
--strings: 0 Opponent cannot Build / 1 Opponent cannot Claim / 2 Both / 3 hint: cannot Build / 4 hint: cannot Claim
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(function() return Pyramid and Pyramid.Lock~=nil end)
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	local mode=Duel.SelectOption(tp,aux.Stringid(id,0),aux.Stringid(id,1),aux.Stringid(id,2))
	if mode==0 or mode==2 then Pyramid.Lock(1-tp,"build",nil,aux.Stringid(id,3)) end
	if mode==1 or mode==2 then Pyramid.Lock(1-tp,"claim",nil,aux.Stringid(id,4)) end
end
