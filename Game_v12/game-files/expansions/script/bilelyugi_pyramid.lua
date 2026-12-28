--bilelyugi_pyramid.lua  -  Bilel&&Yugi: PYRAMID STACK rule (owner: Trinity). Loaded by bilelyugi_global.lua in EVERY duel.
--Contains the Pyramid Stack system (table "Pyramid"). No card is needed.
--The menu texts come from the entry 900000501 of BilelYugi_Pyramid.cdb (a hidden token used only for its strings).
--PROTOTYPE LIMITS: the Pyramid is stored FACE-DOWN IN THE BANISHED ZONE (no new zone). Real Pyramid Phase between Draw and Standby.
local id=900000501
local id3=900000515  --third strings holder (v2): hole hints
local id2=900000502  --second strings holder: Claim / opponent-claimed hint / test menu (the first holder is full with the 15 Build texts and Wait)
PHASE_PYRAMID=PHASE_PYRAMID or 0x400  --the engine's real Pyramid Phase (Bilel&&Yugi engine patch)

Pyramid=Pyramid or {}
Pyramid.MAXTIER=15
Pyramid.stack=Pyramid.stack or {[0]={},[1]={}}  --cards stored, in order (layer 1 first)
Pyramid.tier=Pyramid.tier or {[0]=0,[1]=0}      --current tier of each player (0 = empty)
Pyramid.tierOf=Pyramid.tierOf or setmetatable({},{__mode="k"})  --layer number (1 to 15) of each Pyramid card (used by the card doors)
Pyramid.slotOf=Pyramid.slotOf or setmetatable({},{__mode="k"})  --slot number (1 to layer) of each Pyramid card in its layer (v2: holes)
Pyramid.pyOwner=Pyramid.pyOwner or setmetatable({},{__mode="k"}) --player whose Pyramid the card belongs to (v2: it may differ from the card's owner)

--put a card in the slot (layer, slot) of the Pyramid of owner (bookkeeping + the engine tells the client; patch 09)
function Pyramid.SetSlot(c,owner,layer,slot)
	Pyramid.tierOf[c]=layer
	Pyramid.slotOf[c]=slot
	Pyramid.pyOwner[c]=owner
	--[LEAD v12] the client learns the place of the card (Duel.Hint 230, no card number in it): real triangle, holes, cards in the other player's Pyramid
	Duel.Hint(230,0,1|(c:GetControler()<<4)|(owner<<5)|(layer<<8)|(slot<<16)|(c:GetSequence()<<32))
end
--[LEAD v12] number of layers of a Pyramid, also told to the client
function Pyramid.SetTier(p,n)
	Pyramid.tier[p]=n
	Duel.Hint(230,0,3|(p<<5)|(n<<8))
end
--EVENTS FOR CARDS [LEAD v12]. "single" events are raised on the card itself (EFFECT_TYPE_SINGLE + a TRIGGER type), wherever it is now.
Pyramid.EV_CLAIMED=EVENT_CUSTOM+900000501   --single: this card was added to the hand by a Claim
Pyramid.EV_TAKEN=EVENT_CUSTOM+900000502     --single: this card was taken out of a Pyramid by a card effect. rp = the player who took it, ep = the owner of the Pyramid
Pyramid.EV_BUILT=EVENT_CUSTOM+900000503     --field: player ep built layer ev (eg = its cards)
Pyramid.EV_CLAIM=EVENT_CUSTOM+900000504     --field: player ep claimed ev cards
--PROTECTION [LEAD v12]: a field effect with this code on a player = the other player's cards cannot look at, pick or take out cards of his Pyramid
Pyramid.EFFECT_GUARD=900000522
function Pyramid.CanTouch(tp,owner)
	return tp==owner or not Duel.IsPlayerAffectedByEffect(owner,Pyramid.EFFECT_GUARD)
end
--the cards of g that player tp may touch
function Pyramid.Touchable(tp,g)
	return g:Filter(function(c) return Pyramid.CanTouch(tp,Pyramid.pyOwner[c] or c:GetControler()) end,nil)
end
--a menu with a title: Pyramid.Option(tp,caption,...) = Duel.SelectOption. Captions (texts of 900000502): 7 whose Pyramid, 8 what, 9 where to, 10 layer, 11 lock, 12 hole
function Pyramid.Option(tp,cap,...)
	if select('#',...)==1 then return 0 end   --only one choice: nothing to ask
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(id2,cap))
	return Duel.SelectOption(tp,...)
