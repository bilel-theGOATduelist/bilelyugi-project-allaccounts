-- bilelyugi_vex_interactions.lua (v1.4 / engine package v9 - GEMINI-PRO v13 + CLAUDE-LEAD 2026-12-25)
-- LEAD CHANGES (marked [LEAD v9]): the window, the menu, the titles and the mutes moved to bilelyugi_vex_window.lua; no question when there is
--   only one possible card; no red messages unless VEX_TRACE=true.
-- Implements:
--   * GAME_Vex-Windows_v8_TEST (Patch 13, DOCS_Spec_AbilityMoments-Loop_v2.txt sec. 10)
--   * DOCS_Message_LEAD-to-RELAY-GEMINI_Engine-v8-Patch13_v1.txt (2026-12-25)
--   * DOCS_Message_RELAY-to-GEMINI_Lua-v12-Brief_v1.txt & AsText_v4 (Scenarios 1..10)
--   * Engine contract: EVENT_VEX_WINDOW (0x45a4e902), ONE offer for `ep` = ONE answer.
--     Flags `r` (always tested with &, never ==):
--       bit0 (1) = LAST CALL, bit1 (2) = VEX STEP,
--       bit2 (4) = INSIDE VEX ATTACK, bit3 (8) = VEX BLOCK ALREADY USED THIS ATTACK.
--   * v13 updates (2026-12-25):
--     (1) Removed `Duel.GetAttacker() ~= nil` block in VexInt.CanVexAttack so Vex Attack
--         is offered between two attacks and at the end of the Battle Phase (engine
--         already prevents Vex Attack from declaration until attack end, E5).
--     (2) Uses engine flag `(flags & 8) ~= 0` for "Vex Block already used in this attack"
--         in place of Lua `_attack_id` / `_attack_blocked_id` tracking.
--   * Keeps all v5-v10 live-verified fixes: GetRealFieldID(), no nested aux.Next, TYPE_GEMINI,
--     FitsTheLine-Rule v2 + R3, Highlander, zero RegisterFlagEffect (D17 safe), no own-turn button.
-- ZERO conflict with CLAUDE-LEAD Stage A/B files or official files.
-- Only active when a card calling VexInt.RegisterLeader(...) is in the duel.

if _G.VexInt then return end
Duel.LoadScript("bilelyugi_vex_window.lua") -- [LEAD v9]
VexInt = {}

-- Confirmed reserved IDs (CLAUDE-LEAD: cards 900000021..29, events 900000051..59)
VexInt.EV_OPEN_WINDOW     = 0x45a4e902               -- EVENT_CUSTOM + 900000002 (per-player window)
VexInt.EV_NOMORE          = 0x45a4e903               -- EVENT_CUSTOM + 900000003 (No more this phase -> core)
VexInt.EV_EXEC_JOB        = EVENT_CUSTOM + 900000055 -- Deferred non-reentrant executor (P24 safe)
VexInt.CARD_ALPHA         = 900000021
VexInt.CARD_BETA          = 900000022
VexInt.UI_TITLES          = 900000023
VexInt.UI_OPTS            = 900000024
VexInt.UI_LASTCALL        = 900000025
VexInt.UI_ACTIONS         = 900000026
VexInt.UI_EXTRA           = 900000027

-- Stage B Patch 11 v4 hook (aligned with Trinity)
VexInt.EFFECT_VEX_ACT_SET = 0x0b1e0001

-- Patch 12b/12c feature flag (enabled; auto-checks type(Duel.VexAttack) == "function")
VexInt.VEX_ATTACK_ENABLED = true

-- Pure Lua runtime tables (ZERO RegisterFlagEffect with RESET_PHASE - D17 safe!)
VexInt._profiles          = {} -- [orig_code] = profile table
VexInt._state             = {} -- [card_userdata] = per-monster runtime state
VexInt._global_init       = false
VexInt._busy              = false
VexInt._bypass_nopos      = false
VexInt._hl_busy           = { [0] = false, [1] = false }
VexInt._pending_job       = nil
VexInt._turn_nomore       = { [0] = -1, [1] = -1 } -- Relay Point 1: turn-level "No more this turn"
VexInt._phase_fresh       = false -- v12: start-of-phase flag (Standby, Main 1, Main 2, End)
VexInt._last_action       = nil   -- Relay Point 4: blue-bar "what just happened"
VexInt._last_action_turn  = -1
VexInt._last_action_nph   = -1

-- [LEAD v9] a choice with ONE possible card is not asked (same outcome)
local function pick_one(tp, g, hint)
	if #g <= 1 then return g:GetFirst() end
	Duel.Hint(HINT_SELECTMSG, tp, hint)
	return g:Select(tp, 1, 1, nil):GetFirst()
end
local function vdbg(msg)
	if _G.VEX_TRACE then -- [LEAD v9] VEX_INT_DEBUG of the old puzzles is ignored
		Debug.Message("[VEX-v13] " .. msg)
	end
end

local function S1(idx) return aux.Stringid(VexInt.UI_TITLES, idx) end
local function S2(idx) return aux.Stringid(VexInt.UI_OPTS, idx) end
local function S3(idx) return aux.Stringid(VexInt.UI_LASTCALL, idx) end
local function S4(idx) return aux.Stringid(VexInt.UI_ACTIONS, idx) end
local function S5(idx) return aux.Stringid(VexInt.UI_EXTRA, idx) end

-- Patch 12c safe Real Values accessors (identical to normal calls outside a Vex Attack)
local function get_real_turn_player()
	if Duel.GetRealTurnPlayer then return Duel.GetRealTurnPlayer() end
	return Duel.GetTurnPlayer()
end

local function get_real_phase()
	if Duel.GetRealPhase then return Duel.GetRealPhase() end
	return Duel.GetCurrentPhase()
end

--------------------------------------------------------------------------------
-- 1. HOVER TOOLTIP STRING LOOKUP (RESERVED IDs 900000021, 900000022, 900000026, 900000027)
--    Compact per-turn counts (incl. Vex Attack) + "Phase: 0/1" / "Phase: 1/1" at the end.
--------------------------------------------------------------------------------
local HINT_PHASE_READY = aux.Stringid(900000027, 14) -- "Phase: 0/1" (highest reserved ID -> sorts last)
local HINT_PHASE_USED  = aux.Stringid(900000027, 15) -- "Phase: 1/1" (highest reserved ID -> sorts last)

