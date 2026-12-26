--Pyramid Hand (TEST)  -  test card for the doors PICK and TAKE OUT (package CARDS_Pyramid-Doors_v1_TEST)
--Normal Spell, no limit. strings: 0 My Pyramid / 1 Opponent's Pyramid / 2 Choose a layer (take the whole layer)
--3 Pick 1 card blind from the whole Pyramid / 4 Pick 1 card blind from a layer / 5 To the owner's hand / 6 To the Graveyard
--7 Back to the Deck (shuffled) / 8 Banish face-up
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
	return Pyramid and Pyramid.Pick and (Pyramid.GetAll(tp):GetCount()>0 or Pyramid.GetAll(1-tp):GetCount()>0)
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	local list={}
	if Pyramid.GetAll(tp):GetCount()>0 then table.insert(list,{desc=aux.Stringid(id,0),owner=tp}) end
	if Pyramid.GetAll(1-tp):GetCount()>0 then table.insert(list,{desc=aux.Stringid(id,1),owner=1-tp}) end
	if #list==0 then return end
	local opts={}
	for _,o in ipairs(list) do table.insert(opts,o.desc) end
	local owner=list[Duel.SelectOption(tp,table.unpack(opts))+1].owner
	local mode=Duel.SelectOption(tp,aux.Stringid(id,2),aux.Stringid(id,3),aux.Stringid(id,4))
	local g=nil
	if mode==0 then
		local k=Pyramid.SelectLayer(tp,owner)
		if k then g=Pyramid.GetLayer(owner,k) end
	elseif mode==1 then
		g=Pyramid.Pick(tp,Pyramid.GetAll(owner),1,1)
	else
		local k=Pyramid.SelectLayer(tp,owner)
		if k then g=Pyramid.Pick(tp,Pyramid.GetLayer(owner,k),1,1) end
	end
	if not g or g:GetCount()==0 then return end
	local dest=Duel.SelectOption(tp,aux.Stringid(id,5),aux.Stringid(id,6),aux.Stringid(id,7),aux.Stringid(id,8))
	if dest==0 then Pyramid.ToHand(g)
	elseif dest==1 then Pyramid.ToGrave(g)
	elseif dest==2 then Pyramid.ToDeck(g)
	else Pyramid.BanishUp(g) end
end