end
--big announcement for player p (texts of 900000010)
function Pyramid.Say(p,i) Duel.Hint(231,p,aux.Stringid(900000010,i)) end
local function actor(default)
	if Duel.GetCurrentChain()>0 then return Duel.GetChainInfo(0,CHAININFO_TRIGGERING_PLAYER) end
	return default
end

--keep only the stored cards that are still face-down in the banished zone, controlled by tp
function Pyramid.Refresh(tp)
	local list={}
	for _,c in ipairs(Pyramid.stack[tp]) do
		if c:IsLocation(LOCATION_REMOVED) and c:IsFacedown() then  --v2: the card may sit in the banished zone of the OTHER player (its owner)
			table.insert(list,c)
		elseif c.SetPyramidHidden then
			c:SetPyramidHidden(false)  --the card left the Pyramid by another effect: show its face again
		end
	end
	Pyramid.stack[tp]=list
	return list
end

--can the next tier be built? the whole tier or nothing (no partial tier)
function Pyramid.CanBuild(tp)
	local n=Pyramid.tier[tp]+1
	if n>Pyramid.MAXTIER then return false end
	if Pyramid.IsLocked and Pyramid.IsLocked(tp,"build") then return false end  --a card effect locked the Build (door LOCK)
	if Duel.GetFieldGroupCount(tp,LOCATION_DECK,0)<n then return false end
	--the Build is a rule move, not a banish (Bilel 2026-11-08, PYR-7): "cannot be banished" effects do not stop it,
	--so there is no IsPlayerCanRemove / IsAbleToRemove check any more (the engine patch 07 also ignores them)
	return true
end

--BUILD: move the next tier's cards from the top of the Deck into the Pyramid
function Pyramid.Build(tp)
	local n=Pyramid.tier[tp]+1
	local g=Duel.GetDecktopGroup(tp,n)
	local cards={}
	for c in aux.Next(g) do table.insert(cards,c) end
	if Card.SetPyramidHidden then  --engine patch: nobody sees the faces of Pyramid cards
		for _,c in ipairs(cards) do c:SetPyramidHidden(true) end
	end
	Duel.DisableShuffleCheck()   --[LEAD v12] the Build never shuffles the Deck
	Duel.Remove(g,POS_FACEDOWN,REASON_EFFECT)
	for _,c in ipairs(cards) do
		if c:IsLocation(LOCATION_REMOVED) and c:IsFacedown() then
			table.insert(Pyramid.stack[tp],c)
			Pyramid.slotOf[c]=nil
		end
	end
	Pyramid.SetTier(tp,n)
	local slot=0
	for _,c in ipairs(cards) do
		if c:IsLocation(LOCATION_REMOVED) and c:IsFacedown() then
			slot=slot+1
			Pyramid.SetSlot(c,tp,n,slot)
		end
	end
	Duel.RaiseEvent(Pyramid.GetLayer(tp,n),Pyramid.EV_BUILT,nil,0,tp,tp,n)
end

