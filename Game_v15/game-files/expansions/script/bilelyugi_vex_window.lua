--bilelyugi_vex_window.lua - Bilel&&Yugi - CLAUDE-LEAD, chat "chat 5_Lead", 2026-12-26 (assembled game: the Vex-set goes to the 10 Vex zones)
--THE ONLY MENU of the Vex moments: abilities (offered by bilelyugi_vex_interactions.lua) AND the Vex-set (this file).
--ENGINE CONTRACT: EVENT_VEX_WINDOW (0x45a4e902), ONE call for the player ep = ONE answer. r: 1 last call, 2 Vex step, 4 inside a Vex Attack, 8 Block used.
--  answer "something was done" = an event was raised; Pass = nothing raised. The mutes ("no more...") live HERE, one per kind, the engine mute is not used.
--VEX-SET RULES (Bilel): only the NON-turn player; 5 cards per opponent's turn, every card shown counts; the opponent picks blind; the owner sees the
--  picks first and accepts or refuses the whole batch; picks without any zone are shown to the opponent; the deck is never shuffled; never in the Vex step;
--  no new Vex-set until something else happened; the opponent can react after a Vex-set (the engine opens a card window, then asks him first).
--To use the Vex-set in a duel: Duel.LoadScript("bilelyugi_vex_window.lua") then VexWin.EnableVexSet(player).
if _G.VexWin then return end
VexWin={}
VexWin.STR={eng_battle=aux.Stringid(900000070,0),eng_stop=aux.Stringid(900000070,1),eng_vattack=aux.Stringid(900000070,2),start_standby_y=aux.Stringid(900000070,3),start_standby_o=aux.Stringid(900000070,4),start_main1_y=aux.Stringid(900000070,5),start_main1_o=aux.Stringid(900000070,6),start_battle_y=aux.Stringid(900000070,7),start_battle_o=aux.Stringid(900000070,8),start_main2_y=aux.Stringid(900000070,9),start_main2_o=aux.Stringid(900000070,10),start_end_y=aux.Stringid(900000070,11),start_end_o=aux.Stringid(900000070,12),ev_draw_y=aux.Stringid(900000070,13),lc_draw_y=aux.Stringid(900000070,14),ev_draw_o=aux.Stringid(900000070,15),lc_draw_o=aux.Stringid(900000071,0),ev_summon_y=aux.Stringid(900000071,1),lc_summon_y=aux.Stringid(900000071,2),ev_summon_o=aux.Stringid(900000071,3),lc_summon_o=aux.Stringid(900000071,4),ev_spsummon_y=aux.Stringid(900000071,5),lc_spsummon_y=aux.Stringid(900000071,6),ev_spsummon_o=aux.Stringid(900000071,7),lc_spsummon_o=aux.Stringid(900000071,8),ev_flipsummon_y=aux.Stringid(900000071,9),lc_flipsummon_y=aux.Stringid(900000071,10),ev_flipsummon_o=aux.Stringid(900000071,11),lc_flipsummon_o=aux.Stringid(900000071,12),ev_mset_y=aux.Stringid(900000071,13),lc_mset_y=aux.Stringid(900000071,14),ev_mset_o=aux.Stringid(900000071,15),lc_mset_o=aux.Stringid(900000072,0),ev_sset_y=aux.Stringid(900000072,1),lc_sset_y=aux.Stringid(900000072,2),ev_sset_o=aux.Stringid(900000072,3),lc_sset_o=aux.Stringid(900000072,4),ev_manifest_y=aux.Stringid(900000072,5),lc_manifest_y=aux.Stringid(900000072,6),ev_manifest_o=aux.Stringid(900000072,7),lc_manifest_o=aux.Stringid(900000072,8),ev_chpos_y=aux.Stringid(900000072,9),lc_chpos_y=aux.Stringid(900000072,10),ev_chpos_o=aux.Stringid(900000072,11),lc_chpos_o=aux.Stringid(900000072,12),ev_swap_y=aux.Stringid(900000072,13),lc_swap_y=aux.Stringid(900000072,14),ev_swap_o=aux.Stringid(900000072,15),lc_swap_o=aux.Stringid(900000073,0),ev_vattack_y=aux.Stringid(900000073,1),lc_vattack_y=aux.Stringid(900000073,2),ev_vattack_o=aux.Stringid(900000073,3),lc_vattack_o=aux.Stringid(900000073,4),ev_vexset_y=aux.Stringid(900000073,5),lc_vexset_y=aux.Stringid(900000073,6),ev_vexset_o=aux.Stringid(900000073,7),lc_vexset_o=aux.Stringid(900000073,8),ev_poschange_y=aux.Stringid(900000073,9),lc_poschange_y=aux.Stringid(900000073,10),ev_poschange_o=aux.Stringid(900000073,11),lc_poschange_o=aux.Stringid(900000073,12),ev_pyramid_y=aux.Stringid(900000073,13),lc_pyramid_y=aux.Stringid(900000073,14),ev_pyramid_o=aux.Stringid(900000073,15),lc_pyramid_o=aux.Stringid(900000074,0),ev_chain_y=aux.Stringid(900000074,1),lc_chain_y=aux.Stringid(900000074,2),ev_chain_o=aux.Stringid(900000074,3),lc_chain_o=aux.Stringid(900000074,4),ev_battle_y=aux.Stringid(900000074,5),lc_battle_y=aux.Stringid(900000074,6),ev_stop_y=aux.Stringid(900000074,7),lc_stop_y=aux.Stringid(900000074,8),ev_other_y=aux.Stringid(900000074,9),lc_other_y=aux.Stringid(900000074,10),ending_draw_y=aux.Stringid(900000074,11),ending_draw_o=aux.Stringid(900000074,12),ending_standby_y=aux.Stringid(900000074,13),ending_standby_o=aux.Stringid(900000074,14),ending_pyramid_y=aux.Stringid(900000074,15),ending_pyramid_o=aux.Stringid(900000075,0),ending_main1_y=aux.Stringid(900000075,1),ending_main1_o=aux.Stringid(900000075,2),ending_main2_y=aux.Stringid(900000075,3),ending_main2_o=aux.Stringid(900000075,4),ending_end_y=aux.Stringid(900000075,5),ending_end_o=aux.Stringid(900000075,6),ending_bstep_y=aux.Stringid(900000075,7),ending_bstep_o=aux.Stringid(900000075,8),ending_bend_y=aux.Stringid(900000075,9),step_attack_y=aux.Stringid(900000075,10),step_vattack_y=aux.Stringid(900000075,11),step_block_y=aux.Stringid(900000075,12),step_manifest_y=aux.Stringid(900000075,13),step_chpos_y=aux.Stringid(900000075,14),step_swap_y=aux.Stringid(900000075,15),step_attack_o=aux.Stringid(900000076,0),step_vattack_o=aux.Stringid(900000076,1),step_block_o=aux.Stringid(900000076,2),step_manifest_o=aux.Stringid(900000076,3),step_chpos_o=aux.Stringid(900000076,4),step_swap_o=aux.Stringid(900000076,5),card_manifest_y=aux.Stringid(900000076,6),card_manifest_o=aux.Stringid(900000076,7),card_chpos_y=aux.Stringid(900000076,8),card_chpos_o=aux.Stringid(900000076,9),card_swap_y=aux.Stringid(900000076,10),card_swap_o=aux.Stringid(900000076,11),card_vexset_y=aux.Stringid(900000076,12),card_vexset_o=aux.Stringid(900000076,13),b_vexset1=aux.Stringid(900000076,14),b_vexset2=aux.Stringid(900000076,15),b_vexset3=aux.Stringid(900000077,0),b_vexset4=aux.Stringid(900000077,1),b_vexset5=aux.Stringid(900000077,2),b_n1=aux.Stringid(900000077,3),b_n2=aux.Stringid(900000077,4),b_n3=aux.Stringid(900000077,5),b_n4=aux.Stringid(900000077,6),b_n5=aux.Stringid(900000077,7),ab_manifest_1=aux.Stringid(900000077,8),ab_manifest_2=aux.Stringid(900000077,9),ab_manifest_3=aux.Stringid(900000077,10),ab_manifest_4=aux.Stringid(900000077,11),ab_manifest_5=aux.Stringid(900000077,12),ab_vex_block_1=aux.Stringid(900000077,13),ab_vex_block_2=aux.Stringid(900000077,14),ab_vex_block_3=aux.Stringid(900000077,15),ab_vex_block_4=aux.Stringid(900000078,0),ab_vex_block_5=aux.Stringid(900000078,1),ab_chpos_1=aux.Stringid(900000078,2),ab_chpos_2=aux.Stringid(900000078,3),ab_chpos_3=aux.Stringid(900000078,4),ab_chpos_4=aux.Stringid(900000078,5),ab_chpos_5=aux.Stringid(900000078,6),ab_swap_1=aux.Stringid(900000078,7),ab_swap_2=aux.Stringid(900000078,8),ab_swap_3=aux.Stringid(900000078,9),ab_swap_4=aux.Stringid(900000078,10),ab_swap_5=aux.Stringid(900000078,11),ab_vex_attack_1=aux.Stringid(900000078,12),ab_vex_attack_2=aux.Stringid(900000078,13),ab_vex_attack_3=aux.Stringid(900000078,14),ab_vex_attack_4=aux.Stringid(900000078,15),ab_vex_attack_5=aux.Stringid(900000079,0),self_alpha=aux.Stringid(900000079,1),self_beta=aux.Stringid(900000079,2),self_gamma=aux.Stringid(900000079,3),self_delta=aux.Stringid(900000079,4),self_epsilon=aux.Stringid(900000079,5),self_kappa=aux.Stringid(900000079,6),self_lambda=aux.Stringid(900000079,7),b_abil=aux.Stringid(900000079,8),b_pass=aux.Stringid(900000079,9),b_pass_step=aux.Stringid(900000079,10),b_stop=aux.Stringid(900000079,11),b_back=aux.Stringid(900000079,12),b_ab_phase=aux.Stringid(900000079,13),b_ab_turn=aux.Stringid(900000079,14),b_vs_phase=aux.Stringid(900000079,15),b_vs_turn=aux.Stringid(900000080,0),b_accept=aux.Stringid(900000080,1),b_refuse=aux.Stringid(900000080,2),b_nozone=aux.Stringid(900000080,3),c_nozone=aux.Stringid(900000080,4),c_abil=aux.Stringid(900000080,5),c_stop=aux.Stringid(900000080,6),c_howmany=aux.Stringid(900000080,7),c_accept=aux.Stringid(900000080,8),c_blind=aux.Stringid(900000080,9),c_pick=aux.Stringid(900000080,10),c_keep=aux.Stringid(900000080,11),s_manifest=aux.Stringid(900000080,12),s_block=aux.Stringid(900000080,13),s_chpos=aux.Stringid(900000080,14),s_swap1=aux.Stringid(900000080,15),s_swap2=aux.Stringid(900000081,0),s_atk=aux.Stringid(900000081,1),s_tgt=aux.Stringid(900000081,2),s_two=aux.Stringid(900000081,3),t_left0=aux.Stringid(900000081,4),t_left1=aux.Stringid(900000081,5),t_left2=aux.Stringid(900000081,6),t_left3=aux.Stringid(900000081,7),t_left4=aux.Stringid(900000081,8),t_left5=aux.Stringid(900000081,9),t_done0=aux.Stringid(900000081,10),t_done1=aux.Stringid(900000081,11),t_done2=aux.Stringid(900000081,12),t_done3=aux.Stringid(900000081,13),t_done4=aux.Stringid(900000081,14),t_done5=aux.Stringid(900000081,15),t_waste1=aux.Stringid(900000082,0),t_waste2=aux.Stringid(900000082,1),t_waste3=aux.Stringid(900000082,2),t_waste4=aux.Stringid(900000082,3),t_waste5=aux.Stringid(900000082,4),t_why1=aux.Stringid(900000082,5),t_why2=aux.Stringid(900000082,6),h_manifest_0=aux.Stringid(900000082,7),h_manifest_1=aux.Stringid(900000082,8),h_manifest_2=aux.Stringid(900000082,9),h_manifest_3=aux.Stringid(900000082,10),h_manifest_4=aux.Stringid(900000082,11),h_manifest_5=aux.Stringid(900000082,12),h_vex_block_0=aux.Stringid(900000082,13),h_vex_block_1=aux.Stringid(900000082,14),h_vex_block_2=aux.Stringid(900000082,15),h_vex_block_3=aux.Stringid(900000083,0),h_vex_block_4=aux.Stringid(900000083,1),h_vex_block_5=aux.Stringid(900000083,2),h_chpos_0=aux.Stringid(900000083,3),h_chpos_1=aux.Stringid(900000083,4),h_chpos_2=aux.Stringid(900000083,5),h_chpos_3=aux.Stringid(900000083,6),h_chpos_4=aux.Stringid(900000083,7),h_chpos_5=aux.Stringid(900000083,8),h_swap_0=aux.Stringid(900000083,9),h_swap_1=aux.Stringid(900000083,10),h_swap_2=aux.Stringid(900000083,11),h_swap_3=aux.Stringid(900000083,12),h_swap_4=aux.Stringid(900000083,13),h_swap_5=aux.Stringid(900000083,14),h_vex_attack_0=aux.Stringid(900000083,15),h_vex_attack_1=aux.Stringid(900000084,0),h_vex_attack_2=aux.Stringid(900000084,1),h_vex_attack_3=aux.Stringid(900000084,2),h_vex_attack_4=aux.Stringid(900000084,3),h_vex_attack_5=aux.Stringid(900000084,4),h_ready=aux.Stringid(900000084,5),h_used=aux.Stringid(900000084,6),ban_vs1=aux.Stringid(900000084,7),ban_vs2=aux.Stringid(900000084,8),ban_vs3=aux.Stringid(900000084,9),ban_vs4=aux.Stringid(900000084,10),ban_vs5=aux.Stringid(900000084,11),ban_land1=aux.Stringid(900000084,12),ban_land2=aux.Stringid(900000084,13),ban_land3=aux.Stringid(900000084,14),ban_land4=aux.Stringid(900000084,15),ban_land5=aux.Stringid(900000085,0),ban_manifest=aux.Stringid(900000085,1),ban_chpos=aux.Stringid(900000085,2),ban_swap=aux.Stringid(900000085,3),ban_block=aux.Stringid(900000085,4),ban_vattack=aux.Stringid(900000085,5),ev_vexplay_y=aux.Stringid(900000085,6),lc_vexplay_y=aux.Stringid(900000085,7),ev_vexplay_o=aux.Stringid(900000085,8),lc_vexplay_o=aux.Stringid(900000085,9),ev_reload_y=aux.Stringid(900000085,10),lc_reload_y=aux.Stringid(900000085,11),ev_reload_o=aux.Stringid(900000085,12),lc_reload_o=aux.Stringid(900000085,13),ending_reload_y=aux.Stringid(900000085,14),ending_reload_o=aux.Stringid(900000085,15),step_vexplay_y=aux.Stringid(900000086,0),card_vexplay_y=aux.Stringid(900000086,1),step_vexplay_o=aux.Stringid(900000086,2),card_vexplay_o=aux.Stringid(900000086,3),b_play=aux.Stringid(900000086,4)}
local S=VexWin.STR
VexWin.EV_WINDOW=0x45a4e902
VexWin.EV_PLACE=EVENT_CUSTOM+900000070
VexWin.MAX=5            --Vex-set cards per opponent's turn
VexWin.last={kind='other',actor=0}
VexWin.prev={}
VexWin.mute={ab={},vs={}}   --[kind][player]={turn=,phase=} (phase nil = whole turn)
VexWin.abilities=nil        --function(p,flags) -> list of {str=,run=function(e)}
VexWin.set_on={}            --players who can Vex-set
VexWin.wait={}              --[p]=true: nothing happened since his last Vex-set
VexWin.fresh={}
VexWin.busy=false
local mem,snap,cnt,vexturn,hintfx,hintval={[0]={},[1]={}},{},{},{},{[0]={},[1]={}},{}
local job=nil

