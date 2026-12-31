--bilelyugi_global.lua - Bilel&&Yugi - THE START OF THE ASSEMBLED GAME (CLAUDE-LEAD, 2026-12-26)
--The engine loads this file at the start of EVERY duel (patch 02). It switches on the rules of Bilel&&Yugi, one file per feature.
--SWITCHES: bilelyugi_settings.lua (the only file to edit to turn a rule ON or OFF).
--PUZZLES: the official puzzles must stay as they were made, so the rules are OFF in a puzzle, except when the puzzle itself says
--         BILELYUGI_RULES=true (all) or BILELYUGI_RULES={pyramid=true} (some) before Debug.ReloadFieldEnd().
BY={pyramid=true,vexset=true,summa=true,side=true}
pcall(Duel.LoadScript,"bilelyugi_settings.lua")
local want=_G.BILELYUGI_RULES
local puzzle=Duel.GetFieldGroupCount(0,0xff&~(LOCATION_DECK|LOCATION_EXTRA),0xff&~(LOCATION_DECK|LOCATION_EXTRA))>0   --a normal duel starts with cards only in the decks
local function on(rule)
	if want==true then return true end
	if type(want)=="table" then return want[rule] and true or false end
	return not puzzle and BY[rule]==true
end
local function load(name)
	local ok,err=pcall(Duel.LoadScript,name)
	if not ok then Debug.Message("Bilel&&Yugi: "..name.." failed: "..tostring(err)) end   --one broken file never stops the others
end
if on("summa") then load("proc_summa.lua") end
if on("vexset") then load("bilelyugi_vex.lua") end
if on("pyramid") then load("bilelyugi_pyramid.lua") end
if on("side") then load("bilelyugi_side.lua") if Side then Side.Register() end end   --v14: Side Deck in the duel + Reload Phase
