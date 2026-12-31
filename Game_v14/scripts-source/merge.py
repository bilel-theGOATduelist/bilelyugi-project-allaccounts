import glob,strings
t=open('window.tmpl.lua').read().replace('--@STR@',strings.lua()); open('bilelyugi_vex_window.lua','w').write(t)
s=open('lib9.lua').read().replace('\r\n','\n')
def r(o,n,c=1):
    global s
    assert s.count(o)==c,(s.count(o),o[:80]); s=s.replace(o,n)

r('(v1.4 / engine package v9 -','(v1.5 / package v10 -')
# texts: all in VexWin.STR
i=s.index('local function S1(idx)'); j=s.index('-- Patch 12c safe Real Values')
s=s[:i]+'local T = VexWin.STR -- [LEAD v10] every text (bilelyugi_vex_windows.cdb)\n\n'+s[j:]
i=s.index('local HINT_PHASE_READY'); j=s.index('--------------------------------------------------------------------------------\n-- 2. FITS-THE-LINE')
s=s[:i]+'local HINT_PHASE_READY = T.h_ready\nlocal HINT_PHASE_USED  = T.h_used\n\n'+s[j:]
r("""			local by_max = HINT_MAP[act_id] and HINT_MAP[act_id][rule.max_uses]
			if by_max and by_max[used] then
				table.insert(desc_list, by_max[used])
			end
""","""			table.insert(desc_list, T["h_" .. act_id .. "_" .. math.min(5, rule.max_uses - used)])
""")
r('S2(8)','T.s_two'); r('S1(14)','T.s_atk'); r('S3(10)','T.s_tgt'); r('S1(10)','T.s_block'); r('S1(9)','T.s_manifest'); r('S1(11)','T.s_chpos'); r('S1(12)','T.s_swap1'); r('S1(13)','T.s_swap2')
for o in ('S2(5)','S2(1)','S2(0)','S2(2)','S2(3)','S3(11)'): r('str = '+o+', ','')
r("""					str = prof.flat_strs and prof.flat_strs[a.id] or a.str,
""","""					str = a.id == "manifest_self" and T["self_" .. (prof.name or "alpha")]
						or T["ab_" .. a.id .. "_" .. math.min(5, VexInt.GetCardUsesLeft(tc, a.id, a.rule.max_uses))],
""")
import leaders
leaders.build('../files')
open('bilelyugi_vex_interactions.lua','w').write(s)