--CLAIM: all Pyramid cards go to the hand, then the Pyramid is reset to empty
--NEW RULE (v0.3): when a player claims (not as a reaction), the OTHER player may claim or wait at once
function Pyramid.Claim(tp,reaction)
	local list=Pyramid.Refresh(tp)
	if Pyramid.HasHoles(tp) then return end  --v2 (Bilel 2026-11-11): no Claim while a hole exists
	if #list>0 then
		local g=Group.CreateGroup()
		for _,c in ipairs(list) do
			if c.SetPyramidHidden then c:SetPyramidHidden(false) end  --faces are revealed to their owner on Claim
			g:AddCard(c)
		end
		Pyramid.Say(1-tp,2)
		Duel.SendtoHand(g,tp,REASON_EFFECT)   --a card owned by the opponent goes to MY hand too (Bilel 2026-11-12: a real steal)
		for _,c in ipairs(list) do
			if c:IsLocation(LOCATION_HAND) then Duel.RaiseSingleEvent(c,Pyramid.EV_CLAIMED,nil,0,tp,tp,0) end
		end
		Duel.RaiseEvent(g,Pyramid.EV_CLAIM,nil,0,tp,tp,#list)
	end
	Pyramid.stack[tp]={}
	Pyramid.SetTier(tp,0)
	if not reaction and Pyramid.tier[1-tp]>0 then
		Pyramid.Menu(1-tp,true)
	end
end

--=====================================================================================
--DOORS FOR CARDS (Bilel 2026-11-11/12, v2): SEE, PICK, PUT IN (holes), TAKE OUT, SWAP, LOCK
--The engine hides the Pyramid from every card effect (patch 06), so a card script reads the Pyramid ONLY through these functions.
--Layer 1 = the first layer built (1 card, the apex); the newest layer is the last one built (the base).
--=====================================================================================

--all the cards still in the Pyramid of owner, as a Group (the Group is only a list of references: effects cannot target them)
function Pyramid.GetAll(owner)
	local g=Group.CreateGroup()
	for _,c in ipairs(Pyramid.Refresh(owner)) do g:AddCard(c) end
	return g
end

--the cards of layer k of the Pyramid of owner (empty Group if the layer is empty or does not exist)
function Pyramid.GetLayer(owner,k)
	local g=Group.CreateGroup()
	for _,c in ipairs(Pyramid.Refresh(owner)) do
		if Pyramid.tierOf[c]==k then g:AddCard(c) end
	end
	return g
end

--the numbers of the layers that still hold at least one card, in order (for example {1,2,3})
function Pyramid.GetLayers(owner)
	local nums={}
	for k=1,Pyramid.MAXTIER do
		if Pyramid.GetLayer(owner,k):GetCount()>0 then table.insert(nums,k) end
	end
	return nums
end

--the viewer chooses one of the layers of the Pyramid of owner; returns the layer number, or nil if there is no layer
function Pyramid.SelectLayer(viewer,owner)
	local nums=Pyramid.GetLayers(owner)
	if #nums==0 then return nil end
	if #nums==1 then return nums[1] end
	Duel.Hint(HINT_SELECTMSG,viewer,aux.Stringid(id2,10))
	return Duel.AnnounceNumber(viewer,table.unpack(nums))
end

--a random layer number of the Pyramid of owner (nil if empty), and a random card of a Group (nil if empty)
function Pyramid.RandomLayer(owner)
	local nums=Pyramid.GetLayers(owner)
	if #nums==0 then return nil end
	return nums[Duel.GetRandomNumber(1,#nums)]
end
function Pyramid.RandomCard(g)
	local n=g:GetCount()
	if n==0 then return nil end
	local i=Duel.GetRandomNumber(0,n-1)
	local c=g:GetFirst()
	while i>0 do c=g:GetNext() i=i-1 end
	return c
end

--SEE: show the real faces of the cards of Group g to the player viewer only.
--notify_desc = a string code (aux.Stringid(...)) shown to the OTHER player as a hint ("he looked at your Pyramid"); nil = in secret.
function Pyramid.See(viewer,g,notify_desc)
	g=Pyramid.Touchable(viewer,g)
	if g:GetCount()==0 then return end
	if notify_desc then for c in aux.Next(g) do if Pyramid.pyOwner[c]==1-viewer then Pyramid.Say(1-viewer,5) break end end end
	Duel.ConfirmCards(viewer,g)  --the engine writes the real code of each card here (patch 01 hides it only in the card lists)
end


--PICK: the player tp picks min..max cards of Group g. The cards are shown as card BACKS (patch 01 hides their code in lists):
--it is a BLIND pick (like the Vex Rule). Use Pyramid.See first if the player must know the faces. Returns a Group.
function Pyramid.Pick(tp,g,min,max)
	g=Pyramid.Touchable(tp,g)
	if g:GetCount()==0 then return Group.CreateGroup() end
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(id2,6))
	return g:Select(tp,min,max,nil)
end

--HOLES (v2, Bilel 2026-11-11): layer k has k slots; a card that leaves keeps an empty slot (a hole).
--the free slots of the Pyramid of owner as a list of {layer,slot}, in order (layer 1 first)
function Pyramid.GetHoles(owner)
	local used={}
	for _,c in ipairs(Pyramid.Refresh(owner)) do
		local k,j=Pyramid.tierOf[c],Pyramid.slotOf[c]
		if k and j then used[k*100+j]=true end
	end
	local holes={}
	for k=1,Pyramid.tier[owner] do
		for j=1,k do
			if not used[k*100+j] then table.insert(holes,{k,j}) end
		end
	end
	return holes
end
function Pyramid.HasHoles(owner) return #Pyramid.GetHoles(owner)>0 end
--the numbers of the layers of owner that have at least one hole (for example {2,3})
function Pyramid.GetHoleLayers(owner)
	local nums,seen={},{}
	for _,h in ipairs(Pyramid.GetHoles(owner)) do
		if not seen[h[1]] then seen[h[1]]=true table.insert(nums,h[1]) end
	end
	return nums
end

--PUT IN AT A SLOT: put the card tc face-down in the slot (layer,slot) of the Pyramid of owner, which must be a free slot. Returns true if it went in.
--The card goes to the banished zone of its OWNER (the engine rule): for a card of the other player this is the cross-Pyramid case (needs engine patch 09).
function Pyramid.PutAt(tc,owner,layer,slot)
	Duel.Hint(230,0,2|(owner<<5))   --the client makes the card fly to this Pyramid
	Duel.DisableShuffleCheck()
	if tc.SetPyramidHidden then tc:SetPyramidHidden(true) end
	Duel.Remove(tc,POS_FACEDOWN,REASON_EFFECT)
	if tc:IsLocation(LOCATION_REMOVED) and tc:IsFacedown() then
		table.insert(Pyramid.stack[owner],tc)
		Pyramid.SetSlot(tc,owner,layer,slot)
		return true
	end
	if tc.SetPyramidHidden then tc:SetPyramidHidden(false) end  --it did not go in: show its face again
	return false
end

--PUT IN: put the card(s) c (a Card or a Group, from anywhere) face-down into a HOLE of a Pyramid.
--layer = the number of a layer that has a hole, or nil (the first hole, layer 1 first). owner = the player whose Pyramid it is (nil = the owner of the card).
--With no hole nothing happens: a Put in effect must check Pyramid.HasHoles(owner) in its condition. Returns the Group of the cards that really went in.
function Pyramid.Add(c,layer,owner)
	local g=Group.CreateGroup()
	if c.GetCount then g:Merge(c) else g:AddCard(c) end
	local done=Group.CreateGroup()
	for tc in aux.Next(g) do
		local po=owner or tc:GetOwner()
		local hole=nil
		for _,h in ipairs(Pyramid.GetHoles(po)) do
			if layer==nil or h[1]==layer then hole=h break end
		end
		if hole and Pyramid.PutAt(tc,po,hole[1],hole[2]) then done:AddCard(tc) end
	end
	return done
end

--SWAP: the card old (an UNKNOWN card of a Pyramid) leaves with the function moveOut(Group) (for example Pyramid.ToGrave) and the card new
--takes its EXACT slot: no hole appears. Returns true if both moves worked.
function Pyramid.Swap(old,new,moveOut)
	local owner,layer,slot=Pyramid.pyOwner[old],Pyramid.tierOf[old],Pyramid.slotOf[old]
	if not (owner and layer and slot) then return false end
	Pyramid.swapping=true
	moveOut(Group.FromCards(old))
	Pyramid.swapping=nil
	Pyramid.Refresh(owner)
	if old:IsLocation(LOCATION_REMOVED) and old:IsFacedown() then return false end  --the old card did not leave
	return Pyramid.PutAt(new,owner,layer,slot)
end

--TAKE OUT: take the cards of Group g out of the Pyramid. The cards go to their OWNER's zone, as in the real rules.
--Each function returns the number of cards moved. A card that could not move goes back, hidden, in the Pyramid.
local function leave(g,move)
	local by=actor(nil)
	if by then g=Pyramid.Touchable(by,g) end
	if g:GetCount()==0 then return 0 end
	g=g:Clone()
	local from={}
	for tc in aux.Next(g) do from[tc]=Pyramid.pyOwner[tc] end
	if by then for tc in aux.Next(g) do if from[tc]==1-by then Pyramid.Say(1-by,Pyramid.swapping and 6 or 4) break end end end
	for tc in aux.Next(g) do
		if tc.SetPyramidHidden then tc:SetPyramidHidden(false,true) end  --plain unhide (engine patch 09: a normal effect move; an old engine ignores the 3rd argument)
	end
	local ct=move(g)
	for tc in aux.Next(g) do
		if tc:IsLocation(LOCATION_REMOVED) and tc:IsFacedown() then
			if tc.SetPyramidHidden then tc:SetPyramidHidden(true) end
		elseif by and from[tc] then
			Duel.RaiseSingleEvent(tc,Pyramid.EV_TAKEN,nil,REASON_EFFECT,by,from[tc],0)
		end
	end
	return ct
end
function Pyramid.ToHand(g)  return leave(g,function(g) return Duel.SendtoHand(g,nil,REASON_EFFECT) end) end
--the card goes to the hand of player tp, whoever owns it: a real steal
function Pyramid.Steal(tp,g) return leave(g,function(g) return Duel.SendtoHand(g,tp,REASON_EFFECT) end) end
function Pyramid.ToGrave(g) return leave(g,function(g) return Duel.SendtoGrave(g,REASON_EFFECT) end) end
function Pyramid.ToDeck(g)  return leave(g,function(g) return Duel.SendtoDeck(g,nil,SEQ_DECKSHUFFLE,REASON_EFFECT) end) end
function Pyramid.BanishUp(g) return leave(g,function(g) return Duel.Remove(g,POS_FACEUP,REASON_EFFECT) end) end
--(not in the first test) Special Summon from the Pyramid: tp summons for himself
function Pyramid.SpSummon(tp,g,pos) return leave(g,function(g) return Duel.SpecialSummon(g,0,tp,tp,false,false,pos or POS_FACEUP) end) end

--LOCK: forbid the Build and/or the Claim of player tp. kind = "build" or "claim"; untilturn = last turn count where it applies
--(nil = until the end of the next turn of tp).
Pyramid.locks=Pyramid.locks or {[0]={},[1]={}}
function Pyramid.NextTurnCount(tp)
	if Duel.GetTurnPlayer()==tp then return Duel.GetTurnCount()+2 end
	return Duel.GetTurnCount()+1
end
function Pyramid.Lock(tp,kind,untilturn,desc)
	untilturn=untilturn or Pyramid.NextTurnCount(tp)
	Pyramid.locks[tp][kind]=untilturn
	Pyramid.SyncLock(tp)
	if desc then  --a client hint on the locked player (the little icon next to his life points, text on mouse over)
		pcall(function()
			local e=Effect.GlobalEffect()
			e:SetType(EFFECT_TYPE_FIELD)
			e:SetCode(900000514)
			e:SetDescription(desc)
			e:SetProperty(EFFECT_FLAG_PLAYER_TARGET+EFFECT_FLAG_CLIENT_HINT)
			e:SetTargetRange(1,0)
			e:SetReset(RESET_PHASE+PHASE_END,math.max(1,untilturn-Duel.GetTurnCount()+1))
			Duel.RegisterEffect(e,tp)
		end)
	end
end
--the Pyramid window of both players shows the locks [LEAD v12]
function Pyramid.SyncLock(p)
	local v=(Pyramid.IsLocked(p,"build") and 1 or 0)|(Pyramid.IsLocked(p,"claim") and 2 or 0)
	if v==(Pyramid.lockshown and Pyramid.lockshown[p] or 0) then return end
	Pyramid.lockshown=Pyramid.lockshown or {[0]=0,[1]=0}
	Pyramid.lockshown[p]=v
	Duel.Hint(230,0,4|(p<<5)|(v<<8))
end
--an extra Build by a card effect, outside of the Pyramid Phase [LEAD v12]
function Pyramid.BuildByEffect(tp)
	if not Pyramid.CanBuild(tp) then return false end
	Pyramid.Say(1-tp,3)
	Pyramid.Build(tp)
	return true
end
function Pyramid.IsLocked(tp,kind)
	local u=Pyramid.locks[tp][kind]
	return u~=nil and Duel.GetTurnCount()<=u
end

--the choice menu: Build / Wait / Claim (texts: 15 Build texts + Wait in 900000501, Claim + hint in 900000502)
--reaction=true: the player is answering the opponent's Claim, so only Wait / Claim are offered
function Pyramid.Menu(tp,reaction)
	Pyramid.Refresh(tp)
	local t=Pyramid.tier[tp]
	local opts,acts={},{}
	if not reaction and Pyramid.CanBuild(tp) then
		table.insert(opts,aux.Stringid(id,t))      --"Build Tier t+1"
		table.insert(acts,"build")
	end
	table.insert(opts,aux.Stringid(id,15))          --"Wait"
	table.insert(acts,"wait")
	local holes=(t>0 and Pyramid.HasHoles(tp))
	if t>0 and not holes and not (Pyramid.IsLocked and Pyramid.IsLocked(tp,"claim")) then  --no Claim while a hole exists (v2); door LOCK can forbid it too
		table.insert(opts,aux.Stringid(id2,0))        --"Claim Pyramid" (the whole Pyramid)
		table.insert(acts,"claim")
	end
	if #opts==1 then return end                     --only Wait possible: nothing to ask
	local act
	if Pyramid.Auto and tp==1 then
		act=Pyramid.Auto(acts,reaction)              --TEST HOOK: scripted opponent (used by the puzzles)
	else
		--[LEAD, assembled game] one window with a title instead of a message box and a menu without title
		Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(id2,holes and 5 or reaction and 4 or 3))
		act=acts[Duel.SelectOption(tp,table.unpack(opts))+1]
	end
	if act=="build" then Pyramid.Build(tp)
	elseif act=="claim" then Pyramid.Claim(tp,reaction) end
	if act~="wait" and VexWin and VexWin.Note then VexWin.Note("pyramid",tp) end  --[LEAD] title of the next Vex window
end

--automatic rule: at the end of the Draw Phase, the turn player gets the menu
function Pyramid.Register()
	if Pyramid.registered then return end
	Pyramid.registered=true
	local engine=(Duel.EnablePyramidPhase~=nil)
	if engine then Duel.EnablePyramidPhase() end  --patched engine: a REAL Pyramid Phase between Draw and Standby
	Pyramid.engine=engine
	local w=Effect.GlobalEffect()
	w:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	w:SetCode(EVENT_PHASE_START+PHASE_DRAW)
	w:SetOperation(function() Pyramid.SyncLock(0) Pyramid.SyncLock(1) end)
	Duel.RegisterEffect(w,0)
	for p=0,1 do
		local e=Effect.GlobalEffect()
		e:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
		if engine then
			e:SetCode(EVENT_PHASE_START+PHASE_PYRAMID)
		else
			e:SetCode(EVENT_PHASE+PHASE_DRAW)       --prototype fallback: end of the Draw Phase
			e:SetCountLimit(1)
		end
		e:SetCondition(function() return Duel.GetTurnPlayer()==p and Duel.GetFlagEffect(p,id)==0 end)
		e:SetOperation(function()
			--safety: the automatic menu can open only ONCE per turn for each player
			Duel.RegisterFlagEffect(p,id,RESET_PHASE+PHASE_END,0,1)
			if type(_G.BILELYUGI_RULES)=="table" and BILELYUGI_RULES.layers then   --[LEAD v12] a puzzle can start with ready Pyramids: BILELYUGI_RULES={pyramid=true,layers=3}
				for q=0,1 do for i=1,BILELYUGI_RULES.layers do if Pyramid.CanBuild(q) then Pyramid.Build(q) end end end
				BILELYUGI_RULES.layers=nil
				return
			end
			Pyramid.Menu(p)
		end)
		Duel.RegisterEffect(e,p)
	end
end

--switch the rule on (each duel has its own Lua state, so this runs once per duel)
Pyramid.Register()
