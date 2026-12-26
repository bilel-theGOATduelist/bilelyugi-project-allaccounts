import sys,random,os
import drv; from drv import *
drv.HUB=''
def one(seed):
    R=random.Random(seed); f=[(89631139,p,'LOCATION_HAND',0,D) for p in (0,1)]
    for p in (0,1):
        for s in R.sample(range(5),R.randint(1,4)): f.append(mon(R.choice([46986414,70781052,15025844,88241506]),p,s,R.choice([A,A,DEF])))
        for s in range(R.randint(0,3)): f.append(st_(R.choice([44095762,14315573]),p,s))
    P=Policy(battle=lambda s,w,st,i:'attack' if R.random()<.8 else 'end',idle=lambda s,w,st,i:R.choice(['bp','bp','ep']),
     cards=lambda s,w,st,n:R.randrange(len(n)) if n and R.random()<.4 else None,effectyn=lambda *a:R.random()<.6)
    return run(f,P,maxsteps=3000,until_turn=6)
for s in range(150): print('SEED',s); print('\n'.join(one(s)))
