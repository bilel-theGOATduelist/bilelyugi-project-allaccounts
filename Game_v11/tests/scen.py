import drs,sys
from drs import *
MG,SK,EL,MX,BE,MS,CG,MD,MF=46986414,70781052,15025844,1,89631139,5318639,91152256,88241506,44095762
H='LOCATION_HAND'
def go(name,field,ab,cards=None,turn=2,idle=None,battle=None,pre='',frm=None,to=None,mst=True):
    f=list(field)
    if mst: f+=[(MS,p,S,q,D) for p in (0,1) for q in (3,4)]
    base=drs.puzzle
    def pz(x): return pre.encode()+b'\n'+base(x)
    drs.drv_puzzle=pz
    P=Policy(idle=lambda s,w,st,i:(idle(s,w,st) if idle and st['turn']==turn else None),
      battle=lambda s,w,st,i:(battle(s,w,st) if battle and st['turn']==turn else None),
      ability=lambda s,w,st,r:(ab(s,w,st,r) if st['turn']==turn else None),
      cards=lambda s,w,st,n:(cards(s,w,st,n) if cards and st['turn']==turn else None),effectyn=lambda *a:True)
    o=run(f,P,until_turn=turn+1)
    i=next(i for i,l in enumerate(o) if l.startswith('== turn %d'%turn)); o=o[i:]
    if frm: 
        j=next(j for j,l in enumerate(o) if frm in l); o=o[j:]
    if to:
        k=[j for j,l in enumerate(o) if to in l and j>0]; o=o[:k[0]+1] if k else o
    print('\n########',name); lp=None
    for l in o:
        if ' lp ' in l:
            if l!=lp: print(l)
            lp=l; continue
        print(l.replace("['MST', 'MST']",'[can]'))
summ=lambda s,w,st:'summon' if s.once('sum') else None
atk=lambda s,w,st:'attack' if s.once('atk') else None
me=0;op=1
which=sys.argv[1:]
def W(n): return not which or n in which
if W('1'): go('1',[mon(MG,0),mon(SK,0,2),(EL,0,H,0,D),mon(SK,1)],lambda s,w,st,r:'use' if w==0 and s.seen.get('mst') and r==0 and s.once('u') else None,
  lambda s,w,st,n:0 if w==1 and st['phase']==4 and n and s.seen.get('sum') and s.once('mst') else None,turn=1,idle=summ,frm='phase Main1',to='phase End')
if W('1b'): go('1b',[mon(MG,0),mon(SK,0,2)],lambda s,w,st,r:'use' if w==0 and st['phase']==4 and s.once('u') else None,turn=1,frm='phase Main1',to='main:')
if W('2'): go('2',[mon(MG,0),mon(SK,1),mon(BE,1,2),(EL,1,H,0,D)],lambda s,w,st,r:'vex' if w==0 and st['phase']==4 and s.seen.get('sum') and r==0 and s.once('v') else 'block' if w==1 and r&2 and not r&8 else None,idle=summ,pre='BT=%d'%BE,frm='main:',to='main: P1 -> bp')
if W('3'): go('3',[mon(MG,0),mon(EL,0,2,DEF),mon(BE,1)],lambda s,w,st,r:'block' if w==0 and r&2 and not r&8 else None,battle=atk,frm='phase BattleStart',to='phase Main2')
if W('4'): go('4',[mon(MG,0),mon(MD,0,2),(BE,0,H,0,D),mon(BE,1)],lambda s,w,st,r:'block' if w==0 and r&2 and not r&8 else None,battle=atk,pre='BT=%d'%MD,frm='ATTACK',to='battle menu')
if W('6'): go('6',[mon(MG,0),(EL,1,H,0,D),(EL,1,H,0,D),mon(SK,1)],lambda s,w,st,r:'nomore' if w==0 and st['phase']==4 and s.once('n') else None,idle=summ,frm='phase Main1',to='battle menu')
if W('7'): go('7',[mon(MG,0),mon(EL,0,2,DEF),(EL,0,H,0,D),mon(BE,1)],lambda s,w,st,r:'vex' if w==1 and s.seen.get('sum') and r==0 and s.once('v') else 'block' if w==0 and r&2 and not r&8 else None,idle=summ,pre='VT=%d'%MG,turn=1,frm='main:',to='main: P0 -> ep')
if W('8'): go('8',[mon(MG,0),mon(SK,1),(EL,1,H,0,D),st_(MF,1)],lambda s,w,st,r:'vex' if w==0 and s.seen.get('sum') and r==0 and s.once('v') else None,lambda s,w,st,n:n.index('MirrorForce') if 'MirrorForce' in n else None,idle=summ,frm='main:',to='main: P1 -> bp')
if W('9'): go('9',[mon(MG,0),mon(CG,1)],lambda s,w,st,r:'vex' if w==0 and st['phase']==2 and r&1 and s.once('v') else None,frm='phase Standby',to='phase Main1')
if W('10'): go('10',[mon(MG,0),mon(EL,0,2,DEF),mon(SK,1),mon(BE,1,2)],lambda s,w,st,r:('block' if w==0 else 'vex') if r&2 and s.once((w,r)) else None,battle=atk,frm='ATTACK',to='battle menu')
if W('E'): go('END PHASE / last call ability',[mon(MG,0),mon(SK,1)],lambda s,w,st,r:'use' if w==0 and st['phase'] in (2,512) and r&1 and s.once(st['phase']) else None,frm='phase Standby')
