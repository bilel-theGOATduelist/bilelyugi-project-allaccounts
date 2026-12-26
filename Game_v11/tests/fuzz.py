import sys,random,signal,multiprocessing as mp
from drv import *
TR=[44095762,14315573,44095762]
def one(seed):
    R=random.Random(seed); signal.alarm(20)
    mons=[46986414,70781052,15025844,88241506]
    f=[(89631139,p,'LOCATION_HAND',0,D) for p in (0,1)]
    for p in (0,1):
        for s in R.sample(range(5),R.randint(1,4)): f.append(mon(R.choice(mons),p,s,R.choice([A,A,DEF,'POS_FACEDOWN_ATTACK'])))
        for s in range(R.randint(0,3)): f.append(st_(R.choice(TR),p,s))
    P=Policy(battle=lambda s,w,st,i:'attack' if R.random()<.7 else 'end',
      idle=lambda s,w,st,i:R.choice(['bp','bp','ep']),
      ability=lambda s,w,st,r:R.choices(['pass','use','vex','block','nomore'],[5,1.2,3,2 if r&2 and not r&8 else 0,.4])[0],
      cards=lambda s,w,st,n:R.randrange(len(n)) if n and R.random()<.4 else None,
      effectyn=lambda *a:R.random()<.6)
    o=run(f,P,maxsteps=3000,until_turn=7)
    err=[l for l in o if l=='BAD' or 'STEP LIMIT' in l or '[log]' in l]
    # invariants
    va=sum('vexattack true' in l for l in o)
    dep=0;step=False
    for l in o:
        if 'DAMAGE STEP start' in l: dep=1
        elif 'damage step end' in l: dep=0
        elif 'ABILITY?' in l and dep: err.append('ability in damage step')
    for a,b in zip(o,o[1:]):
        if 'ABILITY? ' in a and 'r=2 ' in a and 'cards?' in b and 'pass' : pass
    return seed,err[:3],va,sum('block true' in l for l in o),sum('CHAINING' in l for l in o),' | '.join(o[-5:]) if err else ''
if __name__=='__main__':
    n=int(sys.argv[1]); bad=[];T=[0,0,0]
    ps=[]
    import subprocess,json
    from concurrent.futures import ThreadPoolExecutor
    def sh(s):
        p=subprocess.run([sys.executable,'-c','import fuzz,json;print("@@"+json.dumps(fuzz.one(%d)))'%s],capture_output=True,text=True)
        l=[x for x in p.stdout.splitlines() if x.startswith('@@')]
        return json.loads(l[-1][2:]) if l else [s,['CRASH/HANG rc=%d %s'%(p.returncode,p.stderr[-200:])],0,0,0,'']
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(sh,range(n)):
            if r[1]: bad.append(r)
            for i in range(3): T[i]+=r[2+i]
    print('duels',n,'vex attacks',T[0],'blocks',T[1],'chains',T[2],'problems',len(bad)); 
    for b in bad[:6]: print(b)
