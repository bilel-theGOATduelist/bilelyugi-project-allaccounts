import sys,random,signal,glob,os,json,subprocess,re,sqlite3
import drv
V='/home/claude/v11/files'
OLD='/home/claude/w/v13/CARDS_Vex-Interactions-Test_v13_GEMINI-PRO_TEST/files'
drv.defs=drv.defs.replace('"/tmp/stageA/expansions/bilelyugi.cdb"]','"/tmp/stageA/expansions/bilelyugi.cdb",*__import__("glob").glob("/tmp/bc/*.cdb"),*__import__("glob").glob("%s/expansions/*.cdb")]'%V,1)
drv.random=random; drv.srd="dirs=['%s/expansions/script']+[x[0] for x in os.walk('/tmp/cs')]\n"%V+drv.srd
TX={}
for f in glob.glob('/tmp/bc/*.cdb')+glob.glob(V+'/expansions/*.cdb'):
    for r in sqlite3.connect(f).execute('select * from texts'):
        TX[r[0]]=r
        drv.NAMES.setdefault(r[0],r[1])
def desc(d):
    c,i=d>>20,d&0xfffff
    if not c: return {27:'Before the normal draw',28:'Start Step of Battle Phase',23:'Attempting to end the Main Phase',29:'Attempting to end the Battle Phase'}.get(i,'sys%d'%i)
    return TX[c][3+i] if c in TX else '?%d,%d'%(c,i)
src=open('drv.py').read()
# readable windows
src=src.replace("            if t==40:","            if t==2:\n                hd=struct.unpack_from('<Q',m,3)[0]\n                if m[1]==3: st['cap']=desc(hd)\n                if m[1]==1: st['ev%d'%m[2]]=desc(hd); L('   (card-window text for P%d: %s)'%(m[2],desc(hd)))\n                continue\n            if t==40:",1)
src=src.replace("        elif t==14:\n            k=OPT(m[2]); L('   menu P%d %d options -> %d'%(who,m[2],k)); ri(k)\n","        elif t==14:\n            b=[desc(struct.unpack_from('<Q',m,3+8*i)[0]) for i in range(m[2])]\n            k=PICK(who,st.get('cap'),b,st); L('   [P%d] %s || %s  => %s'%(who,st.pop('cap',None),' ¦ '.join(b),b[k])); ri(k)\n",1)
old="            if a=='bp' and not m[-3]: a='ep'\n"
assert old in src
src=src.replace(old,"""            o=2; cs=[]
            for sz in (10,10,7,10,10,19):
                n=struct.unpack_from('<I',m,o)[0]; cs.append(n); o+=4+sz*n
            r=random.random()
            if cs[1] and r<.8: L('   main: SPSUMMON'); ri(1); continue
            if cs[5] and r<.8: L('   main: ACTIVATE'); ri(5|(random.randrange(cs[5])<<16)); continue
"""+old)
o15="""            mn=struct.unpack_from('<I',m,3)[0]; resp(struct.pack('<iI',0,mn)+b''.join(struct.pack('<I',k) for k in range(mn)))"""
assert o15 in src
src=src.replace(o15,"""            mn,mx,ct=struct.unpack_from('<III',m,3); ln=(len(m)-15)//max(1,ct)
            cs=[NAMES.get(struct.unpack_from('<I',m,15+ln*k)[0],struct.unpack_from('<I',m,15+ln*k)[0]) for k in range(ct)]
            n=random.randint(max(mn,min(1,mx) if random.random()<.85 else mn),min(mx,ct)) if mx>=mn else mn; ks=random.sample(range(ct),min(n,ct))
            L('   [P%d] SELECT %s %d-%d of %s -> %s'%(who,st.pop('cap',None),mn,mx,cs[:12],[cs[k] for k in ks]))
            resp(struct.pack('<iI',0,len(ks))+b''.join(struct.pack('<I',k) for k in ks))""")