local HINT_MAP = {
	manifest = {
		[3] = {
			[0] = aux.Stringid(900000021, 1),
			[1] = aux.Stringid(900000021, 2),
			[2] = aux.Stringid(900000021, 3),
			[3] = aux.Stringid(900000021, 4),
		},
		[2] = {
			[0] = aux.Stringid(900000022, 11),
			[1] = aux.Stringid(900000022, 12),
			[2] = aux.Stringid(900000022, 13),
		},
	},
	vex_block = {
		[3] = {
			[0] = aux.Stringid(900000021, 5),
			[1] = aux.Stringid(900000021, 6),
			[2] = aux.Stringid(900000021, 7),
			[3] = aux.Stringid(900000021, 8),
		},
		[2] = {
			[0] = aux.Stringid(900000022, 2),
			[1] = aux.Stringid(900000022, 3),
			[2] = aux.Stringid(900000022, 4),
		},
	},
	chpos = {
		[3] = {
			[0] = aux.Stringid(900000021, 9),
			[1] = aux.Stringid(900000021, 10),
			[2] = aux.Stringid(900000021, 11),
			[3] = aux.Stringid(900000021, 12),
		},
		[2] = {
			[0] = aux.Stringid(900000022, 5),
			[1] = aux.Stringid(900000022, 6),
			[2] = aux.Stringid(900000022, 7),
		},
	},
	swap = {
		[3] = {
			[0] = aux.Stringid(900000021, 13),
			[1] = aux.Stringid(900000021, 14),
			[2] = aux.Stringid(900000021, 15),
			[3] = aux.Stringid(900000022, 1),
		},
		[2] = {
			[0] = aux.Stringid(900000022, 8),
			[1] = aux.Stringid(900000022, 9),
			[2] = aux.Stringid(900000022, 10),
		},
	},
	vex_attack = {
		[3] = {
			[0] = aux.Stringid(900000026, 12),
			[1] = aux.Stringid(900000026, 13),
			[2] = aux.Stringid(900000026, 14),
			[3] = aux.Stringid(900000026, 15),
		},
		[2] = {
			[0] = aux.Stringid(900000027, 0),
			[1] = aux.Stringid(900000027, 1),
			[2] = aux.Stringid(900000027, 2),
		},
	},
}

--------------------------------------------------------------------------------
-- 2. FITS-THE-LINE RULE v2 PROPERTY HELPERS (BILEL 2026-12-03 + R3 2026-12-05)
--------------------------------------------------------------------------------
-- Face-down -> PRINTED properties ONLY.
-- Face-up   -> EDOPro's normal engine behavior (effect-modified values count - R3).
VexInt.Prop = {}

function VexInt.Prop.IsMonster(c)
	if not c then return false end
	if not c:IsFaceup() then
		return (c:GetOriginalType() & TYPE_MONSTER) ~= 0
	end
	return c:IsMonster()
end

function VexInt.Prop.IsType(c, typ)
	if not c then return false end
	if not c:IsFaceup() then
		return (c:GetOriginalType() & typ) ~= 0
	end
	return c:IsType(typ)
end

-- Level helpers (Xyz/Link have no Level -> 0)
function VexInt.Prop.GetLevel(c)
	if not c then return 0 end
	if not c:IsFaceup() then
		local ot = c:GetOriginalType()
		if (ot & (TYPE_XYZ | TYPE_LINK)) ~= 0 then return 0 end
		return c:GetOriginalLevel()
	end
	return c:GetLevel()
end

function VexInt.Prop.IsLevel(c, lv)
	return VexInt.Prop.IsMonster(c) and VexInt.Prop.GetLevel(c) == lv
end

function VexInt.Prop.IsLevelBelow(c, lv)
	local l = VexInt.Prop.GetLevel(c)
	return VexInt.Prop.IsMonster(c) and l > 0 and l <= lv
end

function VexInt.Prop.IsLevelAbove(c, lv)
	return VexInt.Prop.IsMonster(c) and VexInt.Prop.GetLevel(c) >= lv
end

-- Rank helpers (Xyz)
function VexInt.Prop.GetRank(c)
	if not c then return 0 end
	if not c:IsFaceup() then
		if (c:GetOriginalType() & TYPE_XYZ) == 0 then return 0 end
		if c.GetOriginalRank then return c:GetOriginalRank() end
		return c:GetOriginalLevel()
	end
	return c:GetRank()
end

function VexInt.Prop.IsRank(c, rk)
	return VexInt.Prop.IsMonster(c) and VexInt.Prop.GetRank(c) == rk
end

function VexInt.Prop.IsRankBelow(c, rk)
	local r = VexInt.Prop.GetRank(c)
	return VexInt.Prop.IsMonster(c) and r > 0 and r <= rk
end

function VexInt.Prop.IsRankAbove(c, rk)
	return VexInt.Prop.IsMonster(c) and VexInt.Prop.GetRank(c) >= rk
end

-- Link rating helpers
function VexInt.Prop.GetLink(c)
	if not c then return 0 end
	if not c:IsFaceup() then
		if (c:GetOriginalType() & TYPE_LINK) == 0 then return 0 end
		if c.GetOriginalLink then return c:GetOriginalLink() end
		return c:GetOriginalLevel()
	end
	return c:GetLink()
end

function VexInt.Prop.IsLink(c, lk)
	return VexInt.Prop.IsMonster(c) and VexInt.Prop.GetLink(c) == lk
end

function VexInt.Prop.IsLinkBelow(c, lk)
	local k = VexInt.Prop.GetLink(c)
	return VexInt.Prop.IsMonster(c) and k > 0 and k <= lk
end

function VexInt.Prop.IsLinkAbove(c, lk)
	return VexInt.Prop.IsMonster(c) and VexInt.Prop.GetLink(c) >= lk
end

-- Type / Race / Attribute / Name / Archetype helpers
function VexInt.Prop.IsRace(c, race)
	if not c then return false end
	if not c:IsFaceup() then
		return (c:GetOriginalRace() & race) ~= 0
	end
	return c:IsRace(race)
end

function VexInt.Prop.IsAttribute(c, attr)
	if not c then return false end
	if not c:IsFaceup() then
		return (c:GetOriginalAttribute() & attr) ~= 0
	end
	return c:IsAttribute(attr)
end

function VexInt.Prop.IsCode(c, ...)
	if not c then return false end
	if not c:IsFaceup() then
		local oc = c:GetOriginalCode()
		local oc2 = c.GetOriginalCodeRule and c:GetOriginalCodeRule() or oc
		for _, code in ipairs({...}) do
			if oc == code or oc2 == code then return true end
		end
		return false
	end
	return c:IsCode(...)
end

function VexInt.Prop.IsSetCard(c, setcode)
	if not c then return false end
	if not c:IsFaceup() then
		if c.IsOriginalSetCard then return c:IsOriginalSetCard(setcode) end
		return c:IsSetCard(setcode)
	end
	return c:IsSetCard(setcode)
end

