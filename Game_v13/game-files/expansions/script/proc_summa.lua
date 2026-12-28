-- proc_summa.lua : "Summa" summon procedure (Bilel&&Yugi)
-- Rule: from the Extra Deck, send face-up monsters you control (min..max, set per card) to the GY
-- such that SUM(ATK) == ATK of the Summa monster AND SUM(DEF) == DEF of the Summa monster.
-- Stats used = current stats (buffs/debuffs count). Target stats = printed (text) stats.
if not TYPE_SUMMA then TYPE_SUMMA=0x8 end
-- v4 (RELAY 2026-11-24): the engine stores the summon type as (type & 0x0f00ffff) | SUMMON_TYPE_SPECIAL and reads it back with & 0xff00ffff,
-- so bits 16-23 are LOST: the old value 0x40100000 (v0.8-v3) was stored as plain 0x40000000 and IsSummonType(SUMMON_TYPE_SUMMA) was always false.
-- Bits 24-27 cannot be used either (every free value contains or is contained in Fusion/Ritual/Synchro/Xyz/Pendulum/Link/Maximum).
-- New value = SPECIAL + bit 15 of the low 16 bits (official scripts use only small offsets up to 9300): kept by the engine, no overlap.
if not SUMMON_TYPE_SUMMA then SUMMON_TYPE_SUMMA=0x40008000 end
-- Bilel 2026-11-11: a Summa is an Extra Deck monster like Fusion/Synchro/Xyz/Link, so effects using TYPE_EXTRA must see it
if TYPE_EXTRA and (TYPE_EXTRA&TYPE_SUMMA)==0 then TYPE_EXTRA=TYPE_EXTRA|TYPE_SUMMA end
Summa={}
function Summa.MatFilter(c,sc,tp)
	return c:IsFaceup() and c:IsCanBeSummaMaterial(sc,tp)
end
function Card.IsCanBeSummaMaterial(c,sc,tp)
	return c:IsMonster()
end
-- rescon for Aux.SelectUnselectGroup: returns (valid, stop)
function Summa.Rescon(sc)
	return function(sg,e,tp,mg)
		local a=sg:GetSum(Card.GetAttack)
		local d=sg:GetSum(Card.GetDefense)
		local ta,td=sc:GetTextAttack(),sc:GetTextDefense()
		if a>ta or d>td then return false,true end -- stats never negative: stop early
		return a==ta and d==td and Duel.GetLocationCountFromEx(tp,tp,sg,sc)>0,false
	end
end
function Summa.Condition(minc,maxc,f)
	return function(e,c,smat,mg)
		if c==nil then return true end
		local tp=c:GetControler()
		local g=Duel.GetMatchingGroup(Summa.MatFilter,tp,LOCATION_MZONE,0,nil,c,tp)
		if f then g=g:Filter(f,nil,c,tp) end
		return aux.SelectUnselectGroup(g,e,tp,minc,maxc,Summa.Rescon(c),0)
	end
end
function Summa.Target(minc,maxc,f)
	return function(e,tp,eg,ep,ev,re,r,rp,chk,c,smat,mg)
		local g=Duel.GetMatchingGroup(Summa.MatFilter,tp,LOCATION_MZONE,0,nil,c,tp)
		if f then g=g:Filter(f,nil,c,tp) end
		local rescon=Summa.Rescon(c)
		-- finishcon: the player may only finish when the chosen group matches exactly
		local finishcon=function(sg,e,tp,mg) return (rescon(sg,e,tp,mg)) end
		local sg=aux.SelectUnselectGroup(g,e,tp,minc,maxc,rescon,1,tp,HINTMSG_RELEASE,finishcon,nil,Duel.IsSummonCancelable())
		if sg and #sg>=minc and rescon(sg,e,tp,sg) then
			sg:KeepAlive()
			e:SetLabelObject(sg)
			return true
		end
		return false
	end
end
function Summa.Operation(e,tp,eg,ep,ev,re,r,rp,c,smat,mg)
	local g=e:GetLabelObject()
	c:SetMaterial(g)
	for p=0,1 do Duel.Hint(231,p,aux.Stringid(900000010,p==tp and 0 or 1)) end   --[LEAD v12] big announcement
	Duel.SendtoGrave(g,REASON_MATERIAL+REASON_SPSUMMON)
	g:DeleteGroup()
end
-- Usage in a card script: Summa.AddProcedure(c,2,3)  (2 to 3 materials)
function Summa.AddProcedure(c,minc,maxc,f)
	minc=minc or 2
	maxc=maxc or minc
	c:EnableReviveLimit() -- like Synchro/Fusion/Xyz/Link: only a properly summoned Summa can be revived
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetCode(EFFECT_SPSUMMON_PROC)
	e1:SetProperty(EFFECT_FLAG_UNCOPYABLE+EFFECT_FLAG_IGNORE_IMMUNE)
	e1:SetRange(LOCATION_EXTRA)
	e1:SetCondition(Summa.Condition(minc,maxc,f))
	e1:SetTarget(Summa.Target(minc,maxc,f))
	e1:SetOperation(Summa.Operation)
	e1:SetValue(SUMMON_TYPE_SUMMA)
	c:RegisterEffect(e1)
	return e1
end
