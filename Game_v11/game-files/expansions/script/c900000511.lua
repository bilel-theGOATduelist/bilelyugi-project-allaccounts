--Pyramid Eye (TEST)  -  Bilel&&Yugi test card for the Pyramid door SEE (owner: Trinity, package CARDS_Pyramid-See_v1_TEST)
--Normal Spell, no limit (test card). It shows faces of Pyramid cards ONLY to you. All texts are in its own cdb entry.
--strings: 0 My Pyramid / 1 Opponent's Pyramid (secret) / 2 Opponent's Pyramid (opponent told) / 3 Whole Pyramid / 4 Choose a layer
--          5 Newest layer / 6 Random layer / 7 Random card of a layer I choose / 8 hint for the opponent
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
	return Pyramid and Pyramid.GetAll and (Pyramid.GetAll(tp):GetCount()>0 or Pyramid.GetAll(1-tp):GetCount()>0)
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	--1) whose Pyramid, and is the opponent told?
	local list={}
	if Pyramid.GetAll(tp):GetCount()>0 then table.insert(list,{desc=aux.Stringid(id,0),owner=tp}) end
	if Pyramid.GetAll(1-tp):GetCount()>0 then
		table.insert(list,{desc=aux.Stringid(id,1),owner=1-tp})
		table.insert(list,{desc=aux.Stringid(id,2),owner=1-tp,notify=aux.Stringid(id,8)})
	end
	if #list==0 then return end
	local opts={}
	for _,o in ipairs(list) do table.insert(opts,o.desc) end
	local pick=list[Duel.SelectOption(tp,table.unpack(opts))+1]
	local owner,notify=pick.owner,pick.notify
	--2) what to look at
	local mode=Duel.SelectOption(tp,aux.Stringid(id,3),aux.Stringid(id,4),aux.Stringid(id,5),aux.Stringid(id,6),aux.Stringid(id,7))
	local g=nil
	if mode==0 then
		g=Pyramid.GetAll(owner)
	elseif mode==1 then
		local k=Pyramid.SelectLayer(tp,owner)
		if k then g=Pyramid.GetLayer(owner,k) end
	elseif mode==2 then
		local nums=Pyramid.GetLayers(owner)
		if #nums>0 then g=Pyramid.GetLayer(owner,nums[#nums]) end
	elseif mode==3 then
		local k=Pyramid.RandomLayer(owner)
		if k then g=Pyramid.GetLayer(owner,k) end
	else
		local k=Pyramid.SelectLayer(tp,owner)
		if k then
			local c=Pyramid.RandomCard(Pyramid.GetLayer(owner,k))
			if c then g=Group.FromCards(c) end
		end
	end
	if g then Pyramid.See(tp,g,notify) end
end