-- Explicit monster category helpers (FitsTheLine-Rule v2 Section 2; TYPE_GEMINI verified)
function VexInt.Prop.IsNormal(c)   return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_NORMAL) end
function VexInt.Prop.IsEffect(c)   return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_EFFECT) end
function VexInt.Prop.IsTuner(c)    return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_TUNER) end
function VexInt.Prop.IsGemini(c)   return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_GEMINI) end
function VexInt.Prop.IsUnion(c)    return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_UNION) end
function VexInt.Prop.IsToon(c)     return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_TOON) end
function VexInt.Prop.IsRitual(c)   return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_RITUAL) end
function VexInt.Prop.IsPendulum(c) return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_PENDULUM) end
function VexInt.Prop.IsFlip(c)     return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_FLIP) end
function VexInt.Prop.IsSpirit(c)   return VexInt.Prop.IsMonster(c) and VexInt.Prop.IsType(c, TYPE_SPIRIT) end
function VexInt.Prop.IsVex(c)      return VexInt.IsLeader(c) end

-- ATK / DEF value & comparison helpers (? stats return < 0 -> never match numeric comparisons)
function VexInt.Prop.GetAttack(c)
	if not c or not VexInt.Prop.IsMonster(c) then return -1 end
	if not c:IsFaceup() then
		return c:GetTextAttack()
	end
	return c:GetAttack()
end

function VexInt.Prop.IsAttack(c, val)
	local a = VexInt.Prop.GetAttack(c)
	return a >= 0 and a == val
end

function VexInt.Prop.IsAttackBelow(c, val)
	local a = VexInt.Prop.GetAttack(c)
	return a >= 0 and a <= val
end

function VexInt.Prop.IsAttackAbove(c, val)
	local a = VexInt.Prop.GetAttack(c)
	return a >= 0 and a >= val
end

function VexInt.Prop.GetDefense(c)
	if not c or not VexInt.Prop.IsMonster(c) or VexInt.Prop.IsType(c, TYPE_LINK) then return -1 end
	if not c:IsFaceup() then
		return c:GetTextDefense()
	end
	return c:GetDefense()
end

function VexInt.Prop.IsDefense(c, val)
	local d = VexInt.Prop.GetDefense(c)
	return d >= 0 and d == val
end

function VexInt.Prop.IsDefenseBelow(c, val)
	local d = VexInt.Prop.GetDefense(c)
	return d >= 0 and d <= val
end

function VexInt.Prop.IsDefenseAbove(c, val)
	local d = VexInt.Prop.GetDefense(c)
	return d >= 0 and d >= val
end

--------------------------------------------------------------------------------
-- 3. PHASE GROUP NORMALIZATION & PER-MONSTER STATE / RESET / HOVER NOTES
--------------------------------------------------------------------------------
-- Matches Patch 10 v5 phase groups: Battle Start + Battle Step + Damage + Battle = ONE group.
function VexInt.NormalizePhase(ph)
	if ph == PHASE_BATTLE_START or ph == PHASE_BATTLE_STEP
		or ph == PHASE_DAMAGE or ph == PHASE_DAMAGE_CAL
		or ph == PHASE_BATTLE then
		return PHASE_BATTLE
	end
	return ph
end

local function phase_name(norm_ph)
	if norm_ph == PHASE_DRAW then return "Draw" end
	if norm_ph == 0x400 then return "Pyramid" end
	if norm_ph == PHASE_STANDBY then return "Standby" end
	if norm_ph == PHASE_MAIN1 then return "Main 1" end
	if norm_ph == PHASE_BATTLE then return "Battle" end
	if norm_ph == PHASE_MAIN2 then return "Main 2" end
	if norm_ph == PHASE_END then return "End" end
	return "Phase " .. tostring(norm_ph)
end

function VexInt.IsLeader(c)
	return c ~= nil and VexInt._profiles[c:GetOriginalCode()] ~= nil
end

-- [LEAD v14] CARDS THAT GIVE ABILITIES TO A LEADER. A card effect with code VexInt.EFFECT_GRANT on the Leader, label = number of the grant:
--   local n=VexInt.DefineGrant{act="vex_attack",uses=2,match=function(tc,leader) return true end}
--   uses are ADDED to the uses of the Leader; if the Leader does not have this ability, he gets it (then match says for which monsters).
--   VexInt.EFFECT_PHASE (value = n) = n more abilities per phase.
VexInt.EFFECT_GRANT = 900000603
VexInt.EFFECT_PHASE = 900000604
VexInt._grants = {}
function VexInt.DefineGrant(d) table.insert(VexInt._grants, d) return #VexInt._grants end
function VexInt.WithGrants(c, base)
	if not c:IsLocation(LOCATION_MZONE) or not c:IsHasEffect(VexInt.EFFECT_GRANT) then return base end
	local p = {}
	for k, v in pairs(base) do p[k] = v end
	for _, e in ipairs({ c:GetCardEffect(VexInt.EFFECT_GRANT) }) do
		local d = VexInt._grants[e:GetLabel()]
		if d then
			local r = p[d.act]
			p[d.act] = { max_uses = (r and r.max_uses or 0) + d.uses, allow_self = r and r.allow_self or false, match = r and r.match or d.match or function() return true end }
		end
	end
	return p
end
function VexInt.PhaseLimit(c)
	local n = 1
	if c:IsLocation(LOCATION_MZONE) then
		for _, e in ipairs({ c:GetCardEffect(VexInt.EFFECT_PHASE) }) do local v = e:GetValue() n = n + (type(v) == "number" and v or 1) end
	end
	return n
end

function VexInt.GetProfile(c)
	if not c then return nil end
	local base = VexInt._profiles[c:GetOriginalCode()]
	if not base then return nil end
	return VexInt.WithGrants(c, base)
end

local function clear_card_hints(st)
	if not st or not st.hints then return end
	for _, eff in ipairs(st.hints) do
		pcall(function() eff:Reset() end)
	end
	st.hints = {}
	st.hint_sig = nil
end

local function reset_card_state(c, st, reason)
	clear_card_hints(st)
	st.turn_used = {}
	st.phase_used = {}
	st.field_id = c:IsLocation(LOCATION_MZONE) and c:GetRealFieldID() or 0
	st.on_field = c:IsLocation(LOCATION_MZONE)
	st.was_faceup = st.on_field and c:IsFaceup() or false
	vdbg("Reset counters on " .. tostring(c:GetOriginalCode()) .. " (" .. reason .. ").")
end

-- Keeps per-monster state synced with field presence & face-up/face-down transitions.
-- Uses GetRealFieldID() (live-verified by Relay in v5-v10):
--   * Self-Manifest (FD-ATK -> FU-ATK) keeps its own spent cost (BUG-1).
--   * Control Steal keeps spent turn uses (R1), while phase_used is per controller.
--   * Leaving LOCATION_MZONE & returning resets counters (R2).
--   * Flipping face-up -> face-down resets counters (R4).
function VexInt.SyncCard(c)
	if not c or not VexInt.IsLeader(c) then return nil end
	local st = VexInt._state[c]
	local on_field = c:IsLocation(LOCATION_MZONE)
	local now_fid = on_field and c:GetRealFieldID() or 0
	local now_fu = on_field and c:IsFaceup() or false

	if not st then
		st = {
			on_field = on_field,
			field_id = now_fid,
			was_faceup = now_fu,
			turn_used = {},
			phase_used = {},
			hints = {},
			hint_sig = nil,
		}
		VexInt._state[c] = st
		return st
	end

	if not on_field then
		if st.on_field or st.hint_sig ~= nil then
			reset_card_state(c, st, "left field")
		end
		return st
	end

	if (not st.on_field) or (st.field_id ~= now_fid) then
		reset_card_state(c, st, "returned to field")
		return st
	end

	if st.was_faceup and not now_fu then
		reset_card_state(c, st, "flipped face-down")
		return st
	end

	if (not st.was_faceup) and now_fu then
		st.was_faceup = true
	end

	return st
