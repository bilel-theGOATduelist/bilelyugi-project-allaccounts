--bilelyugi_vexplay.lua - Bilel&&Yugi v14 (CLAUDE-LEAD): VEX-PLAY CARDS. Spells/Traps that are played with ONE MORE BUTTON of the Vex window ("Play a card").
--They are played from the hand, or face-down on the field (not the turn they were Set). They are not a Chain Link: only another Vex-Play card can answer.
--A CARD: VexPlay.Register(c,{con=function(p,target_entry) return true end, choose=function(p,entry) return data or nil end, op=function(p,data,entry) end, answer="only"})
--  con   = can p play it now? answered = the Vex-Play entry it would answer (nil when it is not an answer)
--  choose= p makes his choices, BEFORE the opponent answers. Returns the data for op (false = no legal choice)
--  op    = the effect. entry.negated=true stops an entry.   answer="only" = the card can only be played as an answer
if _G.VexPlay then return end
Duel.LoadScript("bilelyugi_vex_window.lua")
VexPlay={def={}}
VexPlay.TXT=900000012
VexPlay.EV=EVENT_CUSTOM+900000071
local function T(i) return aux.Stringid(VexPlay.TXT,i) end
function VexPlay.Register(c,def)
	VexPlay.def[c:GetOriginalCode()]=def
	VexWin.Init()
end
local function ready(c)
	if c:IsLocation(LOCATION_HAND) then return true end
	return c:IsLocation(LOCATION_SZONE) and c:IsFacedown() and not c:IsStatus(STATUS_SET_TURN) and not (VexWin.IsVexsetNow and VexWin.IsVexsetNow(c))
end
--the cards p can play now (answered = the entry he would answer, or nil)
function VexPlay.List(p,answered)
	return Duel.GetMatchingGroup(function(c)
		local d=VexPlay.def[c:GetOriginalCode()]
		if not d or not ready(c) then return false end
		if d.answer=="only" and not answered then return false end
		return not d.con or d.con(p,answered)
	end,p,LOCATION_HAND|LOCATION_SZONE,0,nil)
end
local function pick(p,g)
	Duel.Hint(HINT_SELECTMSG,p,T(0))
	return g:Select(p,0,1,nil):GetFirst()   --none = back
end
local pending=nil
--called by the Vex window. true = a card is played (the window closes), false = back to the window
function VexPlay.Start(p,e)
	local c=pick(p,VexPlay.List(p))
	if not c then return false end
	pending={p=p,c=c}
	Duel.RaiseEvent(Group.CreateGroup(),VexPlay.EV,e,0,p,p,0)
	return true
end
local function put(stack,p,c)
	local d=VexPlay.def[c:GetOriginalCode()]
	local entry={p=p,c=c,def=d,answers=stack[#stack]}
	Duel.Hint(HINT_CARD,1-p,c:GetOriginalCode())
	Duel.Hint(231,1-p,T(9))
	Duel.Hint(232,p,T(9))
	--it leaves at once to the Graveyard, face-up: it takes no zone and starts no Chain
	Duel.SendtoGrave(c,REASON_RULE)
	local data=d.choose and d.choose(p,entry)
	if d.choose and not data then entry.negated=true end
	entry.data=data
	stack[#stack+1]=entry
end
local function run()
	local j=pending
	pending=nil
	if not j then return end
	VexWin.busy=true
	local stack={}
	put(stack,j.p,j.c)
	local p=1-j.p
	while true do
		local top=stack[#stack]
		local g=VexPlay.List(p,top)
		if #g==0 then break end
		Duel.Hint(HINT_SELECTMSG,p,T(1))
		if Duel.SelectOption(p,T(2),T(3))==1 then break end
		local c=pick(p,g)
		if not c then break end
		put(stack,p,c)
		p=1-p
	end
	for i=#stack,1,-1 do   --the last one first
		local x=stack[i]
		if not x.negated then x.def.op(x.p,x.data,x) Duel.BreakEffect() end
	end
	VexWin.busy=false
	VexWin.Note('vexplay',j.p)
	VexWin.CardText('vexplay',j.p)
	if VexInt then VexInt.SyncAllLeaders() end
end
local w=Effect.GlobalEffect()
w:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
w:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
w:SetCode(VexPlay.EV)
w:SetOperation(run)
Duel.RegisterEffect(w,0)
