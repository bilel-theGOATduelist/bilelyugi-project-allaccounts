--Pyramid Exchange (900000518) - Bilel&&Yugi, CLAUDE-LEAD v12 - doors and events: bilelyugi_pyramid.lua
local s,id=GetID()
function s.owners(tp)
	local t={}
	for i,p in ipairs{tp,1-tp} do
		if Pyramid.CanTouch(tp,p) and Pyramid.GetAll(p):GetCount()>0 then t[#t+1]={p,aux.Stringid(id,i-1)} end
	end
	return t
end
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(function(e,tp) return Pyramid and #s.owners(tp)>0 and Duel.IsExistingMatchingCard(aux.TRUE,tp,LOCATION_HAND,0,1,e:GetHandler()) end)
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)
end
function s.activate(e,tp)
	local t=s.owners(tp)
	if #t==0 or Duel.GetFieldGroupCount(tp,LOCATION_HAND,0)==0 then return end
	local p=t[1][1]
	if #t==2 then p=t[Pyramid.Option(tp,7,t[1][2],t[2][2])+1][1] end
	local old=Pyramid.Pick(tp,Pyramid.GetAll(p),1,1):GetFirst()
	if not old then return end
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(900000010,8))
	local new=Duel.SelectMatchingCard(tp,aux.TRUE,tp,LOCATION_HAND,0,1,1,nil):GetFirst()
	if new then Pyramid.Swap(old,new,Pyramid.ToGrave) end
end
