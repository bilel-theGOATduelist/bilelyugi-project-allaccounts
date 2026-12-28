# two-player driver: every card window and every ability window is logged, both players scripted
import ctypes as C, struct, sys, os
src=open('/tmp/harness_vex2_rand.py').read()
defs=src[src.index('class CardData'):src.index("duel=C.c_void_p()\ndef script_reader")]
srd=src[src.index("def script_reader"):src.index("log=[]\ndef log_handler")]
LIB=os.environ.get('LIB','/tmp/libocgcore_lead.so')
NAMES={46986414:'Magician',70781052:'Skull',15025844:'Elf',44095762:'MirrorForce',14315573:'NegateAttack',88241506:'Maiden',89631139:'BlueEyes',5318639:'MST',91152256:'Celtic'}
import sqlite3
PH={1:'Draw',2:'Standby',4:'Main1',8:'BattleStart',16:'BattleStep',32:'Damage',64:'DmgCalc',128:'Battle',256:'Main2',512:'End'}
HUB='''
local CODE={}
local e=Effect.GlobalEffect(); e:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS); e:SetCode(0x45a4e902)
e:SetOperation(function(e,tp,eg,ep,ev,re,r,rp)
 Debug.Message(string.format("W %d %d %d",ep,r,ev))
 Debug.Message('R lp '..Duel.GetLP(0)..'/'..Duel.GetLP(1)) local a=Duel.SelectOption(ep,1,2,3,4,5,6,7,8)
 local mine=Duel.GetFieldGroup(ep,LOCATION_MZONE,0)
 local theirs=Duel.GetFieldGroup(ep,0,LOCATION_MZONE)
 local c=mine:GetFirst() or theirs:GetFirst()
 if not c then return end
 if a==1 then Duel.RaiseEvent(c,0x10000001,e,0,ep,ep,0)
 elseif a==2 then Duel.RaiseEvent(c,0x45a4e903,e,0,ep,ep,0)
 elseif a==3 then local g=mine:Filter(function(x) return x~=Duel.GetAttackTarget() and x:IsCode(BT or 15025844) end,nil)
   if g:GetCount()>0 then Debug.Message("R block "..tostring(Duel.ChangeAttackTarget(g:GetFirst(),true))) end
 elseif a==4 then local x=mine:GetMaxGroup(Card.GetAttack):GetFirst() local y=theirs:Filter(function(c) return c:IsCode(VT or 70781052) end,nil):GetFirst() or theirs:GetFirst()
   Debug.Message("R vexattack "..tostring(x~=nil and y~=nil and Duel.VexAttack(x,y)))
 end
end)
Duel.RegisterEffect(e,0)
'''
OPT=lambda n:0
def puzzle(field):
    s='Debug.SetAIName("AI")\nDebug.ReloadFieldBegin(0,5)\nDebug.SetPlayerInfo(0,8000,0,1)\nDebug.SetPlayerInfo(1,8000,0,1)\n'
    for code,p,loc,seq,pos in field: s+='Debug.AddCard(%d,%d,%d,%s,%d,%s)\n'%(code,p,p,loc,seq,pos)
    s+='for i=1,12 do Debug.AddCard(15025844,0,0,LOCATION_DECK,0,POS_FACEDOWN) Debug.AddCard(15025844,1,1,LOCATION_DECK,0,POS_FACEDOWN) end\nDebug.ReloadFieldEnd()\n'
    return (s+HUB).encode()
