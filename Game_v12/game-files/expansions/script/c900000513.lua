--Pyramid Gift v2  -  test card for the door PUT IN (holes)
--Normal Spell, no limit: put 1 card from your hand into a hole of YOUR Pyramid. It can only be activated if your Pyramid has a hole.
--strings: 0 The first hole / 1 A layer I choose (a layer that has a hole)
local s,id=GetID()
function s.initial_effect(c)
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCondition(s.condition)
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)
end
function s.condition(e,tp,eg,ep,ev,re,r,rp)
	return Pyramid and Pyramid.Add and Pyramid.HasHoles(tp) and Duel.GetFieldGroupCount(tp,LOCATION_HAND,0)>=2
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	if not Pyramid.HasHoles(tp) then return end
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(900000010,8))
	local g=Duel.SelectMatchingCard(tp,aux.TRUE,tp,LOCATION_HAND,0,1,1,nil)
	if g:GetCount()==0 then return end
	local layer=nil
	local layers=Pyramid.GetHoleLayers(tp)
	if #layers>1 and Pyramid.Option(tp,12,aux.Stringid(id,0),aux.Stringid(id,1))==1 then
		layer=Duel.AnnounceNumber(tp,table.unpack(layers))
	end
	Pyramid.Add(g:GetFirst(),layer,tp)
end