end

function VexInt.GetCardUsed(leader, act_id)
	local st = VexInt.SyncCard(leader)
	if not st then return 0 end
	local turn = Duel.GetTurnCount()
	return (st.turn_used[turn] and st.turn_used[turn][act_id]) or 0
end

function VexInt.GetCardUsesLeft(leader, act_id, max_n)
	if not leader or not max_n or max_n <= 0 then return 0 end
	local left = max_n - VexInt.GetCardUsed(leader, act_id)
	return left > 0 and left or 0
end

-- Patch 12c: Key per-phase budgets on REAL phase (Duel.GetRealPhase())
function VexInt.GetMonsterPhaseUsed(p, leader)
	local st = VexInt.SyncCard(leader)
	if not st or not st.on_field then return 99 end
	local nph = VexInt.NormalizePhase(get_real_phase())
	local key = p .. ":" .. Duel.GetTurnCount() .. ":" .. nph
	return st.phase_used[key] or 0
end

function VexInt.HasMonsterPhaseBudget(p, leader)
	return VexInt.GetMonsterPhaseUsed(p, leader) < VexInt.PhaseLimit(leader)
end

function VexInt.SpendMonsterPhaseBudget(p, leader)
	local st = VexInt.SyncCard(leader)
	if not st then return end
	local nph = VexInt.NormalizePhase(get_real_phase())
	local key = p .. ":" .. Duel.GetTurnCount() .. ":" .. nph
	st.phase_used[key] = (st.phase_used[key] or 0) + 1
	vdbg("P" .. p .. " card " .. leader:GetOriginalCode() .. " used 1/1 for REAL " .. phase_name(nph) .. " Phase (Turn " .. Duel.GetTurnCount() .. ").")
end

function VexInt.SpendCardUse(leader, act_id, max_n)
	local st = VexInt.SyncCard(leader)
	if not st then return end
	local turn = Duel.GetTurnCount()
	if not st.turn_used[turn] then st.turn_used[turn] = {} end
	local used = (st.turn_used[turn][act_id] or 0) + 1
	st.turn_used[turn][act_id] = used
	vdbg("Card " .. leader:GetOriginalCode() .. " " .. act_id .. ": " .. used .. "/" .. tostring(max_n) .. " this turn.")
end

-- Refreshes compact live hover notes (EFFECT_FLAG_CLIENT_HINT) on face-up Vex monsters ONLY.
-- Includes [Vex Attack] and compact "Phase: 0/1" / "Phase: 1/1" (using REAL phase).
function VexInt.RefreshHints(c)
	local st = VexInt.SyncCard(c)
	if not st then return end
	if not st.on_field or not c:IsFaceup() then
		if st.hint_sig ~= nil then
			clear_card_hints(st)
		end
		return
	end

	local prof = VexInt.GetProfile(c)
	if not prof then return end

	local ctrl = c:GetControler()
	local nph = VexInt.NormalizePhase(get_real_phase())
	local ph_used = VexInt.GetMonsterPhaseUsed(ctrl, c) >= VexInt.PhaseLimit(c) and 1 or 0

	local desc_list = {}
	local sig_parts = { tostring(Duel.GetTurnCount()), tostring(nph), tostring(ctrl), "ph=" .. ph_used }

	local order = { "manifest", "vex_block", "chpos", "swap", "vex_attack" }
	for _, act_id in ipairs(order) do
		local rule = prof[act_id]
		if rule and rule.max_uses and rule.max_uses > 0 then
			local used = VexInt.GetCardUsed(c, act_id)
			if used > rule.max_uses then used = rule.max_uses end
			table.insert(sig_parts, act_id .. "=" .. used .. "/" .. rule.max_uses)
			local by_max = HINT_MAP[act_id] and HINT_MAP[act_id][rule.max_uses]
			if by_max and by_max[used] then
				table.insert(desc_list, by_max[used])
			end
		end
	end

	table.insert(desc_list, ph_used > 0 and HINT_PHASE_USED or HINT_PHASE_READY)

	local sig = table.concat(sig_parts, "|")
	if st.hint_sig == sig then return end

	clear_card_hints(st)
	for _, desc_id in ipairs(desc_list) do
		local eh = Effect.CreateEffect(c)
		eh:SetType(EFFECT_TYPE_SINGLE)
		eh:SetProperty(EFFECT_FLAG_CLIENT_HINT + EFFECT_FLAG_CANNOT_DISABLE + EFFECT_FLAG_UNCOPYABLE)
		eh:SetDescription(desc_id)
		eh:SetReset(RESET_EVENT + RESETS_STANDARD)
		c:RegisterEffect(eh, true)
		table.insert(st.hints, eh)
	end
	st.hint_sig = sig
end

function VexInt.SyncAllLeaders()
	for c, _ in pairs(VexInt._state) do
		VexInt.RefreshHints(c)
	end
	local g = Duel.GetFieldGroup(0, LOCATION_MZONE, LOCATION_MZONE)
	for tc in aux.Next(g) do
		if VexInt.IsLeader(tc) then
			VexInt.RefreshHints(tc)
		end
	end
end

--------------------------------------------------------------------------------
-- 4. PHRASE MATCHER (FitsTheLine-Rule v2: ZERO INVENTED RULES)
--------------------------------------------------------------------------------
function VexInt.MatchesPhrase(tc, leader, rule)
	if not tc or not rule then return false end
	if tc == leader and rule.allow_self then
		return true
	end
	if rule.match then
		return rule.match(tc, leader)
	end
	return false
end