def drv_puzzle(f): return puzzle(f)
def run(field,policy,maxsteps=900,until_turn=3):
    g={'C':C,'os':os,'sqlite3':sqlite3,'struct':struct}
    g['lib']=lib=C.CDLL(LIB)
    exec(defs,g)
    duel=C.c_void_p(); g['duel']=duel
    exec(srd,g)
    out=[]; st={'turn':0,'phase':0}
    def L(s): out.append(s)
    def lh(_,s,t):
        s=s.decode(errors='replace')
        if s.startswith('W '):
            p,r,ev=map(int,s.split()[1:]); st['w']=(p,r,ev)
        elif s.startswith('R '): L('      '+s[2:])
        else: L('   [log] '+s)
    crd=g['RD'](g['card_reader']); csr=g['SR'](g['script_reader']); clh=g['LH'](lh); crdd=g['RDD'](lambda a,b:None)
    o=g['Opts'](); o.seed[0]=1; o.flags=0; o.team1=g['Player'](8000,0,1); o.team2=g['Player'](8000,0,1)
    o.cardReader=crd; o.scriptReader=csr; o.logHandler=clh; o.cardReaderDone=crdd
    assert lib.OCG_CreateDuel(C.byref(duel),C.byref(o))==0
    for s in [b'constant.lua',b'utility.lua']: assert g['script_reader'](None,duel.value,s)
    p=drv_puzzle(field); assert lib.OCG_LoadScript(duel,p,len(p),b'p.lua')
    lib.OCG_StartDuel(duel)
    def resp(b): lib.OCG_DuelSetResponse(duel,b,len(b))
    def ri(v): resp(struct.pack('<i',v))
    gm=lib.OCG_DuelGetMessage; gm.restype=C.c_void_p
    for step in range(maxsteps):
        status=lib.OCG_DuelProcess(duel)
        n=C.c_uint32(0); ptr=gm(duel,C.byref(n)); data=C.string_at(ptr,n.value) if n.value else b''
        i=0; ask=None
        while i<len(data):
            sz=struct.unpack_from('<I',data,i)[0]; m=data[i+4:i+4+sz]; i+=4+sz; t=m[0]
            if t==40: st['turn']+=1; st['tp']=m[1]; L('== turn %d (P%d)'%(st['turn'],m[1]))
            elif t==41: st['phase']=struct.unpack_from('<H',m,1)[0]; L('-- phase '+PH.get(st['phase'],str(st['phase'])))
            elif t==110: L('   ATTACK declared / retargeted: P%d#%d -> P%d#%d'%(m[1],struct.unpack_from('<I',m,3)[0],m[11],struct.unpack_from('<I',m,13)[0]))
            elif t==112: L('   attack negated')
            elif t==113: L('   DAMAGE STEP start')
            elif t==50: L('   move %s P%d loc %d -> P%d loc %d'%(NAMES.get(struct.unpack_from('<I',m,1)[0],'?'),m[5],m[6],m[15],m[16]))
            elif t in (60,62): L('   summon %s'%NAMES.get(struct.unpack_from('<I',m,1)[0],'?'))
            elif t==91: L('   damage %d to P%d'%(struct.unpack_from('<I',m,2)[0],m[1]))
            elif t==53: L('   position change')
            elif t==114: L('   damage step end')
            elif t==70: L('   CHAINING %s (chain %d)'%(NAMES.get(struct.unpack_from('<I',m,1)[0],struct.unpack_from('<I',m,1)[0]),m[-1] if len(m)>1 else 0))
            elif t==1: L('!! RETRY to msg %s %s'%(st.get('last'),st.get('lastm'))); return out+['BAD']
            elif t in (10,11,12,13,14,15,16,18,19,26): ask=(t,m)
        if st['turn']>=until_turn: break
        if status==0: L('DUEL END'); break
        if not ask: continue
        t,m=ask; who=m[1]; st['last']=t; st['lastm']=m.hex()[:120]
        if t==16:
            cnt=struct.unpack_from('<I',m,12)[0]; forced=m[3]
            codes=[]; k=16
            while k+4<=len(m) and len(codes)<cnt:
                codes.append(struct.unpack_from('<I',m,k)[0]); k+=(len(m)-16)//cnt
            names=[NAMES.get(c,c) for c in codes]
            a=policy('cards',who,st,names)
            L('   cards? P%d %s%s'%(who,names if names else '', ' -> ACTIVATE %s'%names[a] if a is not None and a>=0 else ''))
            ri(a if a is not None else (0 if forced else -1))
        elif t==14 and 'w' in st and m[2]==8:
            p,r,ev=st.pop('w')
            a=policy('ability',who,st,r) or 'pass'
            L('   ABILITY? P%d r=%d (%s)%s'%(who,r,PH.get(ev,ev),'' if a=='pass' else ' -> '+a))
            ri({'pass':0,'use':1,'nomore':2,'block':3,'vex':4}[a])
        elif t==14:
            k=OPT(m[2]); L('   menu P%d %d options -> %d'%(who,m[2],k)); ri(k)
        elif t==11:
            a=policy('idle',who,st,None) or ('bp' if m[-3] else 'ep')
            if a=='bp' and not m[-3]: a='ep'
            L('   main: P%d -> %s'%(who,a)); ri({'bp':6,'ep':7,'summon':0}[a])
        elif t==10:
            a=policy('battle',who,st,None) or 'end'
            to_m2,to_ep=m[-2],m[-1]
            nc=struct.unpack_from('<I',m,2)[0]; na=struct.unpack_from('<I',m,6+19*nc)[0]
            if a=='attack' and not na: a='end'
            L('   battle menu: P%d -> %s'%(who,a))
            if a=='attack': ri(1)
            else: ri(2 if to_m2 else 3)
        elif t==15:
            mn=struct.unpack_from('<I',m,3)[0]; resp(struct.pack('<iI',0,mn)+b''.join(struct.pack('<I',k) for k in range(mn)))
        elif t==13: ri(1 if policy('yesno',who,st,None) is None else 0)
        elif t==12: ri(1 if policy('effectyn',who,st,None) else 0); L('   optional effect question P%d'%who)
        elif t==19: resp(struct.pack('<i',1))
        elif t==18:
            flag=struct.unpack_from('<I',m,3)[0]; base=0
            fm=[i for i in range(7) if not (flag>>(base+i))&1]; fs=[i for i in range(8) if not (flag>>(base+8+i))&1]
            resp(bytes([who,4,fm[0]]) if fm else bytes([who,8,fs[0]]))
        else: ri(0)
    else: out.append('STEP LIMIT (stuck?)')
    lib.OCG_DestroyDuel(duel)
    return out
M='LOCATION_MZONE';S='LOCATION_SZONE';A='POS_FACEUP_ATTACK';D='POS_FACEDOWN';DEF='POS_FACEUP_DEFENSE'
def mon(c,p,seq=1,pos=A): return (c,p,M,seq,pos)
def st_(c,p,seq=0): return (c,p,S,seq,D)
# attack policy: P1 attacks once in turn 2
class Policy:
    def __init__(self,**kw): self.kw=kw; self.n={}; self.seen={}
    def __call__(self,kind,who,st,info):
        f=self.kw.get(kind)
        return f(self,who,st,info) if f else None
    def once(self,key):
        if key in self.seen: return False
        self.seen[key]=1; return True
