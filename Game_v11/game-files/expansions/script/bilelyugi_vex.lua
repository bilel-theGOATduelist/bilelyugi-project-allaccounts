--bilelyugi_vex.lua - Bilel&&Yugi: the Vex-set for BOTH players in every duel (CLAUDE-LEAD). Loaded by bilelyugi_global.lua.
--In a puzzle: BILELYUGI_RULES={vexset="me"} = only the player (the puzzle opponent answers nothing by himself).
Duel.LoadScript("bilelyugi_vex_window.lua")
VexWin.EnableVexSet(0)
local r=_G.BILELYUGI_RULES
if not (type(r)=="table" and r.vexset=="me") then VexWin.EnableVexSet(1) end