--------------------------------------------------------------------------------
-- 5. HIGHLANDER RULE (Max 1 face-up Vex Monster per player; face-down allowed)
--------------------------------------------------------------------------------
function VexInt.RunHighlanderCheck()
	local ph = Duel.GetCurrentPhase()
	if ph == PHASE_DAMAGE and not Duel.IsDamageCalculated() then return end
	local tp_turn = Duel.GetTurnPlayer()
	local order = { tp_turn, 1 - tp_turn }
	local changed = false
	for _, p in ipairs(order) do
		if not VexInt._hl_busy[p] then
			local guard = 0
			while guard < 10 do
				guard = guard + 1
				local g = Duel.GetMatchingGroup(function(tc)
					return tc:IsFaceup() and VexInt.IsLeader(tc)
				end, p, LOCATION_MZONE, 0, nil)
				if #g < 2 then break end
				VexInt._hl_busy[p] = true
				Duel.Hint(HINT_SELECTMSG, p, S2(8))
				local send = g:Select(p, 1, 1, nil)
				if #send > 0 then
					Duel.SendtoGrave(send, REASON_RULE)
					changed = true
				end
				VexInt._hl_busy[p] = false
			end
		end
	end
	if changed then
		Duel.Readjust()
		VexInt.SyncAllLeaders()
	end
end

--------------------------------------------------------------------------------
-- 6. ABILITY TARGET FILTERS & LEGALITY CHECKS (FitsTheLine-Rule v2 + Patch 12a/b/c)
--------------------------------------------------------------------------------
local function manifest_target_ok(tc, leader, rule)
	return VexInt.Prop.IsMonster(tc) and tc:IsPosition(POS_FACEDOWN_ATTACK)
		and VexInt.MatchesPhrase(tc, leader, rule)
end

local function block_target_ok(tc, leader, rule, old_tg)
	if tc == old_tg or not VexInt.Prop.IsMonster(tc) then return false end
	if tc:IsHasEffect(EFFECT_CANNOT_BE_BATTLE_TARGET) then return false end
	return VexInt.MatchesPhrase(tc, leader, rule)
end

local function chpos_target_ok(tc, leader, rule)
	return VexInt.Prop.IsMonster(tc) and not VexInt.Prop.IsType(tc, TYPE_LINK)
		and VexInt.MatchesPhrase(tc, leader, rule)
end

local function can_swap_pair(c1, c2, leader, rule)
	if not c1 or not c2 or c1 == c2 then return false end
	if c1:GetControler() ~= c2:GetControler() then return false end
	if not VexInt.MatchesPhrase(c1, leader, rule) or not VexInt.MatchesPhrase(c2, leader, rule) then
		return false
	end
	local l1, l2 = c1:GetLocation(), c2:GetLocation()
	if l1 ~= l2 then return false end
	if l1 ~= LOCATION_MZONE then return false end
	local s1, s2 = c1:GetSequence(), c2:GetSequence()
	if s1 == 5 or s1 == 6 or s2 == 5 or s2 == 6 then return false end
	if (s2 >= 7 and VexInt.Prop.IsType(c1, TYPE_EXTRA))
		or (s1 >= 7 and VexInt.Prop.IsType(c2, TYPE_EXTRA)) then
		return false
	end
	return true
end

-- Copy player's own monster zones to a Lua table (no nested aux.Next!; v12: monsters only)
local function has_valid_swap(tp, leader, rule)
	local t = {}
	for c in aux.Next(Duel.GetFieldGroup(tp, LOCATION_MZONE, 0)) do table.insert(t, c) end
	for i = 1, #t do
		for j = 1, #t do
			if can_swap_pair(t[i], t[j], leader, rule) then return true end
		end
	end
	return false
end

-- Patch 12b/12c Vex Attack filters:
--   * Attacker must match the Leader's phrase, be face-up ATK (or DEF with EFFECT_DEFENSE_ATTACK),
--     and not be blocked by EFFECT_CANNOT_ATTACK / EFFECT_CANNOT_ATTACK_ANNOUNCE.
--   * Target MUST be an opponent's monster (NO direct Vex Attack, Bilel 2026-12-13) and attackable.
local function vex_attack_attacker_ok(tc, leader, rule)
	if not tc or not tc:IsLocation(LOCATION_MZONE) then return false end
	if not VexInt.Prop.IsMonster(tc) then return false end
	local pos_ok = tc:IsPosition(POS_FACEUP_ATTACK)
		or (tc:IsPosition(POS_FACEUP_DEFENSE) and tc:IsHasEffect(EFFECT_DEFENSE_ATTACK))
	if not pos_ok then return false end
	if tc:IsHasEffect(EFFECT_CANNOT_ATTACK) or tc:IsHasEffect(EFFECT_CANNOT_ATTACK_ANNOUNCE) then
		return false
	end
	return VexInt.MatchesPhrase(tc, leader, rule)
end

local function vex_attack_target_ok(tc)
	if not tc or not tc:IsLocation(LOCATION_MZONE) then return false end
	if tc:IsHasEffect(EFFECT_CANNOT_BE_BATTLE_TARGET) then return false end
	if EFFECT_IGNORE_BATTLE_TARGET and tc:IsHasEffect(EFFECT_IGNORE_BATTLE_TARGET) then return false end
	return true
end

--------------------------------------------------------------------------------
-- 7. VEX ATTACK LEGALITY & DIRECT IN-WINDOW EXECUTION (PATCH 12b + 12c)
--------------------------------------------------------------------------------
function VexInt.CanVexAttack(tp, leader, in_vex_attack, is_vex_step)
	if not VexInt.VEX_ATTACK_ENABLED then return false end
	if type(Duel.VexAttack) ~= "function" then return false end
	if in_vex_attack or is_vex_step then return false end
	-- v13 (Patch 13): do NOT check Duel.GetAttacker() ~= nil; engine keeps last attacker
	-- until Battle Phase ends, and core already blocks Vex Attack during an active attack (E5).
	local cur_ph = Duel.GetCurrentPhase()
	if cur_ph == PHASE_DAMAGE or cur_ph == PHASE_DAMAGE_CAL then return false end
	-- Patch 12c: Opponent's REAL turn ONLY!
	if tp == get_real_turn_player() then return false end
	if not leader or not leader:IsFaceup() then return false end
	if not VexInt.HasMonsterPhaseBudget(tp, leader) then return false end
	local prof = VexInt.GetProfile(leader)
	if not prof or not prof.vex_attack then return false end
	if VexInt.GetCardUsesLeft(leader, "vex_attack", prof.vex_attack.max_uses) <= 0 then return false end
	-- NO direct Vex Attack (Bilel 2026-12-13): opponent must control at least 1 legal target monster
	if not Duel.IsExistingMatchingCard(vex_attack_target_ok, tp, 0, LOCATION_MZONE, 1, nil) then
		return false
	end
	return Duel.IsExistingMatchingCard(vex_attack_attacker_ok, tp, LOCATION_MZONE, 0, 1, nil, leader, prof.vex_attack)
end