--RED MESSAGES: nothing is printed unless VEX_TRACE=true (the old switches of the test puzzles are ignored on purpose)
local function dbg(m) if _G.VEX_TRACE then Debug.Message("VEX "..m) end end
VexWin.dbg=dbg

local function rtp() return Duel.GetRealTurnPlayer and Duel.GetRealTurnPlayer() or Duel.GetTurnPlayer() end
local function rph() return Duel.GetRealPhase and Duel.GetRealPhase() or Duel.GetCurrentPhase() end
local BATTLE=PHASE_BATTLE_START|PHASE_BATTLE_STEP|PHASE_DAMAGE|PHASE_DAMAGE_CAL|PHASE_BATTLE
local function group() local ph=rph() if ph&BATTLE~=0 then return BATTLE end return ph end
local function rel(p,actor) return p==actor and '_y' or '_o' end
local function str(key,p,actor) return S[key..rel(p,actor)] or S[key..'_y'] end

--WHAT HAPPENED LAST. actor = the player who did it
function VexWin.Note(kind,actor,instep)
	VexWin.last={kind=kind,actor=actor or 0,instep=instep}
	VexWin.wait={}
end
--big announcement on the screen of player "to" (client: HINT_BANNER 231). An old client ignores it.
--(231 = the announcement, 232 = one line in the duel log of both players: the actor is the other player)
function VexWin.Banner(to,key) if S[key] then Duel.Hint(232,1-to,S[key]) Duel.Hint(231,to,S[key]) end end
VexWin.TXT=900000010   --shared texts
VexWin.NOTHING=aux.Stringid(VexWin.TXT,10)   --the only button of an empty Vex window. The client answers it alone, unless "Always pause" is on
--text of the next CARD window of both players ("Your opponent used Pos Swap")
function VexWin.CardText(kind,actor)
	for p=0,1 do local s=S['card_'..kind..rel(p,actor)] if s then Duel.Hint(HINT_EVENT,p,s) end end
