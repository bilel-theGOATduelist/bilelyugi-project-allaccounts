--bilelyugi_chain.lua - Bilel&&Yugi v15 (CLAUDE-LEAD): BREAK, BLIND and REVERSE cards. They change how a Chain works.
--BREAK  : played between two Chain Links, while the Chain resolves. Break.Register(c,{con=function(p) end, op=function(e,p,c) end})
--         From the hand in your own turn, or face-down on the field (not the turn it was Set). One Break per player between two Links.
--BLIND  : activated face-down. The opponent learns which card it is only when it resolves. Blind.Register(c), then the normal activation effect.
--REVERSE: the Chain resolves from Link 1 upwards. In the target or cost function of an effect: Reverse.Use()
if _G.Break then return end
Break={def={}}
Break.TXT=900000012
Break.EV=EVENT_CUSTOM+900000601   --raised by the engine between two links: ev = the links that remain, ep = the player of the next link
local function T(i) return aux.Stringid(Break.TXT,i) end
function Break.Register(c,def) Break.def[c:GetOriginalCode()]=def Break.Init() end
local function ready(c,p)
	if c:IsLocation(LOCATION_HAND) then return Duel.GetTurnPlayer()==p end
	return c:IsFacedown() and not c:IsStatus(STATUS_SET_TURN) and not (VexWin and VexWin.IsVexsetNow and VexWin.IsVexsetNow(c))
end
function Break.List(p)
	return Duel.GetMatchingGroup(function(c)
		local d=Break.def[c:GetOriginalCode()]
		return d and ready(c,p) and (not d.con or d.con(p))
	end,p,LOCATION_HAND|LOCATION_SZONE,0,nil)
end
function Break.Init()
	if Break.on then return end
	Break.on=true
	local w=Effect.GlobalEffect()
	w:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	w:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
	w:SetCode(Break.EV)
	w:SetOperation(function(e,tp,eg,ep)
		if Break.busy then return end
		Break.busy=true
		for _,p in ipairs{ep,1-ep} do
			local g=Break.List(p)
			if #g>0 then
				Duel.Hint(HINT_SELECTMSG,p,T(4))
				if Duel.SelectOption(p,T(5),T(6))==0 then
					local c=g:GetFirst()
					if #g>1 then
						Duel.Hint(HINT_SELECTMSG,p,T(7))
						c=g:Select(p,1,1,nil):GetFirst()
					end
					Duel.Hint(HINT_CARD,1-p,c:GetOriginalCode())
					Duel.Hint(231,1-p,T(8))
					Duel.Hint(232,p,T(8))
					Duel.SendtoGrave(c,REASON_RULE)
					Break.def[c:GetOriginalCode()].op(e,p,c)
				end
			end
		end
		Break.busy=false
	end)
	Duel.RegisterEffect(w,0)
end
--the next link: its number, its player and its card
function Break.Next()
	local n=Duel.GetCurrentChain(true)
	if n==0 then return nil end
	local te,p=Duel.GetChainInfo(n,CHAININFO_TRIGGERING_EFFECT,CHAININFO_TRIGGERING_PLAYER)
	return n,p,te
end

Blind={EFFECT=900000602}
function Blind.Register(c)
	local e=Effect.CreateEffect(c)
	e:SetType(EFFECT_TYPE_SINGLE)
	e:SetProperty(EFFECT_FLAG_CANNOT_DISABLE+EFFECT_FLAG_UNCOPYABLE)   --no range: it must also count while the card is face-down
	e:SetCode(Blind.EFFECT)
	c:RegisterEffect(e)
end

Reverse={}
function Reverse.CanUse() return Duel.ReverseChain~=nil and Duel.GetCurrentChain()>0 and not Duel.IsChainReversed() end
function Reverse.Use(tp)
	if Duel.ReverseChain() then Duel.Hint(231,1-tp,T(14)) Duel.Hint(232,tp,T(14)) end
end