-- MUST be called directly inside EVENT_VEX_WINDOW handler (Patch 12b contract).
-- Returns true ONLY when Duel.VexAttack(attacker, target) succeeds; spends budget only on true.
function VexInt.ExecuteVexAttackDirect(tp, leader)
	if not leader or not leader:IsLocation(LOCATION_MZONE) then return false end
	if not VexInt.HasMonsterPhaseBudget(tp, leader) then return false end
	local prof = VexInt.GetProfile(leader)
	if not prof or not prof.vex_attack then return false end
	local rule = prof.vex_attack

	local attacker = pick_one(tp, Duel.GetMatchingGroup(vex_attack_attacker_ok, tp, LOCATION_MZONE, 0, nil, leader, rule), S1(14))
	if not attacker then return false end

	local target = pick_one(tp, Duel.GetMatchingGroup(vex_attack_target_ok, tp, 0, LOCATION_MZONE, nil), S3(10))
	if not target then return false end

	local ok = Duel.VexAttack(attacker, target)
	vdbg("Duel.VexAttack(P" .. tp .. ", atk=" .. attacker:GetOriginalCode()
		.. ", tg=" .. target:GetOriginalCode() .. ") -> " .. tostring(ok))
	if not ok then
		return false
	end

	VexInt.SpendMonsterPhaseBudget(tp, leader)
	VexInt.SpendCardUse(leader, "vex_attack", rule.max_uses)
	VexInt._phase_fresh = false
	VexInt._last_action = "vex"
	VexInt._last_action_turn = Duel.GetTurnCount()
	VexInt._last_action_nph = VexInt.NormalizePhase(get_real_phase())
	VexInt.SyncAllLeaders()
	return true
end

--------------------------------------------------------------------------------
-- 8. VEX BLOCK LEGALITY & DIRECT IN-WINDOW EXECUTION (PATCH 12a)
--------------------------------------------------------------------------------
local function can_leader_vex_block(leader, tp, block_used)
	if block_used then return false end
	if not leader or not leader:IsFaceup() then return false end
	if not VexInt.HasMonsterPhaseBudget(tp, leader) then return false end
	local prof = VexInt.GetProfile(leader)
	if not prof or not prof.vex_block then return false end
	if VexInt.GetCardUsesLeft(leader, "vex_block", prof.vex_block.max_uses) <= 0 then return false end
	local at = Duel.GetAttacker()
	if not at or at:IsControler(tp) then return false end
	local tg = Duel.GetAttackTarget()
	return Duel.IsExistingMatchingCard(block_target_ok, tp, LOCATION_MZONE, 0, 1, tg, leader, prof.vex_block, tg)
end

-- Executes Vex Block directly inside the Vex Step window (r & 2 ~= 0) so
-- Duel.ChangeAttackTarget redirects with no Replay and sets engine bit3 (r & 8) for this attack.
local function execute_vex_block_direct(tp, leader, block_used)
	if not leader or not leader:IsLocation(LOCATION_MZONE) then return false end
	if block_used then return false end
	if not VexInt.HasMonsterPhaseBudget(tp, leader) then return false end
	local prof = VexInt.GetProfile(leader)
	local rule = prof and prof.vex_block
	local at = Duel.GetAttacker()
	local tg = Duel.GetAttackTarget()
	if not rule or not at or at:IsControler(tp) or not at:IsRelateToBattle() then return false end

	local blk = pick_one(tp, Duel.GetMatchingGroup(block_target_ok, tp, LOCATION_MZONE, 0, tg, leader, rule, tg), S1(10))
	if not blk then return false end

	VexInt.SpendMonsterPhaseBudget(tp, leader)
	VexInt.SpendCardUse(leader, "vex_block", rule.max_uses)
	VexInt._phase_fresh = false
	VexInt._last_action = "vex"
	VexInt._last_action_turn = Duel.GetTurnCount()
	VexInt._last_action_nph = VexInt.NormalizePhase(get_real_phase())
	Duel.HintSelection(Group.FromCards(blk), true)
	Duel.ChangeAttackTarget(blk)
	VexInt.SyncAllLeaders()
	vdbg("P" .. tp .. " Vex Block redirected attack to " .. blk:GetOriginalCode() .. ".")
	return true
end

--------------------------------------------------------------------------------
-- 9. COLLECT LEGAL ABILITIES FOR A VEX MONSTER
--------------------------------------------------------------------------------
local function get_available_actions(leader, tp, is_vex_step, in_vex_attack, block_used)
	if not VexInt.HasMonsterPhaseBudget(tp, leader) then return {} end
	local prof = VexInt.GetProfile(leader)
	if not prof then return {} end
	local acts = {}

	-- Face-down ATK Vex Monster: can self-manifest ONLY if it satisfies FitsTheLine-Rule v2
	if leader:IsPosition(POS_FACEDOWN_ATTACK) then
		local mr = prof.manifest
		if mr and VexInt.MatchesPhrase(leader, leader, mr)
			and VexInt.GetCardUsesLeft(leader, "manifest", mr.max_uses) > 0 then
			table.insert(acts, { id = "manifest_self", str = S2(5), rule = mr })
		end
		return acts
	end

	if not leader:IsFaceup() then return {} end

	-- Vex Step (r & 2 ~= 0): put Vex Block FIRST for defender if legal & not yet used this attack (r & 8 == 0)
	if is_vex_step and can_leader_vex_block(leader, tp, block_used) then
		table.insert(acts, { id = "vex_block", str = S2(1), rule = prof.vex_block })
	end

	if prof.manifest and VexInt.GetCardUsesLeft(leader, "manifest", prof.manifest.max_uses) > 0 then
		if Duel.IsExistingMatchingCard(manifest_target_ok, tp, LOCATION_MZONE, 0, 1, nil, leader, prof.manifest) then
			table.insert(acts, { id = "manifest", str = S2(0), rule = prof.manifest })
		end
	end

	if prof.chpos and VexInt.GetCardUsesLeft(leader, "chpos", prof.chpos.max_uses) > 0 then
		if Duel.IsExistingMatchingCard(chpos_target_ok, tp, LOCATION_MZONE, 0, 1, nil, leader, prof.chpos) then
			table.insert(acts, { id = "chpos", str = S2(2), rule = prof.chpos })
		end
	end

	if prof.swap and VexInt.GetCardUsesLeft(leader, "swap", prof.swap.max_uses) > 0 then
		if has_valid_swap(tp, leader, prof.swap) then
			table.insert(acts, { id = "swap", str = S2(3), rule = prof.swap })
		end
	end

	if VexInt.CanVexAttack(tp, leader, in_vex_attack, is_vex_step) then
		table.insert(acts, { id = "vex_attack", str = S3(11), rule = prof.vex_attack })
	end

	return acts
end