end

local PHNAME={[PHASE_DRAW]='draw',[PHASE_STANDBY]='standby',[0x400]='pyramid',[0x800]='reload',[PHASE_MAIN1]='main1',[PHASE_BATTLE_STEP]='bstep',[PHASE_BATTLE]='bend',[PHASE_MAIN2]='main2',[PHASE_END]='end'}
local STEPKIND={vexplay=true,block=true,manifest=true,chpos=true,swap=true}
local function title(p,r)
	local l=VexWin.last
	if r&2~=0 then
		if l.instep and STEPKIND[l.kind] then return str('step_'..l.kind,p,l.actor) end
		return str(r&4~=0 and 'step_vattack' or 'step_attack',p,Duel.GetTurnPlayer())
	end
	if l.kind:sub(1,6)=='start_' or l.kind:sub(1,7)=='ending_' then return str(l.kind,p,l.actor) or S.ev_other_y end
	return str((r&1~=0 and 'lc_' or 'ev_')..l.kind,p,l.actor) or S.ev_other_y
end

--MUTES
local function muted(kind,p)
	local m=VexWin.mute[kind][p]
	return m and m.turn==Duel.GetTurnCount() and (not m.phase or m.phase==group())
end

---------------------------------------------------------------- VEX-SET
local function get(p,name) local c=cnt[p..name] return c and c.turn==Duel.GetTurnCount() and c.n or 0 end
local function add(p,name,k) cnt[p..name]={turn=Duel.GetTurnCount(),n=get(p,name)+k} end
local function order(p)
	local t={}
	for c in aux.Next(Duel.GetFieldGroup(p,LOCATION_DECK,0)) do t[#t+1]=c end
	table.sort(t,function(a,b) return a:GetSequence()<b:GetSequence() end)
	return t
end
--refused cards are remembered until the deck is shuffled (= the relative order of the cards changed)
local function check_shuffle(p)
	if not snap[p] then return end
	local idx,last={},0
	for i,c in ipairs(snap[p]) do idx[c]=i end
	for _,c in ipairs(order(p)) do
		local i=idx[c]
		if i then
			if i<last then mem[p]={}; snap[p]=nil; dbg("deck shuffled: refused cards forgotten") return end
			last=i
		end
	end
end
--THE VEX ZONES (engine patch 11): 5 monster zones = LOCATION_MZONE 7-11, 5 Spell/Trap zones = LOCATION_SZONE 8-12. index 0-4 = column, from the owner's left
local function free_zones(p,loc)
	local base,t=(loc==LOCATION_MZONE) and 7 or 8,{}
	for i=0,4 do if not Duel.GetFieldCard(p,loc,base+i) then t[#t+1]=i end end
	return t
end
local function capacity(p) return #free_zones(p,LOCATION_MZONE),#free_zones(p,LOCATION_SZONE) end
local function place(tc,p)
	local loc=tc:IsMonster() and LOCATION_MZONE or LOCATION_SZONE
	local free=free_zones(p,loc)
	if #free==0 then return false end
	local i=free[1]
	if #free>1 then   --the OWNER chooses: the client lights the free zones and he clicks one (it recognises the texts of 900000008 / 900000009)
		local id=(loc==LOCATION_MZONE) and 900000008 or 900000009
		Duel.Hint(HINT_EFFECT,p,tc:GetCode())   --private: HINT_CARD would show the hidden card to BOTH players
		Duel.Hint(HINT_SELECTMSG,p,aux.Stringid(id,5))
		local o={}
		for k,x in ipairs(free) do o[k]=aux.Stringid(id,x) end
		i=free[Duel.SelectOption(p,table.unpack(o))+1]
	end
	return Duel.MoveToVexZone(tc,p,p,loc,loc==LOCATION_MZONE and POS_FACEDOWN_ATTACK or POS_FACEDOWN,true,i)
end
--COUNTERS: hover your name bar. Refreshed only when a number changes. A counter at 0 that says nothing is not shown.
local function counters(p,why)
	local turn,left,done,waste=Duel.GetTurnCount(),math.max(VexWin.MAX-get(p,'used'),0),math.min(get(p,'placed'),5),math.min(get(p,'wasted'),5)
	local key=table.concat({turn,left,done,waste,why or 0},'/')
	if hintval[p]==key then return end
	hintval[p]=key
	for _,fx in ipairs(hintfx[p]) do pcall(function() fx:Reset() end) end
	hintfx[p]={}
	local function tip(desc)
		if not desc then return end
		local e=Effect.GlobalEffect()
		e:SetType(EFFECT_TYPE_FIELD)
		e:SetCode(900000070)
		e:SetProperty(EFFECT_FLAG_PLAYER_TARGET+EFFECT_FLAG_CLIENT_HINT)
		e:SetDescription(desc)
		e:SetTargetRange(1,0)
		e:SetReset(RESET_PHASE|PHASE_END)
		Duel.RegisterEffect(e,p)
		table.insert(hintfx[p],e)
	end
	tip(S['t_left'..left]); tip(S['t_done'..done]); tip(waste>0 and S['t_waste'..waste] or nil); tip(why and S['t_why'..why] or nil)
end
--how many cards can p Vex-set now? nil = not offered
local function vexset_count(p,r)
	if not VexWin.set_on[p] or p==rtp() then return nil end
	check_shuffle(p)
	local left=VexWin.MAX-get(p,'used')
	local deck=Duel.GetFieldGroupCount(p,LOCATION_DECK,0)
	local m,st=capacity(p)
	local why=left>0 and ((deck==0 and 2) or (m+st==0 and 1)) or nil
	counters(p,why)
	if left<=0 or why or r&6~=0 or VexWin.wait[p] or muted('vs',p) then return nil end
	return math.min(left,deck)
end
--returns 'back' (nothing chosen), 'used' (cards are placed) or 'pass' (refused: nothing changed on the field)
local function vexset(p,N,e)
	local n=1
	if N>1 then
		local o={}
		for i=1,N do o[i]=S['b_n'..i] end
		o[N+1]=S.b_back
		Duel.Hint(HINT_SELECTMSG,p,S.c_howmany)
		n=Duel.SelectOption(p,table.unpack(o))+1
		if n>N then return 'back' end
	end
	VexWin.Banner(1-p,'ban_vs'..n)
	--BLIND PICK by the opponent; cards refused before come back only when nothing else is left
	local pool=Duel.GetMatchingGroup(function(c) return not mem[p][c] end,p,LOCATION_DECK,0,nil)
	local n1=math.min(n,pool:GetCount())
	local g=Group.CreateGroup()
	if n1>0 then
		Duel.Hint(HINT_SELECTMSG,1-p,S.c_blind)
		g=Duel.SelectMatchingCard(1-p,function(c) return not mem[p][c] end,p,LOCATION_DECK,0,n1,n1,nil)
	end
	if n>n1 then
		Duel.Hint(HINT_SELECTMSG,1-p,S.c_blind)
		g=g+Duel.SelectMatchingCard(1-p,function(c) return mem[p][c] end,p,LOCATION_DECK,0,n-n1,n-n1,nil)
	end
	add(p,'used',n)
	snap[p]=order(p)
	--the owner sees the picks first, alone
	if g:GetCount()==1 then
		Duel.Hint(HINT_SELECTMSG,p,S.c_pick)
		Duel.SelectMatchingCard(p,function(c) return g:IsContains(c) end,p,LOCATION_DECK,0,1,1,nil)
	else
		Duel.ConfirmCards(p,g)
	end
	local mc,sc=capacity(p)
	local function fits(sg) return sg:FilterCount(Card.IsMonster,nil)<=mc and sg:FilterCount(Card.IsSpellTrap,nil)<=sc end
	local can=g:Filter(function(c) return not c:IsOriginalSetCard(0xb09) and ((c:IsMonster() and mc>0) or (c:IsSpellTrap() and sc>0)) end,nil)
	local out=g-can
	local keep=Group.CreateGroup()
	if can:GetCount()==0 then
		Duel.Hint(HINT_SELECTMSG,p,S.c_nozone)
		Duel.SelectOption(p,S.b_nozone)
	else
		Duel.Hint(HINT_SELECTMSG,p,S.c_accept)
		if Duel.SelectOption(p,S.b_accept,S.b_refuse)==0 then
			if fits(can) then keep=can:Clone()
			else
				keep=aux.SelectUnselectGroup(can,e,p,1,can:GetCount(),function(sg) return fits(sg) end,1,p,S.c_keep,nil,nil,false) or Group.CreateGroup()
				out=out+(can-keep)
			end
		end
	end
	for tc in aux.Next(g) do if not keep:IsContains(tc) then mem[p][tc]=true end end
	if keep:GetCount()==0 then
		if out:GetCount()>0 then add(p,'wasted',out:GetCount()) Duel.ConfirmCards(1-p,out) end
		counters(p)
		VexWin.wait[p]=true
		Duel.Hint(232,p,aux.Stringid(VexWin.TXT,11))
		return 'pass'
	end
	--the placement runs in ANOTHER effect (an operation that waits for a zone must not be interrupted by its own events)
	job={p=p,keep=keep,out=out}
	Duel.RaiseEvent(Group.CreateGroup(),VexWin.EV_PLACE,e,0,p,p,0)
	return 'used'
end
local function place_op()
	local j=job
	job=nil
	if not j then return end
	local p=j.p
	VexWin.busy=true
	Duel.DisableShuffleCheck(true)
	VexWin.fresh={}
	for tc in aux.Next(j.keep) do VexWin.fresh[tc]=true end
	for tc in aux.Next(j.keep) do
		if place(tc,p) then
			add(p,'placed',1)
			if not tc:IsMonster() then vexturn[tc]=Duel.GetTurnCount() end
		else j.out:AddCard(tc) end
	end
	if j.out:GetCount()>0 then add(p,'wasted',j.out:GetCount()) Duel.ConfirmCards(1-p,j.out) end
	VexWin.busy=false
	counters(p)
	VexWin.Note('vexset',p)
	VexWin.wait[p]=true
	VexWin.CardText('vexset',p)
end

---------------------------------------------------------------- THE MENU
--opts = list of {text, value}
local function menu(p,cap,opts)
	local t={}
	for i,o in ipairs(opts) do t[i]=o[1] end
	Duel.Hint(HINT_SELECTMSG,p,cap)
	return opts[Duel.SelectOption(p,table.unpack(t))+1][2]
end
--returns true when something was done
local function ask(p,r,e)
	local lastcall,step=r&1~=0,r&2~=0
	local noplay=false   --[v14] he opened the list of his Vex-Play cards and took none: the button does not come back in this window
	while true do
		local ab=(VexWin.abilities and not muted('ab',p)) and VexWin.abilities(p,r) or {}
		local N=vexset_count(p,r)
		local play=VexPlay and not noplay and not muted('ab',p) and #VexPlay.List(p)>0   --[v14] a Vex-Play card can be played now
		--the other player learns that a Vex window is open and why. It is sent for EVERY window, also an empty one: it never tells that a card is ready
		Duel.Hint(233,1-p,title(1-p,r))
		if #ab==0 and not N and not play then
			--an empty window: shown only when "Always pause" is on, like the empty card windows
			if VexWin.set_on[p] and not muted('ab',p) and not muted('vs',p) then
				Duel.Hint(HINT_SELECTMSG,p,title(p,r))
				Duel.SelectOption(p,VexWin.NOTHING)
			end
			return false
		end
		--"no more this phase" says nothing new at a last call; "no more this turn" says nothing new in the End Phase
		local m_phase,m_turn=not lastcall,rph()~=PHASE_END
		local stop=m_phase or m_turn
		local cap=title(p,r)
		local opts={}
		local room=5-1-(stop and 1 or 0)-(N and 1 or 0)-(play and 1 or 0)
		if #ab<=room then for _,a in ipairs(ab) do opts[#opts+1]={a.str,a} end
		else opts[#opts+1]={S.b_abil,'abil'} end
		if N then opts[#opts+1]={S['b_vexset'..N],'vexset'} end
		if play then opts[#opts+1]={S.b_play,'play'} end
		opts[#opts+1]={step and S.b_pass_step or S.b_pass,'pass'}
		if stop then opts[#opts+1]={S.b_stop,'stop'} end
		local a=menu(p,cap,opts)
		if a=='abil' then
			local o2={}
			for _,x in ipairs(ab) do o2[#o2+1]={x.str,x} end
			o2[#o2+1]={S.b_back,'back'}
			a=menu(p,cap,o2)   --same title: kind of window + what just happened
		end
		if a=='pass' then return false
		elseif a=='stop' then
			local o2={}
			if #ab>0 or play then
				if m_phase then o2[#o2+1]={S.b_ab_phase,{'ab',group()}} end
				if m_turn then o2[#o2+1]={S.b_ab_turn,{'ab'}} end
			end
			if N then
				if m_phase then o2[#o2+1]={S.b_vs_phase,{'vs',group()}} end
				if m_turn then o2[#o2+1]={S.b_vs_turn,{'vs'}} end
			end
			o2[#o2+1]={S.b_back,'back'}
			local m=menu(p,S.c_stop,o2)
			if m~='back' then VexWin.mute[m[1]][p]={turn=Duel.GetTurnCount(),phase=m[2]} end
			--then the menu comes back with what is left (or closes when nothing is left)
		elseif a=='play' then
			if VexPlay.Start(p,e) then return true end
			noplay=true
		elseif a=='vexset' then
			local res=vexset(p,N,e)
			if res=='used' then return true elseif res=='pass' then return false end
		elseif a~='back' then
			return a.run(e)
		end
	end
end
local function on_window(e,tp,eg,ep,ev,re,r,rp)
	if VexWin.busy or Duel.GetCurrentChain()>0 or (ep~=0 and ep~=1) then return end
	local cur=Duel.GetCurrentPhase()
	if cur==PHASE_DAMAGE or cur==PHASE_DAMAGE_CAL then return end
	--a NEW attempt to end the phase: that is what happened last
	local q,turn=VexWin.prev,Duel.GetTurnCount()
	if r&1~=0 and (not q.lc or q.ev~=ev or q.turn~=turn or q.passes>=2 or (q.ep==ep and q.passes>=1)) then
		VexWin.last={kind='ending_'..(PHNAME[ev] or 'end'),actor=rtp()}
		if ev==PHASE_MAIN1 or ev==PHASE_MAIN2 or ev==PHASE_BATTLE_STEP then VexWin.wait={} end   --the turn player chose to end: something happened
		q={passes=0}
	end
	VexWin.fresh={}
	local n={lc=r&1~=0,ev=ev,turn=turn,ep=ep,passes=(q.lc and q.passes or q.passes==0 and 0) or 0}
	VexWin.prev=n
	dbg("window p"..ep.." r="..r.." last="..VexWin.last.kind.." wait="..tostring(VexWin.wait[ep]))
	local done=ask(ep,r,e)
	n.passes=done and 0 or n.passes+1
end

---------------------------------------------------------------- INIT
local function watch(code,f)
	local e=Effect.GlobalEffect()
	e:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	e:SetProperty(EFFECT_FLAG_IGNORE_IMMUNE)
	e:SetCode(code)
	e:SetOperation(f)
	Duel.RegisterEffect(e,0)
end
--our own Vex-set is not "something that happened"
local function own(eg)
	if VexWin.busy then return true end
	if not eg or eg:GetCount()==0 then return false end
	for c in aux.Next(eg) do if not VexWin.fresh[c] then return false end end
	return true
end
function VexWin.Init()
	if VexWin.ready then return end
	VexWin.ready=true
	watch(VexWin.EV_WINDOW,on_window)
	watch(VexWin.EV_PLACE,place_op)
	for _,x in ipairs{{PHASE_DRAW,'other'},{0x400,'other'},{0x800,'other'},{PHASE_STANDBY,'start_standby'},{PHASE_MAIN1,'start_main1'},{PHASE_BATTLE_START,'start_battle'},{PHASE_MAIN2,'start_main2'},{PHASE_END,'start_end'}} do
		watch(EVENT_PHASE_START+x[1],function() VexWin.Note(x[2],rtp()) end)
	end
	local function by_rp(kind) return function(e,tp,eg,ep,ev,re,r,rp) if not own(eg) then VexWin.Note(kind,rp) end end end
	local function by_summoner(kind) return function(e,tp,eg,ep,ev,re,r,rp)
		if not own(eg) then local c=eg:GetFirst() VexWin.Note(kind,c and c:GetSummonPlayer() or rp) end end end
	watch(EVENT_DRAW,function(e,tp,eg,ep) VexWin.Note('draw',ep) end)
	watch(EVENT_SUMMON_SUCCESS,by_summoner('summon'))
	watch(EVENT_SPSUMMON_SUCCESS,by_summoner('spsummon'))
	watch(EVENT_FLIP_SUMMON_SUCCESS,by_summoner('flipsummon'))
	watch(EVENT_MSET,by_rp('mset'))
	watch(EVENT_SSET,by_rp('sset'))
	watch(EVENT_CHAIN_SOLVED,function(e,tp,eg,ep,ev,re,r,rp) VexWin.Note('chain',rp) end)
	watch(EVENT_ATTACK_ANNOUNCE,function() VexWin.wait={} end)
	watch(EVENT_ATTACK_DISABLED,function() VexWin.Note('stop',rtp()) end)
	watch(EVENT_DAMAGE_STEP_END,function() VexWin.Note('battle',rtp()) end)
	watch(EVENT_CHANGE_POS,function(e,tp,eg,ep,ev,re,r,rp)
		if not own(eg) and not VexWin.ability_running and Duel.GetCurrentPhase()&(PHASE_DAMAGE|PHASE_DAMAGE_CAL)==0 then VexWin.Note('poschange',rp) end end)
	watch(EVENT_MOVE,function(e,tp,eg) if not own(eg) then VexWin.wait={} end end)
end
function VexWin.EnableVexSet(p)
	Duel.LoadScript("bilelyugi_vex_interactions.lua")   --rules of the face-down Attack Position monsters
	VexInt.InitGlobalRules()
	if not VexWin.vs_ready then
		VexWin.vs_ready=true
		--a Vex-set Spell/Trap cannot be activated the turn it was Vex-set (it was not Set)
		local ca=Effect.GlobalEffect()
		ca:SetType(EFFECT_TYPE_FIELD)
		ca:SetCode(EFFECT_CANNOT_ACTIVATE)
		ca:SetProperty(EFFECT_FLAG_PLAYER_TARGET)
		ca:SetTargetRange(1,1)
		ca:SetValue(function(e,re,tp) return re:IsHasType(EFFECT_TYPE_ACTIVATE) and vexturn[re:GetHandler()]==Duel.GetTurnCount() end)
		Duel.RegisterEffect(ca,0)
	end
	VexWin.set_on[p]=true
end
function VexWin.IsVexsetNow(c) return vexturn[c]==Duel.GetTurnCount() end
VexWin.Used=function(p) return get(p,'used') end
VexWin.Placed=function(p) return get(p,'placed') end