ns={'__name__':'drv9'}; 
src=src.replace("src=open('/tmp/harness","src_=open('/tmp/harness")
g=drv.run.__globals__
code=compile(src[src.index('def run('):src.index("M='LOCATION_MZONE'")],'drv9','exec')
g['desc']=desc; g['PICK']=lambda *a:0; exec(code,g)
def play(path,policy,pick,seed=1,turns=5,steps=4000):
    g['PICK']=pick; text=open(path,'rb').read()
    if os.environ.get('BOTH'): text=text.replace(b'vexset="me"',b'vexset=true')
    if os.environ.get('HUMAN'): text=text.replace(b'DUEL_SIMPLE_AI',b'0')
    g['drv_puzzle']=lambda f:text
    return g['run']([],policy,maxsteps=steps,until_turn=turns)
PZ=sorted(glob.glob(V+'/puzzles/'+os.environ.get('PZ','*')+'.lua'))
def check(o):
    err=[l for l in o if l=='BAD' or 'STEP LIMIT' in l or 'RETRY' in l or ('[log]' in l and 'PASS]' not in l)]
    for l in o:
        m=re.match(r'\s+\[P(\d)\] (.*?) \|\| (.*?)  =>',l)
        if not m: continue
        cap,b=m[2],m[3].split(' ¦ ')
        if len(set(b))!=len(b): err.append('DUP BUTTON '+l)
        if cap=='None' : err.append('NO CAPTION '+l)
        if len(b)==1 and 'OK:' not in b[0] and 'Nothing to use now' not in b[0]: err.append('ONE BUTTON '+l)
        if 'None' in b or '' in b or '?' in 'zz': err.append('EMPTY '+l)
        if cap.startswith('Vex step') and any('Vex-set' in x for x in b): err.append('VEXSET IN STEP '+l)
        if len(b)>5 and not cap.startswith(('Vex-set: how','Vex window: ','Last','Vex step','Vex-set: click')): err.append('SCROLL '+l)
        if 'last call' in cap or cap.startswith('Last'):
            pass
    return err
def one(pi,seed):
    signal.alarm(40); R=random.Random(seed); random.seed(seed)
    P=drv.Policy(battle=lambda s,w,st,i:'attack' if R.random()<.75 else 'end',idle=lambda s,w,st,i:R.choice(['bp','bp','ep']),
      cards=lambda s,w,st,n:R.randrange(len(n)) if n and R.random()<.3 else None,effectyn=lambda *a:R.random()<.6)
    def pick(w,cap,b,st):
        if R.random()<.35:
            for i,x in enumerate(b):
                if 'Pass' in x[:8]: return i
        return R.randrange(len(b))
    o=play(PZ[pi],P,pick,turns=6); return check(o),o
if __name__=='__main__':
    if sys.argv[1]=='show':
        e,o=one(int(sys.argv[2]),int(sys.argv[3])); print('\n'.join(l for l in o if 'cards?' not in l or 'ACT' in l)); print(e)
    else:
        from concurrent.futures import ThreadPoolExecutor
        N=int(sys.argv[1]); jobs=[(p,s) for p in range(len(PZ)) for s in range(N)]
        def sh(j):
            p=subprocess.run([sys.executable,'-c','import v14 as v11,json;e,o=v11.one(%d,%d);print("@@"+json.dumps([e[:4],sum("vexattack" in l or "ATTACK decl" in l for l in o),sum("=> \ue905 Vex-set" in l for l in o),sum("=> \ue909 YES" in l for l in o),sum(" => " in l for l in o)]))'%j],capture_output=True,text=True)
            l=[x for x in p.stdout.splitlines() if x.startswith('@@')]
            return j,(json.loads(l[-1][2:]) if l else [['CRASH rc=%d %s'%(p.returncode,p.stderr[-300:])],0,0,0,0])
        T={}
        with ThreadPoolExecutor(8) as ex:
            for (p,s),r in ex.map(sh,jobs):
                t=T.setdefault(p,[0,0,0,0,0,None]); 
                for i in range(4): t[i]+=r[1+i]
                if r[0]: t[4]+=1; t[5]=t[5] or [s,r[0]]
        for p,t in T.items(): print(os.path.basename(PZ[p])[10:45],'attacks',t[0],'vexset',t[1],'accepted',t[2],'menus',t[3],'PROBLEMS',t[4],t[5] or '')