--------------------------------------------------------------------------------
-- 10. DEFERRED ACTION EXECUTOR (Manifest / Change Pos / Pos Swap - P24 SAFE)
--------------------------------------------------------------------------------
local function execute_deferred_action(tp, leader, act_id)
	if not leader or not leader:IsLocation(LOCATION_MZONE) then return false end
	if not VexInt.HasMonsterPhaseBudget(tp, leader) then return false end
	local prof = VexInt.GetProfile(leader)
	if not prof then return false end

	local did = false

	if act_id == "manifest_self" then
		local rule = prof.manifest
		if not rule or not leader:IsPosition(POS_FACEDOWN_ATTACK)
			or not VexInt.MatchesPhrase(leader, leader, rule) then
			return false
		end
		VexInt.SpendMonsterPhaseBudget(tp, leader)
		VexInt.SpendCardUse(leader, "manifest", rule.max_uses)
		VexInt._bypass_nopos = true
		Duel.ChangePosition(leader, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, true)
		VexInt._bypass_nopos = false
		VexInt.SyncAllLeaders()
		VexInt.RunHighlanderCheck()
		did = true

	elseif act_id == "manifest" then
		local rule = prof.manifest
		if not rule then return false end
		local tc = pick_one(tp, Duel.GetMatchingGroup(manifest_target_ok, tp, LOCATION_MZONE, 0, nil, leader, rule), S1(9))
		if not tc then return false end
		local g = Group.FromCards(tc)
		VexInt.SpendMonsterPhaseBudget(tp, leader)
		VexInt.SpendCardUse(leader, "manifest", rule.max_uses)
		Duel.HintSelection(g, true)
		VexInt._bypass_nopos = true
		Duel.ChangePosition(tc, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, true)
		VexInt._bypass_nopos = false
		VexInt.SyncAllLeaders()
		VexInt.RunHighlanderCheck()
		did = true

	elseif act_id == "chpos" then
		local rule = prof.chpos
		if not rule then return false end
		local tc = pick_one(tp, Duel.GetMatchingGroup(chpos_target_ok, tp, LOCATION_MZONE, 0, nil, leader, rule), S1(11))
		if not tc then return false end
		local g = Group.FromCards(tc)
		VexInt.SpendMonsterPhaseBudget(tp, leader)
		VexInt.SpendCardUse(leader, "chpos", rule.max_uses)
		Duel.HintSelection(g, true)
		VexInt._bypass_nopos = true
		Duel.ChangePosition(tc, POS_FACEUP_DEFENSE, POS_FACEDOWN_DEFENSE, POS_FACEUP_ATTACK, POS_FACEDOWN_ATTACK, true)
		VexInt._bypass_nopos = false
		VexInt.SyncAllLeaders()
		did = true

	elseif act_id == "swap" then
		local rule = prof.swap
		if not rule then return false end
		local all = Duel.GetFieldGroup(tp, LOCATION_MZONE, 0)
		local all_tbl = {}
		for c in aux.Next(all) do table.insert(all_tbl, c) end
		local valid1 = all:Filter(function(c1)
			for _, c2 in ipairs(all_tbl) do
				if can_swap_pair(c1, c2, leader, rule) then return true end
			end
			return false
		end, nil)
		if #valid1 < 2 then return false end
		local c1
		if #valid1 == 2 then c1 = valid1:GetFirst() else c1 = pick_one(tp, valid1, S1(12)) end
		if not c1 then return false end
		local valid2 = all:Filter(function(c2) return can_swap_pair(c1, c2, leader, rule) end, nil)
		if #valid2 == 0 then return false end
		local c2 = pick_one(tp, valid2, S1(13))
		if not c2 then return false end
		VexInt.SpendMonsterPhaseBudget(tp, leader)
		VexInt.SpendCardUse(leader, "swap", rule.max_uses)
		Duel.SwapSequence(c1, c2)
		VexInt.SyncAllLeaders()
		did = true
	end

	if did then
		VexInt._phase_fresh = false
		VexInt._last_action = "vex"
		VexInt._last_action_turn = Duel.GetTurnCount()
		VexInt._last_action_nph = VexInt.NormalizePhase(get_real_phase())
	end
	return did
end

--------------------------------------------------------------------------------
-- 11. VEX MONSTER REGISTRATION (R6: NO OWN-TURN ACTIVATE BUTTON / NO CHAIN LINK)
--------------------------------------------------------------------------------
function VexInt.RegisterLeader(c, profile)
	if not c then return end
	local code = c:GetOriginalCode()
	VexInt._profiles[code] = profile
	VexInt.InitGlobalRules()
end

--------------------------------------------------------------------------------
-- 12. [LEAD v9] titles, menu and mutes: see bilelyugi_vex_window.lua
--------------------------------------------------------------------------------

--------------------------------------------------------------------------------
-- 13. GLOBAL RULES INITIALIZATION
--------------------------------------------------------------------------------
local function note_game_action(tag)
	VexInt._phase_fresh = false
	if tag then
		VexInt._last_action = tag
		VexInt._last_action_turn = Duel.GetTurnCount()
		VexInt._last_action_nph = VexInt.NormalizePhase(get_real_phase())
	end
end

function VexInt.InitGlobalRules()
	if VexInt._global_init then return end
	VexInt._global_init = true

	-- Rule 1: Highlander Rule + Live State/Hover Sync (EVENT_ADJUST)
	local e_hl = Effect.GlobalEffect()
	e_hl:SetType(EFFECT_TYPE_FIELD + EFFECT_TYPE_CONTINUOUS)
	e_hl:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
	e_hl:SetCode(EVENT_ADJUST)
	e_hl:SetOperation(function()
		VexInt.SyncAllLeaders()
		VexInt.RunHighlanderCheck()
	end)
	Duel.RegisterEffect(e_hl, 0)

	-- Rule 1b: Phase-start trackers (reset blue-bar last_action, set Start-of-Phase flag for Standby/Main1/Main2/End, refresh hints)
	local phase_starts = {
		{ PHASE_DRAW, false },
		{ PHASE_STANDBY, true },
		{ PHASE_MAIN1, true },
		{ PHASE_BATTLE_START, false },
		{ PHASE_MAIN2, true },
		{ PHASE_END, true },
		{ 0x400, false },
		{ 0x800, false },
	}
	for _, pair in ipairs(phase_starts) do
		local ph_code, has_start_window = pair[1], pair[2]
		if ph_code then
			local ep_eff = Effect.GlobalEffect()
			ep_eff:SetType(EFFECT_TYPE_FIELD + EFFECT_TYPE_CONTINUOUS)
			ep_eff:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
			ep_eff:SetCode(EVENT_PHASE_START + ph_code)
			ep_eff:SetOperation(function()
				VexInt._last_action = nil
				VexInt._phase_fresh = has_start_window
				VexInt.SyncAllLeaders()
			end)
			Duel.RegisterEffect(ep_eff, 0)
		end
	end

	-- Rule 1c: Track blue-bar action labels (Patch 13 engine tracks 1 Vex Block/attack via r & 8)
	local e_atk = Effect.GlobalEffect()
	e_atk:SetType(EFFECT_TYPE_FIELD + EFFECT_TYPE_CONTINUOUS)
	e_atk:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
	e_atk:SetCode(EVENT_ATTACK_ANNOUNCE)
	e_atk:SetOperation(function()
		note_game_action("attack")
		VexInt.SyncAllLeaders()
	end)
	Duel.RegisterEffect(e_atk, 0)

	local action_events = {
		{ EVENT_SUMMON_SUCCESS,      "summon" },
		{ EVENT_SPSUMMON_SUCCESS,    "spsummon" },
		{ EVENT_FLIP_SUMMON_SUCCESS, "flipsummon" },
		{ EVENT_MSET,                "mset" },
		{ EVENT_SSET,                "sset" },
		{ EVENT_CHAIN_END,           "chain" },
		{ EVENT_DAMAGE_STEP_END,     "dmg_end" },
		{ EVENT_CHANGE_POS,          "chpos" },
		{ EVENT_LEAVE_FIELD,         nil },
		{ EVENT_CONTROL_CHANGED,     nil },
		{ EVENT_TO_GRAVE,            nil },
		{ EVENT_REMOVE,              nil },
		{ EVENT_TO_HAND,             nil },
		{ EVENT_TO_DECK,             nil },
		{ EVENT_CHAINING,            nil },
		{ EVENT_CHAIN_SOLVED,        nil },
		{ EVENT_DRAW,                nil },
		{ EVENT_DISCARD,             nil },
	}
	for _, pair in ipairs(action_events) do
		local evcode, tag = pair[1], pair[2]
		if evcode then
			local ea = Effect.GlobalEffect()
			ea:SetType(EFFECT_TYPE_FIELD + EFFECT_TYPE_CONTINUOUS)
			ea:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
			ea:SetCode(evcode)
			ea:SetOperation(function()
				if not VexInt._busy then
					note_game_action(tag)
				end
				VexInt.SyncAllLeaders()
			end)
			Duel.RegisterEffect(ea, 0)
		end
	end

	-- Rule 2: Face-down ATK vexed monsters cannot be Flip Summoned or manually switched
	local e_noflip = Effect.GlobalEffect()
	e_noflip:SetType(EFFECT_TYPE_FIELD)
	e_noflip:SetCode(EFFECT_CANNOT_FLIP_SUMMON)
	e_noflip:SetProperty(EFFECT_FLAG_PLAYER_TARGET + EFFECT_FLAG_SET_AVAILABLE)
	e_noflip:SetTargetRange(1, 1)
	e_noflip:SetTarget(function(e, c) return c:IsPosition(POS_FACEDOWN_ATTACK) end)
	Duel.RegisterEffect(e_noflip, 0)

	local e_nopos = Effect.GlobalEffect()
	e_nopos:SetType(EFFECT_TYPE_FIELD)
	e_nopos:SetCode(EFFECT_CANNOT_CHANGE_POSITION)
	e_nopos:SetProperty(EFFECT_FLAG_SET_AVAILABLE)
	e_nopos:SetTargetRange(LOCATION_MZONE, LOCATION_MZONE)
	e_nopos:SetTarget(function(e, c)
		return not VexInt._bypass_nopos and c:IsPosition(POS_FACEDOWN_ATTACK)
	end)
	Duel.RegisterEffect(e_nopos, 0)

	-- Rule 3: Universal Flip Rule for Battle (2.12)
	-- FD-ATK vexed monster attacked/blocking flips to FU-ATK (never triggers Flip effects).
	-- FD-DEF monster keeps normal Yu-Gi-Oh Flip behavior (triggers Flip effects).
	local e_bf = Effect.GlobalEffect()
	e_bf:SetType(EFFECT_TYPE_FIELD + EFFECT_TYPE_CONTINUOUS)
	e_bf:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
	e_bf:SetCode(EVENT_BATTLE_START)
	e_bf:SetOperation(function()
		local d = Duel.GetAttackTarget()
		if d and d:IsPosition(POS_FACEDOWN_ATTACK) then
			VexInt._bypass_nopos = true
			Duel.ChangePosition(d, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, POS_FACEUP_ATTACK, true)
			VexInt._bypass_nopos = false
			VexInt.SyncAllLeaders()
		end
	end)
	Duel.RegisterEffect(e_bf, 0)

	-- Rule 4 [LEAD v9]: the window and its menu are in bilelyugi_vex_window.lua; here we only list the usable abilities of player p
	VexWin.Init()
	VexWin.abilities = function(p, flags)
		if VexInt._busy then return {} end
		VexInt.SyncAllLeaders()
		local step, inatk, blk = (flags & 2) ~= 0, (flags & 4) ~= 0, (flags & 8) ~= 0
		local leaders, list = {}, {}
		for tc in aux.Next(Duel.GetFieldGroup(p, LOCATION_MZONE, 0)) do
			if VexInt.IsLeader(tc) and VexInt.HasMonsterPhaseBudget(p, tc) then table.insert(leaders, tc) end
		end
		for _, tc in ipairs(leaders) do
			local prof = VexInt.GetProfile(tc)
			for _, a in ipairs(get_available_actions(tc, p, step, inatk, blk)) do
				table.insert(list, {
					str = prof.flat_strs and prof.flat_strs[a.id] or a.str,
					run = function(e)
						if a.id == "vex_block" then
							local ok = execute_vex_block_direct(p, tc, blk)
							if ok then VexWin.Note("block", p, true) VexWin.Banner(1-p,"ban_block") end
							return ok
						elseif a.id == "vex_attack" then
							local ok = VexInt.ExecuteVexAttackDirect(p, tc)
							if ok then VexWin.Note("vattack", p) VexWin.Banner(1-p,"ban_vattack") end
							return ok
						end
						VexInt._pending_job = { tp = p, leader = tc, action = a.id, instep = step }
						Duel.RaiseEvent(tc, VexInt.EV_EXEC_JOB, e, 0, p, p, 0)
						return true
					end
				})
			end
		end
		return list
	end

	-- Rule 5: Separate Deferred Job Executor (Manifest / Change Pos / Pos Swap - P24 re-entrancy SAFE!)
	local e_exec = Effect.GlobalEffect()
	e_exec:SetType(EFFECT_TYPE_FIELD + EFFECT_TYPE_CONTINUOUS)
	e_exec:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
	e_exec:SetCode(VexInt.EV_EXEC_JOB)
	e_exec:SetOperation(function()
		local job = VexInt._pending_job
		if not job then return end
		VexInt._pending_job = nil
		VexInt._busy = true
		VexWin.ability_running = true
		VexWin.Banner(1-job.tp, "ban_" .. (job.action == "manifest_self" and "manifest" or job.action))
		local did = execute_deferred_action(job.tp, job.leader, job.action)
		VexWin.ability_running = false
		VexInt._busy = false
		if did then -- [LEAD v9] "what happened last" for the Vex windows and the card windows
			local kind = job.action == "manifest_self" and "manifest" or job.action
			VexWin.Note(kind, job.tp, job.instep)
			VexWin.CardText(kind, job.tp)
		end
		VexInt.SyncAllLeaders()
	end)
	Duel.RegisterEffect(e_exec, 0)
end
